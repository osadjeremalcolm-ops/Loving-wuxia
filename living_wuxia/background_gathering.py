"""XIII.12–13. Taking a finite share and caring for the source are separate decisions."""

from dataclasses import KW_ONLY, dataclass
from fractions import Fraction

from .background_careers import _occupied
from .background_news import _check, _latest
from .geography import _fields, label
from .harvest import _count
from .routes import minutes
from .routines import Routine


def _window(c, body, place, protected, duration, earliest, *uses):
    """Check the completed shift against both the actor and the local resource."""
    owner = c.people.owner(body)
    if owner in protected:
        return "The person retains this decision."
    world = c.atlas.place(place).world
    try:
        c.harvest._present(body, place)
        since = c.endurance.usable_since(body, *dict.fromkeys(uses))
    except (KeyError, ValueError):
        return "The actor cannot perform this work here."
    since = max(since, c.atlas.arrived(body), c.background._last_present.get(owner, 0))
    if c.reading(world) - duration < max(earliest, c.history.reading_at(world, since)):
        return "Allow the whole interval after arrival and access to the resource."
    if _occupied(c, owner, place, duration):
        return "Another duty or recovery occupies this interval."
    return ""


def _book(c, key, body, place, duration, title):
    world = c.atlas.place(place).world
    c.calendar.add(f"background/gathering/{key}", Routine(
        world, title, c.reading(world) - duration, duration, place=place,
        participants=(c.people.owner(body),)))


def _access(c, stock, body, place, units):
    lot = c.harvest._check(stock, units)
    if lot.place != place or lot.holder != body or lot.preparation is not None:
        raise ValueError("use this body's accessible, unprepared goods")
    since = c.harvest.history(stock)[-1].when
    if lot.store:
        since = max(since, c.harvest._unlocked.get(lot.store, since))
    return c.history.reading_at(c.atlas.place(place).world, since)


@dataclass(frozen=True, slots=True)
class Forage:
    """Collect a fixed share, leaving the chosen reserve of this grade standing.

    If a sign is specified, taking stock down to the threshold or below
    creates a disturbance at the source. Noticing the sign is a separate act.
    """

    source: str
    grade: str
    quantity: int
    minutes: int
    method: str
    remains: str
    _: KW_ONLY
    keep: int = 0
    shelf_life: Fraction | None = None
    weight: Fraction | None = None
    threshold: int = 0
    sign: str = ""
    blocks: bool = True

    def __post_init__(self):
        _fields(self, required=("source", "grade", "method", "remains"))
        _count(self.quantity)
        _count(self.minutes)
        _count(self.keep, zero=True)
        _count(self.threshold, zero=True)
        if type(self.blocks) is not bool:
            raise TypeError("state whether this damage blocks formation")
        if self.sign != "":
            _fields(self, required=("sign",))
        elif self.threshold or not self.blocks:
            raise ValueError("supply a perceptible sign of this disturbance")
        for field in ("shelf_life", "weight"):
            value = getattr(self, field)
            if isinstance(value, str):
                value = Fraction(value)
            if value is not None:
                object.__setattr__(self, field, minutes(value, field, positive=True))

    def validate(self, c, body, place):
        member = c.wilds.source(self.source).member
        if c.wilds.member(member).place != place:
            raise ValueError("gather at the source's own site")

    def claims(self, c, body, place):
        return f"wild/{self.source}", f"habitat/{c.wilds.source(self.source).member}"

    def blocked(self, c, body, place, protected):
        history = c.wilds.history(self.source)
        if not history or history[-1].available(self.grade) < self.quantity + self.keep:
            return "Too little of this grade to gather and leave the chosen reserve."
        return _window(c, body, place, protected, self.minutes,
                       c.wilds._grade_since[self.source, self.grade], "forage", self.method)

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        key, reason = c.harvest._new(key), label(reason)
        left = c.wilds.history(self.source)[-1].available(self.grade) - self.quantity
        damage = self.sign and left <= self.threshold
        if damage and key in c.wilds._pressures:
            raise ValueError("another disturbance uses the gathering key")
        _book(c, key, body, place, self.minutes, self.method)
        c.wilds.gather(self.source, self.grade, key, self.quantity, collector=body,
                       method=self.method, owner=c.people.owner(body), remains=self.remains,
                       shelf_life=self.shelf_life, weight=self.weight)
        if damage:
            c.wilds.disturb(key, c.wilds.source(self.source).member, reason, self.sign,
                            blocks=self.blocks)
        return f"Gathered {self.quantity} of {self.grade} as {key}. {left} of that grade remain."


