"""Player actions settled inside the turn journal.

Binding fixes identities, never prices, stock, seats or time. Checks are pure,
including when repeated partway through a watch. The enclosing turn advances
the clock and pays effort. Only finish may commit the promised effects.
"""

from dataclasses import KW_ONLY, asdict, dataclass
from fractions import Fraction

from .background_careers import _course, _occupied
from .background_trade import Purchase
from .geography import Number, _fields, earliest, label
from .harvest import _count
from .routes import minutes
from .routines import Routine
from .training import _distinct


def _positive(value, name):
    if isinstance(value, str):  # Exact rational text in saves.
        value = Fraction(value)
    return minutes(value, name, positive=True)


def _same(expected, binding):
    if expected != tuple(binding):
        raise ValueError("The parties or terms no longer match this turn.")


def _free(c, owner, world, start, end):
    now = c.reading(world)
    if not start <= now <= end:
        raise ValueError("This action is outside its interval.")
    span = c.intervals.current()
    if span and span.person == owner and (span.world, span.start, span.until) != (world, start, end):
        raise ValueError("The interval no longer matches the authorised watch.")
    if any(book.busy(owner, world, start, end)
           for book in (c.calendar, c.rosters, c.districts, c.forces)):
        raise ValueError("The time conflicts with another commitment.")


def _attendance(c, event, routine):
    key = label(event)
    if key in c.calendar._versions:
        raise ValueError("This period has already been recorded.")
    c.calendar._validate(routine)
    return key, routine


@dataclass(frozen=True, slots=True)
class Buy(Purchase):
    """Pay a live whole-copper quote for a finite share, up to a total ceiling."""

    def bind(self, c, body):
        offer = c.services.quote(self.quote).service
        self.validate(c, body, offer.place)
        return (body, c.people.owner(body), c.people.owner(self.seller),
                offer.place, offer.what, c.harvest.lot(self.stock).crop)

    def check(self, c, body, binding):
        _same(self.bind(c, body), binding)
        owner, place = c.people.owner(body), c.atlas.position(body)
        c.harvest._present(body, place)
        c.endurance.require(body, "trade")
        if _occupied(c, owner, place, 0):
            raise ValueError("The buyer has a conflicting commitment.")
        if issue := self.blocked(c, body, place, c.background.protected() - {owner}):
            raise ValueError(issue)
        return Fraction()

    def finish(self, c, body, event, binding, *, start):
        self.check(c, body, binding)
        offer = c.services.quote(self.quote).service
        if start != c.reading(c.atlas.place(offer.place).world):
            raise ValueError("A purchase must use the current quote.")
        total = c.markets.buy(self.quote, body, self.seller, self.quantity,
                              stock=self.stock, share=c.harvest._new(event))
        return f"Bought {self.quantity} × {offer.what} for {total} copper.", "success"

    def record(self):
        return asdict(self)

    @classmethod
    def read(cls, record):
        return cls(**record)


