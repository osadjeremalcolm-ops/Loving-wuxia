"""XII.4. Carry a finite share to a local market, paying even on a poor crossing."""

from dataclasses import dataclass, replace

from .background_gathering import Forage
from .background_journey import Traverse
from .background_trade import _purse
from .geography import _fields, label
from .harvest import _count


@dataclass(frozen=True, slots=True, kw_only=True)
class Haul(Traverse):
    """The stock may come from a planned purchase or this traveller's own harvest.

    A journey starts with the gross load. The toll is payable at the landing.
    Loss is the keeper's finding for this particular leg. A surviving lot can
    spoil in motion and retains the original expiry on this same local clock.
    """

    stock: str
    crop: str
    quantity: int
    loss: int = 0
    payee: str = ""
    fee: int = 0
    keep: int = 0

    def __post_init__(self):
        super(Haul, self).__post_init__()
        _fields(self, required=("stock", "crop"))
        if self.payee != "":
            _fields(self, required=("payee",))
        _count(self.quantity)
        _count(self.keep, zero=True)
        _count(self.fee, zero=True)
        if bool(self.fee) != bool(self.payee):
            raise ValueError("give the landing fee and its recipient together")
        if _count(self.loss, zero=True) > self.quantity:
            raise ValueError("the loss exceeds the load")
        if self.stock == self.pack:
            raise ValueError("pack the traveller's provisions separately from the cargo")

    def validate(self, c, body, place):
        super(Haul, self).validate(c, body, place)
        try:
            c.harvest.crop(self.crop)
        except KeyError:
            # Only a known gathering plan can promise a future crop. At departure
            # _journey still demands the actual lot, holder, weight and history.
            name, _, number = self.crop.removeprefix("activity/").rpartition("/")
            if (self.stock != self.crop or not self.crop.startswith("activity/") or not name
                    or not number.isascii() or not number.isdigit() or number.startswith("0")):
                raise
            plan = (c.background.revisions(name)[-1].ambition if name in c.background._plans
                    else c.simulation.get(name).ambition)
            if (plan is None or (plan.body, plan.place) != (body, place)
                    or not any(isinstance(a, Forage) for a in plan.options)):
                raise
        if self.payee == c.people.owner(body):
            raise ValueError("pay a separate account for freight")

    def prompt(self, c, owner):
        try:
            lot = c.harvest.lot(self.stock)
            if lot.crop != self.crop or not lot.quantity or c.people.owner(lot.holder) != owner:
                return ""
        except KeyError:
            return ""
        return super(Haul, self).prompt(c, owner)

    def claims(self, c, body, place):
        claims = (*super(Haul, self).claims(c, body, place), f"lot/{self.stock}")
        if self.fee:
            claims += (f"account/{c.people.owner(body)}", f"account/{self.payee}")
        return claims

    def _journey(self, c, body, place, protected):
        # Freshness is tested at departure below, not at the end of the journey.
        lot = c.harvest._check(self.stock, self.quantity, discard=True)
        if (lot.holder, lot.crop, lot.place) != (body, self.crop, place):
            raise ValueError("Take only this traveller's own local goods.")
        route = c.atlas.route(self.route)
        crop = c.harvest.crop(self.crop)
        if set(crop.hazards).intersection(route.excludes):
            raise ValueError("The route excludes this cargo.")
        if route.capacity is not None and crop.weight is None:
            raise ValueError("A limited crossing needs a measured cargo weight.")
        if self.fee:
            if self.payee in protected:
                raise ValueError("The recipient must decide whether to accept this fee.")
            if issue := _purse(c, c.people.owner(body), protected, self.fee, self.keep):
                raise ValueError(issue)

        base = self.load
        if self.trek:
            base = max(base, c.expeditions.traveller(self.trek, body).load)
        loaded = replace(self, load=base + (crop.weight or 1) * self.quantity)
        leg, load = Traverse._journey(loaded, c, body, place, protected)
        world = c.atlas.place(place).world
        since = c.harvest.history(self.stock)[-1].when
        if lot.store:
            since = max(since, c.harvest._unlocked.get(lot.store, since))
        if c.history.reading_at(world, since) > leg.arrival - self.minutes:
            raise ValueError("The cargo was not available for the whole journey.")
        if lot.expires is not None and lot.expires <= leg.departure:
            raise ValueError("The goods spoiled before departure.")
        return leg, load

    def succeeds(self, c):
        return self.loss < self.quantity and not c.harvest.spoiled(self.stock)

    def apply(self, c, body, place, key, reason):
        key, reason = c.harvest._new(key), label(reason)
        travel = super(Haul, self).apply(c, body, place, key, reason)
        if self.fee:
            c.markets.pay(c.people.owner(body), self.payee, self.fee, reason)
        arrived = c.harvest._land(self.stock, key, self.destination, self.quantity, self.loss, reason)
        c.commerce._land(self.stock, key, self.quantity, self.loss, self.fee)
        state = "lost" if not arrived.quantity else "spoiled" if c.harvest.spoiled(key) else "fresh"
        return (f"{travel} Landed {arrived.quantity} of {self.quantity} from {self.stock} "
                f"as {key} ({state}). Paid {self.fee} copper in freight.")


ACTIONS = (Haul,)
