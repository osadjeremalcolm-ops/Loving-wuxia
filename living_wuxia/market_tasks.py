"""Bind and settle a public provision purchase or a half-day of paid work."""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .background_careers import _occupied
from .endurance import Pace
from .geography import label
from .harvest import _count
from .routines import Routine
from .turn_tasks import _attendance, _free, _same


@dataclass(frozen=True)
class MarketTask:
    task: str
    lot: str
    amount: int

    def __post_init__(self):
        if self.task not in ("provisions", "labour", "herb", "greens"):
            raise ValueError("choose a provision sale or a porter's shift")
        label(self.lot)
        _count(self.amount)

    @property
    def duration(self):
        return 240 if self.task == "labour" else 0

    @property
    def description(self):
        if self.duration:
            return f"Work four hours carrying sacks for {self.amount} copper."
        item = {"herb": "spirit reed stem", "greens": "bundle of greens",
                "provisions": "daily portion of rice"}[self.task]
        return f"Buy one {item} for up to {self.amount} copper."

    def paces(self, body):
        return (Pace(body, "stamina", 60, draw=1),) if self.duration else ()

    def bind(self, c, body):
        key, product, seller, *_ = c.economy._offers[self.lot]
        expected = self.task if self.task in ("greens", "herb") else "grain"
        if (product != expected or self.task == "labour" and self.lot != key + "/rice" or
                c.people.owner(seller) == c.people.owner(body)):
            raise ValueError("choose a provision merchant")
        return (body, c.people.owner(body), key, seller, c.people.owner(seller),
                c.economy.get(key).place, c.harvest.lot(self.lot).crop)

    def validate(self, c, body, binding, *, start):
        _same(self.bind(c, body), binding)
        _, person, key, seller, employer, site, _ = binding
        c.harvest._present(body, site)
        c.harvest._present(seller, site)
        world = c.atlas.place(site).world
        if any(c.history.reading_at(world, c.atlas.arrived(b)) > start for b in (body, seller)):
            raise ValueError("both parties must be present from the start")
        c.endurance.require(body, "labour" if self.duration else "trade")
        if self.duration:
            _free(c, person, world, start, start + self.duration)
            if c.economy.wage(key, minutes=self.duration) != self.amount:
                raise ValueError("the offered wage has changed")
            c.markets._check(employer, person, self.amount)
        else:
            if _occupied(c, person, site, 0):
                raise ValueError("finish the current commitment before trading")
            price = c.economy.cost(self.lot)
            if price > self.amount:
                raise ValueError("the price exceeds the offer")
            c.markets._check(person, c.economy.recipient(self.lot, seller), price)

    def check(self, c, body, binding):
        self.validate(c, body, binding, start=c.economy._now(binding[2]))
        if self.duration and c.reserves.get(body, "stamina").amount < self.duration // 60:
            raise ValueError("rest before carrying sacks")
        return Fraction(self.duration)

    def finish(self, c, body, event, binding, *, start):
        self.validate(c, body, binding, start=start)
        _, person, key, _, employer, site, _ = binding
        if c.economy._now(key) != start + self.duration:
            raise ValueError("complete the agreed shift")
        if self.duration:
            world = c.atlas.place(site).world
            visit = _attendance(c, event, Routine(world, self.description, start, self.duration,
                                                  place=site, participants=(person,)))
            c.calendar.add(*visit)
            c.markets.pay(employer, person, self.amount, self.description)
            return f"You finish the shift and receive {self.amount} copper.", "success"
        sale = c.economy.purchase(self.lot, event, body, 1, limit=self.amount, reason=self.description)
        name = c.harvest.crop(c.harvest.lot(event).crop).name
        return f"You receive {name} for {sale.total} copper.", "success"

    def record(self):
        return asdict(self)

    @classmethod
    def read(cls, record):
        return cls(**record)


def counter(c, site):
    return next((k for k in c.economy.keys() if c.economy.get(k).place == site
                 and k + "/rice" in c.economy._offers), None)


def offers(c, body):
    site = c.atlas.position(body)
    # Offer only public, present goods. A named counterparty or an unusual
    # bargain can always be selected directly by the keeper.
    for product in ("herb", "greens"):
        choices = [(c.economy.cost(lot), lot)
                   for market in c.economy.keys() if c.economy.get(market).place == site
                   for lot in c.economy.stock(market, product)
                   if c.people.owner(c.harvest.lot(lot).holder) != c.people.owner(body)]
        if choices:
            price, lot = min(choices)
            yield MarketTask(product, lot, price)
    key = counter(c, site)
    if key is None:
        return
    lot = key + "/rice"
    seller = c.economy._offers[lot][2]
    try:
        c.harvest._present(seller, c.economy.get(key).place)
    except (KeyError, ValueError):
        return
    if lot in c.economy.stock(key, "grain"):
        yield MarketTask("provisions", lot, c.economy.cost(lot))
    wage = c.economy.wage(key, minutes=240)
    if (lot in c.economy.stock(key, "grain")
            and c.markets.spendable(c.people.owner(seller)) >= wage):
        yield MarketTask("labour", lot, wage)
