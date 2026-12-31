"""XVII.11–12, 20. Interpret the work and residents already in the chronicle."""

from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction
from math import ceil

from .census import Count
from .geography import label
from .realms import REALMS, realm
from .register import CensusRecord
from .routes import minutes
from .training import _distinct


def _count(n, *, positive=False):
    if type(n) is not int or n < int(positive):
        raise ValueError("expected a positive integer" if positive else "expected a count")
    return n


@dataclass(frozen=True, slots=True)
class WorkEstimate:
    remaining: int
    shortfall: int
    effort: Fraction | None
    conditions: str

    @property
    def working_days(self):
        return None if self.effort is None else ceil(self.effort)


def work_forecast(target, completed, *, rate, supply, conditions):
    """One supply per remaining unit. No finish date if that rate cannot be sustained."""
    remaining = _count(target) - _count(completed)
    if remaining < 0:
        raise ValueError("work exceeds this target")
    rate = minutes(rate, "daily rate")
    gap = max(0, remaining - _count(supply))
    effort = Fraction() if not remaining else (remaining / rate if rate and not gap else None)
    return WorkEstimate(remaining, gap, effort, label(conditions))


@dataclass(frozen=True, slots=True)
class PracticeSeason:
    available: tuple[int, ...]
    meetings: tuple[int, ...]
    charged_limit: int

    def plan(self, *, lessons=(), charged=()):
        """A lesson can share a morning with one charged attempt."""
        lessons, charged = _dates(lessons), _dates(charged)
        if (not lessons.issubset(self.meetings) or not charged.issubset(self.available)
                or len(charged) > self.charged_limit):
            raise ValueError("check access, teacher and material")
        occupied = lessons | charged
        return tuple(day for day in self.available if day not in occupied)


def _dates(values):
    dates = [_count(v, positive=True) for v in values]
    if len(dates) != len(set(dates)):
        raise ValueError("a morning can only be used once for the same purpose")
    return set(dates)


def practice_season(mornings, *, teacher=(), unavailable=(), materials=0):
    """Opportunities only. No lessons, consumptions or retained gains are recorded."""
    mornings = _count(mornings)
    teacher, blocked = _dates(teacher), _dates(unavailable)
    if any(d > mornings for d in teacher | blocked):
        raise ValueError("date outside the season")
    available = tuple(d for d in range(1, mornings + 1) if d not in blocked)
    return PracticeSeason(available, tuple(d for d in available if d in teacher),
                          min(len(available), _count(materials)))


@dataclass(frozen=True, slots=True)
class SchoolCapacity:
    attending: int
    lodging_shortfall: int
    meal_shortfall: int | None
    teaching_shortfall: int | None


def school_capacity(cohorts, *, beds, commuters=0, meals=None, teaching_places=None):
    """For each overlapping class, give its original intake and cumulative departures."""
    total = 0
    for admitted, gone in cohorts:
        if _count(gone) > _count(admitted):
            raise ValueError("departures exceed this class")
        total += admitted - gone
    if _count(commuters) > total:
        raise ValueError("commuters must be among those attending")
    return SchoolCapacity(
        total, max(0, total - commuters - _count(beds)),
        None if meals is None else max(0, total - _count(meals)),
        None if teaching_places is None else max(0, total - _count(teaching_places)),
    )


@dataclass(frozen=True, slots=True)
class RealmDistribution:
    """Usual residents only, on a specific census edition. Omitted higher ranks are zero."""

    census: CensusRecord
    edition: int
    when: Fraction
    source: str
    cumulative: tuple[Count, ...]

    def at_least(self, rank):
        return self.cumulative[realm(rank).rank - 1]

    def between(self, first, last):
        """Subtract the two outer bounds directly. Adjacent bands are correlated."""
        low, high = realm(first).rank, realm(last).rank
        if low > high:
            raise ValueError("reversed realm range")
        above = self.cumulative[high] if high < len(REALMS) else Count(0)
        return self.cumulative[low - 1] - above

    def at(self, rank):
        return self.between(rank, rank)

    @property
    def others(self):
        return self.census.totals.residents - self.cumulative[0]


@dataclass(frozen=True, slots=True)
class Repetition:
    rhythm: str
    held: bool

    def __post_init__(self):
        object.__setattr__(self, "rhythm", label(self.rhythm))
        if type(self.held) is not bool:
            raise TypeError("did the return hold?")


@dataclass(frozen=True, slots=True)
class PracticeStandard:
    when: Fraction
    course: str
    measure: str
    kind: str
    target: int
    source: str
    steps: tuple[str, ...] = ()
    rhythms: tuple[str, ...] = ()
    consecutive: bool = False
    # The first newly observed work after the test was agreed.
    after: int = 0


@dataclass(frozen=True, slots=True)
class PracticeSeries:
    work_number: int
    attempts: tuple[Repetition, ...]
    source: str
    continue_run: bool


