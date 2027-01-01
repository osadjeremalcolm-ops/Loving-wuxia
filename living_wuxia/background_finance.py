"""XII.5, 16. Honour signed terms, tied-up deposits and outstanding balances."""

from dataclasses import KW_ONLY, dataclass

from .background_social import _Pair
from .background_trade import _purse
from .geography import _fields
from .harvest import _count
from .markets import Listing


@dataclass(frozen=True, slots=True)
class Repay(_Pair):
    """An agreed local payment to the present creditor of a due trade note."""

    note: str
    guest: str
    _: KW_ONLY
    ceiling: int | None = None
    keep: int = 0
    partial: bool = False

    def __post_init__(self):
        _fields(self, required=("note", "guest"))
        _count(self.keep, zero=True)
        if self.ceiling is not None:
            _count(self.ceiling)
        if type(self.partial) is not bool:
            raise TypeError("choose whether a partial payment is agreed")

    def _debtor(self, c):
        note = c.markets.note(self.note)
        return note.worker if note.loan else note.sponsor

    def validate(self, c, body, place):
        _Pair.validate(self, c, body, place)
        if c.people.owner(body) != self._debtor(c):
            raise ValueError("only the debtor can make this payment")

    def reserved(self, c, protected):
        return (self._debtor(c) in protected or c.markets.creditor(self.note) in protected
                or c.people._owners.get(self.guest) in protected)

    def claims(self, c, body, place):
        return (*_Pair.claims(self, c, body, place), f"note/{self.note}",
                f"account/{self._debtor(c)}", f"account/{c.markets.creditor(self.note)}")

    def prompt(self, c, owner):
        if (not c.markets.due_now(self.note) or self._debtor(c) != owner
                or c.people._owners.get(self.guest) != c.markets.creditor(self.note)):
            return ""
        return f"{owner} owes {c.markets.outstanding(self.note)} copper on {self.note}."

    def _amount(self, c):
        due = c.markets.outstanding(self.note)
        available = c.markets.spendable(self._debtor(c)) - self.keep
        amount = min(due, available, self.ceiling or due)
        return amount if self.partial or amount == due else 0

    def blocked(self, c, body, place, protected):
        if issue := self._available(c, body, place, protected, talk=False, attending=True):
            return issue
        owner = c.people.owner(body)
        if not self.prompt(c, owner):
            return "No balance is due to this creditor from this person."
        if (amount := self._amount(c)) <= 0:
            return "The agreed payment exceeds the available budget."
        return _purse(c, owner, protected, amount, self.keep)

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        amount = self._amount(c)
        c.markets.settle(self.note, amount, reason)
        return f"Paid {amount} copper on {self.note}. Outstanding {c.markets.outstanding(self.note)}."


class _Auction(_Pair):
    """The guest is the other body actually needed at the counter."""

    __slots__ = ()

    def validate(self, c, body, place):
        super().validate(c, body, place)
        c.markets.ware(self.ware)

    def reserved(self, c, protected):
        return (c.people._owners.get(self.guest) in protected
                or c.markets.ware(self.ware).owner in protected)

    def claims(self, c, body, place):
        return (*super().claims(c, body, place), f"ware/{self.ware}",
                f"account/{c.people.owner(body)}")

    def _present(self, c, body, place, protected):
        if self.reserved(c, protected):
            return "The affected people retain their own decisions."
        if issue := self._available(c, body, place, protected, talk=False, attending=True):
            return issue
        if c.markets.ware(self.ware).place != place:
            return "The original is elsewhere."
        return ""

    def _auction(self, c, agent):
        listing = c.markets.listing(self.ware)
        item = c.markets.ware(self.ware)
        if (listing is None or listing.agent != agent or listing.deposit is None
                or item.holder != agent or c.keeping.current(self.ware)
                or c.people._owners.get(agent) in (None, item.owner)):
            return None
        return listing

    def _authorised(self, c, agent):
        mandate = c.markets._mandates.get(self.ware)
        if mandate is None:  # An existing keeper-managed listing.
            return True
        parties = {c.markets.ware(self.ware).owner, c.people.owner(agent)}
        return (parties == set(c.social.proposal(mandate).participants)
                and c.social.agreed(mandate))


