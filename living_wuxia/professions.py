"""XII.6–7, XII.18. What a worker tried, can repeat and can ask a witness to confirm."""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .geography import label
from .identity import Practice, _Record
from .martial import MASTERY
from .training import _distinct


_MODES = ("observed", "assisted", "independent")


@dataclass(frozen=True, slots=True)
class CraftLesson(_Record):
    """One contribution to a job. Scope the skill as narrowly as its evidence."""

    skill: str
    mode: str
    task: str
    conditions: str
    result: str
    unknown: str
    source: str = ""
    correction: str = ""

    def __post_init__(self):
        _Record.__post_init__(self)
        if self.mode not in _MODES:
            raise ValueError("describe observation, assisted work or an independent attempt")


@dataclass(frozen=True, slots=True)
class CraftRecord:
    when: Fraction
    person: str
    body: str
    place: str
    lesson: CraftLesson
    mentor: str | None
    witnesses: tuple[str, ...]
    course: str | None
    entry: int | None
    assignment: str | None
    creation: str | None


@dataclass(frozen=True, slots=True)
class Scope:
    when: Fraction
    person: str
    skill: str
    mode: str
    reliable: str
    limits: str
    evidence: tuple[str, ...]
    mastery: str | None

    def practice(self, *, travelling=False, teaching=False, available=False, required_traits=()):
        """Preview a People entry. The keeper separately revises the specialist list."""
        return Practice(self.mode == "independent", travelling, teaching, available,
                        f"{self.reliable} — {self.limits}", required_traits)


@dataclass(frozen=True, slots=True)
class Reference:
    when: Fraction
    record: str
    by: str
    recipient: str
    via: str
    statement: str


class Professions:
    """Evidence follows a person through changes of form. A title alone proves no skill."""

    def __init__(self, session):
        self._session = session
        self._records: dict[str, CraftRecord] = {}
        self._scopes: dict[tuple[str, str], list[Scope]] = {}
        self._references: list[Reference] = []

    def _log(self, *event):
        self._session._journal.append(["profession", *event])

    def get(self, key: str) -> CraftRecord:
        return self._records[label(key)]

    def portfolio(self, person: str, skill=None) -> tuple[str, ...]:
        person = label(person)
        self._session.people.person(person)
        skill = None if skill is None else label(skill)
        return tuple(key for key, row in self._records.items()
                     if row.person == person and (skill is None or row.lesson.skill == skill))

    def record(self, key: str, body: str, lesson: CraftLesson, *, mentor=None,
               witnesses=(), course=None, assignment=None, creation=None) -> CraftRecord:
        """Record the work at its site. Optional links point at existing activity.

        A single afternoon may support several observations. Charge its minutes
        once through Training. Each linked record points at the same dated entry.
        """
        key, body = label(key), label(body)
        if key in self._records or not isinstance(lesson, CraftLesson):
            raise ValueError("supply a CraftLesson and an unused record key")
        mentor, course, assignment, creation = (
            None if v is None else label(v) for v in (mentor, course, assignment, creation)
        )
        c = self._session
        person = c.people.owner(body)
        if lesson.mode == "observed":
            if not c.people._active(person).mind.can_sense(body):
                raise ValueError("observation needs a sensing body")
        else:
            c.people._check_travel(body)
        place = c.atlas.position(body)
        c.interiors._require(c.atlas.place(place).world)
        if lesson.mode != "independent" and not (mentor or lesson.source):
            raise ValueError("identify the demonstration or assistance")
        if mentor:
            if lesson.mode == "independent":
                raise ValueError("list a silent observer as a witness, not a helper")
            c.people._check_travel(mentor)
        eyes = _distinct(witnesses)
        if mentor and mentor not in eyes:
            eyes = (*eyes, mentor)
        observers = _distinct(c.people.owner(eye) for eye in eyes)
        for eye, who in zip(eyes, observers):
            if (who == person or c.atlas.position(eye) != place
                    or not c.people._active(who).mind.can_sense(eye)):
                raise ValueError("identify another observer who can sense the work here")
        entry = None
        if course:
            study = c.training.get(course)
            if (study.person != person or not study.history or study.history[-1].when != c.now
                    or not study.history[-1].spent):
                raise ValueError("link the worker's just-recorded time on this course")
            entry = len(study.history) - 1
        if assignment:
            job = c.commissions.get(assignment)
            if person not in job.party or job.outcome:
                raise ValueError("this worker needs an open assignment")
        if creation:
            work = c.creation.get(creation)
            if work.finish is None or body not in (work.maker, *work.collaborators):
                raise ValueError("credit a maker's own contribution to a finished attempt")
        item = CraftRecord(c.now, person, body, place, lesson, mentor, observers,
                           course, entry, assignment, creation)
        self._records[key] = item
        self._log("record", key, body, asdict(lesson), mentor, eyes, course, assignment, creation)
        return item

    def assess(self, person: str, skill: str, mode: str, *, evidence, reliable: str,
               limits: str, mastery=None) -> Scope:
        """The keeper decides what a mistake or success actually demonstrates."""
        person, skill, mode, reliable, limits = map(label, (person, skill, mode, reliable, limits))
        if mode not in _MODES or (mastery is not None and mastery not in MASTERY):
            raise ValueError("use a known mode and, where useful, a technique mastery")
        if mode == "observed" and mastery is not None:
            raise ValueError("observation alone cannot establish technique mastery")
        evidence = _distinct(evidence)
        records = tuple(self.get(k) for k in evidence)
        if not records or any(r.person != person or r.lesson.skill != skill for r in records):
            raise ValueError("cite the person's own evidence for this particular skill")
        if max(_MODES.index(r.lesson.mode) for r in records) < _MODES.index(mode):
            raise ValueError("the evidence stops short of the claimed independence")
        scope = Scope(self._session.now, person, skill, mode, reliable, limits, evidence, mastery)
        self._scopes.setdefault((person, skill), []).append(scope)
        self._log("assess", person, skill, mode, evidence, reliable, limits, mastery)
        return scope

    def history(self, person: str, skill: str) -> tuple[Scope, ...]:
        return tuple(self._scopes.get((label(person), label(skill)), ()))

    def refer(self, key: str, by: str, recipient: str, *, via: str, statement: str) -> Reference:
        """Deliver just this testimony. Use ordinary accounts for second-hand rumours."""
        key, by, recipient, via, statement = map(label, (key, by, recipient, via, statement))
        if by == recipient or by not in self.get(key).witnesses:
            raise ValueError("a first-hand witness must address another person")
        c = self._session
        c.people._active(by)
        c.people._active(recipient)
        note = Reference(c.now, key, by, recipient, via, statement)
        c._receive(recipient, key, via, statement)
        self._references.append(note)
        self._log("refer", key, by, recipient, via, statement)
        return note

    def references(self, key: str) -> tuple[Reference, ...]:
        key = label(key)
        self.get(key)
        return tuple(item for item in self._references if item.record == key)

    def _replay(self, event):
        match event:
            case ["record", key, body, dict() as data, mentor, eyes, course, assignment, creation]:
                self.record(key, body, CraftLesson(**data), mentor=mentor, witnesses=eyes,
                            course=course, assignment=assignment, creation=creation)
            case ["assess", person, skill, mode, evidence, reliable, limits, mastery]:
                self.assess(person, skill, mode, evidence=evidence, reliable=reliable,
                            limits=limits, mastery=mastery)
            case ["refer", key, by, recipient, via, statement]:
                self.refer(key, by, recipient, via=via, statement=statement)
            case _:
                raise ValueError("invalid profession event")
