"""Qualitative crossings and losses. The keeper establishes what the evidence proves."""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .geography import _labels, label
from .realms import REALMS, Realm, realm
from .routes import minutes


def _names(items):
    return tuple(dict.fromkeys(_labels(items)))


def _rank(value):
    # Zero denotes a person before their first lasting refinement.
    return 0 if type(value) is int and value == 0 else realm(value).rank


@dataclass(frozen=True, slots=True)
class Attainment:
    when: Fraction
    rank: int
    highest: int
    basis: str
    functions: tuple[str, ...]
    change: str
    reason: str

    @property
    def current(self) -> Realm | None:
        return realm(self.rank) if self.rank else None

    @property
    def next_realm(self) -> Realm | None:
        return REALMS[self.rank] if self.rank < len(REALMS) else None


@dataclass(frozen=True, slots=True)
class Influence:
    """A restriction or conditional aid. Times are absolute reference minutes."""

    person: str
    kind: str
    functions: tuple[str, ...]
    source: str
    start: Fraction
    until: Fraction | None
    ended: Fraction | None = None
    reason: str | None = None


@dataclass(frozen=True, slots=True)
class Attempt:
    person: str
    target: int
    revision: int
    method: str
    kind: str
    course: str | None
    risk: str | None
    proposal: str | None
    when: Fraction


@dataclass(frozen=True, slots=True)
class Demonstration:
    """What happened, what sustained it and what remains after the event."""

    observation: str
    source: str
    basis: str
    retained: str = ""
    dependency: str = ""

    def __post_init__(self):
        for key in ("observation", "source", "basis"):
            object.__setattr__(self, key, label(getattr(self, key)))
        for key in ("retained", "dependency"):
            value = getattr(self, key)
            if value != "":
                object.__setattr__(self, key, label(value))
        if self.basis not in ("uncertain", "borrowed", "independent", "integrated"):
            raise ValueError("identify the basis of the achievement")
        if self.basis == "integrated" and not self.dependency:
            raise ValueError("name the lasting relationship that makes this possible")

    @property
    def lasting(self) -> bool:
        return self.basis in ("independent", "integrated") and bool(self.retained)


@dataclass(frozen=True, slots=True)
class Breakthrough:
    when: Fraction
    attempt: Attempt
    outcome: str
    evidence: Demonstration
    changes: str
    witnesses: tuple[str, ...]
    body: str
    costs: tuple[tuple[str, Fraction], ...]
    consequence: str | None
    after: Attainment


