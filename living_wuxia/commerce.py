"""XII.4–5, 15–16. Local quotes, funded demand and the accounts of individual loads.

The keeper establishes the commodity and its local range. A quote is an offer,
a bid earmarks ordinary copper and only an exchange creates an actual sale.
"""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction
import json

from .geography import _fields, label
from .harvest import _count
from .services import Service


@dataclass(frozen=True, slots=True)
class Market:
    place: str
    product: str
    unit: str
    reference: int
    floor: int
    ceiling: int
    step: int
    interval: int

    def __post_init__(self):
        _fields(self, required=("place", "product", "unit"))
        for amount in (self.reference, self.floor, self.ceiling, self.step, self.interval):
            _count(amount)
        if not self.floor <= self.reference <= self.ceiling:
            raise ValueError("give a credible opening price within the local range")


@dataclass(frozen=True, slots=True)
class Stall:
    market: str
    body: str
    person: str
    minimum: int


@dataclass(frozen=True, slots=True)
class Order:
    key: str
    market: str
    body: str
    person: str
    when: Fraction
    until: Fraction
    wanted: int
    funded: int
    bid: int
    keep: int
    bought: int = 0
    spent: int = 0
    withdrawn: Fraction | None = None

    @property
    def remaining(self):
        return self.funded - self.bought


@dataclass(frozen=True, slots=True)
class Asking:
    when: Fraction
    local: Fraction
    stall: str
    stock: str
    price: int
    cause: str


@dataclass(frozen=True, slots=True)
class Sale:
    when: Fraction
    quote: str
    stock: str
    share: str
    buyer: str
    seller: str
    quantity: int
    total: int


@dataclass(frozen=True, slots=True)
class Board:
    when: Fraction
    local: Fraction
    market: str
    stock: int
    lowest: int | None
    bid: int | None
    at_bid: int
    demand: int
    last: int | None

    def words(self, market):
        """A public reading. No private purse, name, unmet need or hidden cost."""
        ask = "no asking price" if self.lowest is None else f"lowest {self.lowest} copper per {market.unit}"
        bid = "none" if self.bid is None else f"{self.bid} for {self.at_bid}"
        last = "none" if self.last is None else str(self.last)
        return (f"{market.product} at {market.place}, local minute {self.local}. "
                f"{self.stock} on offer, {ask}. "
                f"{self.demand} sought. Best bid {bid}. Last sale per unit {last}.")


@dataclass(frozen=True, slots=True)
class CargoBasis:
    """Cash basis of this lot alone, including pro rata costs of any earlier legs."""

    quantity: int
    acquisition: Fraction | None
    carriage: Fraction


@dataclass(frozen=True, slots=True)
class LotAccount:
    stock: str
    basis: CargoBasis
    sold: int
    receipts: int
    remaining: int
    spoiled: int
    forwarded: int

    @property
    def cost(self):
        if self.basis.acquisition is None:
            return None
        total = self.basis.acquisition + self.basis.carriage
        # The next leg carries its share of both costs, even if the carrier
        # loses everything. Only the unforwarded part belongs to this account.
        if self.forwarded:
            return total * Fraction(self.basis.quantity - self.forwarded, self.basis.quantity)
        return total

    @property
    def net_cash(self):
        return None if self.cost is None else self.receipts - self.cost

    @property
    def break_even(self):
        """Average price needed on each *remaining fresh* unit to cover this load."""
        if self.net_cash is None:
            return None
        if self.net_cash >= 0:
            return Fraction()
        fresh = self.remaining - self.spoiled
        return -self.net_cash / fresh if fresh else None


