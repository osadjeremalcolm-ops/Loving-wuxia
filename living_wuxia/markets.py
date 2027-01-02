"""Local cash, physical sales and unsettled promises. All books are GM private.

Cash names can identify people or pooled accounts. For transactions involving
physical goods, use bodies on site. Their owners hold the corresponding money.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from typing import TYPE_CHECKING

from .geography import Number, _fields, label
from .harvest import _count, _exact
from .routes import minutes

if TYPE_CHECKING:
    from .chronicle import Chronicle


@dataclass(frozen=True, slots=True)
class CashFlow:
    when: Fraction
    payer: str | None
    recipient: str | None
    amount: int
    reason: str


@dataclass(frozen=True, slots=True)
class TradeNote:
    """Total is the agreed purchase price or, on a loan, the promised return."""

    sponsor: str
    worker: str
    principal: int
    total: int
    world: str
    due: Number
    terms: str
    loan: bool = False
    security: str = ""
    guarantor: str = ""

    def __post_init__(self):
        _fields(self, required=("sponsor", "worker", "world", "terms"))
        if type(self.loan) is not bool:
            raise TypeError("loan flag must be a boolean")
        if not isinstance(self.security, str) or not isinstance(self.guarantor, str):
            raise TypeError("expected security and guarantor as text")
        if _count(self.total) < _count(self.principal) and not self.loan:
            raise ValueError("advance exceeds agreed price")
        object.__setattr__(self, "due", minutes(self.due))


@dataclass(frozen=True, slots=True)
class SpiritStone:
    origin: str
    character: str
    purity: str
    stability: str
    unit: str
    capacity: int
    charge: int

    def __post_init__(self):
        _fields(self, required=("origin", "character", "purity", "stability", "unit"))
        if _count(self.charge, zero=True) > _count(self.capacity):
            raise ValueError("charge exceeds tested capacity")


@dataclass(frozen=True, slots=True)
class Ware:
    """One identifiable item. Holder is a body, owner is a person."""

    name: str
    condition: str
    place: str
    holder: str
    owner: str
    stone: SpiritStone | None = None

    def __post_init__(self):
        _fields(self, required=("name", "condition", "place", "holder", "owner"))
        if self.stone is not None and not isinstance(self.stone, SpiritStone):
            raise TypeError("expected a SpiritStone")


@dataclass(frozen=True, slots=True)
class Listing:
    """A deposit, including zero, specifies a highest-bid auction."""

    agent: str
    minimum: int
    fee: int
    terms: str
    expenses: int = 0
    supplier: str | None = None
    deposit: int | None = None

    def __post_init__(self):
        _fields(self, required=("agent", "terms"))
        if _count(self.minimum) < _count(self.expenses, zero=True) + _count(self.fee, zero=True):
            raise ValueError("minimum does not cover the agreed deductions")
        if self.supplier is not None:
            _fields(self, required=("supplier",))
        if bool(self.expenses) != (self.supplier is not None):
            raise ValueError("name the supplier for actual expenses only")
        if self.deposit is not None and _count(self.deposit, zero=True) > self.minimum:
            raise ValueError("deposit exceeds minimum")


@dataclass(frozen=True, slots=True)
class Bid:
    body: str
    amount: int
    limit: int
    channel: str


class Markets:
    def __init__(self, session: Chronicle):
        self._session = session
        self._cash: dict[str, int] = {}
        self._entries: list[CashFlow] = []
        self._notes: dict[str, TradeNote] = {}
        self._due: dict[str, int] = {}
        self._creditors: dict[str, str] = {}
        self._stock: dict[str, str] = {}
        self._goods: dict[str, Ware] = {}
        self._custody: dict[str, Fraction] = {}
        self._listings: dict[str, Listing] = {}
        self._bids: dict[str, dict[str, Bid]] = {}
        # Rebuilt by background consignments. An agreement can be used only once.
        self._consignments: set[str] = set()
        self._mandates: dict[str, str] = {}

    def _log(self, *event):
        self._session._journal.append(["market", *event])

    def balance(self, name: str) -> int:
        return self._cash.get(label(name), 0)

    def spendable(self, name: str) -> int:
        """Balance available after restrictions and outstanding appropriations."""
        return self._session.districts._spendable(name, 0)

    def entries(self, name: str) -> tuple[CashFlow, ...]:
        name = label(name)
        return tuple(e for e in self._entries if name in (e.payer, e.recipient))

    def _post(self, payer, recipient, amount, reason):
        if payer is not None:
            self._cash[payer] -= amount
        if recipient is not None:
            self._cash[recipient] = self.balance(recipient) + amount
        self._entries.append(CashFlow(self._session.now, payer, recipient, amount, reason))

    def fund(self, name: str, amount: int, reason: str) -> None:
        """Opening holdings or a documented injection from outside the tracked books."""
        name, reason = label(name), label(reason)
        self._post(None, name, _count(amount), reason)
        self._log("fund", name, amount, reason)

    def _check(self, payer, recipient, amount):
        if payer == recipient or self.spendable(payer) < _count(amount):
            raise ValueError("expected a distinct recipient and sufficient cash")

    def _pay(self, payer: str, recipient: str, amount: int, reason: str) -> None:
        payer, recipient, reason = map(label, (payer, recipient, reason))
        self._check(payer, recipient, amount)
        self._post(payer, recipient, amount, reason)

    def pay(self, payer: str, recipient: str, amount: int, reason: str) -> None:
        self._pay(payer, recipient, amount, reason)
        self._log("pay", payer, recipient, amount, reason)

    def advance(self, key: str, note: TradeNote) -> None:
        key = label(key)
        if key in self._notes or not isinstance(note, TradeNote):
            raise ValueError("expected a new trade note")
        if note.due < self._session.reading(note.world):
            raise ValueError("use the current local date or later")
        self._pay(note.sponsor, note.worker, note.principal, note.terms)
        self._notes[key] = note
        self._creditors[key] = note.sponsor if note.loan else note.worker
        self._due[key] = note.total if note.loan else note.total - note.principal
        self._log("advance", key, asdict(note))

    def note(self, key: str) -> TradeNote:
        return self._notes[label(key)]

    def outstanding(self, key: str) -> int:
        return self._due[label(key)]

    def due_now(self, key: str) -> bool:
        note = self.note(key)
        return bool(self.outstanding(key)) and self._session.reading(note.world) >= note.due

    def creditor(self, key: str) -> str:
        return self._creditors[label(key)]

    def assign(self, key: str, creditor: str, acknowledgement: str) -> None:
        """Resolve whether the debtor recognised the transfer before calling."""
        key, creditor, acknowledgement = map(label, (key, creditor, acknowledgement))
        note = self.note(key)
        debtor = note.worker if note.loan else note.sponsor
        if not self.outstanding(key) or creditor in (self.creditor(key), debtor):
            raise ValueError("expected an outstanding note and a new holder")
        self._creditors[key] = creditor
        self._log("assign", key, creditor, acknowledgement)

    def settle(self, key: str, amount: int, reason: str) -> None:
        key, reason = label(key), label(reason)
        note = self.note(key)
        if _count(amount) > self.outstanding(key):
            raise ValueError("payment exceeds remaining obligation")
        debtor = note.worker if note.loan else note.sponsor
        self._pay(debtor, self.creditor(key), amount, reason)
        self._due[key] -= amount
        self._log("settle", key, amount, reason)

    def pay_claim(self, key: str, amount: int, evidence: str) -> int:
        """Two checked receipts, one for the family claim and one for its purse."""
        claim = self._session.households.claim(key)
        if claim.unit != "copper" or claim.crop is not None:
            raise ValueError("only cash claims can be paid this way")
        self._check(claim.house, claim.creditor, amount)
        result = self._session.households.settle(key, amount, evidence=evidence)
        self.pay(claim.house, claim.creditor, amount, evidence)
        return result.remaining

    def _local(self, body, place):
        self._session.harvest._present(body, place)
        return self._session.people.owner(body)

    def bind_stock(self, key: str, stock: str, reason: str) -> None:
        """Keep a shop quote tied to one finite local lot until restocked."""
        key, stock, reason = map(label, (key, stock, reason))
        c = self._session
        lot = c.harvest.lot(stock)
        if stock in c.economy._offers:
            raise ValueError("withdraw the existing market offer first")
        offer = c.services.quote(key).service
        if (lot.place != offer.place or c.harvest.crop(lot.crop).name != offer.what
                or (offer.provider and c.people.owner(lot.holder) != offer.provider)):
            raise ValueError("expected the quoted product at the provider's shop")
        self._stock[key] = stock
        self._log("stock", key, stock, reason)

    def buy(self, key: str, buyer: str, seller: str, quantity: int = 1, *,
            stock: str | None = None, share: str | None = None) -> int:
        """Pay a current local quote. Supply a source lot and a new share for tracked goods."""
        return self._buy(key, buyer, seller, quantity, stock, share, replay=False)

    def _buy(self, key, buyer, seller, quantity, stock, share, *, replay):
        key, buyer, seller = map(label, (key, buyer, seller))
        c = self._session
        quote = c.services.quote(key, _count(quantity))
        offer = quote.service
        payer, provider = self._local(buyer, offer.place), self._local(seller, offer.place)
        if offer.provider is not None and provider != offer.provider:
            raise ValueError("seller does not supply this quote")
        if not quote.possible or offer.unit != "copper" or quote.total.denominator != 1:
            raise ValueError("expected a currently available quote in whole copper")
        total = int(quote.total)
        self._check(payer, provider, total)
        reason = f"{quantity} × {offer.what} at {offer.place}"
        if key in self._stock:
            if stock is not None and label(stock) != self._stock[key]:
                raise ValueError("quote names a different lot")
            stock = self._stock[key]
        if stock is not None or share is not None:
            stock, share = label(stock), label(share)
            lot = c.harvest.lot(stock)
            if c.harvest.crop(lot.crop).name != offer.what:
                raise ValueError("stock does not match the quoted product")
            if stock in c.economy._offers:
                raise ValueError("withdraw the existing market offer first")
            if lot.holder != seller or lot.place != offer.place:
                raise ValueError("stock is elsewhere or held by another seller")
            if replay:
                # Allocation already checked freshness, locks, quantity and both bodies.
                expected = ["harvest", "allocate", stock, share, quantity, buyer, reason, False]
                if c._journal[-1:] != [expected]:
                    raise ValueError("missing handover for this purchase")
            else:
                c.harvest.allocate(stock, share, quantity, holder=buyer, reason=reason)
            c.commerce._purchase(key, stock, share, payer, provider, quantity, total)
        self._post(payer, provider, total, reason)
        self._log("buy", key, buyer, seller, quantity, stock, share)
        return total

    def ware(self, key: str) -> Ware:
        return self._goods[label(key)]

    def custody_since(self, key: str) -> Fraction:
        """Reference time this original came into these hands at its current place."""
        return self._custody[label(key)]

    def _place_ware(self, key: str, item: Ware) -> None:
        self._goods[key] = item
        self._custody[key] = self._session.now

    def _register(self, key: str, item: Ware, reason: str) -> None:
        key, reason = label(key), label(reason)
        if key in self._goods or not isinstance(item, Ware):
            raise ValueError("expected a new ware")
        if self._local(item.holder, item.place) != item.owner:
            raise ValueError("begin with the owner in possession")
        self._place_ware(key, item)

    def register(self, key: str, item: Ware, reason: str) -> None:
        self._register(key, item, reason)
        self._log("register", key, asdict(item), reason)

    def _held(self, key, body):
        if label(key) in self._session.treasures._stored:
            raise ValueError("retrieve this item from spatial storage first")
        item = self.ware(key)
        if item.holder != body:
            raise ValueError("item is in someone else's keeping")
        self._local(body, item.place)
        return item

    def carry(self, key: str, body: str, reason: str) -> None:
        """Immediately follow an Atlas movement, once per declared item in its load."""
        key, body, reason = map(label, (key, body, reason))
        item, c = self.ware(key), self._session
        place = c.atlas.position(body)
        if (key in self._listings or body != item.holder or item.place == place
                or c.keeping.current(key) or self._local(body, place) != item.owner):
            raise ValueError("use a declared load for borrowed goods, only owners may move other unlisted goods")
        for event in reversed(c._journal):
            if event[:2] != ["market", "carry"]:
                break
        if event[:4] != ["atlas", "locate", body, place]:
            raise ValueError("record the item at the time of the holder's travel")
        if c.atlas.previous_position(body) != item.place:
            raise ValueError("the journey started elsewhere")
        self._place_ware(key, replace(item, place=place))
        self._log("carry", key, body, reason)

    def mend(self, key: str, body: str, condition: str, reason: str) -> None:
        key, body, condition, reason = map(label, (key, body, condition, reason))
        item = self._held(key, body)
        if self.bids(key):
            raise ValueError("resolve bids before changing the goods")
        self._goods[key] = replace(item, condition=condition)
        self._log("mend", key, body, condition, reason)

    def drain(self, key: str, body: str, units: int, use: str) -> int:
        """Resolve the accepted application in the stone's own measured unit."""
        key, body, use = map(label, (key, body, use))
        item = self._held(key, body)
        stone = item.stone
        if key in self._listings or stone is None or _count(units) > stone.charge:
            raise ValueError("insufficient available charge")
        left = replace(stone, charge=stone.charge - units)
        self._goods[key] = replace(item, stone=left)
        self._log("drain", key, body, units, use)
        return left.charge

    def listing(self, key: str) -> Listing | None:
        return self._listings.get(label(key))

    def consign(self, key: str, listing: Listing) -> None:
        """Transfer custody. Charge the agent real expenses now. No proceeds are advanced."""
        key = label(key)
        if key in self._listings or not isinstance(listing, Listing):
            raise ValueError("expected a new listing")
        item = self._held(key, self.ware(key).holder)
        if key in self._session.treasures and self._session.treasures.get(key).cargo:
            raise ValueError("unpack the owner's property before listing")
        agent = self._local(listing.agent, item.place)
        if (self._session.keeping.current(key)
                or self._session.people.owner(item.holder) != item.owner):
            raise ValueError("holder no longer represents this owner")
        if agent == item.owner:
            raise ValueError("use a distinct sales agent")
        if listing.expenses:
            self._pay(agent, listing.supplier, listing.expenses, listing.terms)
        self._place_ware(key, replace(item, holder=listing.agent))
        self._listings[key] = listing
        self._bids[key] = {}
        self._log("consign", key, asdict(listing))

    def bids(self, key: str) -> tuple[Bid, ...]:
        return tuple(self._bids.get(label(key), {}).values())

    def bid(self, key: str, body: str, amount: int, limit: int, channel: str) -> None:
        """One refundable deposit per person. Revision replaces the earlier bid."""
        key, body, channel = map(label, (key, body, channel))
        listing = self._listings[key]
        item = self.ware(key)
        who = self._local(body, item.place)
        agent = self._local(item.holder, item.place)
        if listing.deposit is None or who in (agent, item.owner):
            raise ValueError("expected an auction and an independent bidder")
        deposit = listing.deposit
        first = who not in self._bids[key]
        funds = self._session.districts._spendable(who, 0 if first else deposit)
        if _count(amount) < deposit or amount > min(funds, _count(limit)):
            raise ValueError("bid outside deposit, funds or personal limit")
        if first and deposit:
            self._post(who, None, deposit, f"Deposit for {key}")
        self._bids[key][who] = Bid(body, amount, limit, channel)
        self._log("bid", key, body, amount, limit, channel)

    def _refund(self, key, who):
        deposit = self._listings[key].deposit
        if deposit:
            self._post(None, who, deposit, f"Release deposit for {key}")
        del self._bids[key][who]

    def retract(self, key: str, who: str, reason: str) -> None:
        key, who, reason = map(label, (key, who, reason))
        if who not in self._bids[key]:
            raise ValueError("no deposit or bid held")
        self._refund(key, who)
        self._log("retract", key, who, reason)

    def _close(self, key):
        for who in tuple(self._bids[key]):
            self._refund(key, who)
        del self._bids[key], self._listings[key]
        self._mandates.pop(key, None)

    def unsold(self, key: str, body: str, reason: str) -> None:
        """Return the item. The agent bears costs until separately reimbursed."""
        key, body, reason = map(label, (key, body, reason))
        item = self._held(key, self._listings[key].agent)
        if self._local(body, item.place) != item.owner:
            raise ValueError("the owner must collect")
        self._close(key)
        self._place_ware(key, replace(item, holder=body))
        self._log("unsold", key, body, reason)

    def sell(self, key: str, seller: str, buyer: str, price: int, reason: str) -> int:
        """Immediate handover at an agreed price. Return the owner's actual receipts."""
        key, seller, buyer, reason = map(label, (key, seller, buyer, reason))
        item = self._held(key, seller)
        if key in self._session.treasures and self._session.treasures.get(key).cargo:
            raise ValueError("unpack the owner's property before sale")
        payer = self._local(buyer, item.place)
        payee = self._session.people.owner(seller)
        if payer in (payee, item.owner):
            raise ValueError("buyer must be independent")
        listing = self.listing(key)
        if self._session.keeping.current(key) or (listing is None and payee != item.owner):
            raise ValueError("holder no longer represents this owner")
        proceeds, deposit = _count(price), 0
        if listing is not None:
            if price < listing.minimum:
                raise ValueError("sale below agreed minimum")
            proceeds -= listing.fee + listing.expenses
            if listing.deposit is not None:
                bid = self._bids[key].get(payer)
                if (bid is None or bid.body != buyer or bid.amount != price
                        or any(other.amount > price for other in self.bids(key))):
                    raise ValueError("expected a highest standing bid")
                deposit = listing.deposit
        if self._session.districts._spendable(payer, deposit) < price:
            raise ValueError("buyer cannot cover the balance")
        if listing is not None:
            self._close(key)
        if proceeds:
            self._post(payer, item.owner, proceeds, reason)
        if price > proceeds:
            self._post(payer, payee, price - proceeds, reason)
        self._place_ware(key, replace(item, owner=payer, holder=buyer))
        self._log("sell", key, seller, buyer, price, reason)
        return proceeds

    def _replay(self, event):
        match event:
            case ["fund", name, amount, reason]:
                self.fund(name, amount, reason)
            case ["pay", payer, recipient, amount, reason]:
                self.pay(payer, recipient, amount, reason)
            case ["advance", key, dict() as data]:
                values = data.copy()
                values["due"] = _exact(values["due"])
                self.advance(key, TradeNote(**values))
            case ["assign", key, creditor, acknowledgement]:
                self.assign(key, creditor, acknowledgement)
            case ["settle", key, amount, reason]:
                self.settle(key, amount, reason)
            case ["stock", key, stock, reason]:
                self.bind_stock(key, stock, reason)
            case ["buy", key, buyer, seller, quantity, stock, share]:
                self._buy(key, buyer, seller, quantity, stock, share, replay=True)
            case ["register", key, dict() as data, reason]:
                values = data.copy()
                if values["stone"] is not None:
                    values["stone"] = SpiritStone(**values["stone"])
                self.register(key, Ware(**values), reason)
            case ["carry", key, body, reason]:
                self.carry(key, body, reason)
            case ["mend", key, body, condition, reason]:
                self.mend(key, body, condition, reason)
            case ["drain", key, body, units, use]:
                self.drain(key, body, units, use)
            case ["consign", key, dict() as data]:
                self.consign(key, Listing(**data))
            case ["bid", key, body, amount, limit, channel]:
                self.bid(key, body, amount, limit, channel)
            case ["retract", key, who, reason]:
                self.retract(key, who, reason)
            case ["unsold", key, body, reason]:
                self.unsold(key, body, reason)
            case ["sell", key, seller, buyer, price, reason]:
                self.sell(key, seller, buyer, price, reason)
            case _:
                raise ValueError("unknown market event")
