"""XII.4, 15 and 17. What one line can finish, deliver and actually collect.

A line takes one blank per unit. Stage rates are simultaneous throughput
ceilings. The keeper settles setup, interruptions and actual losses. No batch
finishes just because time passes. A fading property leaves the goods intact.
"""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .channels import _number
from .geography import Number, _fields, label
from .harvest import _count
from .routes import minutes


def _pairs(entries):
    if not isinstance(entries, (tuple, list)):
        raise ValueError("supply ordered pairs of stage and count")
    result = {}
    for entry in entries:
        if not isinstance(entry, (tuple, list)) or len(entry) != 2:
            raise ValueError("each stage needs a name and count")
        stage, count = entry
        stage = label(stage)
        if stage in result:
            raise ValueError("duplicate stage")
        result[stage] = _count(count)
    return tuple(result.items())


@dataclass(frozen=True, slots=True)
class Workshop:
    place: str
    purse: str
    product: str
    unit: str
    interval: Number
    stages: tuple[tuple[str, int], ...]
    storage: int
    means: str
    rights: str

    def __post_init__(self):
        _fields(self, required=("place", "purse", "product", "unit", "means", "rights"))
        object.__setattr__(self, "interval", minutes(self.interval, positive=True))
        object.__setattr__(self, "stages", _pairs(self.stages))
        if not self.stages:
            raise ValueError("at least one operation sets the pace")
        _count(self.storage)

    @property
    def capacity(self):
        return min(rate for _, rate in self.stages)

    def duration(self, quantity, *, losses=()):
        """Optimistic local minutes. Every ruined blank still used the step it failed."""
        left, waste = _count(quantity), dict(_pairs(losses))
        needed = Fraction()
        for stage, rate in self.stages:
            needed = max(needed, self.interval * left / rate)
            left -= waste.pop(stage, 0)
            if left < 0:
                raise ValueError("loss exceeds work reaching this stage")
        if waste:
            raise ValueError("unknown stage")
        return needed


@dataclass(frozen=True, slots=True)
class ProductionRun:
    shop: str
    line: Workshop
    started: Fraction
    blanks: int
    finished: Fraction | None = None
    losses: tuple[tuple[str, int], ...] = ()
    remaining: int = 0
    finding: str = ""
    effect: str = ""
    expires: Fraction | None = None


@dataclass(frozen=True, slots=True)
class SupplyOrder:
    """Buyer is a purse. Receiver is a body. Due is on the named local clock."""

    buyer: str
    receiver: str
    destination: str
    quantity: int
    price: int
    calendar: str
    due: Number
    terms: str
    effect: str = ""

    def __post_init__(self):
        _fields(self, required=("buyer", "receiver", "destination", "calendar", "terms"))
        if self.effect != "":
            object.__setattr__(self, "effect", label(self.effect))
        _count(self.quantity)
        _count(self.price, zero=True)
        object.__setattr__(self, "due", minutes(self.due))


@dataclass(frozen=True, slots=True)
class SalesAccount:
    shop: str
    order: SupplyOrder
    pending: int = 0
    accepted: int = 0
    paid: int = 0

    @property
    def unshipped(self):
        return self.order.quantity - self.accepted - self.pending

    @property
    def owed(self):
        return self.accepted * self.order.price - self.paid


@dataclass(frozen=True, slots=True)
class FreightDelivery:
    """Until inspection this stock is on the receiver's shelf, unpaid."""

    order: str
    batch: str
    quantity: int
    loss: int
    gate: str | None
    departure: Fraction
    arrival: Fraction
    effect: str
    expires: Fraction | None
    accepted: int | None = None
    judgement: str = ""
    inspected: Fraction | None = None


@dataclass(frozen=True, slots=True)
class Investment:
    investor: str
    amount: int
    consideration: str
    risk: str
    settlement: str
    withdrawal: str

    def __post_init__(self):
        _fields(self, required=("investor", "consideration", "risk", "settlement", "withdrawal"))
        _count(self.amount)


