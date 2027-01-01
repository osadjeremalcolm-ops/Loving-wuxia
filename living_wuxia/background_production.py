"""XII.5 and 15. A proprietor, investor and buyer act on separate decisions.

The shop uses the named proprietor's purse. A standing supply order permits
a handover at the shop. Only the actual buyer may inspect and pay for it.
"""

from dataclasses import KW_ONLY, dataclass

from .background_careers import _occupied
from .background_news import _check
from .background_trade import _purse
from .geography import _fields, label
from .harvest import _count
from .routines import Routine
from .workshops import Investment, _pairs


def _maker(c, shop, body, place):
    line = c.workshops.get(shop)
    if line.purse != c.people.owner(body) or line.place != place:
        raise ValueError("choose the proprietor's workshop at this site")
    return line


def _local_order(c, order, place):
    sale = c.workshops.sale(order)
    terms = sale.order
    if (terms.destination != place or c.workshops.get(sale.shop).place != place
            or c.people.owner(terms.receiver) != terms.buyer):
        raise ValueError("use a local order collected by its buyer")
    return sale


def _window(c, body, place, minutes, earliest, *uses):
    owner = c.people.owner(body)
    world = c.atlas.place(place).world
    start = c.reading(world) - minutes
    try:
        capable = c.endurance.usable_since(body, *dict.fromkeys(uses))
    except ValueError as exc:
        return str(exc)
    since = max(capable, c.atlas.arrived(body), c.background._last_present.get(owner, 0))
    if start < max(earliest, c.history.reading_at(world, since)):
        return "The full shift must follow arrival and availability of the line."
    if _occupied(c, owner, place, minutes):
        return "Another duty interrupts the shift."
    return ""


def _book(c, key, body, place, minutes, task):
    world = c.atlas.place(place).world
    c.calendar.add(f"background/production/{key}", Routine(
        world, task, c.reading(world) - minutes, minutes, place=place,
        participants=(c.people.owner(body),)))


@dataclass(frozen=True, slots=True)
class StartBatch:
    """Commit an actual lot one unit per blank, optionally against unfilled demand."""

    shop: str
    stock: str
    crop: str
    quantity: int
    _: KW_ONLY
    order: str = ""

    def __post_init__(self):
        _fields(self, required=("shop", "stock", "crop"))
        _count(self.quantity)
        if self.order != "":
            _fields(self, required=("order",))

    def validate(self, c, body, place):
        _maker(c, self.shop, body, place)
        c.harvest.crop(self.crop)
        if self.order and c.workshops.sale(self.order).shop != self.shop:
            raise ValueError("use this line's own order")

    def claims(self, c, body, place):
        keys = (f"shop/{self.shop}", f"lot/{self.stock}")
        return (*keys, f"order/{self.order}") if self.order else keys

    def blocked(self, c, body, place, protected):
        line = _maker(c, self.shop, body, place)
        if line.purse in protected:
            return "The proprietor decides whether to commit this lot."
        if self.quantity > line.storage:
            return "This run exceeds the entire shelf capacity."
        if self.order and (c.workshops.overdue(self.order)
                           or c.workshops.sale(self.order).unshipped < self.quantity):
            return "The order no longer calls for this many units."
        try:
            c.workshops._idle(self.shop)
            c.endurance.require(body, "production")
            lot = c.harvest.lot(self.stock)
        except KeyError:
            return "The expected supplies have not arrived."
        except ValueError as exc:
            return str(exc)
        if (lot.place, lot.holder, lot.crop) != (place, body, self.crop):
            return "Check the origin, location and holder of these materials."
        if c.harvest.available(self.stock) < self.quantity:
            return "Too few fresh accessible units to start."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        if label(key) in c.workshops._runs:
            raise ValueError("another batch uses this key")
        c.workshops.supply(self.shop, self.quantity, source=reason, lot=self.stock)
        c.workshops.start(key, self.shop, self.quantity, reason=reason)
        return f"Started {key} at {self.shop} with {self.quantity} from {self.stock}."


