"""VII.23–28. Conditional rulings on the next step of a named NPC's path.

Training owns the work and obstructions. Progression owns the crossing and
updates to the local population. A ruling here only connects a particular
observed exercise to consequences the keeper has already established.
"""

import json
from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .endurance import Injury
from .geography import label
from .inner_practice import InternalPractice
from .harvest import _count
from .lifetime_scale import LifeScale, life_scale
from .progression import Breakthrough, Demonstration
from .realms import Realm, realm
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Finding:
    """One possible result of an exact exercise, never a general rule for a realm."""

    work: str
    outcome: str
    evidence: Demonstration
    changes: str
    gains: tuple[str, ...] = ()
    functions: tuple[str, ...] = ()
    reopen: tuple[str, ...] = ()
    obstacle: str = ""
    injury: Injury | None = None

    def __post_init__(self):
        for name in ("work", "outcome", "changes"):
            object.__setattr__(self, name, label(getattr(self, name)))
        for name in ("gains", "functions", "reopen"):
            object.__setattr__(self, name, _distinct(getattr(self, name)))
        if self.obstacle != "":
            object.__setattr__(self, "obstacle", label(self.obstacle))
        if type(self.evidence) is not Demonstration:
            raise TypeError("supply a demonstration for this particular exercise")
        if self.injury is not None and type(self.injury) is not Injury:
            raise TypeError("describe the specific injury")
        if self.outcome == "success":
            if not self.evidence.lasting or self.reopen or self.obstacle:
                raise ValueError("success requires a lasting change and no unfinished steps")
        elif self.outcome not in ("failure", "interrupted", "partial") or self.functions:
            raise ValueError("only a successful crossing can add new functions")
        elif self.outcome == "partial" and not self.evidence.retained:
            raise ValueError("identify the part that survived")

    @classmethod
    def _read(cls, row):
        data = dict(row)
        data["evidence"] = Demonstration(**data["evidence"])
        if data["injury"] is not None:
            data["injury"] = Injury(**data["injury"])
        return cls(**data)


@dataclass(frozen=True, slots=True)
class Trial:
    body: str
    place: str
    course: str
    method: str
    risk: str
    findings: tuple[Finding, ...]
    standards: tuple[str, ...]
    needs: tuple[str, ...]
    pool: str
    cost: int
    revision: int
    form: int
    prepared: tuple[int, int]
    after: int
    tests: tuple[int, ...]


@dataclass(frozen=True, slots=True)
class _Exercise:
    number: int
    body: str
    place: str
    attainment: int
    start: Fraction
    held: bool


@dataclass(frozen=True, slots=True)
class Outlook:
    person: str
    rank: int
    highest: int
    target: Realm
    next_step: bool
    spent: Fraction
    remaining: tuple[str, ...]
    blockers: tuple[str, ...]
    retained: tuple[str, ...]
    pending: tuple[str, ...]
    attempts: tuple[Breakthrough, ...]

    @property
    def scale(self) -> LifeScale:
        """Historical comparisons never impose a minimum age or award more life."""
        return life_scale(self.target.rank)


