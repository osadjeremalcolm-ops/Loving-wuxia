"""Phase V martial meetings. The GM resolves the bouts and supplies the lots."""

from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import combinations
from typing import TYPE_CHECKING

from .geography import label

if TYPE_CHECKING:
    from .chronicle import Chronicle


@dataclass(frozen=True, slots=True)
class Result:
    a: str
    b: str
    outcome: str
    winner: str | None
    reason: str
    round: int
    when: Fraction


@dataclass(frozen=True, slots=True)
class Withdrawal:
    person: str
    reason: str
    when: Fraction


@dataclass(frozen=True, slots=True)
class Meeting:
    """Round zero awards marks. Later rounds decide the prize without rescoring."""

    prize: str
    entrants: tuple[str, ...] = ()
    locked: bool = False
    pending: tuple[tuple[str, str], ...] = ()
    results: tuple[Result, ...] = ()
    withdrawals: tuple[Withdrawal, ...] = ()
    contenders: tuple[str, ...] = ()
    winners: tuple[str, ...] = ()
    round: int = 0
    bye: str | None = None

    @property
    def next_pair(self) -> tuple[str, str] | None:
        return self.pending[0] if self.pending else None

    @property
    def standings(self) -> dict[str, int]:
        """Marks in entry order, including those earned before a withdrawal."""
        points = dict.fromkeys(self.entrants, 0)
        for result in self.results:
            if result.round:
                continue
            if result.winner is None:
                points[result.a] += 1
                points[result.b] += 1
            else:
                points[result.winner] += 2
        return points


def _settle(m: Meeting) -> Meeting:
    if m.pending:
        return m
    contenders = m.contenders
    if not m.round:
        marks = m.standings
        for w in m.withdrawals:
            marks.pop(w.person, None)
        top = max(marks.values())
        contenders = tuple(p for p, score in marks.items() if score == top)
    winners = contenders if len(contenders) == 1 else ()
    return replace(m, contenders=contenders, winners=winners)


def _ordered(items) -> tuple:
    if not isinstance(items, (tuple, list)):
        raise TypeError("expected a list or tuple in draw order")
    return tuple(items)


def _field(m: Meeting, names) -> tuple[str, ...]:
    order = tuple(label(p) for p in _ordered(names))
    if not m.contenders or sorted(order) != sorted(m.contenders):
        raise ValueError("include each surviving contender exactly once")
    return order


