"""Off-screen practice and voluntary requests for a keeper's crossing ruling."""

from dataclasses import dataclass

from .geography import _fields, label
from .harvest import _count
from .routines import Routine


def _course(c, body, key):
    course = c.training.get(key)
    if course.person != c.people.owner(body):
        raise ValueError("choose this person's own undertaking")
    if course.target:
        c.progression.get(course.person)
    return course


def _occupied(c, person, place, minutes):
    """Protect the completed bout and the current local minute of attendance."""
    world = c.atlas.place(place).world
    now = c.reading(world)
    return any(book.busy(person, world, max(0, now - minutes), now + 1)
               for book in (c.calendar, c.rosters, c.districts, c.forces))


def _obstacle(c, body, place, protected, course, use, minutes=0, skill=""):
    person = course.person
    if person in protected or c.people.owner(body) != person:
        return "The practitioner must decide for themselves."
    if course.blockers:
        return f"{course.blockers[0]} still prevents practice."
    if course.target:
        target = c.progression.get(person).next_realm
        if not target or target.name != course.target:
            return "The undertaking no longer leads to the next realm."
        if c.progression.pending(person):
            return "A crossing already awaits a ruling."
    if _occupied(c, person, place, minutes):
        return "The practitioner has a conflicting duty or recovery period."
    try:
        uses = (use, skill) if skill and skill != use else (use,)
        c.endurance.require(body, *uses)
    except ValueError as exc:
        return str(exc)
    return ""


@dataclass(frozen=True, slots=True)
class Rehearse:
    """Report one completed bout, optionally under a particular teacher's guidance.

    Minutes come from the pupil's unallocated active life. An optional step
    names one specific piece of work that this bout was intended to complete.
    The calendar holds the completed interval for pupil and any instructor.
    Two courses cannot reuse the same minutes even with different teachers.
    """

    course: str
    work: str
    minutes: int
    step: str = ""
    tutor: str = ""
    skill: str = ""
    pool: str = ""
    cost: int = 0

    def __post_init__(self):
        _fields(self, required=("course", "work"))
        for key in ("step", "tutor", "skill", "pool"):
            value = getattr(self, key)
            if value != "":
                object.__setattr__(self, key, label(value))
        _count(self.minutes)
        _count(self.cost, zero=True)
        if bool(self.tutor) != bool(self.skill):
            raise ValueError("name both the teaching body and its skill")
        if bool(self.pool) != bool(self.cost):
            raise ValueError("name both a reserve and its positive cost")

    def validate(self, c, body, place):
        course = _course(c, body, self.course)
        if self.step and self.step not in course.steps:
            raise ValueError("choose a named step of this undertaking")
        if self.tutor and c.people.owner(self.tutor) == course.person:
            raise ValueError("choose a different person as tutor")
        if self.pool:
            c.reserves.get(body, self.pool)

    def _guidance(self, c, place, protected):
        try:
            teacher = c.people.owner(self.tutor)
        except KeyError:
            return "The teacher has lost this body."
        if teacher in protected:
            return "The teacher must decide whether to give this lesson."
        if c.atlas.position(self.tutor) != place:
            return "The teacher is elsewhere."
        if teacher not in c.people.specialists(self.skill, among=(teacher,),
                                                teaching=True, available=True):
            return f"No available teacher of {self.skill}."
        traits = c.people.practice(teacher, self.skill).required_traits
        if not set(traits).issubset(c.people.body(self.tutor).traits):
            return "This body lacks the traits required to teach the skill."
        if (c.reading(c.atlas.place(place).world) < self.minutes
                or c.people.experience(teacher).active < self.minutes):
            return "The teacher lacks time for a full lesson here."
        if _occupied(c, teacher, place, self.minutes):
            return "The teacher has a conflicting duty or recovery period."
        try:
            c.endurance.require(self.tutor, self.skill)
        except ValueError as exc:
            return str(exc)
        return ""

    def blocked(self, c, body, place, protected):
        course = c.training.get(self.course)
        issue = _obstacle(c, body, place, protected, course, self.work, self.minutes, self.skill)
        if issue:
            return issue
        if not c.cultivation._practice_window(self.course, body, place, self.minutes):
            return "Too little practice time here since the last change or crossing."
        if self.step and self.step not in course.remaining:
            return f"Already completed {self.step}."
        if (c.reading(c.atlas.place(place).world) < self.minutes
                or c.training.available(self.course) < self.minutes):
            return f"Need {self.minutes} unallocated active minutes."
        if self.pool:
            try:
                c.reserves.check(body, {self.pool: self.cost})
            except ValueError as exc:
                return str(exc)
        return self._guidance(c, place, protected) if self.tutor else ""

    def claims(self, c, body, place):
        return (f"person/{c.people.owner(self.tutor)}",) if self.tutor else ()

    def apply(self, c, body, place, key, reason):
        participants = [c.people.owner(body)]
        guidance = None
        if self.tutor:
            teacher = c.people.owner(self.tutor)
            participants.append(teacher)
            guidance = c.people.person(teacher).name
        world = c.atlas.place(place).world
        start = c.reading(world) - self.minutes
        c.calendar.add(f"background/lesson/{key}", Routine(
            world, f"Practice of {self.work}", start, self.minutes, place=place,
            participants=tuple(participants)))
        if self.pool:
            c.reserves.spend(body, {self.pool: self.cost}, reason=reason)
        c.training.record(self.course, self.work, spent=self.minutes, conditions=reason,
                          guidance=guidance, completed=(self.step,) if self.step else ())
        result = f"Practised {self.work} for {self.minutes} minutes"
        if guidance:
            result += f" with {guidance}"
        if self.pool:
            result += f", spending {self.cost} {self.pool}"
        return result + "." + (f" Completed {self.step}." if self.step else "")


@dataclass(frozen=True, slots=True)
class SeekBreakthrough:
    """Open and accept one NPC's own proposal. Only the keeper rules on its outcome."""

    course: str
    method: str
    risk: str
    review = True

    def __post_init__(self):
        _fields(self, required=("course", "method", "risk"))

    def validate(self, c, body, place):
        if not _course(c, body, self.course).target:
            raise ValueError("name an undertaking with a target realm")

    def blocked(self, c, body, place, protected):
        course = c.training.get(self.course)
        issue = _obstacle(c, body, place, protected, course, self.method)
        if issue:
            return issue
        if course.remaining:
            return f"Still needs {course.remaining[0]}."
        last_work = next((w for w in reversed(course.history) if w.spent), None)
        if not last_work:
            return "No actual practice recorded."
        if any(r.attempt.course == self.course and r.when >= last_work.when
               for r in c.progression.results(course.person)):
            return "Needs fresh practice after the previous attempt."
        return ""

    def apply(self, c, body, place, key, reason):
        person = c.people.owner(body)
        c.progression.offer(key, person, self.method, course=self.course, risk=self.risk)
        c.progression.answer(key, person, "accept")
        target = c.training.get(self.course).target
        return (f"Requested {target} by {self.method}. "
                f"Accepted the risk of {self.risk}. Rule on {key}.")


ACTIONS = (Rehearse, SeekBreakthrough)
