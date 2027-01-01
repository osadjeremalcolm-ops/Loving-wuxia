"""Agreed challenges and exchanges. The keeper judges what actually happened."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from typing import TYPE_CHECKING

from .geography import _labels, label

if TYPE_CHECKING:
    from .chronicle import Chronicle


@dataclass(frozen=True, slots=True)
class Terms:
    place: str
    purpose: str
    objective: str
    permitted: str
    forbidden: str
    risks: str
    stakes: str
    judge: str
    limit: int | None = None

    def __post_init__(self):
        for name in ("place", "purpose", "objective", "permitted", "forbidden",
                     "risks", "stakes", "judge"):
            object.__setattr__(self, name, label(getattr(self, name)))
        if self.limit is not None and (type(self.limit) is not int or self.limit < 1):
            raise ValueError("time limit must be a positive number of intervals")

    def wording(self) -> str:
        # Escape line breaks so a clause cannot shift across field boundaries.
        fields = asdict(self)
        fields["limit"] = "Untimed" if self.limit is None else f"{self.limit} intervals"
        return "\n".join(f"{k.title()} · {json.dumps(v, ensure_ascii=False)}"
                         for k, v in fields.items())


@dataclass(frozen=True, slots=True)
class Exchange:
    when: Fraction
    action: str
    detail: str
    actor: str | None
    witnesses: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Bout:
    parties: tuple[str, ...]
    terms: Terms
    proposal: str
    meeting: str | None
    round: int | None
    status: str = "offered"
    position: str = ""
    intervals: int = 0
    exchanges: tuple[Exchange, ...] = ()
    outcome: str | None = None
    winner: str | None = None


class Bouts:
    """The first two parties compete. Companions decide for themselves as well."""

    def __init__(self, session: Chronicle):
        self._session = session
        self._bouts: dict[str, Bout] = {}

    def _log(self, *event):
        self._session._journal.append(["bout", *event])

    def get(self, key: str) -> Bout:
        b = self._bouts[label(key)]
        if b.meeting is not None and b.status != "closed":
            meeting = self._session.meetings.get(b.meeting)
            pair = b.parties[:2]
            if (meeting.round != b.round or
                    (pair not in meeting.pending and pair[::-1] not in meeting.pending)):
                # Withdrawal, a shared award or an alternative agreement ended this slot.
                return replace(b, status="closed")
        return b

    def _reserved(self, meeting, stage, pair):
        """One live bout or concluded verdict may occupy a pending appointment."""
        for b in self._bouts.values():
            if (b.meeting == meeting and b.round == stage
                    and b.parties[:2] in (pair, pair[::-1])
                    and (b.status in ("live", "paused") or b.outcome is not None)):
                return b
        return None

    def _pairing(self, meeting, parties):
        if meeting is None:
            return None
        m = self._session.meetings.get(meeting)
        pair = parties[:2]
        if pair not in m.pending and pair[::-1] not in m.pending:
            raise ValueError("this pairing is not outstanding")
        return m.round

    def challenge(self, key: str, challenger: str, opponent: str, terms: Terms, *,
                  companions=(), meeting: str | None = None) -> Bout:
        parties = (label(challenger), label(opponent), *_labels(companions))
        return self._offer(key, parties, terms, meeting, replay=False)

    def _offer(self, key, parties, terms, meeting, *, replay):
        key = label(key)
        if key in self._bouts or not isinstance(terms, Terms):
            raise ValueError("use a fresh key and Terms")
        if len(parties) < 2 or len(set(parties)) != len(parties) or terms.judge in parties:
            raise ValueError("distinct entrants, companions and judge required")
        c = self._session
        c.atlas.place(terms.place)
        c.people.person(terms.judge)
        if meeting is not None:
            meeting = label(meeting)
        stage = self._pairing(meeting, parties)
        if stage and terms.limit is not None:
            raise ValueError("deciders have no time limit")
        proposal = f"bout/{key}"
        if replay:
            offer = c.social.proposal(proposal)
            if (offer.participants != parties or offer.proposer != parties[0]
                    or offer.terms != terms.wording()):
                raise ValueError("challenge must match its original proposal")
        else:
            c.social.propose(proposal, parties[0], parties, terms.wording())
        self._bouts[key] = Bout(parties, terms, proposal, meeting, stage)
        self._log("offer", key, parties, asdict(terms), meeting)
        return self._bouts[key]

    def answer(self, key: str, person: str, decision: str) -> None:
        bout = self.get(key)
        if bout.status == "closed":
            raise ValueError("bout already closed")
        self._session.social.answer(bout.proposal, person, decision)

    def _here(self, person, place):
        c = self._session
        mind = c.people._active(person).mind
        if not any(c.atlas.contains(place, c.atlas.position(body)) for body in mind.focus):
            raise ValueError("no focused body at the venue")

    def start(self, key: str, *, position: str) -> Bout:
        key, position = label(key), label(position)
        old = self.get(key)
        if old.status != "offered" or not self._session.social.agreed(old.proposal):
            raise ValueError("all participants must accept before the start")
        if self._pairing(old.meeting, old.parties) != old.round:
            raise ValueError("pairing belongs to a different round")
        if old.meeting and self._reserved(old.meeting, old.round, old.parties[:2]):
            raise ValueError("this appointment already has a bout or result")
        for person in (*old.parties, old.terms.judge):
            self._here(person, old.terms.place)
        self._bouts[key] = replace(old, status="live", position=position)
        self._log("start", key, position)
        return self._bouts[key]

    def exchange(self, key: str, action: str, detail: str, *, actor=None, position=None,
                 witnesses=()) -> Bout:
        """Record one consequential beat without advancing time or drafting a witness account.

        For win and ruling the actor is the winner. For concede it is the entrant
        who yields. A pause or stop can be recorded after incapacitation.
        """
        start = len(self._session._journal)
        result = self._exchange(key, action, detail, actor=actor, position=position,
                                witnesses=witnesses, log=True)
        self._session.relationships._bout(label(key), result, start)
        return result

    def _exchange(self, key, action, detail, *, actor, position, witnesses, log=False):
        """A measured move can own the journal event for the entire exchange."""
        key, action, detail = map(label, (key, action, detail))
        old = self.get(key)
        if old.status not in ("live", "paused"):
            raise ValueError("no bout underway")
        if old.status == "paused" and action not in ("resume", "stop", "ruling", "concede"):
            raise ValueError("the judge must resume the bout first")
        if action in ("win", "ruling", "concede"):
            actor = label(actor)
            if actor not in old.parties[:2]:
                raise ValueError("name one of the two competitors")
        elif actor is not None:
            raise ValueError("unexpected actor")
        if position is not None:
            position = label(position)
        witnesses = tuple(dict.fromkeys(_labels(witnesses)))
        for who in witnesses:
            self._here(who, old.terms.place)
        if action not in ("pause", "stop", "concede", "ruling"):
            if not self._session.social.agreed(old.proposal):
                raise ValueError("participation withdrawn")
            for who in (*old.parties, old.terms.judge):
                self._here(who, old.terms.place)
        if action == "concede":
            self._here(actor, old.terms.place)
        if action == "ruling":
            self._here(old.terms.judge, old.terms.place)

        status, intervals = old.status, old.intervals
        outcome = winner = None
        if action in ("win", "ruling"):
            outcome, winner = action, actor
        elif action == "concede":
            outcome = "concession"
            winner = next(p for p in old.parties[:2] if p != actor)
        elif action == "interval":
            if old.terms.limit is None:
                raise ValueError("untimed bout")
            intervals += 1
            if intervals == old.terms.limit:
                outcome = "draw"
        elif action == "draw":
            if old.round or old.terms.limit is not None:
                raise ValueError("cannot declare an early or deciding draw")
            outcome = "draw"
        elif action == "pause":
            status = "paused"
        elif action == "resume" and old.status == "paused":
            status = "live"
        elif action == "stop":
            status = "closed"
        elif action == "reset":
            if position is None:
                raise ValueError("supply the restart position")
        elif action != "move":
            raise ValueError("unknown exchange")
        event = Exchange(self._session.now, action, detail, actor, witnesses)
        result = replace(old, status="closed" if outcome else status,
                         position=position or old.position, intervals=intervals,
                         exchanges=old.exchanges + (event,), outcome=outcome, winner=winner)
        self._bouts[key] = result
        if log:
            self._log("exchange", key, action, detail, actor, position, witnesses)
        return result

    def file(self, key: str):
        """Send a concluded result to its meeting. Only the meeting logs the marks."""
        b = self.get(key)
        if b.meeting is None or b.outcome is None:
            raise ValueError("no meeting result to file")
        if self._pairing(b.meeting, b.parties) != b.round:
            raise ValueError("different round")
        return self._session.meetings.record(b.meeting, *b.parties[:2], b.outcome,
                                             winner=b.winner, reason=b.exchanges[-1].detail)

    def _replay(self, event):
        match event:
            case ["offer", key, list() as parties, dict() as terms, meeting]:
                self._offer(key, _labels(parties), Terms(**terms), meeting, replay=True)
            case ["start", key, position]:
                self.start(key, position=position)
            case ["exchange", key, action, text, actor, position, witnesses]:
                self.exchange(key, action, text, actor=actor, position=position,
                              witnesses=witnesses)
            case _:
                raise ValueError("unknown bout event")