@dataclass(frozen=True, slots=True)
class Consign(_Auction):
    """The agent pays the agreed supplier and takes possession from the owner."""

    ware: str
    guest: str
    agreement: str
    minimum: int
    fee: int
    deposit: int
    _: KW_ONLY
    expenses: int = 0
    supplier: str = ""
    keep: int = 0

    def __post_init__(self):
        _fields(self, required=("ware", "guest", "agreement"))
        if self.supplier != "":
            _fields(self, required=("supplier",))
        _count(self.keep, zero=True)
        _count(self.deposit, zero=True)
        self._listing(self.guest)  # Validate deductions before planning the handover.

    @property
    def terms(self):
        wording = (f"Auction {self.ware} for {self.guest}. Minimum {self.minimum} copper, "
                   f"agent's fee {self.fee}, refundable deposit {self.deposit}.")
        if self.expenses:
            wording += f" The agent fronts {self.expenses} copper to {self.supplier}."
        return wording

    def _listing(self, agent):
        return Listing(agent, self.minimum, self.fee, self.terms, self.expenses,
                       self.supplier or None, self.deposit)

    def claims(self, c, body, place):
        keys = (*_Auction.claims(self, c, body, place), f"agreement/{self.agreement}")
        return (*keys, f"account/{self.supplier}") if self.supplier else keys

    def reserved(self, c, protected):
        return _Auction.reserved(self, c, protected) or self.supplier in protected

    def _agreed(self, c, agent):
        try:
            offer = c.social.proposal(self.agreement)
        except KeyError:
            return False
        owner = c.people._owners.get(self.guest)
        return (set(offer.participants) == {agent, owner} and offer.terms == self.terms
                and offer.consequences is None and c.social.agreed(self.agreement))

    def prompt(self, c, owner):
        if self.agreement in c.markets._consignments:
            return ""
        return self.terms if self._agreed(c, owner) else ""

    def blocked(self, c, body, place, protected):
        if issue := self._present(c, body, place, protected):
            return issue
        agent = c.people.owner(body)
        item = c.markets.ware(self.ware)
        if (item.owner != c.people.owner(self.guest) or item.holder != self.guest
                or c.markets.listing(self.ware) or c.keeping.current(self.ware)):
            return "The owner must hand over the free original."
        if not self._agreed(c, agent):
            return "Need both parties' agreement to these exact terms."
        if self.agreement in c.markets._consignments:
            return "This consignment has already been used."
        if self.expenses:
            if self.supplier == agent:
                return "Choose a separate supplier."
            return _purse(c, agent, protected, self.expenses, self.keep)
        return ""

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        c.markets.consign(self.ware, self._listing(body))
        c.markets._consignments.add(self.agreement)
        c.markets._mandates[self.ware] = self.agreement
        return f"Consigned {self.ware} under {self.agreement}."


@dataclass(frozen=True, slots=True)
class OfferBid(_Auction):
    """A fixed offer within a personal limit. No look at competing bids."""

    ware: str
    guest: str
    amount: int
    limit: int
    channel: str

    def __post_init__(self):
        _fields(self, required=("ware", "guest", "channel"))
        if _count(self.amount) > _count(self.limit):
            raise ValueError("a bid must respect the personal limit")

    def blocked(self, c, body, place, protected):
        if issue := self._present(c, body, place, protected):
            return issue
        listing = self._auction(c, self.guest)
        bidder = c.people.owner(body)
        if not listing or c.markets.ware(self.ware).owner == bidder:
            return "Need an independent bidder at a live auction."
        if not self._authorised(c, self.guest):
            return "The agent no longer has authority to take bids."
        if self.amount < listing.deposit or bidder in c.districts._funds:
            return "The bid must cover the deposit from a personal purse."
        old = c.markets._bids[self.ware].get(bidder)
        if old and old.amount == self.amount:
            return "This offer is already standing."
        credit = listing.deposit if old else 0
        if self.amount > c.districts._spendable(bidder, credit):
            return "Cannot cover the bid."
        return ""

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        c.markets.bid(self.ware, body, self.amount, self.limit, self.channel)
        return f"Placed a bid on {self.ware} through {self.channel}."


