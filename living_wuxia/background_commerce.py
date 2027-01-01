"""XII.4, 16. Public demand, voluntary shop prices and private purchasing decisions."""

from dataclasses import KW_ONLY, dataclass, replace
from math import ceil

from .background_news import _check
from .background_trade import Purchase
from .geography import _fields, label
from .harvest import _count
from .training import _distinct


class _Local:
    __slots__ = ()

    def validate(self, c, body, place):
        if c.commerce.get(self.market).place != place:
            raise ValueError("use the market at this place")

    def claims(self, c, body, place):
        return f"market/{self.market}", f"account/{c.people.owner(body)}"


@dataclass(frozen=True, slots=True)
class ReadBoard(_Local):
    """Acquire a dated local quotation. Relay can carry these same words elsewhere."""

    market: str
    sense: str = "sight"

    def __post_init__(self):
        _fields(self, required=("market", "sense"))

    def blocked(self, c, body, place, protected):
        person = c.people.owner(body)
        if (person in protected or not c.people.mind(person).can_sense(body)
                or self.sense not in c.people.body(body).senses):
            return "This observer cannot take a reading."
        if c.commerce.heard(self.market, person) == c.commerce.board(self.market):
            return "Already took this reading."
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        return c.commerce._read(self.market, c.people.owner(body))


@dataclass(frozen=True, slots=True)
class SeekGoods(_Local):
    """Post an order, capping the bid against an optional known resale prospect."""

    market: str
    quantity: int
    ceiling: int
    duration: int
    _: KW_ONLY
    keep: int = 0
    minimum: int = 1
    outlet: str = ""
    expenses: int = 0
    profit: int = 0
    within: int | None = None

    def __post_init__(self):
        _fields(self, required=("market",))
        for n in (self.quantity, self.ceiling, self.duration, self.minimum):
            _count(n)
        for n in (self.keep, self.expenses, self.profit):
            _count(n, zero=True)
        if self.minimum > self.quantity:
            raise ValueError("order at least the minimum quantity")
        if self.within is not None:
            _count(self.within, zero=True)
        if self.outlet != "":
            _fields(self, required=("outlet",))
        elif self.expenses or self.profit or self.within is not None:
            raise ValueError("name the market where this load might be resold")

    def validate(self, c, body, place):
        super(SeekGoods, self).validate(c, body, place)
        if self.outlet:
            here, there = c.commerce.get(self.market), c.commerce.get(self.outlet)
            if (here.place == there.place or
                    (here.product, here.unit) != (there.product, there.unit)):
                raise ValueError("compare the same goods and units at different places")

    def _bid(self, c, owner):
        if not self.outlet:
            return self.ceiling
        view = c.commerce.heard(self.outlet, owner)
        if (not view or view.bid is None or view.at_bid < self.quantity
                or self.within is not None and c.now - view.when > self.within):
            return 0
        # A fixed journey cost is assessed against the proposed full cargo.
        margin = (self.expenses + self.profit + self.quantity - 1) // self.quantity
        return min(self.ceiling, max(0, view.bid - margin))

    def prompt(self, c, owner):
        if not self.outlet:
            return f"{owner} wants {self.quantity} at {self.market}."
        if view := c.commerce.heard(self.outlet, owner):
            return view.words(c.commerce.get(self.outlet))
        return ""

    def blocked(self, c, body, place, protected):
        who = c.people.owner(body)
        if who in protected or who in c.districts._funds:
            return "This order needs the owner's decision and unrestricted funds."
        if c.commerce.pending(self.market, who):
            return "There is already a funded order for this person."
        bid = self._bid(c, who)
        if not bid:
            return "No suitable current report supports this trading margin."
        minimum = self.quantity if self.outlet else self.minimum
        if c.markets.spendable(who) < minimum * bid + self.keep:
            return "Cannot back the minimum order and leave the agreed balance."
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        if key in c.commerce._orders:
            raise ValueError("the order identifier is taken")
        row = c.commerce._request(key, self.market, body, self.quantity,
                                  self._bid(c, c.people.owner(body)), self.keep, self.duration)
        return (f"{row.person} wanted {row.wanted}, backed {row.funded} at {row.bid} copper "
                f"each until local minute {row.until}.")