class Commerce:
    def __init__(self, session):
        self._session = session
        self._markets = {}
        self._stalls = {}
        self._asks = {}
        self._orders = {}
        self._buyers = {}
        self._orders_by_person = {}
        self._counters = {}
        self._forwarded = {}
        self._sales = {}
        self._outgoing = {}
        self._cargo = {}
        self._reports = {}

    def open(self, key, market, *, source):
        key, source = label(key), label(source)
        if key in self._markets or type(market) is not Market:
            raise ValueError("choose a new market and its local terms")
        self._session.atlas.place(market.place)
        if any((m.place, m.product, m.unit) == (market.place, market.product, market.unit)
               for m in self._markets.values()):
            raise ValueError("use the existing local market for this commodity and unit")
        self._markets[key] = market
        self._buyers[key] = {}
        self._counters[key] = []
        self._session._journal.append(["commerce", "open", key, asdict(market), source])

    def get(self, key):
        return self._markets[label(key)]

    def _now(self, key):
        c = self._session
        return c.reading(c.atlas.place(self.get(key).place).world)

    def stall(self, key, market, body, *, minimum=None, price=None, hours=(), closures=(), terms):
        """A standing authorisation. The stall has zero capacity until the owner stocks it."""
        c = self._session
        key, market, body, terms = map(label, (key, market, body, terms))
        rule = self.get(market)
        person = c.people.owner(body)
        if key in c.services._offers or key in self._stalls:
            raise ValueError("use a new service for the stall")
        floor = rule.floor if minimum is None else _count(minimum)
        price = max(rule.reference, floor) if price is None else _count(price)
        if not rule.floor <= floor <= price <= rule.ceiling:
            raise ValueError("set the stall's price within its agreed limits")
        offer = Service(rule.place, rule.product, price, terms=terms, provider=person,
                        hours=hours, closures=closures, capacity=0)
        start = len(c._journal)
        c.services.set(key, offer, reason=terms)
        self._stalls[key] = Stall(market, body, person, floor)
        self._asks[key] = []
        self._counters[market].append(key)
        c._journal[start:] = [["commerce", "stall", key, market, body, floor, price,
                               offer.hours, offer.closures, terms, c._journal[start:]]]

    def seller(self, key):
        return self._stalls[label(key)]

    def prices(self, key):
        return tuple(self._asks[label(key)])

    def _post(self, key, stock, price, cause):
        c = self._session
        stall = self.seller(key)
        offer = c.services.quote(key).service
        capacity = offer.capacity if self._asks[key] else None
        c.services.set(key, replace(offer, price=price, capacity=capacity), reason=cause)
        c.markets.bind_stock(key, stock, cause)
        self._asks[key].append(Asking(c.now, self._now(stall.market), key, stock, price, cause))

    def _matches(self, ask, offer):
        c = self._session
        stall = self.seller(ask.stall)
        rule = self.get(stall.market)
        lot = c.harvest.lot(ask.stock)
        if (not offer.possible or offer.service.provider != stall.person
                or c.people._owners.get(stall.body) != stall.person
                or offer.service.price != ask.price or offer.service.place != rule.place
                or offer.service.what != rule.product or offer.service.unit != "copper"
                or c.markets._stock.get(ask.stall) != ask.stock or lot.holder != stall.body
                or lot.place != rule.place):
            return False
        crop = c.harvest.crop(lot.crop)
        return (crop.name, crop.unit) == (rule.product, rule.unit)

    def _listed(self, ask):
        offer = self._session.services.quote(ask.stall)
        if not self._matches(ask, offer):
            return 0
        units = self._session.harvest.available(ask.stock)
        cap = offer.service.capacity
        return units if cap is None else min(units, int(cap))

    def offers(self, market):
        """Cheapest first. Among equal prices, honour the earliest posted offer."""
        self.get(market)
        rows = []
        for key in self._counters[market]:
            if self._asks[key]:
                ask = self._asks[key][-1]
                if qty := self._listed(ask):
                    rows.append((ask, qty))
        return tuple(sorted(rows, key=lambda r: (r[0].price, r[0].when)))

    def order(self, key):
        return self._orders[label(key)]

    def _live(self, order):
        return (order.withdrawn is None and order.remaining > 0 and
                self._now(order.market) < order.until)

    def pending(self, market, person):
        """One live order per person and market, even with multiple bodies."""
        key = self._buyers[label(market)].get(label(person))
        if key and self._live(self._orders[key]):
            return self._orders[key]
        return None

    def held(self, person):
        """Unspent commitments remain in the purse and lapse on the market's clock."""
        return sum(row.remaining * row.bid for key in self._orders_by_person.get(person, {}).values()
                   if self._live(row := self._orders[key]))

    def _request(self, key, market, body, quantity, bid, keep, duration):
        c = self._session
        who = c.people.owner(body)
        funded = min(quantity, max(0, c.markets.spendable(who) - keep) // bid)
        row = Order(key, market, body, who, c.now, self._now(market) + duration,
                    quantity, funded, bid, keep)
        self._orders[key] = row
        self._buyers[market][who] = key
        self._orders_by_person.setdefault(who, {})[market] = key
        return row

    def _withdraw(self, order):
        self._orders[order.key] = replace(order, withdrawn=self._session.now)

    def bids(self, market):
        """Only currently present buyers can put pressure on a street price."""
        c = self._session
        place = self.get(market).place
        rows = []
        for person, key in self._buyers[market].items():
            order = self.order(key)
            if not self._live(order) or c.people._owners.get(order.body) != person:
                continue
            try:
                c.harvest._present(order.body, place)
            except (KeyError, ValueError):
                continue
            rows.append(order)
        return tuple(rows)

    def board(self, market):
        asks = self.offers(market)
        bids = self.bids(market)
        high = max((b.bid for b in bids), default=None)
        sales = self._sales.get(market, ())
        return Board(self._session.now, self._now(market), market,
                     sum(q for _, q in asks), asks[0][0].price if asks else None,
                     high, sum(b.remaining for b in bids if b.bid == high),
                     sum(b.remaining for b in bids),
                     sales[-1].total // sales[-1].quantity if sales else None)

    def _read(self, market, person):
        view = self.board(market)
        words = view.words(self.get(market))
        self._reports[market, words] = view
        self._session.tell(person, f"market/{market}", self.get(market).place, words)
        return words

    def heard(self, market, person):
        """Match the latest actual receipt, never consult the remote market to refresh it."""
        receipts = self._session.scenes.received(person, f"market/{market}")
        if receipts:
            return self._reports.get((market, receipts[-1][1].statement))
        return None

    def sales(self, market):
        self.get(market)
        return tuple(self._sales.get(market, ()))

    def _purchase(self, quote, stock, share, buyer, seller, quantity, total):
        """Derived from every physical copper sale, including existing Purchase plans."""
        row = Sale(self._session.now, quote, stock, share, buyer, seller, quantity, total)
        self._outgoing.setdefault(stock, []).append(row)
        self._cargo[share] = CargoBasis(quantity, Fraction(total), Fraction())
        if asks := self._asks.get(quote):
            ask = asks[-1]
            if (ask.stock == stock and ask.price * quantity == total
                    and self._matches(ask, self._session.services.quote(quote))):
                self._sales.setdefault(self.seller(quote).market, []).append(row)

    def _land(self, source, key, quantity, loss, fee):
        self._forwarded[source] = self._forwarded.get(source, 0) + quantity
        old = self._cargo.get(source)
        paid, freight = None, Fraction(fee)
        if old:
            share = Fraction(quantity, old.quantity)
            if old.acquisition is not None:
                paid = old.acquisition * share
            freight += old.carriage * share
        self._cargo[key] = CargoBasis(quantity - loss, paid, freight)

    def account(self, stock):
        """Keeper view of one lot. Unpriced original stock has no invented cost basis."""
        stock = label(stock)
        lot = self._session.harvest.lot(stock)
        sales = self._outgoing.get(stock, ())
        basis = self._cargo.get(stock)
        if basis is None:
            first = self._session.harvest.history(stock)[0]
            basis = CargoBasis(first.lot.quantity, None, Fraction())
        return LotAccount(stock, basis, sum(r.quantity for r in sales),
                          sum(r.total for r in sales), lot.quantity,
                          lot.quantity if self._session.harvest.spoiled(stock) else 0,
                          self._forwarded.get(stock, 0))

    def _replay(self, details):
        c = self._session
        match details:
            case ["open", key, dict() as market, source]:
                self.open(key, Market(**market), source=source)
            case ["stall", key, market, body, floor, price, hours, closures, terms, _]:
                self.stall(key, market, body, minimum=floor, price=price, hours=hours,
                           closures=closures, terms=terms)
            case _:
                raise ValueError("unknown commerce instruction")
        if json.loads(json.dumps(c._journal[-1][1:], default=str)) != details:
            raise ValueError("the local trading terms have changed")