@dataclass(frozen=True, slots=True)
class FinishBatch:
    """Every failed piece still takes time through the stage that ruined it."""

    shop: str
    batch: str
    finding: str
    minutes: int
    _: KW_ONLY
    losses: tuple[tuple[str, int], ...] = ()
    effect: str = ""
    life: int | None = None

    def __post_init__(self):
        _fields(self, required=("shop", "batch", "finding"))
        _count(self.minutes)
        object.__setattr__(self, "losses", _pairs(self.losses))
        if self.life is not None:
            _count(self.life)
        if self.effect != "" or self.life is not None:
            _fields(self, required=("effect",))

    def validate(self, c, body, place):
        _maker(c, self.shop, body, place)

    def claims(self, c, body, place):
        return (f"shop/{self.shop}", f"batch/{self.batch}")

    def prompt(self, c, owner):
        try:
            run = c.workshops.batch(self.batch)
        except KeyError:
            return ""
        if run.shop != self.shop or run.finished is not None or run.line.purse != owner:
            return ""
        return f"{run.blanks} blanks await work on {self.batch}."

    def succeeds(self, c):
        return c.workshops.batch(self.batch).blanks > sum(n for _, n in self.losses)

    def blocked(self, c, body, place, protected):
        line = _maker(c, self.shop, body, place)
        if line.purse in protected:
            return "The proprietor controls the work."
        try:
            run = c.workshops.batch(self.batch)
        except KeyError:
            return "The run has yet to start."
        if run.shop != self.shop or run.finished is not None:
            return "This line has no such pending run."
        try:
            minimum = line.duration(run.blanks, losses=self.losses)
        except ValueError as exc:
            return str(exc)
        if minimum > self.minutes:
            return "The limiting stage needs a longer shift."
        made = run.blanks - sum(n for _, n in self.losses)
        if not made and self.effect:
            return "No surviving piece can carry the property."
        if made + c.workshops.stock(self.shop) > line.storage:
            return "Clear the shelves before finishing new stock."
        return _window(c, body, place, self.minutes, run.started, "production",
                       *(k for k, _ in line.stages))

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        _book(c, key, body, place, self.minutes, f"Work on {self.batch}")
        run = c.workshops.finish(self.batch, finding=self.finding, losses=self.losses,
                                 effect=self.effect, life=self.life)
        return f"{run.remaining} of {run.blanks} survived at {self.shop}. {self.finding}"


@dataclass(frozen=True, slots=True)
class Deliver:
    """Place goods on the contracted local shelf. The buyer can still refuse them."""

    order: str
    batch: str
    quantity: int

    def __post_init__(self):
        _fields(self, required=("order", "batch"))
        _count(self.quantity)

    def validate(self, c, body, place):
        sale = _local_order(c, self.order, place)
        if _maker(c, sale.shop, body, place).purse == sale.order.buyer:
            raise ValueError("an order needs a distinct customer")

    def claims(self, c, body, place):
        return (f"shop/{c.workshops.sale(self.order).shop}", f"order/{self.order}",
                f"batch/{self.batch}")

    def reserved(self, c, protected):
        return c.workshops.sale(self.order).order.buyer in protected

    def blocked(self, c, body, place, protected):
        account = c.workshops.sale(self.order)
        if self.reserved(c, protected) or c.people.owner(body) in protected:
            return "The handover requires a personal decision."
        try:
            self.validate(c, body, place)
            run = c.workshops.batch(self.batch)
        except (KeyError, ValueError):
            return "The run or the intended recipient is unavailable."
        if run.shop != account.shop or self.quantity > min(account.unshipped, run.remaining):
            return "Check the contracted line, demand and finished stock."
        if c.workshops.overdue(self.order):
            return "Negotiate permission for late delivery."
        if account.order.effect and c.workshops.property_of(self.batch) != account.order.effect:
            return "The buyer requires a property missing from these goods."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.workshops.send(key, self.order, self.batch, self.quantity, reason=reason)
        return f"Set aside {self.quantity} units for inspection on {self.order}."