@dataclass(frozen=True, slots=True)
class Practice:
    """One bout of work. Only keeper-approved gains and named steps are recorded."""

    course: str
    work: str
    minutes: Number
    conditions: str
    _: KW_ONLY
    retained: tuple[str, ...] = ()
    completed: tuple[str, ...] = ()
    guidance: str | None = None
    uses: tuple[str, ...] = ()
    site: str | None = None

    def __post_init__(self):
        _fields(self, required=("course", "work", "conditions"))
        object.__setattr__(self, "minutes", _positive(self.minutes, "minutes"))
        for field in ("retained", "completed", "uses"):
            object.__setattr__(self, field, _distinct(getattr(self, field)))
        for field in ("guidance", "site"):
            if getattr(self, field) is not None:
                _fields(self, required=(field,))

    def bind(self, c, body):
        course = _course(c, body, self.course)
        if self.site:
            c.atlas.place(self.site)
        if not set(self.completed).issubset(course.steps):
            raise ValueError("Choose named steps of this undertaking.")
        return body, course.person, self.course

    def _ready(self, c, body, place, start):
        course = _course(c, body, self.course)
        if course.blockers or not set(self.completed).issubset(course.remaining):
            raise ValueError("The work is obstructed or a step is already complete.")
        if course.target:
            target = c.progression.get(course.person).next_realm
            if not target or target.name != course.target or c.progression.pending(course.person):
                raise ValueError("The next realm or a pending ruling prevents this practice.")
        uses = dict.fromkeys(("practice", self.work, *self.uses))
        capable = c.endurance.usable_since(body, *uses)
        world = c.atlas.place(place).world
        since = max(capable, c.atlas.arrived(body), course._start()[0],
                    *(o.resolved or o.when for o in course.obstacles),
                    *(s.when for s in course.setbacks))
        elapsed = c.reading(world) - start
        if (c.history.reading_at(world, since) > start or
                not c.cultivation._practice_window(self.course, body, place, elapsed)):
            raise ValueError("The conditions for this exercise changed during practice.")

    def check(self, c, body, binding):
        world = c.atlas.place(c.atlas.position(body)).world
        self.validate(c, body, binding, start=c.reading(world))
        return self.minutes

    def validate(self, c, body, binding, *, start):
        _same(self.bind(c, body), binding)
        place = c.atlas.position(body)
        if self.site and self.site != place:
            raise ValueError("This exercise requires a different place.")
        c.harvest._present(body, place)
        _free(c, c.people.owner(body), c.atlas.place(place).world, start, start + self.minutes)
        self._ready(c, body, place, start)

    def _record(self, c, basis=""):
        conditions = self.conditions if not basis else f"{self.conditions} — {basis}"
        c.training.record(self.course, self.work, spent=self.minutes, conditions=conditions,
                          retained=self.retained, completed=self.completed, guidance=self.guidance)
        unit = "minute" if self.minutes == 1 else "minutes"
        return f"Practised {self.work} for {self.minutes} {unit}."

    def finish(self, c, body, event, binding, *, start):
        self.validate(c, body, binding, start=start)
        place = c.atlas.position(body)
        world = c.atlas.place(place).world
        if start + self.minutes != c.reading(world):
            raise ValueError("The full practice period has not elapsed.")
        attendance = _attendance(c, event, Routine(
            world, f"Practice of {self.work}", start, self.minutes, place=place,
            participants=(c.people.owner(body),)))
        result = self._record(c)
        c.calendar.add(*attendance)
        c.cultivation._worked(self.course, body, place, True)
        return result, "success"

    def record(self):
        return {**asdict(self), "minutes": str(self.minutes)}

    @classmethod
    def read(cls, record):
        return cls(**record)


