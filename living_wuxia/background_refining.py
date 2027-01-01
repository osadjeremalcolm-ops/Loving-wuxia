"""VI.2–3. Material, intake, usable reserves and release have separate limits.

The keeper specifies a compatible method, the potency of one physical unit
and the useful yield of this particular batch. Neither a credit to a reserve
nor the time spent preparing it establishes an achievement on a course.
"""

from dataclasses import KW_ONLY, dataclass

from .background_careers import _occupied
from .geography import _fields, label
from .harvest import _count
from .routines import Routine


class _Refining:
    __slots__ = ()

    def _terms(self, amount):
        _fields(self, required=("pool", "method"))
        _count(self.minutes)
        _count(self.yielded, zero=True)
        if self.yielded > amount:
            raise ValueError("the yield exceeds the available raw input")
        if self.cost_pool != "":
            _fields(self, required=("cost_pool",))
        _count(self.cost, zero=True)
        if bool(self.cost_pool) != bool(self.cost):
            raise ValueError("give a cost pool and a positive release together")

    def validate(self, c, body, place):
        c.reserves.get(body, self.pool)
        if self.cost:
            c.reserves.get(body, self.cost_pool)

    def blocked(self, c, body, place, protected):
        person = c.people.owner(body)
        world = c.atlas.place(place).world
        start = c.reading(world) - self.minutes
        if person in protected:
            return "The practitioner must decide whether to refine this batch."
        since = max(c.people.body_history(body)[-1].when, c.atlas.arrived(body),
                    c.history._segments[world][0][0])
        if (start < c.history.reading_at(world, since)
                or c.people.experience(person).active < self.minutes):
            return "Too little active time in this form for the preparation."
        if _occupied(c, person, place, self.minutes):
            return "The preparation conflicts with a duty or recovery period."
        try:
            c.harvest._present(body, place)
            c.endurance.require(body, *dict.fromkeys(("refine", self.method)))
            if self.cost:
                c.reserves.check(body, {self.cost_pool: self.cost})
        except ValueError as exc:
            return str(exc)
        pool = c.reserves.get(body, self.pool)
        if pool.innate:
            return "A change to innate essence requires its own ruling."
        released = self.cost if self.pool == self.cost_pool else 0
        if pool.amount - released + self.yielded > pool.capacity:
            return "There is no room for the full yield."
        return self._supply(c, body, place, world, start)

    def apply(self, c, body, place, key, reason):
        if issue := self.blocked(c, body, place, c.background.protected()):
            raise ValueError(issue)
        key, reason = label(key), label(reason)
        if isinstance(self, Refine) and (body, key) in c.reserves._lots:
            raise ValueError("the new intake key is already in use")
        world = c.atlas.place(place).world
        c.calendar.add(f"background/refine/{key}", Routine(
            world, self.method, c.reading(world) - self.minutes, self.minutes, place=place,
            participants=(c.people.owner(body),)))
        if self.cost:
            c.reserves.spend(body, {self.cost_pool: self.cost}, reason=reason)
        lot, amount = self._input(c, body, key, reason)
        change = c.reserves.refine(body, lot, self.pool, amount, method=self.method,
                                   yielded=self.yielded)
        return (f"{body} spent {self.minutes} minutes refining {amount} from {lot} "
                f"by {self.method}, gaining {change.delta} {self.pool}.")


@dataclass(frozen=True, slots=True)
class Refine(_Refining):
    """Consume fresh local stock. A future purchase can create the named share."""

    stock: str
    crop: str
    quantity: int
    pool: str
    yielded: int
    method: str
    minutes: int
    _: KW_ONLY
    potency: int = 1
    cost_pool: str = ""
    cost: int = 0

    def __post_init__(self):
        _fields(self, required=("stock", "crop"))
        self._terms(_count(self.quantity) * _count(self.potency))

    def validate(self, c, body, place):
        super(Refine, self).validate(c, body, place)
        c.harvest.crop(self.crop)

    def prompt(self, c, owner):
        try:
            lot = c.harvest.lot(self.stock)
            if lot.crop == self.crop and c.people.owner(lot.holder) == owner and lot.quantity:
                return f"{owner} holds {self.stock} from {self.crop}."
        except KeyError:
            pass
        return ""

    def claims(self, c, body, place):
        return (f"lot/{self.stock}",)

    def _supply(self, c, body, place, world, start):
        try:
            lot = c.harvest.lot(self.stock)
        except KeyError:
            return "The expected share has not arrived."
        if (lot.crop, lot.holder, lot.place) != (self.crop, body, place):
            return "The batch, holder or place does not match."
        if c.harvest.available(self.stock) < self.quantity:
            return "Too little accessible, fresh stock."
        received = c.harvest.history(self.stock)[0].when
        if c.history.reading_at(world, received) > start:
            return "This lot arrived too recently for the full preparation."
        return ""

    def _input(self, c, body, key, reason):
        c.harvest.use(self.stock, self.quantity, reason=reason)
        raw = self.quantity * self.potency
        c.reserves.intake(body, key, raw, source=f"{self.quantity} from {self.stock} ({self.crop})")
        return key, raw


@dataclass(frozen=True, slots=True)
class Distill(_Refining):
    """Refine part of an existing intake, including an allocated vein delivery."""

    intake: str
    amount: int
    pool: str
    yielded: int
    method: str
    minutes: int
    _: KW_ONLY
    cost_pool: str = ""
    cost: int = 0

    def __post_init__(self):
        _fields(self, required=("intake",))
        self._terms(_count(self.amount))

    def validate(self, c, body, place):
        super(Distill, self).validate(c, body, place)
        c.reserves.source(body, self.intake)

    def claims(self, c, body, place):
        return (f"intake/{body}/{self.intake}",)

    def _supply(self, c, body, place, world, start):
        received = max(c.reserves.received(body, self.intake), c.history._segments[world][0][0])
        if c.history.reading_at(world, received) > start:
            return "The intake arrived too recently for the full preparation."
        if c.reserves.remaining(body, self.intake) < self.amount:
            return "Too little unrefined intake remains."
        return ""

    def _input(self, c, body, key, reason):
        return self.intake, self.amount


ACTIONS = (Refine, Distill)