class Progression:
    def __init__(self, session):
        self._session = session
        self._history: dict[str, list[Attainment]] = {}
        self._influences: dict[str, Influence] = {}
        self._attempts: dict[str, Attempt] = {}
        self._results: dict[str, Breakthrough] = {}

    def _log(self, *event):
        self._session._journal.append(["progression", *event])

    def history(self, person: str) -> tuple[Attainment, ...]:
        return tuple(self._history[label(person)])

    def get(self, person: str) -> Attainment:
        return self._history[label(person)][-1]

    def establish(self, person, attained, *, basis: str, functions=()) -> Attainment:
        """Open an existing life at any supported rank. Later changes keep its history."""
        person, rank, basis = label(person), _rank(attained), label(basis)
        self._session.people.person(person)
        if person in self._history:
            raise ValueError("already established")
        state = Attainment(self._session.now, rank, rank, basis, _names(functions),
                           "established", basis)
        self._history[person] = [state]
        self._log("establish", person, rank, basis, state.functions)
        return state

    def change(self, person, kind, *, basis, reason, functions=None, surviving=None):
        """Reassess a structure. Temporary loss of access goes through influence()."""
        person, kind, basis, reason = map(label, (person, kind, basis, reason))
        old = self.get(person)
        if kind in ("regression", "relinquishment"):
            rank = _rank(surviving)
            if rank >= old.rank or functions is None:
                raise ValueError("name the lower attainment and the functions still intact")
        elif kind in ("damage", "repair", "adaptation") and surviving is None:
            rank = old.rank
        else:
            raise ValueError("this change cannot establish a higher realm")
        retained = old.functions if functions is None else _names(functions)
        after = Attainment(self._session.now, rank, old.highest, basis, retained, kind, reason)
        updates = self._session.practitioners._crossing(person, old, after)
        self._session.practitioners._apply(updates)
        self._history[person].append(after)
        self._session.energy._crossing(person, old, after)
        self._log("change", person, kind, basis, reason, retained,
                  rank if surviving is not None else None)
        return after

    def influence(self, key, person, kind, functions, *, source, duration=None) -> Influence:
        """Apply a seal or assistance for as long as the indicated circumstances hold."""
        key, person, kind, source = map(label, (key, person, kind, source))
        self.get(person)
        names = _names(functions)
        if key in self._influences or not names or kind not in ("seal", "aid"):
            raise ValueError("use a fresh key, seal or aid, and affected functions")
        now = self._session.now
        if duration is not None:
            duration = minutes(duration, "duration", positive=True)
        until = None if duration is None else now + duration
        effect = Influence(person, kind, names, source, now, until)
        self._influences[key] = effect
        self._log("influence", key, person, kind, names, source, duration)
        return effect

    def effect(self, key: str) -> Influence:
        return self._influences[label(key)]

    def _live(self, effect):
        return (effect.ended is None and (effect.until is None or self._session.now < effect.until)
                and self._session.alchemy.live(effect) and self._session.formations._supports(effect))

    def end(self, key: str, *, reason: str) -> None:
        key, reason = label(key), label(reason)
        effect = self.effect(key)
        if not self._live(effect):
            raise ValueError("the influence already ended")
        self._influences[key] = replace(effect, ended=self._session.now, reason=reason)
        self._log("end", key, reason)

    def sealed(self, person: str, *functions: str) -> bool:
        """Check restrictions on a demonstrated use, including rank-based workings."""
        person = label(person)
        self.get(person)
        uses = set(_names(functions))
        return any(effect.person == person and effect.kind == "seal" and self._live(effect)
                   and not uses.isdisjoint(effect.functions)
                   for effect in self._influences.values())

    def available(self, person: str) -> frozenset[str]:
        """Functions with a source and no remaining seal. Other scene checks still apply."""
        person = label(person)
        present = set(self.get(person).functions)
        blocked = set()
        for effect in self._influences.values():
            if effect.person == person and self._live(effect):
                (present if effect.kind == "aid" else blocked).update(effect.functions)
        return frozenset(present - blocked)

    def _until(self, effect):
        formations = self._session.formations
        if effect.source in formations._seals and self._influences.get(effect.source) is effect:
            return formations.until(effect)
        return self._session.alchemy.until(effect)

    def available_since(self, person, function):
        """Earliest continuous support on the current basis, including overlapping aid."""
        person, function = label(person), label(function)
        if function not in self.available(person):
            raise ValueError("the required function is unavailable or sealed")
        state = self.get(person)
        since = state.when if function in state.functions else self._session.now
        unsealed = state.when
        # Effects enter in start order. A chain of adjoining loans can cover
        # the work, except for time when a seal prevented use.
        for effect in reversed(self._influences.values()):
            if effect.person != person or function not in effect.functions:
                continue
            end = effect.ended if effect.ended is not None else self._until(effect)
            if effect.kind == "seal":
                unsealed = max(unsealed, end)
            elif end is None or end >= since:
                since = min(since, effect.start)
        return max(since, unsealed)

    def available_until(self, person, function):
        """Last instant of uninterrupted support at current conditions, in reference time."""
        person, function = label(person), label(function)
        if function not in self.available(person):
            raise ValueError("the required function is unavailable or sealed")
        if function in self.get(person).functions:
            return None
        ends = [self._until(item) for item in self._influences.values()
                if item.person == person and item.kind == "aid" and self._live(item)
                and function in item.functions]
        return None if None in ends else max(ends)

    def offer(self, key, person, method, *, kind="directed", course=None, risk=None,
              companions=()) -> Attempt:
        """Open a proposed effort or identify an already unfolding natural change."""
        return self._offer(key, person, method, kind, course, risk, companions, replay=False)

    def _offer(self, key, person, method, kind, course, risk, companions, *, replay):
        key, person, method, kind = map(label, (key, person, method, kind))
        c = self._session
        if c.people.experience(person).state == "ended":
            raise ValueError("this life has ended")
        target = self.get(person).next_realm
        c.cultivation._check_ascent(person)
        if target is None or key in self._attempts:
            raise ValueError("use a fresh key and an existing next realm")
        if course is not None:
            course = label(course)
            work = c.training.get(course)
            if work.person != person or work.target not in (None, target.name):
                raise ValueError("work belongs to another person or crossing")
        if risk is not None:
            risk = label(risk)
        companions = _labels(companions)
        proposal = f"crossing/{key}"
        if kind == "directed":
            c.people._active(person)
            parties = (person, *companions)
            wording = json.dumps([target.name, method, course], ensure_ascii=False)
            if replay:
                old = c.social.proposal(proposal)
                if (old.proposer, old.participants, old.terms, old.consequences) != (
                        person, parties, wording, risk):
                    raise ValueError("the attempt differs from the proposed effort")
            else:
                c.social.propose(proposal, person, parties, wording, consequences=risk)
        elif kind not in ("natural", "consequence") or companions:
            raise ValueError("a deliberate joint effort needs its participants' answers")
        else:
            try:
                c.social.proposal(proposal)
            except KeyError:
                proposal = None
            else:
                raise ValueError("an existing proposal cannot become an involuntary change")
        trial = Attempt(person, target.rank, len(self._history[person]), method, kind,
                        course, risk, proposal, c.now)
        self._attempts[key] = trial
        self._log("offer", key, person, method, kind, course, risk, companions)
        return trial

    def attempt(self, key: str) -> Attempt:
        return self._attempts[label(key)]

    def result(self, key: str) -> Breakthrough:
        return self._results[label(key)]

    def results(self, person: str) -> tuple[Breakthrough, ...]:
        """Resolved attempts in resolution order, including partial gains and failures."""
        person = label(person)
        self._session.people.person(person)
        return tuple(r for r in self._results.values() if r.attempt.person == person)

    def pending(self, person: str) -> tuple[str, ...]:
        """Keys of unresolved attempts still based on this version of the attainment."""
        person = label(person)
        revision = len(self._history[person])
        return tuple(k for k, a in self._attempts.items() if a.person == person
                     and a.revision == revision and k not in self._results
                     and not self._session.balance._deferred(k))

    def _pending(self, key):
        trial = self.attempt(key)
        if key in self._results or trial.revision != len(self._history[trial.person]):
            raise ValueError("attempt resolved or underlying attainment changed")
        return trial

    def answer(self, key, who, decision):
        proposal = self._pending(label(key)).proposal
        if proposal is None:
            raise ValueError("no voluntary proposal")
        self._session.social.answer(proposal, who, decision)

    def resolve(self, key, outcome, evidence: Demonstration, *, changes, functions=(),
                witnesses=(), body=None, costs=None, consequence=None) -> Breakthrough:
        """Record one GM ruling. No timer, die or practice percentage can earn it alone."""
        key, outcome, changes = map(label, (key, outcome, changes))
        trial = self._pending(key)
        person, c = trial.person, self._session
        old = self.get(person)
        body = person if body is None else label(body)
        if c.people.owner(body) != person or c.people.experience(person).state == "ended":
            raise ValueError("the crossing requires a surviving body of this person")
        if trial.proposal is not None:
            if not c.social.agreed(trial.proposal):
                raise ValueError("the voluntary effort has not been agreed")
            for who in c.social.proposal(trial.proposal).participants:
                c.people._active(who)
            if not c.people.mind(person).can_direct(body):
                raise ValueError("the practitioner cannot direct that body")
        if not isinstance(evidence, Demonstration):
            raise TypeError("describe what the attempt demonstrated")
        witnesses, functions = _names(witnesses), _names(functions)
        for who in witnesses:
            c.people._active(who)
        if outcome == "success":
            c.cultivation._check_ascent(person)
            functions = c.pathcraft._confirm(key, body, functions)
            c.balance._confirm(key, body)
            if not evidence.lasting:
                raise ValueError("establish a durable independent or integrated change")
            if trial.course and c.training.blockers(trial.course):
                raise ValueError("this method still has a known obstacle")
            rank = trial.target
            after = Attainment(c.now, rank, max(rank, old.highest), evidence.retained,
                               _names(old.functions + functions),
                               "return" if rank <= old.highest else "ascent", changes)
        elif outcome in ("partial", "failure", "interrupted") and not functions:
            if outcome == "partial" and not evidence.retained:
                raise ValueError("name the gain that survived")
            after = old
        else:
            raise ValueError("use success, partial, failure or interrupted")
        prepaid = c.development._prepaid(key, body, outcome)
        if prepaid is not None and costs is None:
            costs = prepaid
        if costs is None:
            costs = {}
            if c.energy.tracked(body) and old.rank >= 2:
                costs["qi"] = c.energy.breakthrough(body)
        if not isinstance(costs, Mapping):
            raise TypeError("expected a mapping of reserve costs")
        paid = {label(k): minutes(v, "cost") for k, v in costs.items()}
        if len(paid) != len(costs):
            raise ValueError("duplicate pool")
        if consequence is not None:
            consequence = label(consequence)
        updates = c.practitioners._crossing(person, old, after)
        if prepaid is not None:
            if paid != prepaid or consequence is not None:
                raise ValueError("a pressure test has already settled its actual costs")
        elif paid or consequence is not None:
            c.reserves._spend(body, paid, reason=changes, consequence=consequence)
        result = Breakthrough(c.now, trial, outcome, evidence, changes, witnesses, body,
                              tuple(paid.items()), consequence, after)
        c.practitioners._apply(updates)
        self._results[key] = result
        if after is not old:
            self._history[person].append(after)
            c.energy._crossing(person, old, after)
        self._log("resolve", key, outcome, asdict(evidence), changes, functions,
                  witnesses, body, paid, consequence)
        return result

    def _replay(self, event):
        match event:
            case ["establish", person, rank, basis, functions]:
                self.establish(person, rank, basis=basis, functions=functions)
            case ["change", person, kind, basis, reason, functions, surviving]:
                self.change(person, kind, basis=basis, reason=reason,
                            functions=functions, surviving=surviving)
            case ["influence", key, person, kind, names, source, duration]:
                duration = None if duration is None else _exact(duration)
                self.influence(key, person, kind, names, source=source, duration=duration)
            case ["end", key, reason]:
                self.end(key, reason=reason)
            case ["offer", key, person, method, kind, course, risk, companions]:
                self._offer(key, person, method, kind, course, risk, companions, replay=True)
            case ["resolve", key, outcome, dict() as proof, changes, functions, witnesses,
                  body, dict() as costs, consequence]:
                self.resolve(key, outcome, Demonstration(**proof), changes=changes,
                             functions=functions, witnesses=witnesses, body=body,
                             costs={name: _exact(n) for name, n in costs.items()},
                             consequence=consequence)
            case _:
                raise ValueError("unknown progression event")


def _exact(number):
    if not isinstance(number, str):
        raise ValueError("expected a rational string")
    return Fraction(number)
