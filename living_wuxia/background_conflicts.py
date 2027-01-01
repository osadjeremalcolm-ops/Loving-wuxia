"""Standing orders for local relief, voluntary field duty and court business."""

from dataclasses import dataclass

from .era_scale import DAY
from .geography import _fields
from .harvest import _count
from .routines import Routine


@dataclass(frozen=True, slots=True)
class Provision:
    """Issue whole days to the present detachment, retaining a floor in units.

    A private calendar entry records the interval supplied at this post. It
    covers the command here across changes of donor, lot and standing order.
    Other posts still need their own supplies. The interval records an issue,
    without promising that every recipient ate or kept their share.
    """

    command: str
    stock: str
    days: int = 1
    reserve: int = 0
    unit: str = "daily portion"

    def __post_init__(self):
        _fields(self, required=("command", "stock", "unit"))
        _count(self.days)
        _count(self.reserve, zero=True)

    def _record(self, place):
        # Length-prefix the first key because a command or place can contain '/'.
        return f"background/rations/{len(self.command)}/{self.command}/{place}"

    def validate(self, c, body, place):
        c.forces.command(self.command)
        lot = c.harvest.lot(self.stock)
        if (lot.holder != body or lot.place != place or lot.preparation is not None
                or c.harvest.crop(lot.crop).unit != self.unit):
            raise ValueError("select the donor's own local supply in daily portions")

    def blocked(self, c, body, place, protected):
        if c.people.owner(body) in protected:
            return "The stockholder must decide whether to issue supplies."
        try:
            self.validate(c, body, place)
        except ValueError:
            return "The supplies are no longer held here in the agreed form."
        present = c.forces.present(self.command, place)
        if not present:
            return "Nobody on the roll is present here."
        if protected.intersection(present):
            return "A protected recipient needs the keeper's attention."
        record = self._record(place)
        try:
            previous = c.calendar.routine(record)
        except KeyError:
            pass
        else:
            if (previous.place != place or previous.title != f"Rations for {self.command}"
                    or previous.participants or previous.period is not None):
                return "Another schedule already uses this supply record."
            if c.calendar.active(record):
                return "This detachment has already received provisions for this interval."
        world = c.atlas.place(place).world
        if any(c.forces.field_supplied(self.command, mark, world) for mark in present):
            return "Some of these people still have their field issue."
        if len(present) * self.days + self.reserve > c.harvest.available(self.stock):
            return "The accessible stock cannot cover the roll and leave the agreed reserve."
        return ""

    def claims(self, c, body, place):
        return (f"lot/{self.stock}", f"command/{self.command}")

    def apply(self, c, body, place, key, reason):
        world = c.atlas.place(place).world
        record = self._record(place)
        interval = Routine(world, f"Rations for {self.command}", c.reading(world),
                           DAY * self.days, place=place)
        before = c.harvest.lot(self.stock).quantity
        left = c.forces.issue(self.command, self.stock, self.days, unit=self.unit, reason=reason)
        try:
            c.calendar.routine(record)
        except KeyError:
            c.calendar.add(record, interval)
        else:
            c.calendar.revise(record, interval, reason=reason)
        return (f"Issued {before - left.quantity} portions to {self.command} at {place}. "
                f"{left.quantity} remain in {self.stock}.")


@dataclass(frozen=True, slots=True)
class TakeWatch:
    """Volunteer for a named duty. Both durations are in local minutes."""

    institution: str
    power: str
    feat: str
    duration: int
    recovery: int = 0

    def __post_init__(self):
        _fields(self, required=("institution", "power", "feat"))
        _count(self.duration)
        _count(self.recovery, zero=True)

    def validate(self, c, body, place):
        c.institutions.get(self.institution)

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        if owner in protected:
            return "The watch needs the volunteer's decision."
        if not c.institutions.has(self.institution, owner, self.power):
            return "The volunteer lacks a current appointment for this duty."
        try:
            c.endurance.require(body, self.feat)
        except ValueError as exc:
            return str(exc)
        world = c.atlas.place(place).world
        end = c.now + c.reference_duration(world, self.duration + self.recovery)
        if c.forces._free(owner) > c.now or c.forces._booked(owner, world, c.now, end):
            return "An existing obligation conflicts with this watch or its recovery."
        return ""

    def apply(self, c, body, place, key, reason):
        world = c.atlas.place(place).world
        duty = c.forces.engage(body, self.feat, authority=self.institution, willing=True,
                               until=c.now + c.reference_duration(world, self.duration),
                               recovery=c.reference_duration(world, self.recovery))
        return (f"{body} took the watch at {place} for {self.institution}. "
                f"{duty.feat} ends at reference minute {duty.until}. "
                f"Recovery ends at {duty.until + duty.recovery}.")


@dataclass(frozen=True, slots=True)
class Petition:
    """Table a motion under today's procedure and leave every vote open."""

    polity: str
    scope: str
    text: str
    fallback: str
    review = True

    def __post_init__(self):
        _fields(self, required=("polity", "scope", "text", "fallback"))

    def validate(self, c, body, place):
        c.courts.get(self.polity)
        c.courts.procedures(self.polity, self.scope)
        if c.institutions.get(self.polity).seat != place:
            raise ValueError("table the motion at the current seat of the court")

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        if owner in protected:
            return "The delegate must decide whether to table this motion."
        if not c.institutions.has(self.polity, owner, "table"):
            return "The delegate has no current power to table motions."
        if c.institutions.get(self.polity).seat != place:
            return "The court moved its seat."
        if any(m.closed is None and m.polity == self.polity and m.scope == self.scope
               and m.text == self.text and m.fallback == self.fallback
               for m in c.courts._motions.values()):
            return "These terms are already before the court."
        return ""

    def claims(self, c, body, place):
        return (f"court/{self.polity}/{self.scope}",)

    def apply(self, c, body, place, key, reason):
        motion = c.courts.move(key, self.polity, self.scope, self.text,
                               by=c.people.owner(body), fallback=self.fallback)
        return (f"{motion.by} tabled {key} before {self.polity}. "
                f"{motion.needed} assents needed. The sitting remains open.")


ACTIONS = (Provision, TakeWatch, Petition)