@dataclass(frozen=True, slots=True)
class EatShare:
    """Eat actual food selected by the keeper. Recovery uses its own rules."""

    stock: str
    grade: str
    quantity: int
    minutes: int = 1
    _: KW_ONLY
    keep: int = 0

    def __post_init__(self):
        _fields(self, required=("stock", "grade"))
        _count(self.quantity)
        _count(self.minutes)
        _count(self.keep, zero=True)

    def validate(self, c, body, place):
        # A future gathering may supply this meal.
        if self.stock in c.harvest._history and not self._matches(c):
            raise ValueError("choose the named food")

    def _matches(self, c):
        return c.harvest.crop(c.harvest.lot(self.stock).crop).name == self.grade

    def claims(self, c, body, place):
        return (f"lot/{self.stock}",)

    def prompt(self, c, owner):
        try:
            lot = c.harvest.lot(self.stock)
            if lot.quantity and c.people.owner(lot.holder) == owner and self._matches(c):
                return f"{owner} has a share of {self.grade}."
        except KeyError:
            pass
        return ""

    def blocked(self, c, body, place, protected):
        try:
            since = _access(c, self.stock, body, place, self.quantity + self.keep)
        except (ValueError, KeyError):
            return "No sufficient fresh share of this person's food here."
        if not self._matches(c):
            return "The delivery contains different goods."
        return _window(c, body, place, protected, self.minutes, since, "eat")

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        reason = label(reason)
        _book(c, key, body, place, self.minutes, f"Eat {self.grade}")
        left = c.harvest.use(self.stock, self.quantity, reason=reason)
        return f"Ate {self.quantity} of {self.grade}. {left.quantity} remain in {self.stock}."


class _Habitat:
    __slots__ = ()

    def validate(self, c, body, place):
        if c.wilds.member(self.member).place != place:
            raise ValueError("use this habitat's actual site")
        if self.pressure in c.wilds._pressures and c.wilds.pressure(self.pressure).member != self.member:
            raise ValueError("the pressure belongs to another habitat member")

    def claims(self, c, body, place):
        return f"habitat/{self.member}", f"pressure/{self.pressure}"


@dataclass(frozen=True, slots=True)
class ReadSign(_Habitat):
    """Notice just the visible or otherwise detectable sign of a current pressure."""

    member: str
    pressure: str
    sense: str = "sight"
    minutes: int = 1

    def __post_init__(self):
        _fields(self, required=("member", "pressure", "sense"))
        _count(self.minutes)

    def claims(self, c, body, place):
        return tuple(f"read/{k}" for k in _Habitat.claims(self, c, body, place))

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        if (self.sense not in c.people.body(body).senses
                or not c.people.mind(owner).can_sense(body)):
            return "The observer cannot use this sense."
        if self.pressure not in c.wilds.active(self.member):
            return "No such active local sign."
        pressure = c.wilds.pressure(self.pressure)
        return _window(c, body, place, protected, self.minutes, pressure.local_start, self.sense)

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        _book(c, key, body, place, self.minutes, f"Inspect {self.member}")
        sign = c.wilds.pressure(self.pressure).sign
        c.tell(c.people.owner(body), f"habitat/{self.member}", self.pressure, sign)
        return sign


@dataclass(frozen=True, slots=True)
class RestoreHabitat(_Habitat):
    """Resolve one diagnosed pressure after work, optionally consuming an owned lot."""

    member: str
    pressure: str
    minutes: int
    method: str
    _: KW_ONLY
    stock: str = ""
    quantity: int = 0

    def __post_init__(self):
        _fields(self, required=("member", "pressure", "method"))
        _count(self.minutes)
        _count(self.quantity, zero=True)
        if self.stock != "":
            _fields(self, required=("stock",))
        if bool(self.stock) != bool(self.quantity):
            raise ValueError("supply the input lot and quantity together")

    def claims(self, c, body, place):
        claims = _Habitat.claims(self, c, body, place)
        if effect := c.ecology._effects.get(self.pressure):
            claims = (*claims, *(f"route/{route}" for route in effect.routes))
        return (*claims, f"lot/{self.stock}") if self.stock else claims

    def _receipt(self, c, owner):
        _, report = _latest(c, owner, f"habitat/{self.member}")
        if report and report.source == self.pressure:
            return report
        return None

    def prompt(self, c, owner):
        report = self._receipt(c, owner)
        return report.statement if report else ""

    def blocked(self, c, body, place, protected):
        report = self._receipt(c, c.people.owner(body))
        if not report or self.pressure not in c.wilds.active(self.member):
            return "Identify a current local disturbance before treating it."
        pressure = c.wilds.pressure(self.pressure)
        since = c.history.reading_at(c.atlas.place(place).world, report.received)
        if report.statement != pressure.sign or since < pressure.local_start:
            return "A current observation must support the proposed work."
        if self.stock:
            try:
                since = max(since, _access(c, self.stock, body, place, self.quantity))
            except (ValueError, KeyError):
                return "The materials have not been available here."
        return _window(c, body, place, protected, self.minutes, since, "restore", self.method)

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        reason = label(reason)
        _book(c, key, body, place, self.minutes, self.method)
        if self.stock:
            c.harvest.use(self.stock, self.quantity, reason=self.method)
        c.wilds.resolve(self.pressure, reason)
        return f"Resolved {self.pressure} at {self.member} by {self.method}."


ACTIONS = (Forage, EatShare, ReadSign, RestoreHabitat)
