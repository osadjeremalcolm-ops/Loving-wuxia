"""Local purchasing power, delivered costs and observed trade, in ledger copper.

Price advice is deliberately separate from an agreement. No method for looking
up a quote, a budget or an assay creates coin, work, title or a willing buyer.
"""

from dataclasses import dataclass, asdict
from fractions import Fraction

from .creation import POWER
from .geography import label
from .harvest import _count

# Willowwake reference and keeper defaults. Products are units, never currencies.
BASKET = dict(tea=1, meal=3, grain=2, loft=5, room=180, ferry=2, paper=1, ink=8,
              shoes=30, clothes=85, staff=22, spear=240, weapon=900, armour=900, instruction=6,
              lesson=60, chamber=90, stone=300, pill=160, herb=12, feed=2,
              greens=3, manual=300, technique=600, tool=80, beast=600, fuel=2, sundries=50)
WAGES = dict(apprentice=8, porter=40, guard=55, smith=80, pilot=120)
DAY = 1440


def _ceil(value):
    return -(-value.numerator // value.denominator)


def _percent(n, low=10, high=1000):
    if not low <= _count(n, zero=True) <= high:
        raise ValueError("rate outside local limits")
    return n


@dataclass(frozen=True)
class Exchange:
    place: str
    price_level: int
    wage_level: int
    silver: int
    cord: int
    fee: int
    reason: str


@dataclass(frozen=True)
class Terms:
    reference: int
    normal: int
    freight: int
    loss: int
    demand: int
    board: str | None
    reason: str


@dataclass(frozen=True)
class Quote:
    unit: int
    bid: int
    local: int
    replacement: int
    delivered: int
    supply: int
    orders: int
    recent: int
    pressure: int
    reason: str


@dataclass(frozen=True)
class Budget:
    income: int
    grain: int
    other_food_and_fuel: int
    lodging: int
    sundries: int
    debt: int

    @property
    def costs(self):
        return self.grain + self.other_food_and_fuel + self.lodging + self.sundries + self.debt

    @property
    def margin(self):
        return self.income - self.costs


@dataclass(frozen=True)
class Statement:
    opening: int
    external: int
    received: int
    paid: int
    closing: int
    available: int

    @property
    def restricted(self):
        return self.closing - self.available


@dataclass(frozen=True)
class Sale:
    when: Fraction
    market: str
    product: str
    quantity: int
    total: int
    buyer: str
    seller: str
    reason: str
    entry: int


class Economy:
    def __init__(self, session):
        self._session = session
        self._exchanges = {}
        self._terms = {}
        self._offers = {}
        self._sales = {}

    def _log(self, *event):
        self._session._journal.append(["economy", *event])

    def keys(self):
        return tuple(self._exchanges)

    def get(self, key):
        return self._exchanges[label(key)]

    def _now(self, key):
        c = self._session
        return c.reading(c.atlas.place(self.get(key).place).world)

    def open(self, key, place, *, reason, price_level=100, wage_level=100,
             silver=1000, cord=100, fee=10):
        key, place, reason = map(label, (key, place, reason))
        self._session.atlas.place(place)
        if key in self._exchanges or _count(fee, zero=True) >= _count(silver):
            raise ValueError("use a fresh exchange and a viable assay fee")
        row = Exchange(place, _percent(price_level), _percent(wage_level),
                       silver, _count(cord), fee, reason)
        self._exchanges[key] = row
        self._log("open", key, asdict(row))
        return row

    def statement(self, account, *, since=0):
        """Cash movements from an inclusive common-clock instant. Never infer profit."""
        c = self._session
        if type(since) not in (int, Fraction) or since < 0 or since > c.now:
            raise ValueError("use a past or present chronicle reading")
        received = paid = external = 0
        for entry in reversed(c.markets.entries(account)):
            if entry.when < since:
                break
            if entry.payer == account:
                paid += entry.amount
            elif entry.payer is None:
                external += entry.amount
            else:
                received += entry.amount
        closing = c.markets.balance(account)
        return Statement(closing + paid - received - external, external, received, paid,
                         closing, c.markets.spendable(account))

    def reprice(self, key, *, reason, price_level=None, wage_level=None):
        """Change future quotes after a lasting shift in local conditions."""
        prior = self.get(key)
        if price_level is None and wage_level is None:
            raise ValueError("state what changed")
        price = prior.price_level if price_level is None else _percent(price_level)
        wage = prior.wage_level if wage_level is None else _percent(wage_level)
        self._exchanges[key] = Exchange(prior.place, price, wage, prior.silver,
                                        prior.cord, prior.fee, label(reason))
        self._log("reprice", key, reason, price, wage)

    def change(self, key, bars=1):
        """Cords and loose copper after brokerage, for a stamp accepted here."""
        e = self.get(key)
        return divmod(_count(bars) * (e.silver - e.fee), e.cord)

    def wage(self, key, trade="porter", *, minutes=480):
        return _ceil(Fraction(WAGES[label(trade)] * self.get(key).wage_level
                              * _count(minutes), 48000))

    def terms(self, key, product):
        e = self.get(key)
        if (key, label(product)) in self._terms:
            return self._terms[key, product]
        return Terms(BASKET[product], 0, 0, 0, 100, None, e.reason)

    def revise(self, key, product, *, reason, **changes):
        """Record lasting local evidence. Zero normal stock disables depth pricing."""
        product, reason = label(product), label(reason)
        e = self.get(key)
        if product in BASKET or (key, product) in self._terms:
            data = asdict(self.terms(key, product))
        else:
            data = asdict(Terms(0, 0, 0, 0, 100, None, reason))
        data.update(changes, reason=reason)
        t = Terms(**data)
        _count(t.reference)
        _count(t.normal, zero=True)
        _count(t.freight, zero=True)
        _percent(t.loss, 0, 95)
        _percent(t.demand, 1, 500)
        if t.board is not None:
            rule = self._session.commerce.get(label(t.board))
            if rule.place != e.place or any(other != (key, product) and v.board == t.board
                                            for other, v in self._terms.items()):
                raise ValueError("link one local order book to one product")
        self._terms[key, product] = t
        self._log("revise", key, product, data)
        return t

    def _source(self, lot):
        """An intact estate lot belongs to its estate. A buyer owns a paid share."""
        c = self._session
        root = c.harvest.lot(lot).crop
        for site in c.estates.keys():
            for row in reversed(c.husbandry.yields(site)):
                if root == row.lot:
                    return site, row.quality
        return None, None

    def recipient(self, lot, seller):
        c = self._session
        person = c.people.owner(seller)
        site, _ = self._source(lot)
        if site is not None and c.harvest.lot(lot).crop == lot:
            if not c.estates.can_spend(site, person):
                raise ValueError("the steward lacks authority to sell estate stock")
            return c.estates.get(site).owner
        return person

    def offer(self, key, product, lot, *, seller, reason, quality=None, grade=1):
        """A holder authorises a particular lot for sale at the moving ask."""
        c = self._session
        lot, seller, reason = map(label, (lot, seller, reason))
        self.terms(key, product)
        row = c.harvest._check(lot, 1)
        if (row.holder != seller or row.place != self.get(key).place or lot in self._offers
                or lot in c.markets._stock.values()):
            raise ValueError("offer an uncommitted local lot in the seller's custody")
        payee = self.recipient(lot, seller)
        _, assessed = self._source(lot)
        if quality is None:
            quality = assessed or 3
        if assessed and quality != assessed:
            raise ValueError("use the measured harvest quality")
        self._offers[lot] = (key, product, seller, _percent(quality, 1, 5),
                             _percent(grade, 1, len(POWER)), payee, c.people.owner(seller))
        self._log("offer", key, product, lot, seller, reason, quality, grade)

    def withdraw(self, lot, *, seller, reason):
        reason = label(reason)
        if self._offers[label(lot)][2] != label(seller):
            raise ValueError("expected current seller")
        del self._offers[lot]
        self._log("withdraw", lot, seller, reason)

    def stock(self, key, product):
        self.terms(key, product)
        h = self._session.harvest
        stock = {}
        for lot, (m, p, seller, _, _, payee, person) in self._offers.items():
            if (m, p) != (key, product) or h.lot(lot).holder != seller:
                continue
            if h.lot(lot).place != self.get(key).place or not (units := h.available(lot)):
                continue
            try:
                if (person == self._session.people.owner(seller)
                        and payee == self.recipient(lot, seller)):
                    stock[lot] = units
            except (KeyError, ValueError):
                continue
        return stock

    def history(self, key, product):
        self.terms(key, product)
        return tuple(self._sales.get((key, product), ()))

    def quote(self, key, product, *, quality=3, grade=1, replacement=0, freight=0, division=1):
        e, t = self.get(key), self.terms(key, product)
        _percent(grade, 1, len(POWER))
        _percent(quality, 1, 5)
        stock, orders = sum(self.stock(key, product).values()), 0
        if t.board is not None:
            book = self._session.commerce.board(t.board)
            stock += book.stock
            orders = book.demand
        now = self._now(key)
        recent = 0
        for sale in reversed(self._sales.get((key, product), ())):
            age = (now - sale.when) // DAY
            if age >= 7:
                break
            recent += sale.quantity * (7 - age)
        recent //= 7
        # Recent clearances are a weaker signal than unfilled, funded demand.
        # A thin market cannot multiply prices without bound.
        pressure = 100
        if t.normal:
            pressure += 50 * (t.normal + orders + recent // 2 - stock) // t.normal
            pressure = max(60, min(200, pressure))
        quality_factor = (50, 75, 100, 135, 180)[quality - 1]
        _percent(division, 1, 4)
        from .grades import grade as division_grade
        local = (Fraction(t.reference * e.price_level * quality_factor, 10000)
                 * division_grade(4 * (grade - 1) + division).market_factor)
        base = max(local, _count(replacement, zero=True))
        delivered = (base + t.freight + _count(freight, zero=True)) * Fraction(100, 100 - t.loss)
        unit = max(1, int(delivered * pressure * t.demand / 10000 + Fraction(1, 2)))
        return Quote(unit, unit * 4 // 5, _ceil(local), replacement, _ceil(delivered),
                     stock, orders, recent, pressure, t.reason)

    def ask(self, key, product, **terms):
        return self.quote(key, product, **terms).unit

    def budget(self, key, *, people=3, days=30, workdays=20, trade="porter",
               debt=60, housed=False, fed=False):
        """Planning only. Work is never inferred from elapsed time."""
        if _count(workdays, zero=True) > _count(days) or type(housed) != bool or type(fed) != bool:
            raise ValueError("check worked days and board terms")
        portions = days * _count(people) * int(not fed)
        return Budget(workdays * self.wage(key, trade), portions * self.ask(key, "grain"),
                      portions * self.ask(key, "fuel"),
                      0 if housed else _ceil(Fraction(days * self.ask(key, "room"), 30)),
                      _ceil(Fraction(days * self.ask(key, "sundries"), 30)), _count(debt, zero=True))

    def record(self, key, product, quantity, total, *, buyer, seller, reason):
        """Tie a clearance to the latest actual transfer, at most once."""
        self.terms(key, product)
        buyer, seller, reason = map(label, (buyer, seller, reason))
        c = self._session
        index = len(c.markets._entries) - 1
        if index < 0 or index == getattr(self, "_last", None):
            raise ValueError("expected a new settled payment")
        flow = c.markets._entries[index]
        if (flow.payer, flow.recipient, flow.amount, flow.when, flow.reason) != (
                buyer, seller, _count(total), c.now, reason):
            raise ValueError("receipt disagrees with the payment")
        row = Sale(self._now(key), key, product, _count(quantity), total, buyer, seller, reason, index)
        self._sales.setdefault((key, product), []).append(row)
        self._last = index
        self._log("record", key, product, quantity, total, buyer, seller, reason)
        return row

    def cost(self, lot, quantity=1):
        key, product, seller, quality, grade, *_ = self._offers[label(lot)]
        if self.stock(key, product).get(lot, 0) < _count(quantity):
            raise ValueError("insufficient fresh stock in the seller's hands")
        basis = self._session.commerce.account(lot).basis
        # A freight loss leaves the cost of the whole shipment on the surviving units.
        paid = (basis.acquisition or 0) + basis.carriage
        floor = _ceil(Fraction(paid, basis.quantity)) if paid else 0
        return quantity * self.ask(key, product, quality=quality, grade=grade, replacement=floor)

    def purchase(self, lot, share, buyer, quantity, *, limit, reason, estate=None):
        c = self._session
        price = self.cost(lot, quantity)
        key, product, seller, *_ = self._offers[lot]
        payer, payee = c.people.owner(buyer), self.recipient(lot, seller)
        if estate is not None:
            site = c.estates.get(estate)
            if site.place != self.get(key).place or not c.estates.can_spend(estate, payer):
                raise ValueError("the local estate must authorise this purchase")
            payer = site.owner
        if c.people.owner(buyer) == c.people.owner(seller) or payer == c.people.owner(seller):
            raise ValueError("the seller cannot buy from their own counter")
        if price > _count(limit):
            raise ValueError("ask exceeds the buyer's limit")
        c.markets._check(payer, payee, price)
        start = len(c._journal)
        c.harvest.allocate(lot, share, quantity, holder=buyer, reason=reason)
        c.markets.pay(payer, payee, price, reason)
        c.commerce._purchase("exchange/" + key, lot, share, payer, payee, quantity, price)
        row = self.record(key, product, quantity, price, buyer=payer, seller=payee, reason=reason)
        c._journal[start:] = [["economy", "purchase", lot, share, buyer, quantity, limit, reason, estate, price]]
        return row

    def assay(self, key, ware, *, character, sound, quality=3):
        """Tested lamp standard. The keeper adjudicates fit, stability and damage."""
        item = self._session.markets.ware(ware)
        if item.place != self.get(key).place or item.stone is None or type(sound) != bool:
            raise ValueError("inspect a local stone")
        s = item.stone
        if not sound or s.character != label(character):
            return 0
        full = self.quote(key, "stone", quality=quality).bid
        shell = full // 12
        value = shell + (full - shell) * s.charge // s.capacity
        return value if s.charge in (0, s.capacity) else max(shell, value * 9 // 50 * 5)

    def _replay(self, event):
        match event:
            case ["open", k, dict() as data]:
                self.open(k, **data)
            case ["reprice", k, why, price, wage]:
                self.reprice(k, reason=why, price_level=price, wage_level=wage)
            case ["revise", k, product, dict() as data]:
                self.revise(k, product, **data)
            case ["offer", k, p, lot, seller, why, q, g]:
                self.offer(k, p, lot, seller=seller, reason=why, quality=q, grade=g)
            case ["purchase", lot, share, buyer, n, limit, why, estate, total]:
                sale = self.purchase(lot, share, buyer, n, limit=limit, reason=why, estate=estate)
                if sale.total != _count(total):
                    raise ValueError("changed sale proceeds")
            case ["withdraw", lot, seller, why]:
                self.withdraw(lot, seller=seller, reason=why)
            case ["record", k, p, n, total, buyer, seller, why]:
                self.record(k, p, n, total, buyer=buyer, seller=seller, reason=why)
            case _:
                raise ValueError("unknown economy event")