@dataclass(frozen=True, slots=True)
class WithdrawOrder(_Local):
    market: str

    def __post_init__(self):
        _fields(self, required=("market",))

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        if owner in protected or not c.commerce.pending(self.market, owner):
            return "Only the buyer can withdraw a live order."
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        row = c.commerce.pending(self.market, c.people.owner(body))
        c.commerce._withdraw(row)
        return f"Released {row.remaining * row.bid} copper on {row.key}."


class _Counter:
    __slots__ = ()

    def validate(self, c, body, place):
        stall = c.commerce.seller(self.stall)
        if ((body, c.people.owner(body)) != (stall.body, stall.person)
                or place != c.commerce.get(stall.market).place):
            raise ValueError("only the designated proprietor may run this stall")

    def _issue(self, c, body, place, protected):
        stall = c.commerce.seller(self.stall)
        quote = c.services.quote(self.stall)
        offer = quote.service
        if (stall.person in protected or c.people.owner(body) != stall.person
                or offer.provider != stall.person or offer.place != place
                or offer.what != c.commerce.get(stall.market).product or offer.unit != "copper"):
            return "The seller or posted terms have changed."
        if not quote.attending or not quote.scheduled or quote.blocked_by:
            return "The stall cannot open now."
        return ""


@dataclass(frozen=True, slots=True)
class StockStall(_Counter):
    """Expose a fresh local lot, including a delivery expected later."""

    stall: str
    stock: str
    _: KW_ONLY
    cover: bool = False

    def __post_init__(self):
        _fields(self, required=("stall", "stock"))
        if type(self.cover) is not bool:
            raise TypeError("choose whether the opening quote must recover costs")

    def _price(self, c):
        price = c.services.quote(self.stall).service.price
        if self.cover:
            basis = c.commerce.account(self.stock).break_even
            if basis is None:
                return None
            price = max(price, ceil(basis))
        return price

    def claims(self, c, body, place):
        return f"market/{c.commerce.seller(self.stall).market}", f"lot/{self.stock}"

    def prompt(self, c, owner):
        try:
            lot = c.harvest.lot(self.stock)
            if c.people.owner(lot.holder) == owner and lot.quantity:
                return f"{owner} holds {self.stock}."
        except KeyError:
            pass
        return ""

    def blocked(self, c, body, place, protected):
        if issue := self._issue(c, body, place, protected):
            return issue
        stall = c.commerce.seller(self.stall)
        market = c.commerce.get(stall.market)
        if self.stock in c.markets._stock.values():
            return "This lot already backs a quote."
        try:
            lot = c.harvest.lot(self.stock)
        except KeyError:
            return "The expected lot has not arrived."
        crop = c.harvest.crop(lot.crop)
        if ((lot.holder, lot.place) != (body, place) or not c.harvest.available(self.stock)
                or (crop.name, crop.unit) != (market.product, market.unit)):
            return "Provide fresh, accessible goods from this stall's commodity and unit."
        price = self._price(c)
        if price is None or price.denominator != 1 or not stall.minimum <= price <= market.ceiling:
            return "Use the agreed whole-copper range."
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        price = int(self._price(c))
        c.commerce._post(self.stall, self.stock, price, reason)
        return f"Offered {self.stock} at {self.stall} for {price} copper a unit."