class Cultivation(InternalPractice):
    def __init__(self, session):
        self._session = session
        self._init_practice()
        self._examined = set()
        self._trials = {}
        self._drills = {}
        self._prepared = set()
        self._shared = set()

    def outlook(self, course):
        """Keeper only. Work, retained insights, outstanding issues and the realm's question."""
        c, course = self._session, label(course)
        item = c.training.get(course)
        if not item.target:
            raise ValueError("choose a course with a realm to pursue")
        person, target = item.person, realm(item.target)
        state = c.progression.get(person)
        results = tuple(r for r in c.progression.results(person) if r.attempt.course == course)
        return Outlook(person, state.rank, state.highest, target, state.next_realm == target,
                       item.spent, item.remaining, item.blockers, item.retained,
                       c.progression.pending(person), results)

    def prepare(self, key, body, place, course, method, risk, *, findings=(), standards=(),
                needs=(), pool="", cost=0):
        """Tie an advance ruling to this practitioner, body, place and future evidence.

        Later courses may be prepared together. A loss or repair of the basis
        requires a fresh ruling. The GM can still resolve an ordinary request.
        """
        c = self._session
        key, body, place, course, method, risk = map(label, (key, body, place, course, method, risk))
        owner = c.people.owner(body)
        c.atlas.place(place)
        work = c.training.get(course)
        if key in self._trials or owner != work.person or owner in c.background.protected():
            raise ValueError("give a fresh trial to the NPC pursuing this course")
        if not work.target or realm(work.target).rank <= c.progression.get(owner).rank:
            raise ValueError("choose a realm ahead of the practitioner")
        findings, standards, needs = tuple(findings), _distinct(standards), _distinct(needs)
        if any(type(f) is not Finding for f in findings):
            raise TypeError("supply conditional findings")
        for f in findings:
            if not set(f.reopen).issubset(work.steps):
                raise ValueError("only an actual step of this course can be lost")
        for test in standards:
            if c.standards.history(test)[-1].course != course:
                raise ValueError("use this course's own requirements")
        _count(cost, zero=True)
        if pool != "":
            pool = label(pool)
            if c.reserves.get(body, pool).innate:
                raise ValueError("deliberate loss of innate essence needs a separate ruling")
        if bool(pool) != bool(cost):
            raise ValueError("give the reserve and release together")
        trial = Trial(body, place, course, method, risk, findings, standards, needs, pool, cost,
                      len(c.progression.history(owner)), len(c.people.body_history(body)),
                      c.now.as_integer_ratio(), len(work.history),
                      tuple(len(c.standards.history(name)) for name in standards))
        self._trials[key] = trial
        self._prepared.add(course)
        c._journal.append(["cultivation", "prepare", key, asdict(trial)])
        return trial

    def trial(self, key):
        return self._trials[label(key)]

    def _practice_window(self, course, body, place, minutes):
        """A fresh bout cannot reuse time before a failure, change of form or arrival."""
        if course not in self._prepared:
            return True  # Preserve earlier schedules, including old journals.
        c = self._session
        work = c.training.get(course)
        world = c.atlas.place(place).world
        previous = next((r.when for r in reversed(c.progression.results(work.person))
                         if r.attempt.course == course), work.when)
        since = max(previous, c.progression.get(work.person).when, c.atlas.arrived(body),
                    c.people.body_history(body)[-1].when, c.history._segments[world][0][0],
                    work.setbacks[-1].when if work.setbacks else work.when,
                    *(o.resolved or o.when for o in work.obstacles))
        return c.reading(world) - c.history.reading_at(world, since) >= minutes

    def _worked(self, course, body, place, held):
        # Rebuilt on replay. A lesson on one body never proves that another
        # body could perform the same exercise. A manual report goes to review.
        c = self._session
        if course not in self._prepared:
            return
        work = c.training.get(course)
        world = c.atlas.place(place).world
        self._drills[course] = _Exercise(len(work.history), body, place,
                                         len(c.progression.history(work.person)),
                                         c.reading(world) - work.history[-1].spent, held)

    def _match(self, trial):
        c = self._session
        work = c.training.get(trial.course)
        history = c.progression.history(work.person)
        last = self._drills.get(trial.course)
        world = c.atlas.place(trial.place).world
        if (not last or last.number != len(work.history) or last.number <= trial.after or
                last.body != trial.body or last.place != trial.place or
                last.attainment != len(history) or
                len(c.people.body_history(trial.body)) != trial.form or
                last.start < c.history.reading_at(world, Fraction(*trial.prepared)) or
                trial.tests != tuple(len(c.standards.history(s)) for s in trial.standards)):
            return None
        if any(h.change not in ("ascent", "return") for h in history[trial.revision:]):
            return None
        exercise = work.history[-1]
        if not exercise.spent or exercise.interruption or exercise.when < history[-1].when:
            return None
        matches = [f for f in trial.findings if f.work == exercise.work
                   and set(f.gains).issubset(work.retained)]
        if len(matches) != 1:
            return None
        finding = matches[0]
        if finding.outcome == "success":
            # A temporary aid can help with an exercise but cannot supply the
            # lasting functions on which this particular ruling depends.
            if not set(trial.needs).issubset(history[-1].functions):
                return None
            if not last.held or (finding.evidence.basis == "independent" and exercise.guidance):
                return None
        return finding

    def _check_population(self, trial, finding):
        """Validate any census transfer before opening a voluntary attempt."""
        if finding and finding.outcome == "success":
            c = self._session
            who = c.training.get(trial.course).person
            old = c.progression.get(who)
            c.practitioners._crossing(who, old, replace(old, rank=old.rank + 1,
                                                         reason=finding.changes))

    def _resolve(self, key, trial, finding):
        c, body, course = self._session, trial.body, trial.course
        costs = {trial.pool: trial.cost} if trial.cost else {}
        result = c.progression.resolve(key, finding.outcome, finding.evidence,
                                       body=body, costs=costs, changes=finding.changes,
                                       functions=finding.functions)
        if finding.reopen:
            c.training.setback(course, cause=finding.changes, steps=finding.reopen)
        if finding.obstacle:
            c.training.block(course, finding.obstacle, cause=finding.changes)
        if finding.injury:
            c.endurance.injure(body, key, finding.injury, evidence=finding.changes)
        return result

    def _replay(self, details):
        match details:
            case ["prepare", key, dict() as record]:
                data = dict(record)
                data.pop("revision")
                data.pop("form")
                data.pop("prepared")
                data.pop("after")
                data.pop("tests")
                data["findings"] = tuple(Finding._read(f) for f in data["findings"])
                self.prepare(key, **data)
            case _:
                raise ValueError("unknown cultivation instruction")
        if json.loads(json.dumps(self._session._journal[-1][1:])) != details:
            raise ValueError("the trial's evidence or underlying attainment changed")
