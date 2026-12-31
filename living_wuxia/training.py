"""VII.23–28. A keeper's record of actual work and the difficulties still in the way."""

from dataclasses import dataclass, replace
from fractions import Fraction

from .geography import Number, _labels, label
from .realms import realm
from .routes import minutes


def _distinct(items):
    names = _labels(items)
    if len(names) != len(set(names)):
        raise ValueError("name each item once")
    return names


@dataclass(frozen=True, slots=True)
class Work:
    since: Fraction           # Window in campaign reference minutes
    when: Fraction
    active_from: Fraction     # Same window in this person's active lived minutes
    active_until: Fraction
    spent: Fraction           # Actual work inside that window
    work: str
    conditions: str
    guidance: str | None
    retained: tuple[str, ...]
    completed: tuple[str, ...]
    interruption: str | None


@dataclass(frozen=True, slots=True)
class Obstacle:
    when: Fraction
    name: str
    cause: str
    resolved: Fraction | None = None
    reason: str | None = None


@dataclass(frozen=True, slots=True)
class Setback:
    when: Fraction
    cause: str
    steps: tuple[str, ...]
    gains: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Undertaking:
    person: str
    goal: str
    target: str | None
    measure: str | None
    steps: tuple[str, ...]
    when: Fraction
    active_from: Fraction
    history: tuple[Work, ...] = ()
    obstacles: tuple[Obstacle, ...] = ()
    setbacks: tuple[Setback, ...] = ()
    completed: tuple[str, ...] = ()
    retained: tuple[str, ...] = ()

    @property
    def blockers(self) -> tuple[str, ...]:
        return tuple(o.name for o in self.obstacles if o.resolved is None)

    @property
    def fraction(self) -> Fraction | None:
        """Share of the named work alone. Never a probability of ascent."""
        return Fraction(len(self.completed), len(self.steps)) if self.steps else None

    @property
    def spent(self) -> Fraction:
        return sum((w.spent for w in self.history), Fraction())

    @property
    def remaining(self) -> tuple[str, ...]:
        return tuple(s for s in self.steps if s not in self.completed)

    def _start(self):
        if self.history:
            last = self.history[-1]
            return last.when, last.active_until
        return self.when, self.active_from