@dataclass(frozen=True, slots=True)
class Reprice(_Counter):
    """Review the seller's own price at a market interval, within their stated limits."""

    stall: str
    policy: str = "balance"

    def __post_init__(self):
        _fields(self, required=("stall", "policy"))
        if self.policy not in ("balance", "match", "clear", "cover"):
            raise ValueError("choose a pricing policy")

    def claims(self, c, body, place):
        stall = c.commerce.seller(self.stall)
        return f"market/{stall.market}", f"lot/{c.markets._stock.get(self.stall, self.stall)}"

    def _decision(self, c):
        desk = c.commerce
        stall = desk.seller(self.stall)
        market = desk.get(stall.market)
        previous = desk.prices(self.stall)
        if not previous:
            return None
        ask = previous[-1]
        if desk._now(stall.market) - ask.local < market.interval or not desk._listed(ask):
            return None
        offers = desk.offers(stall.market)
        bids = [b for b in desk.bids(stall.market) if b.person != stall.person]
        supply = sum(n for _, n in offers)
        effective = sum(b.remaining for b in bids if b.bid >= ask.price)
        top = max((b.bid for b in bids), default=0)
        low, high = max(stall.minimum, ask.price - market.step), min(market.ceiling, ask.price + market.step)
        if self.policy == "cover":
            cover = desk.account(ask.stock).break_even
            if cover is None or cover > market.ceiling:
                return None
            low = max(low, min(high, ceil(cover)))
        if self.policy == "clear":
            target = low
        elif self.policy == "match":
            rivals = [a.price for a, _ in offers if desk.seller(a.stall).person != stall.person]
            if not rivals:
                return None
            target = min(ask.price, min(rivals))
        elif effective > supply:
            # Move only as far as competing bids still cover the supply.
            target = ask.price
            wanted = 0
            for b in sorted(bids, key=lambda row: -row.bid):
                wanted += b.remaining
                if wanted > supply:
                    target = b.bid
                    break
        elif effective < supply:
            target = top if top < ask.price else low
        else:
            target = ask.price
        return ask, max(low, min(high, target)), supply, effective

    def blocked(self, c, body, place, protected):
        if issue := self._issue(c, body, place, protected):
            return issue
        if self._decision(c) is None:
            return "No eligible stock, review date or basis for this policy."
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        ask, price, supply, wanted = self._decision(c)
        basis = (f"{self.policy} — {supply} units offered, {wanted} sought at {ask.price}. "
                 f"{reason}")
        c.commerce._post(self.stall, ask.stock, price, basis)
        return f"{basis} Posted {price} at {self.stall}."


@dataclass(frozen=True, slots=True)
class Shop(_Local):
    """Fill a person's own outstanding order at the cheapest eligible local stall."""

    market: str
    _: KW_ONLY
    minimum: int = 1
    maximum: int | None = None
    prefer: tuple[str, ...] = ()

    def __post_init__(self):
        _fields(self, required=("market",))
        _count(self.minimum)
        if self.maximum is not None and _count(self.maximum) < self.minimum:
            raise ValueError("the maximum must cover the minimum")
        object.__setattr__(self, "prefer", _distinct(self.prefer))

    def validate(self, c, body, place):
        super(Shop, self).validate(c, body, place)
        for name in self.prefer:
            if c.commerce.seller(name).market != self.market:
                raise ValueError("compare only local stalls")

    def prompt(self, c, owner):
        order = c.commerce.pending(self.market, owner)
        return f"{owner} still wants {order.remaining} funded units." if order else ""

    def claims(self, c, body, place):
        claims = list(super(Shop, self).claims(c, body, place))
        for ask, _ in c.commerce.offers(self.market):
            seller = c.commerce.seller(ask.stall).person
            claims.extend((f"person/{seller}", f"account/{seller}", f"lot/{ask.stock}"))
        return tuple(claims)

    def _choice(self, c, body, place, protected):
        buyer = c.people.owner(body)
        order = c.commerce.pending(self.market, buyer)
        if not order or order.body != body or buyer in protected:
            return None
        offers = c.commerce.offers(self.market)
        priority = {name: index for index, name in enumerate(self.prefer)}
        for ask, available in sorted(offers, key=lambda r: (
                r[0].price, priority.get(r[0].stall, len(priority)), r[0].when)):
            seller = c.commerce.seller(ask.stall)
            if seller.person == buyer or ask.price > order.bid:
                continue
            qty = min(available, order.remaining, self.maximum or order.remaining)
            if qty < self.minimum:
                continue
            buy = Purchase(ask.stall, seller.body, ask.stock, qty, qty * order.bid, order.keep)
            if not buy.blocked(c, body, place, protected, release=qty * order.bid):
                return order, buy
        return None

    def blocked(self, c, body, place, protected):
        if not self._choice(c, body, place, protected):
            return "No live order and eligible seller agree on the quantity and price."
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        chosen = self._choice(c, body, place, c.background.protected())
        if chosen is None:
            raise ValueError("no matching order")
        order, buy = chosen
        c.harvest._new(key)
        amount = int(c.services.quote(buy.quote, buy.quantity).total)
        # Release exactly the units being purchased. Other orders stay covered.
        c.commerce._orders[order.key] = replace(order, bought=order.bought + buy.quantity,
                                                 spent=order.spent + amount)
        try:
            return buy.apply(c, body, place, key, reason)
        except (KeyError, ValueError):
            c.commerce._orders[order.key] = order
            raise


ACTIONS = (ReadBoard, SeekGoods, WithdrawOrder, StockStall, Reprice, Shop)