class Workshops:
    def __init__(self, session):
        self._session = session
        self._shops = {}
        self._blanks = {}
        self._runs = {}
        self._orders = {}
        self._deliveries = {}
        self._investments = {}
        self._subscriptions = set()
        self._idle_since = {}

    def _log(self, *event):
        self._session._journal.append(["workshop", *event])

    def _local(self, place):
        c = self._session
        world = c.atlas.place(place).world
        c.interiors._require(world)
        return c.reading(world)

    def get(self, shop: str) -> Workshop:
        return self._shops[label(shop)]

    def batch(self, key: str) -> ProductionRun:
        return self._runs[label(key)]

    def sale(self, key: str) -> SalesAccount:
        return self._orders[label(key)]

    def freight(self, key: str) -> FreightDelivery:
        return self._deliveries[label(key)]

    def investments(self, shop: str) -> tuple[Investment, ...]:
        return tuple(self._investments[label(shop)])

    def idle_since(self, shop: str) -> Fraction:
        """Local time that this line last became available for improvements."""
        shop = label(shop)
        self._idle(shop)
        return self._idle_since[shop]

    def open(self, shop: str, line: Workshop, *, reason: str):
        shop, reason = label(shop), label(reason)
        if shop in self._shops or not isinstance(line, Workshop):
            raise ValueError("supply a new workshop")
        self._idle_since[shop] = self._local(line.place)
        self._shops[shop] = line
        self._blanks[shop] = 0
        self._investments[shop] = []
        self._log("open", shop, asdict(line), reason)

    def invest(self, shop: str, stake: Investment):
        shop = label(shop)
        line = self.get(shop)
        self._local(line.place)
        if not isinstance(stake, Investment):
            raise TypeError("state the investor's rights and risks")
        self._session.markets._pay(stake.investor, line.purse, stake.amount, stake.consideration)
        self._investments[shop].append(stake)
        self._log("invest", shop, asdict(stake))

    def blanks(self, shop: str) -> int:
        return self._blanks[label(shop)]

    def stock(self, shop: str) -> int:
        shop = label(shop)
        self.get(shop)
        return sum(b.remaining for b in self._runs.values() if b.shop == shop)

    def supply(self, shop: str, quantity: int, *, source: str, lot: str | None = None):
        """Provision external blanks, or commit units of a counted local lot one for one."""
        shop, source = label(shop), label(source)
        line = self.get(shop)
        self._local(line.place)
        _count(quantity)
        if lot is not None:
            lot = label(lot)
            harvest = self._session.harvest
            if harvest.lot(lot).place != line.place:
                raise ValueError("move the material to the workshop first")
            harvest._use(lot, quantity, source)
        self._blanks[shop] += quantity
        self._log("supply", shop, quantity, source, lot)

    def _idle(self, shop):
        if any(b.shop == shop and b.finished is None for b in self._runs.values()):
            raise ValueError("the line is in use")

    def retool(self, shop: str, stages, *, means: str, reason: str):
        shop, means, reason = map(label, (shop, means, reason))
        line = self.get(shop)
        self._local(line.place)
        self._idle(shop)
        revised = replace(line, stages=stages, means=means)
        self._shops[shop] = revised
        self._idle_since[shop] = self._local(line.place)
        self._log("retool", shop, revised.stages, means, reason)

    def start(self, key: str, shop: str, quantity: int, *, reason: str) -> ProductionRun:
        key, shop, reason = map(label, (key, shop, reason))
        line = self.get(shop)
        self._idle(shop)
        if key in self._runs or _count(quantity) > min(self.blanks(shop), line.storage):
            raise ValueError("use a fresh name and split work to fit supply and the shelves")
        run = ProductionRun(shop, line, self._local(line.place), quantity)
        self._blanks[shop] -= quantity
        self._runs[key] = run
        self._log("start", key, shop, quantity, reason)
        return run

    def finish(self, key: str, *, finding: str, losses=(), effect="",
               life: Number | None = None) -> ProductionRun:
        key, finding = label(key), label(finding)
        run = self.batch(key)
        now = self._local(run.line.place)
        losses = _pairs(losses)
        minimum = run.line.duration(run.blanks, losses=losses)
        if run.finished is not None or now - run.started < minimum:
            raise ValueError("already finished or insufficient local work time")
        made = run.blanks - sum(n for _, n in losses)
        if self.stock(run.shop) + made > run.line.storage:
            raise ValueError("make space for these finished goods first")
        expiry = None
        if effect != "" or life is not None:
            effect = label(effect)
            if not made:
                raise ValueError("no survivors to carry the effect")
            if life is not None:
                life = minutes(life, positive=True)
                expiry = now + life
        result = replace(run, finished=now, remaining=made, finding=finding,
                         losses=losses, effect=effect, expires=expiry)
        self._runs[key] = result
        self._idle_since[run.shop] = now
        self._log("finish", key, finding, losses, effect, life)
        return result

    def treat(self, key: str, service: str, *, effect: str, life: Number, reason: str):
        """An agreed new treatment of all remaining units with an attending provider."""
        key, service, effect, reason = map(label, (key, service, effect, reason))
        run = self.batch(key)
        if not run.remaining:
            raise ValueError("no finished stock")
        life = minutes(life, positive=True)
        expiry = self._local(run.line.place) + life
        quote = self._session.services.quote(service, run.remaining)
        offer = quote.service
        if (not quote.possible or offer.place != run.line.place or not offer.provider
                or offer.unit != "copper" or quote.total.denominator != 1):
            raise ValueError("need a suitable local provider and a whole copper bill")
        if quote.total:
            self._session.markets._pay(run.line.purse, offer.provider, int(quote.total), reason)
        self._runs[key] = replace(run, effect=effect, expires=expiry)
        self._log("treat", key, service, effect, life, reason)

    def property_of(self, key: str) -> str:
        run = self.batch(key)
        if not run.remaining:
            return ""
        if run.expires is not None and self._local(run.line.place) >= run.expires:
            return ""
        return run.effect

    def remove(self, key: str, quantity: int, *, reason: str):
        """Retire local stock for own use, breakage, or a resolved gift."""
        key, reason = label(key), label(reason)
        run = self.batch(key)
        self._local(run.line.place)
        if _count(quantity) > run.remaining:
            raise ValueError("insufficient stock")
        self._runs[key] = replace(run, remaining=run.remaining - quantity)
        self._log("remove", key, quantity, reason)

    def order(self, key: str, shop: str, terms: SupplyOrder):
        key, shop = label(key), label(shop)
        line = self.get(shop)
        if key in self._orders or not isinstance(terms, SupplyOrder):
            raise ValueError("supply fresh order terms")
        self._local(line.place)
        self._local(terms.destination)
        self._session.people.owner(terms.receiver)
        if self._session.reading(terms.calendar) > terms.due:
            raise ValueError("agree a deadline on the named calendar")
        self._orders[key] = SalesAccount(shop, terms)
        self._log("order", key, shop, asdict(terms))

    def overdue(self, key: str) -> bool:
        account = self.sale(key)
        terms = account.order
        return (account.accepted < terms.quantity
                and self._session.reading(terms.calendar) > terms.due)

    def send(self, key: str, order: str, batch: str, quantity: int, *, reason: str,
             gate: str | None = None, loss: int = 0) -> FreightDelivery:
        """Dispatch one load. Transit ages the effect by reference minutes, like harvest."""
        key, order, batch, reason = map(label, (key, order, batch, reason))
        account, run = self.sale(order), self.batch(batch)
        if key in self._deliveries or account.shop != run.shop:
            raise ValueError("use a new delivery from the contracted line")
        if (_count(quantity) > min(account.unshipped, run.remaining)
                or _count(loss, zero=True) > quantity):
            raise ValueError("check remaining demand, stock and loss")
        c = self._session
        departure = c.now
        start, end = run.line.place, account.order.destination
        local = self._local(start)
        self._local(end)
        effect = self.property_of(batch)
        if account.order.effect and effect != account.order.effect:
            raise ValueError("the required property is absent at departure")
        if gate is None:
            if start != end:
                raise ValueError("arrange transport or take delivery at the workshop")
        else:
            gate = label(gate)
            route = c.gates.get(gate)
            if route.origin != start or route.destination != end:
                raise ValueError("the cargo needs matching gate endpoints")
            c.gates._dispatch(gate, "cargo", quantity, unit=run.line.unit, detail=key)
        expires = None
        if run.expires is not None:
            expires = self._local(end) + max(0, run.expires - local - (c.now - departure))
        cargo = FreightDelivery(order, batch, quantity, loss, gate, departure,
                                c.now, effect, expires)
        self._deliveries[key] = cargo
        self._orders[order] = replace(account, pending=account.pending + quantity - loss)
        self._runs[batch] = replace(run, remaining=run.remaining - quantity)
        self._log("send", key, order, batch, quantity, reason, gate, loss)
        return cargo

    def inspect(self, key: str, accepted: int, *, judgement: str) -> FreightDelivery:
        """Accept or refuse each surviving unit once. Record where any refusals go."""
        key, judgement = label(key), label(judgement)
        cargo = self.freight(key)
        account = self.sale(cargo.order)
        terms = account.order
        landed = cargo.quantity - cargo.loss
        if cargo.accepted is not None or not landed or _count(accepted, zero=True) > landed:
            raise ValueError("only inspect a pending delivery")
        self._session.harvest._present(terms.receiver, terms.destination)
        if accepted and terms.effect and (cargo.effect != terms.effect or (
                cargo.expires is not None and self._local(terms.destination) >= cargo.expires)):
            raise ValueError("the contracted property has faded")
        outcome = replace(cargo, accepted=accepted, judgement=judgement,
                          inspected=self._session.reading(terms.calendar))
        self._deliveries[key] = outcome
        self._orders[cargo.order] = replace(account, accepted=account.accepted + accepted,
                                            pending=account.pending - landed)
        self._log("inspect", key, accepted, judgement)
        return outcome

    def collect(self, key: str, amount: int, *, reason: str):
        """Settle the accepted balance on an established payment channel."""
        key, reason = label(key), label(reason)
        account = self.sale(key)
        if _count(amount) > account.owed:
            raise ValueError("payment exceeds the accepted balance")
        purse = self.get(account.shop).purse
        self._session.markets._pay(account.order.buyer, purse, amount, reason)
        self._orders[key] = replace(account, paid=account.paid + amount)
        self._log("collect", key, amount, reason)

    def _replay(self, event):
        match event:
            case ["open", shop, dict() as data, reason]:
                self.open(shop, Workshop(**{**data, "interval": _number(data["interval"])}),
                          reason=reason)
            case ["invest", shop, dict() as data]:
                self.invest(shop, Investment(**data))
            case ["supply", shop, n, source, lot]:
                self.supply(shop, n, source=source, lot=lot)
            case ["retool", shop, stages, means, reason]:
                self.retool(shop, stages, means=means, reason=reason)
            case ["start", key, shop, n, reason]:
                self.start(key, shop, n, reason=reason)
            case ["finish", key, finding, losses, effect, life]:
                self.finish(key, finding=finding, losses=losses, effect=effect,
                            life=None if life is None else _number(life))
            case ["treat", key, service, effect, life, reason]:
                self.treat(key, service, effect=effect, life=_number(life), reason=reason)
            case ["remove", key, n, reason]:
                self.remove(key, n, reason=reason)
            case ["order", key, shop, dict() as data]:
                self.order(key, shop, SupplyOrder(**{**data, "due": _number(data["due"])}))
            case ["send", key, order, batch, n, reason, gate, loss]:
                self.send(key, order, batch, n, reason=reason, gate=gate, loss=loss)
            case ["inspect", key, accepted, judgement]:
                self.inspect(key, accepted, judgement=judgement)
            case ["collect", key, amount, reason]:
                self.collect(key, amount, reason=reason)
            case _:
                raise ValueError("unknown workshop event")