@dataclass(frozen=True, slots=True)
class RetractBid(_Auction):
    ware: str
    guest: str

    def __post_init__(self):
        _fields(self, required=("ware", "guest"))

    def blocked(self, c, body, place, protected):
        if issue := self._present(c, body, place, protected):
            return issue
        if (not self._auction(c, self.guest)
                or c.people.owner(body) not in c.markets._bids[self.ware]):
            return "No standing bid here to withdraw."
        return ""

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        c.markets.retract(self.ware, c.people.owner(body), reason)
        return f"Withdrew the offer on {self.ware}."


class _Close(_Auction):
    """A sale or a return releases every deposit, including those of absent bidders."""

    __slots__ = ()

    def claims(self, c, body, place):
        return (*super().claims(c, body, place), f"account/{c.markets.ware(self.ware).owner}",
                *(f"account/{who}" for who in c.markets._bids.get(self.ware, ())))

    def reserved(self, c, protected):
        return super().reserved(c, protected) or bool(protected.intersection(
            c.markets._bids.get(self.ware, ())))


@dataclass(frozen=True, slots=True)
class Hammer(_Close):
    """The agent can only settle with the unique highest bidder at the standing price."""

    ware: str
    guest: str

    def __post_init__(self):
        _fields(self, required=("ware", "guest"))

    def blocked(self, c, body, place, protected):
        if issue := self._present(c, body, place, protected):
            return issue
        listing = self._auction(c, body)
        if not listing:
            return "No auction in this agent's keeping."
        if not self._authorised(c, body):
            return "The owner and agent must still agree to this sale."
        buyer = c.people.owner(self.guest)
        offer = c.markets._bids[self.ware].get(buyer)
        if (not offer or offer.body != self.guest or offer.amount < listing.minimum
                or buyer == c.markets.ware(self.ware).owner):
            return "No qualifying standing bid from this buyer."
        if any(other is not offer and other.amount >= offer.amount
               for other in c.markets.bids(self.ware)):
            return "Another bid equals or exceeds this one."
        if buyer in c.districts._funds or c.districts._spendable(buyer, listing.deposit) < offer.amount:
            return "The buyer cannot settle the balance."
        return ""

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        price = c.markets._bids[self.ware][c.people.owner(self.guest)].amount
        net = c.markets.sell(self.ware, body, self.guest, price, reason)
        return f"Sold {self.ware} for {price} copper. Owner received {net}."


@dataclass(frozen=True, slots=True)
class ReturnLot(_Close):
    """The agent returns the original when no standing bid covers the reserve."""

    ware: str
    guest: str

    def __post_init__(self):
        _fields(self, required=("ware", "guest"))

    def blocked(self, c, body, place, protected):
        if issue := self._present(c, body, place, protected):
            return issue
        listing = self._auction(c, body)
        if not listing or c.markets.ware(self.ware).owner != c.people.owner(self.guest):
            return "Only this agent can return the original to its owner."
        if any(b.amount >= listing.minimum for b in c.markets.bids(self.ware)):
            return "A standing bid meets the minimum."
        return ""

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        c.markets.unsold(self.ware, self.guest, reason)
        return f"Returned {self.ware} unsold."


ACTIONS = (Repay, Consign, OfferBid, RetractBid, Hammer, ReturnLot)
