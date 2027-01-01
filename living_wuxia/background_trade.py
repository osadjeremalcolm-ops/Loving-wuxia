"""Local trade and public accounts for keeper-directed off-screen plans.

These actions use the same physical stock, purses, appropriations and roles
as a transaction made in a scene. No money or goods are generated here.
"""

from dataclasses import dataclass

from .geography import _fields
from .harvest import _count


def _purse(c, owner, protected, charge, keep):
    if owner in protected:
        return "The owner must decide whether to spend."
    if owner in c.districts._funds:
        return "A public account needs its own appropriation."
    if c.markets.spendable(owner) < charge + keep:
        return "The expense would exceed available funds or use the protected balance."
    return ""


@dataclass(frozen=True, slots=True)
class Purchase:
    """Buy a particular finite lot under a named provider's standing offer.

    Ceiling limits the total price of one purchase. Keep is the minimum
    number of coppers to leave available in the buyer's purse.
    """

    quote: str
    seller: str
    stock: str
    quantity: int
    ceiling: int
    keep: int = 0

    def __post_init__(self):
        _fields(self, required=("quote", "seller", "stock"))
        _count(self.quantity)
        _count(self.ceiling)
        _count(self.keep, zero=True)

    def validate(self, c, body, place):
        offer = c.services.quote(self.quote).service
        lot = c.harvest.lot(self.stock)
        provider = c.people.owner(self.seller)
        if provider == c.people.owner(body) or provider != offer.provider:
            raise ValueError("select another person's posted offer")
        if (lot.place != place or offer.place != place or lot.holder != self.seller
                or offer.what != c.harvest.crop(lot.crop).name or offer.unit != "copper"):
            raise ValueError("select the seller's local stock and its copper quote")

    def blocked(self, c, body, place, protected, *, release=0):
        try:
            seller = c.people.owner(self.seller)
        except KeyError:
            return "The seller's original body is gone."
        if seller in protected:
            return "The seller must decide whether to release the goods."
        buyer = c.people.owner(body)
        quote = c.services.quote(self.quote, self.quantity)
        offer = quote.service
        lot = c.harvest.lot(self.stock)
        if (buyer == seller or offer.provider != seller or offer.place != place
                or offer.what != c.harvest.crop(lot.crop).name or offer.unit != "copper"
                or lot.place != place or lot.holder != self.seller
                or c.markets._stock.get(self.quote, self.stock) != self.stock):
            return "The offer, seller or stock has changed."
        world = c.atlas.place(place).world
        now = c.reading(world)
        hours = tuple(k for k in offer.hours if c.calendar.active(k, now, place=place))
        if (not quote.possible or c.calendar.busy(seller, world, now, now + 1, serving=hours)
                or any(book.busy(seller, world, now, now + 1)
                       for book in (c.rosters, c.districts, c.forces))):
            return "The seller cannot fill the order now."
        if c.harvest.available(self.stock) < self.quantity:
            return "There is too little accessible, fresh stock."
        if not 0 < quote.total <= self.ceiling or quote.total.denominator != 1:
            return "The price falls outside the agreed whole-copper budget."
        return _purse(c, buyer, protected, quote.total - release, self.keep)

    def claims(self, c, body, place):
        seller = c.people.owner(self.seller)
        return (f"account/{c.people.owner(body)}", f"account/{seller}",
                f"person/{seller}", f"lot/{self.stock}")

    def apply(self, c, body, place, key, reason):
        total = c.markets.buy(self.quote, body, self.seller, self.quantity,
                              stock=self.stock, share=key)
        return f"Bought {self.quantity} from {self.stock} for {total} copper. The lot is {key}."


@dataclass(frozen=True, slots=True)
class Contribute:
    """A willing resident remits a fixed payment from their own purse."""

    fund: str
    amount: int
    keep: int = 0

    def __post_init__(self):
        _fields(self, required=("fund",))
        _count(self.amount)
        _count(self.keep, zero=True)

    def validate(self, c, body, place):
        if c.districts.fund(self.fund).place != place:
            raise ValueError("contribute to a fund at this place")

    def blocked(self, c, body, place, protected):
        if self.fund in protected:
            return "The fund shares a protected purse."
        return _purse(c, c.people.owner(body), protected, self.amount, self.keep)

    def claims(self, c, body, place):
        return (f"account/{c.people.owner(body)}", f"account/{self.fund}")

    def apply(self, c, body, place, key, reason):
        paid = c.districts.collect(self.fund, c.people.owner(body), self.amount, basis=reason)
        return f"Contributed {paid} copper to {self.fund}."


@dataclass(frozen=True, slots=True)
class Disburse:
    """Settle the remaining amount of an existing bill when it falls due.

    The public fund names its custodian institution by key. The keeper
    specifies which power its charter requires to sign this payment.
    """

    bill: str
    power: str

    def __post_init__(self):
        _fields(self, required=("bill", "power"))

    def validate(self, c, body, place):
        fund = c.districts.fund(c.districts.bill(self.bill).fund)
        c.institutions.get(fund.custodian)
        if fund.place != place:
            raise ValueError("use the place that holds the public fund")

    def blocked(self, c, body, place, protected):
        bill = c.districts.bill(self.bill)
        fund = c.districts.fund(bill.fund)
        owner = c.people.owner(body)
        if owner in protected or bill.fund in protected or bill.recipient in protected:
            return "A protected party needs the keeper's attention."
        if not c.institutions.has(fund.custodian, owner, self.power):
            return "The signatory lacks current authority over this fund."
        if not bill.outstanding:
            return "This bill is already paid."
        if bill.due > c.reading(c.atlas.place(place).world):
            return "This payment is not yet due."
        if bill.outstanding > c.markets.balance(bill.fund):
            return "The fund cannot cover the outstanding amount."
        return ""

    def claims(self, c, body, place):
        bill = c.districts.bill(self.bill)
        return (f"bill/{self.bill}", f"account/{bill.fund}", f"account/{bill.recipient}")

    def apply(self, c, body, place, key, reason):
        amount = c.districts.bill(self.bill).outstanding
        c.districts.pay(self.bill, amount, receipt=reason)
        return f"Paid the remaining {amount} copper on {self.bill}."


ACTIONS = (Purchase, Contribute, Disburse)
