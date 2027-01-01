"""Completed rest and treatment under terms the keeper has established.

Recovering a store preserves its condition. Clearing an injury needs a separate
assessment, and neither action promises new training or a change of realm.
"""

from dataclasses import KW_ONLY, dataclass

from .background_careers import _occupied
from .background_trade import _purse
from .geography import _fields, label
from .harvest import _count
from .routines import Routine


def _window(c, body, place, protected, duration, use, since):
    """Allow only an entire free local interval after this need arose."""
    person = c.people.owner(body)
    if person in protected:
        return "This person retains their own choice of care."
    try:
        c.harvest._present(body, place)
        c.endurance.require(body, use)
    except ValueError as exc:
        return str(exc)
    world = c.atlas.place(place).world
    start = c.reading(world) - duration
    # An old wound can predate this world's registration or this body's
    # current form. Use the actual reading across changes in the clock rate.
    earliest = max(since, c.people.body_history(body)[-1].when, c.atlas.arrived(body),
                    c.history._segments[world][0][0])
    if (c.people.experience(person).active < duration
            or start < c.history.reading_at(world, earliest)):
        return f"Need {duration} active local minutes under these conditions."
    if _occupied(c, person, place, duration):
        return "This care overlaps another duty or treatment."
    return ""


def _book(c, place, key, duration, title, *people):
    world = c.atlas.place(place).world
    slot = Routine(world, title, c.reading(world) - duration, duration,
                   place=place, participants=people)
    c.calendar.add(f"background/recovery/{label(key)}", slot)


@dataclass(frozen=True, slots=True)
class Recuperate:
    """A demonstrated recovery rate for this pool and method over a full bout."""

    pool: str
    amount: int
    minutes: int
    method: str

    def __post_init__(self):
        _fields(self, required=("pool", "method"))
        _count(self.minutes)
        _count(self.amount)

    def validate(self, c, body, place):
        if c.reserves.get(body, self.pool).innate:
            raise ValueError("innate essence needs a separate ruling")

    def prompt(self, c, owner):
        for body in c.people.mind(owner).focus:
            try:
                reserve = c.reserves.get(body, self.pool)
            except KeyError:
                continue
            if not reserve.innate and reserve.amount < reserve.capacity:
                return f"{body} has {reserve.amount} of {reserve.capacity} {self.pool}."
        return ""

    def blocked(self, c, body, place, protected):
        last = c.reserves.history(body, self.pool)[-1]
        if last.reserve.innate:
            return "Ordinary recovery cannot restore innate essence."
        if last.reserve.amount == last.reserve.capacity:
            return "This reserve is already full."
        return _window(c, body, place, protected, self.minutes, self.method, last.when)

    def apply(self, c, body, place, key, reason):
        if issue := self.blocked(c, body, place, c.background.protected()):
            raise ValueError(issue)
        reason = label(reason)
        _book(c, place, key, self.minutes, self.method, c.people.owner(body))
        change = c.reserves.recover(body, self.pool, self.amount, reason=reason)
        return f"{body} recovered {change.delta} {self.pool} in {self.minutes} minutes."


@dataclass(frozen=True, slots=True)
class Mend:
    """Preauthorise one successful review of a named injury in a qualified healer's care.

    The plan may predate the injury. Any intervening assessment invalidates it,
    even if the keeper prescribed the same care again. The tutor is a body ID.
    """

    injury: str
    tutor: str
    skill: str
    minutes: int
    care: str
    criterion: str
    evidence: str
    _: KW_ONLY
    revision: int = 1
    fee: int = 0
    keep: int = 0

    def __post_init__(self):
        _fields(self, required=("injury", "tutor", "skill", "care", "criterion", "evidence"))
        _count(self.minutes)
        _count(self.revision)
        _count(self.fee, zero=True)
        _count(self.keep, zero=True)
        if self.keep and not self.fee:
            raise ValueError("a retained balance applies to a paid visit")

    def validate(self, c, body, place):
        if c.people.owner(body) == c.people.owner(self.tutor):
            raise ValueError("choose a different person as healer")

    def _assessment(self, c, body):
        injury = c.endurance.active(body).get(self.injury)
        if injury and (injury.care, injury.review) == (self.care, self.criterion):
            history = c.endurance.history(body, self.injury)
            if len(history) == self.revision:
                return history[-1]
        return None

    def prompt(self, c, owner):
        for part in c.people.mind(owner).bodies:
            if self._assessment(c, part.body):
                return f"{owner} needs {self.care} for {self.injury}."
        return ""

    def claims(self, c, body, place):
        healer = c.people.owner(self.tutor)
        if self.fee:
            return (f"person/{healer}", f"account/{healer}", f"account/{c.people.owner(body)}")
        return (f"person/{healer}",)

    def blocked(self, c, body, place, protected):
        row = self._assessment(c, body)
        if row is None:
            return "There is no matching current assessment for this treatment."
        if issue := _window(c, body, place, protected, self.minutes, self.care, row.when):
            return issue
        patient = c.people.owner(body)
        try:
            healer = c.people.owner(self.tutor)
        except KeyError:
            return "The healer has lost this body."
        if (healer == patient or healer not in c.people.specialists(
                self.skill, among=(healer,), available=True)):
            return "An available qualified healer is needed."
        skill = c.people.practice_history(healer, self.skill)[-1]
        if not set(skill.record.required_traits).issubset(c.people.body(self.tutor).traits):
            return "The healer lacks the physical traits for this treatment."
        if issue := _window(c, self.tutor, place, protected, self.minutes, self.skill, skill.when):
            return issue
        if self.fee:
            if healer in c.districts._funds:
                return "The healer needs a personal account."
            return _purse(c, patient, protected, self.fee, self.keep)
        return ""

    def apply(self, c, body, place, key, reason):
        if issue := self.blocked(c, body, place, c.background.protected()):
            raise ValueError(issue)
        patient, healer = c.people.owner(body), c.people.owner(self.tutor)
        reason = label(reason)
        _book(c, place, key, self.minutes, self.care, patient, healer)
        if self.fee:
            c.markets.pay(patient, healer, self.fee, reason)
        c.endurance.reassess(body, self.injury, None, evidence=self.evidence)
        return f"{healer} cleared {self.injury} after {self.minutes} minutes of {self.care}."


ACTIONS = (Recuperate, Mend)