@dataclass(frozen=True, slots=True)
class InspectDelivery:
    """A cash buyer accepts a particular count, paying once for just those goods."""

    order: str
    delivery: str
    accepted: int
    judgement: str
    ceiling: int
    _: KW_ONLY
    keep: int = 0

    def __post_init__(self):
        _fields(self, required=("order", "delivery", "judgement"))
        for n in (self.accepted, self.ceiling, self.keep):
            _count(n, zero=True)

    def validate(self, c, body, place):
        sale = _local_order(c, self.order, place)
        if (body != sale.order.receiver
                or c.workshops.get(sale.shop).purse == sale.order.buyer):
            raise ValueError("only the contracted buyer may inspect this order")

    def claims(self, c, body, place):
        sale = c.workshops.sale(self.order)
        return (f"order/{self.order}", f"delivery/{self.delivery}",
                f"account/{sale.order.buyer}", f"account/{c.workshops.get(sale.shop).purse}")

    def reserved(self, c, protected):
        return c.workshops.get(c.workshops.sale(self.order).shop).purse in protected

    def prompt(self, c, owner):
        try:
            cargo = c.workshops.freight(self.delivery)
        except KeyError:
            return ""
        if (cargo.order != self.order or cargo.accepted is not None
                or cargo.quantity == cargo.loss or c.workshops.sale(self.order).order.buyer != owner):
            return ""
        return f"{cargo.quantity - cargo.loss} units await inspection on {self.order}."

    def blocked(self, c, body, place, protected):
        self.validate(c, body, place)
        terms = c.workshops.sale(self.order).order
        if self.reserved(c, protected) or terms.buyer in protected:
            return "The parties retain this choice."
        if not self.prompt(c, terms.buyer):
            return "No matching uninspected goods have arrived."
        cargo = c.workshops.freight(self.delivery)
        if self.accepted > cargo.quantity - cargo.loss:
            return "Check the delivery and the uninspected units."
        if self.accepted and terms.effect and (cargo.effect != terms.effect or
                cargo.expires is not None and c.workshops._local(place) >= cargo.expires):
            return "The contracted property has faded."
        total = self.accepted * terms.price
        if total > self.ceiling:
            return "The bill exceeds this buyer's ceiling."
        return _purse(c, terms.buyer, protected, total, self.keep) if total else ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        total = self.accepted * c.workshops.sale(self.order).order.price
        c.workshops.inspect(self.delivery, self.accepted, judgement=self.judgement)
        if total:
            c.workshops.collect(self.order, total, reason=reason)
        return f"Accepted {self.accepted} units and paid {total} copper. {self.judgement}"


@dataclass(frozen=True, slots=True)
class Invest:
    """An investor authorises a single subscription on the agreed terms."""

    shop: str
    agreement: str
    amount: int
    consideration: str
    risk: str
    settlement: str
    withdrawal: str
    _: KW_ONLY
    keep: int = 0

    def __post_init__(self):
        _fields(self, required=("shop", "agreement", "consideration", "risk",
                                "settlement", "withdrawal"))
        _count(self.amount)
        _count(self.keep, zero=True)

    @property
    def terms(self):
        return (f"Invest {self.amount} copper in {self.shop!r}. Receive {self.consideration!r}. "
                f"Risk {self.risk!r}. Settlement {self.settlement!r}. Withdrawal {self.withdrawal!r}.")

    def validate(self, c, body, place):
        line = c.workshops.get(self.shop)
        c.people.person(line.purse)
        if line.place != place or line.purse == c.people.owner(body):
            raise ValueError("invest in another proprietor's local workshop")

    def reserved(self, c, protected):
        return c.workshops.get(self.shop).purse in protected

    def claims(self, c, body, place):
        return (f"account/{c.people.owner(body)}", f"account/{c.workshops.get(self.shop).purse}",
                f"agreement/{self.agreement}")

    def prompt(self, c, owner):
        if self.agreement in c.workshops._subscriptions:
            return ""
        try:
            proposal = c.social.proposal(self.agreement)
        except KeyError:
            return ""
        parties = {owner, c.workshops.get(self.shop).purse}
        if (proposal.terms != self.terms or proposal.consequences is not None
                or set(proposal.participants) != parties or not c.social.agreed(self.agreement)):
            return ""
        return self.terms

    def blocked(self, c, body, place, protected):
        self.validate(c, body, place)
        investor, proprietor = c.people.owner(body), c.workshops.get(self.shop).purse
        if protected.intersection((investor, proprietor)):
            return "The participants retain control of this decision."
        try:
            c.people._active(proprietor)
        except (KeyError, ValueError):
            return "Need a current proprietor."
        if self.agreement in c.workshops._subscriptions:
            return "This investment has already been made."
        if not self.prompt(c, investor):
            return "Both parties must agree to these exact investment terms."
        return _purse(c, investor, protected, self.amount, self.keep)

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.workshops.invest(self.shop, Investment(c.people.owner(body), self.amount,
                           self.consideration, self.risk, self.settlement, self.withdrawal))
        c.workshops._subscriptions.add(self.agreement)
        return f"Invested {self.amount} copper in {self.shop} under {self.agreement}."