@dataclass(frozen=True, slots=True)
class ProgressReport:
    when: Fraction
    standard: PracticeStandard
    progress: Fraction
    met: bool
    missing: tuple[str, ...] = ()
    attempts: int = 0
    held: int = 0
    longest: int = 0
    current: int = 0
    tested: tuple[str, ...] = ()
    demonstrated: tuple[str, ...] = ()

    @property
    def fraction(self):
        """Coverage of the quantity only. Rhythm or other evidence may still be missing."""
        return min(self.progress / self.standard.target, Fraction(1))


def _returns(now, test, series):
    count = held = longest = run = 0
    tested, demonstrated, together = {}, {}, set()
    required = set(test.rhythms)
    met = False
    for batch in series:
        if batch.work_number <= test.after:
            continue
        if not batch.continue_run:
            run = 0
            together.clear()
        for rep in batch.attempts:
            count += 1
            tested[rep.rhythm] = None
            if not rep.held:
                run = 0
                together.clear()
                continue
            demonstrated[rep.rhythm] = None
            together.add(rep.rhythm)
            held += 1
            run += 1
            longest = max(longest, run)
            if test.consecutive:
                met |= run >= test.target and required.issubset(together)
            else:
                met |= held >= test.target and required.issubset(demonstrated)
    return ProgressReport(now, test, Fraction(longest if test.consecutive else held), met,
                          tuple(r for r in test.rhythms if r not in demonstrated),
                          count, held, longest, run, tuple(tested), tuple(demonstrated))


