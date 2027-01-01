"""Personal histories, individual answers and the path of a confidence.

All queries on this service are for the keeper. Only the particular statements
delivered to an observer are included in Chronicle.known().
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import islice
from typing import TYPE_CHECKING

from .geography import _labels, label

if TYPE_CHECKING:
    from .chronicle import Chronicle


@dataclass(frozen=True, slots=True)
class ChangeOfView:
    when: Fraction
    aspect: str
    view: str
    reason: str
    initiated_by: str | None


@dataclass(frozen=True, slots=True)
class Proposal:
    when: Fraction
    proposer: str
    participants: tuple[str, ...]
    terms: str
    consequences: str | None


@dataclass(frozen=True, slots=True)
class Answer:
    when: Fraction
    person: str
    decision: str


@dataclass(frozen=True, slots=True)
class Confidence:
    speaker: str
    listener: str
    request: str
    understood: str
    circle: frozenset[str]


@dataclass(frozen=True, slots=True)
class Disclosure:
    when: Fraction
    observer: str
    source: str
    statement: str
    inference: str | None
    speaker: str | None
    previous: int | None


class Social:
    """No score, group decision or automatic forgiveness."""

    def __init__(self, session: Chronicle):
        self._session = session
        self._views: dict[tuple[str, str], list[ChangeOfView]] = {}
        # Standing uses first-mention order. The GM also needs the two
        # latest states per aspect, in order of most recent change.
        self._standing = {}
        self._recent_views = {}
        self._proposals: dict[str, Proposal] = {}
        self._answers: dict[str, list[Answer]] = {}
        self._confidences: dict[str, Confidence] = {}
        self._traces: dict[str, list[Disclosure]] = {}

    def _log(self, *event):
        self._session._journal.append(["social", *event])

    def _inherit(self, original: str, new: str) -> None:
        """A copied account has a source. The split already copied the account itself."""
        for trace in self._traces.values():
            for i, old in enumerate(tuple(trace)):
                if old.observer == original:
                    trace.append(Disclosure(self._session.now, new, "Shared memory",
                                            old.statement, None, None, i))

    def _person(self, key):
        key = label(key)
        self._session.people.person(key)
        return key

    def _pair(self, first, second):
        first, second = self._person(first), self._person(second)
        if first == second:
            raise ValueError("expected two different people")
        return first, second

    def record(self, who: str, toward: str, aspect: str, view: str, *,
               reason: str, initiated_by: str | None = None) -> None:
        """Change one aspect in one direction. A reason can stay private."""
        pair = self._pair(who, toward)
        aspect, view, reason = map(label, (aspect, view, reason))
        if initiated_by is not None:
            initiated_by = self._person(initiated_by)
        change = ChangeOfView(self._session.now, aspect, view, reason, initiated_by)
        self._views.setdefault(pair, []).append(change)
        standing = self._standing.setdefault(pair, {})
        changes = self._recent_views.setdefault(pair, {})
        changes.pop(aspect, None)
        changes[aspect] = standing.get(aspect), change
        standing[aspect] = view
        self._log("view", *pair, aspect, view, reason, initiated_by)

    def history(self, who: str, toward: str) -> tuple[ChangeOfView, ...]:
        return tuple(self._views.get(self._pair(who, toward), ()))

    def standing(self, who: str, toward: str) -> dict[str, str]:
        return self._standing.get(self._pair(who, toward), {}).copy()

    def _towards(self, who, toward, *, limit):
        items = self._standing.get(self._pair(who, toward), {}).items()
        if limit is None or limit >= len(items):
            return tuple(items)
        return tuple(reversed(tuple(islice(reversed(items), limit))))

    def propose(self, key: str, proposer: str, participants, terms: str, *,
                consequences: str | None = None) -> None:
        """Freeze the question. List everyone whose assent matters, including any sponsor."""
        key, terms = label(key), label(terms)
        if key in self._proposals:
            raise ValueError("proposal already exists")
        proposer = self._person(proposer)
        self._session.people._active(proposer)
        parties = _labels(participants)
        if not parties or len(set(parties)) != len(parties):
            raise ValueError("expected a nonempty list of distinct participants")
        for who in parties:
            self._person(who)
        if consequences is not None:
            consequences = label(consequences)
        self._proposals[key] = Proposal(self._session.now, proposer, parties, terms, consequences)
        self._answers[key] = []
        self._log("proposal", key, proposer, parties, terms, consequences)

    def proposal(self, key: str) -> Proposal:
        return self._proposals[key]

    def answer(self, key: str, person: str, decision: str) -> None:
        """An explicit present choice. Does not enact a vow or disclose any answer."""
        person = self._person(person)
        if person not in self.proposal(key).participants:
            raise ValueError("this person cannot answer for the participants")
        if decision not in ("accept", "decline", "undecided", "withdraw"):
            raise ValueError("unknown decision")
        self._session.people._active(person)
        self._answers[key].append(Answer(self._session.now, person, decision))
        if decision != "accept":
            self._session.arts._withdrawn(key)
        self._log("answer", key, person, decision)

    def answers(self, key: str) -> tuple[Answer, ...]:
        return tuple(self._answers[key])

    def agreed(self, key: str) -> bool:
        """Only the latest recorded answers to these exact terms count."""
        latest = {entry.person: entry.decision for entry in self.answers(key)}
        return all(latest.get(who) == "accept" for who in self.proposal(key).participants)

    def confide(self, key: str, speaker: str, listener: str, request: str, *,
                understood: str, source: str, circle=()) -> None:
        """The listener hears the request. Permission to know does not transmit it."""
        key, request, understood, source = map(label, (key, request, understood, source))
        if key in self._confidences:
            raise ValueError("confidence already registered")
        speaker, listener = self._pair(speaker, listener)
        self._session.people._active(speaker)
        self._session.people._active(listener)
        others = tuple(self._person(who) for who in _labels(circle))
        self._confidences[key] = Confidence(speaker, listener, request, understood,
                                            frozenset((speaker, listener, *others)))
        self._traces[key] = []
        self._deliver(key, listener, source, request, understood, speaker, None)
        self._log("confidence", key, speaker, listener, request, understood, source, others)

    def confidence(self, key: str) -> Confidence:
        return self._confidences[key]

    def _deliver(self, key, observer, source, statement, inference, speaker, previous):
        trace = self._traces[key]
        event = Disclosure(self._session.now, observer, source, statement, inference,
                           speaker, previous)
        # The subject is a neutral handle. Keep causal links and private readings out.
        self._session._receive(observer, key, source, statement)
        trace.append(event)
        return len(trace) - 1

    def observe(self, key: str, observer: str, source: str, statement: str, *,
                inference: str | None = None) -> int:
        """An independent sighting. Only disclose the sensory evidence."""
        observer = self._person(observer)
        self._session.people._active(observer)
        source, statement = label(source), label(statement)
        if inference is not None:
            inference = label(inference)
        index = self._deliver(key, observer, source, statement, inference, None, None)
        self._log("observe", key, observer, source, statement, inference)
        return index

    def relay(self, key: str, speaker: str, listener: str, statement: str, *,
              source: str, previous: int, inference: str | None = None) -> int:
        """Trace a retelling or correction without disclosing the chain."""
        speaker, listener = self._pair(speaker, listener)
        self._session.people._active(speaker)
        self._session.people._active(listener)
        source, statement = label(source), label(statement)
        if inference is not None:
            inference = label(inference)
        trace = self._traces[key]
        if type(previous) is not int or not 0 <= previous < len(trace):
            raise ValueError("unknown earlier disclosure")
        if trace[previous].observer != speaker and not (
                previous == 0 and self.confidence(key).speaker == speaker):
            raise ValueError("speaker did not receive that account")
        index = self._deliver(key, listener, source, statement, inference, speaker, previous)
        self._log("relay", key, speaker, listener, statement, source, previous, inference)
        return index

    def trace(self, key: str) -> tuple[Disclosure, ...]:
        return tuple(self._traces[key])

    def first_outside(self, key: str) -> Disclosure | None:
        circle = self.confidence(key).circle
        return next((event for event in self._traces[key] if event.observer not in circle), None)

    def _replay(self, event):
        match event:
            case ["view", who, toward, aspect, view, why, actor]:
                self.record(who, toward, aspect, view, reason=why, initiated_by=actor)
            case ["proposal", key, who, parties, terms, effects]:
                self.propose(key, who, parties, terms, consequences=effects)
            case ["answer", key, who, decision]:
                self.answer(key, who, decision)
            case ["confidence", key, who, other, request, interpretation, source, circle]:
                self.confide(key, who, other, request, understood=interpretation,
                             source=source, circle=circle)
            case ["observe", key, who, source, text, reading]:
                self.observe(key, who, source, text, inference=reading)
            case ["relay", key, who, other, text, source, index, reading]:
                self.relay(key, who, other, text, source=source, previous=index, inference=reading)
            case _:
                raise ValueError("unknown social event")