class Meetings:
    def __init__(self, session: Chronicle):
        self._session = session
        self._events: dict[str, Meeting] = {}

    def get(self, key: str) -> Meeting:
        return self._events[label(key)]

    def _open(self, key: str) -> Meeting:
        m = self.get(key)
        if m.winners:
            raise ValueError("prize already decided")
        return m

    def _active(self, person: str) -> None:
        if self._session.people.experience(person).state != "active":
            raise ValueError("entrant is not active")

    def _update(self, key, meeting, action, *fields) -> Meeting:
        key = label(key)
        self._events[key] = meeting
        self._session._journal.append(["meeting", action, key, *fields])
        return meeting

    def _require_filed(self, key, meeting, person=None):
        for pair in meeting.pending:
            if person is None or person in pair:
                bout = self._session.bouts._reserved(label(key), meeting.round, pair)
                if bout is not None and bout.outcome is not None:
                    raise ValueError("file the completed bout before changing the field")

    def create(self, key: str, prize: str) -> Meeting:
        key, prize = label(key), label(prize)
        if key in self._events:
            raise ValueError("meeting already exists")
        return self._update(key, Meeting(prize), "create", prize)

    def enter(self, key: str, person: str) -> Meeting:
        m, person = self._open(key), label(person)
        if m.locked or person in m.entrants or any(w.person == person for w in m.withdrawals):
            raise ValueError("entry closed or already registered")
        self._active(person)
        return self._update(key, replace(m, entrants=(*m.entrants, person)), "enter", person)

    def lock(self, key: str, order=None) -> Meeting:
        """Close entry. Optional order lists every unordered pair exactly once."""
        m = self._open(key)
        if m.locked or len(m.entrants) < 2:
            raise ValueError("need an open meeting with at least two entrants")
        for p in m.entrants:
            self._active(p)
        pairs = tuple(combinations(m.entrants, 2))
        if order is not None:
            draw = tuple(tuple(label(p) for p in _ordered(pair)) for pair in _ordered(order))
            if (len(draw) != len(pairs) or any(len(pair) != 2 for pair in draw)
                    or set(map(frozenset, pairs)) != set(map(frozenset, draw))):
                raise ValueError("every pair must meet once")
            pairs = draw
        return self._update(key, replace(m, locked=True, pending=pairs), "lock", pairs)

    def record(self, key: str, a: str, b: str, outcome: str, *,
               winner: str | None = None, reason: str) -> Meeting:
        """Resolve a pending appointment from a GM verdict, in either orientation."""
        m = self._open(key)
        a, b, outcome, reason = map(label, (a, b, outcome, reason))
        pair = (a, b) if (a, b) in m.pending else (b, a)
        if pair not in m.pending:
            raise ValueError("pair is not pending")
        if outcome == "draw":
            if m.round or winner is not None:
                raise ValueError("a draw requires a pool bout and no winner")
        elif outcome in ("win", "ruling", "concession", "walkover"):
            winner = label(winner)
            if winner not in pair:
                raise ValueError("winner must be one of the pair")
        else:
            raise ValueError("unknown meeting outcome")
        reserved = self._session.bouts._reserved(label(key), m.round, pair)
        if reserved is not None and (reserved.outcome != outcome or reserved.winner != winner
                                     or reserved.exchanges[-1].detail != reason):
            raise ValueError("use the verdict of the linked bout")
        result = Result(a, b, outcome, winner, reason, m.round, self._session.now)
        survivors = tuple(p for p in m.contenders if p not in pair or p == winner)
        m = replace(m, pending=tuple(x for x in m.pending if x != pair),
                    results=(*m.results, result), contenders=survivors)
        return self._update(key, _settle(m), "record", a, b, outcome, winner, reason)

    def withdraw(self, key: str, person: str, *, reason: str) -> Meeting:
        """Record departure, conceding only appointments still outstanding."""
        m, person, reason = self._open(key), label(person), label(reason)
        if (person not in (m.contenders or m.entrants)
                or any(w.person == person for w in m.withdrawals)):
            raise ValueError("person is outside the field")
        self._require_filed(key, m, person)
        now = self._session.now
        m = replace(m, withdrawals=(*m.withdrawals, Withdrawal(person, reason, now)))
        if not m.locked:
            m = replace(m, entrants=tuple(p for p in m.entrants if p != person))
        else:
            concessions = tuple(
                Result(a, b, "concession", b if person == a else a, reason, m.round, now)
                for a, b in m.pending if person in (a, b)
            )
            m = _settle(replace(m, results=m.results + concessions,
                                pending=tuple(pair for pair in m.pending if person not in pair),
                                contenders=tuple(p for p in m.contenders if p != person),
                                bye=None if m.bye == person else m.bye))
        return self._update(key, m, "withdraw", person, reason)

    def lots(self, key: str, order: tuple[str, ...]) -> Meeting:
        """Draw each deciding round. Consecutive names pair, an odd last name waits."""
        m = self._open(key)
        if m.pending:
            raise ValueError("round still in progress")
        order = _field(m, order)
        for p in order:
            self._active(p)
        pairs = tuple(zip(order[::2], order[1::2]))
        bye = order[-1] if len(order) % 2 else None
        m = replace(m, pending=pairs, round=m.round + 1, bye=bye)
        return self._update(key, m, "lots", order)

    def share(self, key: str, agreed: tuple[str, ...]) -> Meeting:
        """All surviving contenders have agreed to end the contest and share."""
        m = self._open(key)
        agreed = _field(m, agreed)
        self._require_filed(key, m)
        for p in agreed:
            self._active(p)
        m = replace(m, pending=(), winners=m.contenders, bye=None)
        return self._update(key, m, "share", agreed)

    def _replay(self, event):
        match event:
            case ["create", key, prize]:
                self.create(key, prize)
            case ["enter", key, person]:
                self.enter(key, person)
            case ["lock", key, order]:
                self.lock(key, order)
            case ["record", key, a, b, outcome, winner, reason]:
                self.record(key, a, b, outcome, winner=winner, reason=reason)
            case ["withdraw", key, who, reason]:
                self.withdraw(key, who, reason=reason)
            case ["lots", key, order]:
                self.lots(key, order)
            case ["share", key, agreed]:
                self.share(key, agreed)
            case _:
                raise ValueError("unknown meeting event")