class Training:
    """All queries are private. Disclose symptoms or theories separately through tell().

    Advance the chronicle separately. Each entry closes one reporting window on
    that course. The keeper decides how much of the interval was useful, what
    it established and whether a separate realm decision is warranted.
    """

    def __init__(self, session):
        self._session = session
        self._courses: dict[str, Undertaking] = {}

    def _log(self, *event):
        self._session._journal.append(["training", *event])

    def begin(self, key: str, person: str, goal: str, *, target=None, measure=None,
              steps=()) -> Undertaking:
        key, person, goal = map(label, (key, person, goal))
        if key in self._courses:
            raise ValueError("undertaking already exists")
        if target is not None:
            target = realm(target).name
        steps = _distinct(steps)
        if measure is not None and not steps:
            raise ValueError("a measure needs named steps")
        if steps:
            measure = goal if measure is None else label(measure)
        c = self._session
        start = c.people._active(person).active
        item = Undertaking(person, goal, target, measure, steps, c.now, start)
        self._courses[key] = item
        self._log("begin", key, person, goal, target, measure, steps)
        return item

    def get(self, key: str) -> Undertaking:
        return self._courses[label(key)]

    def _include_steps(self, key: str, steps: tuple[str, ...]) -> None:
        """Standards.revise owns the event. Keep earlier named work available as evidence."""
        course = self.get(key)
        catalog = tuple(dict.fromkeys((*course.steps, *steps)))
        self._courses[key] = replace(course, steps=catalog)

    def courses(self, person: str) -> tuple[str, ...]:
        """All of this person's undertakings, including long-paused work."""
        person = label(person)
        self._session.people.person(person)
        return tuple(k for k, item in self._courses.items() if item.person == person)

    def history(self, key: str) -> tuple[Work, ...]:
        return self.get(key).history

    def blockers(self, key: str) -> tuple[str, ...]:
        return self.get(key).blockers

    def available(self, key: str) -> Fraction:
        """Upper bound on unallocated active minutes since this course's last entry.

        For each possible start, reserve time for all work that had to happen
        after it. This permits two courses to share a month without spending
        the same afternoon twice or inventing exact dates for routine work.
        """
        item = self.get(key)
        now = self._session.people.experience(item.person).active
        _, start = item._start()
        charges = {start: Fraction()}
        for course in self._courses.values():
            if course.person == item.person:
                for work in course.history:
                    cutoff = min(start, work.active_from)
                    charges[cutoff] = charges.get(cutoff, 0) + work.spent
        free, used = now - start, Fraction()
        for cutoff in sorted(charges, reverse=True):
            used += charges[cutoff]
            free = min(free, now - cutoff - used)
        return free

    def record(self, key: str, work: str, *, spent: Number, conditions: str, guidance=None,
               retained=(), completed=(), interruption=None) -> Work:
        key, work, conditions = map(label, (key, work, conditions))
        course = self.get(key)
        spent = minutes(spent, "spent")
        if guidance is not None:
            guidance = label(guidance)
        if interruption is not None:
            interruption = label(interruption)
        retained, completed = _distinct(retained), _distinct(completed)
        if not spent and (not interruption or retained or completed):
            raise ValueError("zero work can only record a cancellation without gains")
        if not set(completed).issubset(course.remaining):
            raise ValueError("only unfinished named steps can be completed")
        c = self._session
        active = c.people.experience(course.person).active
        if spent > self.available(key):
            raise ValueError("work exceeds available active time")
        since, start = course._start()
        entry = Work(since, c.now, start, active, spent, work, conditions, guidance,
                     retained, completed, interruption)
        self._courses[key] = replace(
            course, history=(*course.history, entry), completed=(*course.completed, *completed),
            retained=tuple(dict.fromkeys((*course.retained, *retained))),
        )
        self._log("work", key, work, str(spent), conditions, guidance, retained, completed,
                  interruption)
        return entry

    def block(self, key: str, obstacle: str, *, cause: str) -> Obstacle:
        key, obstacle, cause = map(label, (key, obstacle, cause))
        course = self.get(key)
        if obstacle in course.blockers:
            raise ValueError("obstacle already outstanding")
        item = Obstacle(self._session.now, obstacle, cause)
        self._courses[key] = replace(course, obstacles=(*course.obstacles, item))
        self._log("block", key, obstacle, cause)
        return item

    def resolve(self, key: str, obstacle: str, *, reason: str) -> None:
        key, obstacle, reason = map(label, (key, obstacle, reason))
        course = self.get(key)
        if obstacle not in course.blockers:
            raise ValueError("no such outstanding obstacle")
        entries = tuple(replace(o, resolved=self._session.now, reason=reason)
                        if o.name == obstacle and o.resolved is None else o
                        for o in course.obstacles)
        self._courses[key] = replace(course, obstacles=entries)
        self._log("resolve", key, obstacle, reason)

    def setback(self, key: str, *, cause: str, steps=(), gains=()) -> Setback:
        """Remove only the particular accomplishments actually lost."""
        key, cause = label(key), label(cause)
        course = self.get(key)
        steps, gains = _distinct(steps), _distinct(gains)
        if (not (steps or gains) or not set(steps).issubset(course.completed)
                or not set(gains).issubset(course.retained)):
            raise ValueError("identify established steps or gains that were lost")
        item = Setback(self._session.now, cause, steps, gains)
        self._courses[key] = replace(
            course, setbacks=(*course.setbacks, item),
            completed=tuple(s for s in course.completed if s not in steps),
            retained=tuple(g for g in course.retained if g not in gains),
        )
        self._log("setback", key, cause, steps, gains)
        return item

    def _replay(self, event):
        match event:
            case ["begin", key, person, goal, target, measure, steps]:
                self.begin(key, person, goal, target=target, measure=measure, steps=steps)
            case ["work", key, work, str() as spent, conditions, guidance, gains, steps, pause]:
                self.record(key, work, spent=Fraction(spent), conditions=conditions,
                            guidance=guidance, retained=gains, completed=steps, interruption=pause)
            case ["block", key, name, cause]:
                self.block(key, name, cause=cause)
            case ["resolve", key, name, reason]:
                self.resolve(key, name, reason=reason)
            case ["setback", key, cause, steps, gains]:
                self.setback(key, cause=cause, steps=steps, gains=gains)
            case _:
                raise ValueError("unknown training event")
