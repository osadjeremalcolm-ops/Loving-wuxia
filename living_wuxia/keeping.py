"""XVII.1, 13–14. A borrowed object stays the same market good on every bank."""

from dataclasses import dataclass, replace
from fractions import Fraction

from .geography import Leg, _labels, label
from .harvest import _count, _exact
from .routes import minutes
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Loan:
    """A record of the agreement and eventual return. The Ware owns current custody."""

    when: Fraction
    owner: str
    borrower: str
    origin: str
    condition: str
    terms: str
    clock: str
    before: Fraction | None
    returned: Fraction | None = None
    local_return: Fraction | None = None
    destination: str | None = None
    evidence: str | None = None
    received_condition: str | None = None

    @property
    def on_time(self):
        if self.before is not None and self.local_return is not None:
            return self.local_return < self.before
        return None


class Keeping:
    """Permission to carry an item does not confer title or a power to sell."""

    def __init__(self, session):
        self._session = session
        self._loans: dict[str, list[Loan]] = {}

    def history(self, key) -> tuple[Loan, ...]:
        return tuple(self._loans.get(label(key), ()))

    def current(self, key) -> Loan | None:
        rows = self._loans.get(label(key))
        if rows and rows[-1].returned is None:
            return rows[-1]
        return None

    def _can_carry(self, key, person, owner):
        row = self.current(key)
        return person == (row.borrower if row else owner)

    def entrust(self, key, lender, carrier, *, terms, before=None) -> Loan:
        """Give the item to a named carrier. Deadline uses the lending site's clock."""
        key, lender, carrier, terms = map(label, (key, lender, carrier, terms))
        c = self._session
        market = c.markets
        item = market._held(key, lender)
        person = market._local(carrier, item.place)
        if (self.current(key) or market.listing(key) or person == item.owner
                or c.people.owner(lender) != item.owner):
            raise ValueError("expected an unlisted good, its owner and another borrower")
        clock = c.atlas.place(item.place).world
        if before is not None:
            before = minutes(before)
            if before <= c.reading(clock):
                raise ValueError("agree a future deadline on the lender's clock")
        loan = Loan(c.now, item.owner, person, item.place, item.condition, terms, clock, before)
        self._loans.setdefault(key, []).append(loan)
        market._place_ware(key, replace(item, holder=carrier))
        c._journal.append(["keeping", "entrust", key, lender, carrier, terms, before])
        return loan

    def restore(self, key, carrier, recipient, *, evidence) -> Loan:
        """Physically return a good. Record a late or damaged return as it happened."""
        key, carrier, recipient, evidence = map(label, (key, carrier, recipient, evidence))
        c, old = self._session, self.current(key)
        market = c.markets
        item = market._held(key, carrier)
        if (not old or market.listing(key) or old.owner != item.owner
                or old.borrower != c.people.owner(carrier)
                or market._local(recipient, item.place) != item.owner):
            raise ValueError("return the same article to its owner")
        row = replace(old, returned=c.now, local_return=c.reading(old.clock),
                      destination=item.place, evidence=evidence, received_condition=item.condition)
        self._loans[key][-1] = row
        market._place_ware(key, replace(item, holder=recipient))
        c._journal.append(["keeping", "restore", key, carrier, recipient, evidence])
        return row

    def travel(self, body, leg: Leg, goods, *, reason, fare=0, payee=None,
               tags=(), speeds=None, limits=None):
        """One ordinary Atlas leg. Wait, pay at boarding and move declared goods once.

        Each named item occupies one load unit. Use an expedition for a dedicated
        vehicle. A scheduled interruption before arrival needs its own resolution.
        """
        body, reason = label(body), label(reason)
        goods, tags = _distinct(goods), _labels(tags)
        c = self._session
        trip, due = self.preview(body, leg, goods, fare=fare, payee=payee,
                                 tags=tags, speeds=speeds, limits=limits)
        # Atlas charges time aboard and any movement budget. Pay only on departure.
        c.advance(c.reference_duration(trip.world, leg.departure - trip.start))
        if fare:
            c.markets.pay(c.people.owner(body), payee, fare, reason)
        c.atlas.travel(body, leg, tags=tags, speeds=speeds, limits=limits, load=len(goods))
        self._arrive(body, leg.route, goods, reason)
        return due

    def preview(self, body, leg: Leg, goods, *, fare=0, payee=None,
                tags=(), speeds=None, limits=None):
        """Validate a loaded crossing and return the plan and questions due at arrival."""
        body, goods = label(body), _distinct(goods)
        if not goods or not isinstance(leg, Leg) or leg.origin == leg.destination:
            raise ValueError("name the carried goods and one leg to another site")
        c = self._session
        atlas, market = c.atlas, c.markets
        person = market._local(body, leg.origin)
        for key in goods:
            item = market._held(key, body)
            if market.listing(key) or not self._can_carry(key, person, item.owner):
                raise ValueError("an item cannot travel with this person")
        _count(fare, zero=True)
        if fare:
            payee = label(payee)
            market._check(person, payee, fare)
        elif payee is not None:
            raise ValueError("name a recipient only for an actual fare")
        if c.intervals.current() is not None or c.expeditions.vehicle(leg.route) is not None:
            raise ValueError("settle the current activity or use the dedicated craft")
        options = dict(actor=body, load=len(goods), tags=tags, speeds=speeds, limits=limits)
        trip = atlas.plan(leg.origin, leg.destination, modes=(leg.mode,),
                          allowed_routes=(leg.route,), **options)
        if not trip or trip.legs != (leg,):
            raise ValueError("the trip has changed, check the live route")
        duration = c.reference_duration(trip.world, leg.arrival - trip.start)
        delay, due = c.intervals.intersections(duration)
        if delay < duration:
            raise ValueError("settle an earlier event before committing this leg")
        return trip, due

    def _arrive(self, body, route, goods, reason):
        """Close the entire load immediately after its crossing. No later add-ons."""
        c = self._session
        body, route, reason = map(label, (body, route, reason))
        road, goods = c.atlas.route(route), _distinct(goods)
        person = c.markets._local(body, road.destination)
        movement = ["atlas", "locate", body, road.destination, f"Travelled by {route}"]
        if (not goods or c._journal[-1:] != [movement]
                or c.atlas.previous_position(body) != road.origin
                or road.origin == road.destination
                or (road.capacity is not None and len(goods) > road.capacity)):
            raise ValueError("use one load immediately after its journey")
        moved = {}
        for key in goods:
            item = c.markets.ware(key)
            if (item.holder != body or item.place != road.origin or c.markets.listing(key)
                    or not self._can_carry(key, person, item.owner)):
                raise ValueError("goods must have started on this journey with the carrier")
            moved[key] = replace(item, place=road.destination)
        for key, item in moved.items():
            c.markets._place_ware(key, item)
        c._journal.append(["keeping", "arrive", body, route, goods, reason])

    def _replay(self, event):
        match event:
            case ["arrive", body, route, goods, reason]:
                self._arrive(body, route, goods, reason)
            case ["entrust", key, lender, carrier, terms, before]:
                self.entrust(key, lender, carrier, terms=terms, before=_exact(before))
            case ["restore", key, carrier, recipient, evidence]:
                self.restore(key, carrier, recipient, evidence=evidence)
            case _:
                raise ValueError("invalid custody event")