@dataclass(frozen=True, slots=True)
class Retool:
    """The owner spends a shift preparing the line, buying the fitting at completion."""

    shop: str
    stage: str
    rate: int
    means: str
    minutes: int
    service: str
    seller: str
    ceiling: int
    _: KW_ONLY
    keep: int = 0

    def __post_init__(self):
        _fields(self, required=("shop", "stage", "means", "service", "seller"))
        _count(self.rate)
        _count(self.minutes)
        _count(self.ceiling)
        _count(self.keep, zero=True)

    def validate(self, c, body, place):
        line = _maker(c, self.shop, body, place)
        if self.stage not in dict(line.stages) or c.people.owner(self.seller) == line.purse:
            raise ValueError("choose a stage and a separate supplier")

    def reserved(self, c, protected):
        return c.people._owners.get(self.seller) in protected

    def claims(self, c, body, place):
        vendor = c.people.owner(self.seller)
        return (f"shop/{self.shop}", f"account/{c.people.owner(body)}", f"account/{vendor}",
                f"person/{vendor}", f"quote/{self.service}")

    def blocked(self, c, body, place, protected):
        line = _maker(c, self.shop, body, place)
        provider = c.people._owners.get(self.seller)
        if not provider or provider == line.purse or provider in protected:
            return "The supplier must be available and willing."
        if self.rate <= dict(line.stages).get(self.stage, self.rate):
            return "The improvement must raise one existing stage's rate."
        try:
            c.harvest._present(self.seller, place)
            earliest = c.workshops.idle_since(self.shop)
            quote = c.services.quote(self.service)
        except (KeyError, ValueError):
            return "Need the named supplier and an idle workshop."
        if (not quote.possible or quote.service.provider != provider
                or quote.service.place != place or quote.service.what != self.means
                or self.service in c.markets._stock or quote.service.unit != "copper"
                or not 0 < quote.total <= self.ceiling or quote.total.denominator != 1):
            return "The local service is unavailable or outside the agreed terms."
        world = c.atlas.place(place).world
        now = c.reading(world)
        hours = tuple(k for k in quote.service.hours if c.calendar.active(k, now, place=place))
        if (c.calendar.busy(provider, world, now, now + 1, serving=hours)
                or any(book.busy(provider, world, now, now + 1)
                       for book in (c.rosters, c.districts, c.forces))):
            return "The supplier has a conflicting duty."
        return (_purse(c, line.purse, protected, quote.total, self.keep) or
                _window(c, body, place, self.minutes, earliest, "retool", self.stage))

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        _book(c, key, body, place, self.minutes, f"Improve {self.stage} at {self.shop}")
        total = c.markets.buy(self.service, body, self.seller)
        rates = dict(c.workshops.get(self.shop).stages)
        rates[self.stage] = self.rate
        c.workshops.retool(self.shop, tuple(rates.items()), means=self.means, reason=reason)
        return f"Paid {total} copper to raise {self.stage} capacity to {self.rate}."


ACTIONS = (StartBatch, FinishBatch, Deliver, InspectDelivery, Invest, Retool)