@dataclass(frozen=True, slots=True)
class Travel:
    """One directed leg, with optional carried lots and compatible moving practice.

    The limit includes waiting. Load is the traveller's own load before adding
    cargo. Each (source, units) becomes a separate share at event/cargo/1, etc.
    A keeper must justify simultaneous work. No waiting time earns practice.
    """

    route: str
    _: KW_ONLY
    load: Number = 1
    speed: Number | None = None
    limit: Number | None = None
    practice: Practice | None = None
    basis: str = ""
    carry: tuple[tuple[str, int], ...] = ()

    def __post_init__(self):
        _fields(self, required=("route",))
        for field in ("load", "speed", "limit"):
            value = getattr(self, field)
            if field == "load" or value is not None:
                object.__setattr__(self, field, _positive(value, field))
        if self.practice is not None:
            if not isinstance(self.practice, Practice):
                raise TypeError("expected a Practice")
            if self.practice.site:
                raise ValueError("A fixed-site exercise cannot accompany a journey.")
            object.__setattr__(self, "basis", label(self.basis))
        elif self.basis != "":
            raise ValueError("A compatibility ruling needs an exercise.")
        cargo = tuple((label(key), _count(units)) for key, units in self.carry)
        if len({key for key, _ in cargo}) != len(cargo):
            raise ValueError("Combine quantities from the same lot.")
        object.__setattr__(self, "carry", cargo)

    def bind(self, c, body):
        route = c.atlas.route(self.route)
        if c.expeditions.vehicle(self.route) is not None:
            raise ValueError("A dedicated craft needs an expedition manifest.")
        if self.practice:
            self.practice.bind(c, body)
        return (body, c.people.owner(body), self.route, route.origin, route.destination,
                route.mode, c.atlas._world(route))

    def _load(self, c, body, route, world, start):
        load = self.load
        for key, units in self.carry:
            lot = c.harvest._check(key, units, discard=True)
            if (lot.holder, lot.place) != (body, route.origin):
                raise ValueError("Only carry your own local goods.")
            crop = c.harvest.crop(lot.crop)
            if set(crop.hazards).intersection(route.excludes):
                raise ValueError("The route excludes this cargo.")
            if route.capacity is not None and crop.weight is None:
                raise ValueError("A limited crossing needs a measured cargo weight.")
            since = c.harvest.history(key)[-1].when
            if lot.store:
                since = max(since, c.harvest._unlocked.get(lot.store, since))
            if c.history.reading_at(world, since) > start:
                raise ValueError("The goods were unavailable for part of the journey.")
            load += (crop.weight or 1) * units
        return load

    def _leg(self, c, body, binding, start):
        _same(self.bind(c, body), binding)
        atlas = c.atlas
        route = atlas.route(self.route)
        world = atlas._world(route)
        c.harvest._present(body, route.origin)
        uses = dict.fromkeys(("travel", route.mode, self.route))
        since = max(atlas.arrived(body), c.endurance.usable_since(body, *uses),
                    atlas._route_since[self.route], atlas._budget_since.get((body, route.mode), 0))
        if c.terrain.is_vertical(self.route):
            since = max(since, c.surface.point(route.origin).when,
                        c.surface.point(route.destination).when)
        if c.history.reading_at(world, since) > start:
            raise ValueError("The traveller, route or travel allowance changed during this leg.")
        load = self._load(c, body, route, world, start)
        trip = earliest(world, route.origin, route.destination, start,
                        ((self.route, route, atlas.conditions(self.route)),), modes=(route.mode,),
                        tags=c.people._travel_tags(body), limits=atlas.budgets(body), load=load,
                        speeds={route.mode: self.speed} if self.speed is not None else None)
        if trip is None or self.limit is not None and trip.arrival - start > self.limit:
            raise ValueError("No usable departure within the agreed limits.")
        leg, = trip.legs
        if route.departures and route.capacity is not None:
            if atlas._sailings.get((self.route, leg.departure), 0) + load > route.capacity:
                raise ValueError("That departure has insufficient remaining capacity.")
        _free(c, c.people.owner(body), world, start, leg.arrival)
        for source, _ in self.carry:
            expiry = c.harvest.lot(source).expires
            if expiry is not None and expiry <= leg.departure:
                raise ValueError("The goods spoil before departure.")
        if self.practice:
            if self.practice.minutes > leg.arrival - leg.departure:
                raise ValueError("Practice must fit within the moving part of the journey.")
            self.practice._ready(c, body, route.origin, start)
        return leg, load

    def check(self, c, body, binding):
        start = c.reading(c.atlas._world(c.atlas.route(self.route)))
        leg, _ = self._leg(c, body, binding, start)
        return leg.arrival - start

    def validate(self, c, body, binding, *, start):
        self._leg(c, body, binding, start)

    def finish(self, c, body, event, binding, *, start, location=""):
        _, load = self._leg(c, body, binding, start)
        leg = c.atlas._completed_leg(self.route, body, start, load, self.speed)
        destination = c.atlas.place(leg.destination)
        attendance = _attendance(c, event, Routine(
            destination.world, f"Travel to {destination.name}", start, leg.arrival - start,
            participants=(c.people.owner(body),)))
        shares = [c.harvest._new(f"{label(event)}/cargo/{i}")
                  for i in range(1, len(self.carry) + 1)]
        result = f"Arrived at {label(location)}." if location else "You arrive."
        if self.practice:
            # One attendance record covers both actions. Moving practice cannot
            # certify a location-specific crossing exercise at either endpoint.
            result += " " + self.practice._record(c, self.basis)
        c.calendar.add(*attendance)
        c.atlas._arrive(body, leg, load)
        for (source, units), share in zip(self.carry, shares):
            c.harvest._land(source, share, leg.destination, units, 0, "Carried on the journey")
            c.commerce._land(source, share, units, 0, 0)
            if c.harvest.spoiled(share):
                result += " Some goods spoiled in transit."
        if detail := c.exploration._arrive(body, self.route):
            result += "\n" + detail
        return result, "success"

    def record(self):
        data = asdict(self)
        for field in ("load", "speed", "limit"):
            if data[field] is not None:
                data[field] = str(data[field])
        if self.practice:
            data["practice"] = self.practice.record()
        return data

    @classmethod
    def read(cls, record):
        data = dict(record)
        if data.get("practice") is not None:
            data["practice"] = Practice.read(data["practice"])
        return cls(**data)