class Standards:
    """Private reports. Training owns work. Progression owns realm changes."""

    def __init__(self, session):
        self._session = session
        self._standards = {}
        self._assessments = {}
        self._readings = {}
        self._series = {}
        self._distributions = {}

    def _log(self, *event):
        self._session._journal.append(["standard", *event])

    def history(self, key):
        return tuple(self._standards[label(key)])

    def assessments(self, key):
        """Dated findings, including the closing report before each revision."""
        return tuple(self._assessments[label(key)])

    def _new(self, key, course):
        key, course = label(key), label(course)
        if key in self._standards:
            raise ValueError("standard already in use")
        return key, course, self._session.training.get(course)

    def _open(self, key, std):
        self._standards[key] = [std]
        self._assessments[key] = []
        return std

    def named(self, key, course, *, source, steps=None):
        """Use work already catalogued by Training, possibly a specific subset."""
        key, course, work = self._new(key, course)
        steps = work.steps if steps is None else _distinct(steps)
        if not steps or not set(steps).issubset(work.steps):
            raise ValueError("identify named steps in the undertaking")
        std = PracticeStandard(self._session.now, course, work.measure, "named", len(steps),
                               label(source), steps)
        self._log("named", key, course, std.source, steps)
        return self._open(key, std)

    def scale(self, key, course, measure, *, value, target, source):
        """An explicitly agreed display of an observation, independent of the step count."""
        key, course, work = self._new(key, course)
        std = PracticeStandard(self._session.now, course, label(measure), "display",
                               _count(target, positive=True), label(source))
        value = minutes(value, "display")
        if value > target:
            raise ValueError("reading exceeds scale")
        self._readings[key] = [(std.when, len(work.history), value / target, std.source)]
        self._log("scale", key, course, std.measure, value, target, std.source)
        return self._open(key, std)

    def readings(self, key):
        """Reference minute, work number, exact proportion and evidence."""
        return tuple(self._readings[label(key)])

    def mark(self, key, value, *, source):
        key, source = label(key), label(source)
        std = self.history(key)[-1]
        work = self._session.training.history(std.course)
        value = minutes(value, "display")
        if (std.kind != "display" or value > std.target
                or len(work) <= self._readings[key][-1][1] or not work[-1].spent):
            raise ValueError("a new observation needs a display and fresh work")
        self._readings[key].append((self._session.now, len(work), value / std.target, source))
        self._log("mark", key, value, source)
        return self.report(key)

    def test(self, key, course, measure, *, target, source, rhythms=(), consecutive=False):
        key, course, work = self._new(key, course)
        if type(consecutive) is not bool:
            raise TypeError("does an interruption reset the count?")
        std = PracticeStandard(self._session.now, course, label(measure), "returns",
                               _count(target, positive=True), label(source),
                               rhythms=_distinct(rhythms), consecutive=consecutive,
                               after=len(work.history))
        self._log("test", key, course, std.measure, target, std.source, std.rhythms, consecutive)
        return self._open(key, std)

    def series(self, course, measure):
        return tuple(self._series.get((label(course), label(measure)), ()))

    def observe(self, course, measure, attempts, *, source, continue_run=False):
        """Attach evidence once to the most recent work, shared across all applicable tests."""
        course, measure, source = map(label, (course, measure, source))
        work = self._session.training.history(course)
        prior = self.series(course, measure)
        attempts = tuple(attempts)
        if not attempts or any(not isinstance(a, Repetition) for a in attempts):
            raise ValueError("describe every attempted return")
        if (not work or not work[-1].spent or (prior and prior[-1].work_number >= len(work))
                or not any(s[-1].kind == "returns" and s[-1].course == course
                           and s[-1].measure == measure and s[-1].after < len(work)
                           for s in self._standards.values())):
            raise ValueError("use a new work record made after setting the test")
        if type(continue_run) is not bool or (continue_run and
                (not prior or prior[-1].work_number + 1 != len(work))):
            raise ValueError("only adjacent records can carry a streak")
        batch = PracticeSeries(len(work), attempts, source, continue_run)
        self._series.setdefault((course, measure), []).append(batch)
        self._log("observe", course, measure, [(a.rhythm, a.held) for a in attempts],
                  source, continue_run)
        return batch

    def report(self, key):
        key = label(key)
        std = self.history(key)[-1]
        now = self._session.now
        if std.kind == "named":
            done = set(self._session.training.get(std.course).completed)
            missing = tuple(s for s in std.steps if s not in done)
            return ProgressReport(now, std, Fraction(std.target - len(missing)),
                                  not missing, missing)
        if std.kind == "display":
            proportion = self._readings[key][-1][2]
            return ProgressReport(now, std, std.target * proportion, proportion == 1)
        return _returns(now, std, self.series(std.course, std.measure))

    def assess(self, key, *, reason):
        key, reason = label(key), label(reason)
        report = self.report(key)
        self._assessments[key].append((report, reason))
        self._log("assess", key, reason)
        return report

    def revise(self, key, target, *, reason):
        """Change a checklist or a scale prospectively. A different trial needs a fresh test."""
        key, reason = label(key), label(reason)
        before = self.report(key)
        std = before.standard
        if std.kind == "named":
            steps = _distinct(target)
            if not steps:
                raise ValueError("identify the new checklist")
            target = len(steps)
        elif std.kind == "display":
            steps = ()
            target = _count(target, positive=True)
        else:
            raise ValueError("set a separate test before further practice")
        if steps == std.steps and target == std.target:
            raise ValueError("no change to standard")
        updated = replace(std, when=self._session.now, target=target, source=reason, steps=steps)
        if steps:
            self._session.training._include_steps(std.course, steps)
        self._assessments[key].append((before, reason))
        self._standards[key].append(updated)
        self._log("revise", key, steps or target, reason)
        return self.report(key)

    def count(self, series, at_least, *, source):
        """Interpret the latest census. Supply cumulative totals from rank one upwards."""
        supplied = tuple(at_least)
        result = self._prepare_count(series, supplied, source)
        self._store_count(result)
        self._log("count", result.census.series,
                  [(n.low, n.high) for n in result.cumulative[:len(supplied)]], result.source)
        return result

    def _store_count(self, result):
        self._distributions.setdefault(result.census.series, []).append(result)

    def _prepare_count(self, series, at_least, source):
        series, source = label(series), label(source)
        records = self._session.censuses.history(series)
        rows = tuple(n if isinstance(n, Count) else Count(n) for n in at_least)
        if not records or not 1 <= len(rows) <= len(REALMS):
            raise ValueError("use a known census and one to twenty cumulative counts")
        previous = records[-1].totals.residents
        for n in rows:
            if n.high > previous.low:
                raise ValueError("counts exceed the register or a preceding realm band")
            previous = n
        full = rows + (Count(0),) * (len(REALMS) - len(rows))
        return RealmDistribution(records[-1], len(records), self._session.now, source, full)

    def distributions(self, series):
        return tuple(self._distributions.get(label(series), ()))

    def current(self, series):
        rows = self.distributions(series)
        if not rows or rows[-1].edition != len(self._session.censuses.history(series)):
            raise ValueError("classify the current census before using its bands")
        return rows[-1]

    def _replay(self, event):
        match event:
            case ["named", key, course, source, list() as steps]:
                self.named(key, course, source=source, steps=steps)
            case ["scale", key, course, measure, str() as value, target, source]:
                self.scale(key, course, measure, value=Fraction(value), target=target, source=source)
            case ["mark", key, str() as value, source]:
                self.mark(key, Fraction(value), source=source)
            case ["test", key, course, measure, target, source, list() as rhythms, consecutive]:
                self.test(key, course, measure, target=target, source=source,
                          rhythms=rhythms, consecutive=consecutive)
            case ["observe", course, measure, list() as attempts, source, carry]:
                if any(not isinstance(p, list) or len(p) != 2 for p in attempts):
                    raise ValueError("invalid practice evidence")
                self.observe(course, measure, [Repetition(*p) for p in attempts],
                             source=source, continue_run=carry)
            case ["assess", key, reason]:
                self.assess(key, reason=reason)
            case ["revise", key, target, reason]:
                self.revise(key, target, reason=reason)
            case ["count", series, list() as rows, source]:
                if any(not isinstance(p, list) or len(p) != 2 or p[1] is None for p in rows):
                    raise ValueError("invalid count bounds")
                self.count(series, [Count(*p) for p in rows], source=source)
            case _:
                raise ValueError("unknown standard event")
