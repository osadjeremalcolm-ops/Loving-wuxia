"""XV.2–4 and XV.14. Independent purposes, shared provisions and simultaneous legs."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .geography import Leg, Number, _fields, label
from .harvest import _exact
from .identity import _Record
from .routes import minutes
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Trek(_Record):
    purpose: str
    rendezvous: str
    contact: str


@dataclass(frozen=True, slots=True)
class Traveller:
    """One body. Load includes personal kit. A share is daily demand on common food."""

    aim: str
    limit: str
    load: Number = 1
    share: Number = 1
    carried: bool = False
    agreement: str = ""

    def __post_init__(self):
        _fields(self, required=("aim", "limit"))
        if self.agreement != "":
            _fields(self, required=("agreement",))
        if type(self.carried) is not bool:
            raise TypeError("specify whether this body needs assistance")
        object.__setattr__(self, "load", minutes(self.load, "load", positive=True))
        object.__setattr__(self, "share", minutes(self.share, "share"))


@dataclass(frozen=True, slots=True)
class Manifest:
    """A single group moving together. Passengers use space but supply no propulsion."""

    route: str
    active: tuple[str, ...]
    passengers: tuple[str, ...] = ()
    packs: tuple[str, ...] = ()
    tags: tuple[str, ...] = ()
    speed: Number | None = None

    def __post_init__(self):
        _fields(self, required=("route",), names=("active", "passengers", "packs", "tags"))
        if not self.active:
            raise ValueError("someone must move the party")
        _distinct(self.bodies)
        _distinct(self.packs)
        if self.speed is not None:
            object.__setattr__(self, "speed", minutes(self.speed, "speed", positive=True))

    @property
    def bodies(self):
        return self.active + self.passengers


@dataclass(frozen=True, slots=True)
class PassageRecord:
    manifest: Manifest
    leg: Leg
    load: Fraction
    arrival: Fraction       # Reference time. Leg times use the route clock.
    reason: str


@dataclass(frozen=True, slots=True)
class Provision:
    units: int
    daily: Fraction
    expires: Fraction | None     # Local reading, exclusive

    @property
    def days(self):
        """Quantity alone, before future spoilage. None means no demand on this food."""
        return self.units / self.daily if self.daily else None


class Expeditions:
    def __init__(self, session):
        self._session = session
        self._treks = {}
        self._members = {}
        self._turns = {}
        self._results = {}
        self._boats = {}
        self._routes = {}

    def _log(self, *event):
        self._session._journal.append(["expedition", *event])

    def organise(self, key, plan: Trek):
        key = label(key)
        if key in self._treks or not isinstance(plan, Trek):
            raise ValueError("give a new expedition its own arrangements")
        self._treks[key] = plan
        self._members[key] = {}
        self._turns[key] = []
        self._log("organise", key, asdict(plan))

    def get(self, key):
        return self._treks[label(key)]

    def _consent(self, body, entry):
        c = self._session
        owner = c.people.owner(body)
        if entry.agreement and (owner not in c.social.proposal(entry.agreement).participants
                                or not c.social.agreed(entry.agreement)):
            raise ValueError("this arrangement lacks current agreement")

    def join(self, key, body, entry: Traveller):
        key, body = label(key), label(body)
        if not isinstance(entry, Traveller) or body in self._members[key]:
            raise ValueError("add the traveller only once")
        self._consent(body, entry)
        self._session.people._active(self._session.people.owner(body))
        self._session.atlas.position(body)
        self._members[key][body] = [(self._session.now, entry, "Joined")]
        self._log("join", key, body, asdict(entry))

    def revise(self, key, body, entry: Traveller, *, reason):
        """Record a changed condition or a newly negotiated role, retaining earlier terms."""
        key, body, reason = map(label, (key, body, reason))
        if not isinstance(entry, Traveller):
            raise TypeError("expected new terms for this traveller")
        history = self._members[key][body]
        self._consent(body, entry)
        self._session.people._active(self._session.people.owner(body))
        history.append((self._session.now, entry, reason))
        self._log("revise", key, body, asdict(entry), reason)

    def history(self, key, body):
        return tuple(self._members[label(key)][label(body)])

    def traveller(self, key, body):
        return self._members[label(key)][label(body)][-1][1]

    def at(self, key, place):
        """Party bodies present here. Distinct from permanent residents or camp rumours."""
        c = self._session
        place = label(place)
        c.atlas.place(place)
        found = []
        for body in self._members[label(key)]:
            try:
                owner = c.people.owner(body)
            except KeyError:
                continue
            if c.atlas.position(body) == place and c.people.experience(owner).state != "ended":
                found.append(body)
        return tuple(found)

    def outcome(self, key, body, result):
        """One person's success need not determine another's. No automatic announcements."""
        key, body, result = map(label, (key, body, result))
        self.traveller(key, body)
        self._results.setdefault((key, body), []).append((self._session.now, result))
        self._log("outcome", key, body, result)

    def results(self, key, body):
        return tuple(self._results.get((label(key), label(body)), ()))

    def provisions(self, key, pack, bodies) -> Provision:
        key, pack, bodies = label(key), label(pack), _distinct(bodies)
        h = self._session.harvest
        lot = h.lot(pack)
        if h.crop(lot.crop).unit != "daily portion" or lot.preparation is not None:
            raise ValueError("measure ordinary food in daily portions")
        if not bodies or not set(bodies) <= set(self.at(key, lot.place)):
            raise ValueError("only count expedition members beside these stores")
        share = sum((self.traveller(key, body).share for body in bodies), Fraction())
        return Provision(h.available(pack), share, lot.expires)

    def issue(self, key, pack, bodies, days, *, reason):
        """Issue whole units now. Marching and eating take their own time in the fiction."""
        key, pack, reason = map(label, (key, pack, reason))
        bodies, days = _distinct(bodies), minutes(days, positive=True)
        food = self.provisions(key, pack, bodies)
        needed = food.daily * days
        if not needed or needed.denominator != 1 or needed > food.units:
            raise ValueError("choose a positive whole issue within the accessible stock")
        result = self._session.harvest._use(pack, int(needed), reason)
        self._log("issue", key, pack, bodies, days, reason)
        return result

    def dedicate(self, vehicle, place, routes, *, pilot):
        """Tie one identified craft to its own directed legs, wherever its crew may go."""
        vehicle, place, pilot = map(label, (vehicle, place, pilot))
        routes = _distinct(routes)
        c = self._session
        c.people.owner(pilot)
        if vehicle in self._boats or not routes or any(r in self._routes for r in routes):
            raise ValueError("use a fresh vehicle and dedicated routes")
        roads = [c.atlas.route(r) for r in routes]
        world = c.atlas.place(place).world
        if (place not in {r.origin for r in roads}
                or any(c.atlas.place(r.origin).world != world for r in roads)):
            raise ValueError("place the craft on its own network")
        self._boats[vehicle] = (place, pilot)
        self._routes.update(dict.fromkeys(routes, vehicle))
        self._log("dedicate", vehicle, place, routes, pilot)

    def landing(self, vehicle):
        return self._boats[label(vehicle)][0]

    def vehicle(self, route):
        """A dedicated leg requires its own craft, crew and current landing."""
        return self._routes.get(label(route))

    def preview(self, key, manifest: Manifest) -> PassageRecord | None:
        """One local leg. None for an unavailable route, invalid manifests raise."""
        key = label(key)
        if not isinstance(manifest, Manifest):
            raise TypeError("supply a Manifest")
        c = self._session
        route = c.atlas.route(manifest.route)
        world = c.atlas.place(route.origin).world
        c.interiors._require(world)
        if manifest.route in self._routes:
            site, pilot = self._boats[self._routes[manifest.route]]
            if site != route.origin or pilot not in manifest.active:
                raise ValueError("the craft and pilot must be at this landing")
        if not set(manifest.bodies) <= set(self.at(key, route.origin)):
            raise ValueError("assemble these travellers at the departure point")
        load = Fraction()
        for body in manifest.bodies:
            t = self.traveller(key, body)
            self._consent(body, t)
            load += t.load
            if body in manifest.active:
                if t.carried:
                    raise ValueError("this traveller needs a carrier")
                c.people._check_travel(body)
            elif set(route.excludes).intersection(c.people.body(body).travel_tags):
                return None
        for pack in manifest.packs:
            lot = c.harvest.lot(pack)
            c.harvest._check(pack, lot.quantity)
            crop = c.harvest.crop(lot.crop)
            if (lot.place != route.origin or lot.holder not in manifest.bodies
                    or lot.store or lot.preparation or crop.weight is None):
                raise ValueError("carry loose, measured lots with their actual holders")
            if set(route.excludes).intersection(crop.hazards):
                return None
            load += lot.quantity * crop.weight
        speeds = {route.mode: manifest.speed} if manifest.speed is not None else None
        # Atlas.plan includes each actor's own remaining endurance and travel tags.
        for body in manifest.active:
            trip = c.atlas.plan(route.origin, route.destination, modes=(route.mode,),
                                actor=body, allowed_routes=(manifest.route,), load=load,
                                tags=manifest.tags, speeds=speeds)
            if trip is None:
                return None
        leg, = trip.legs
        arrival = c.now + c.reference_duration(world, leg.arrival - trip.start)
        return PassageRecord(manifest, leg, load, arrival, "")

    def passages(self, key):
        return tuple(self._turns[label(key)])

    def cross(self, key, *manifests, reason):
        """Begin independent, uninterrupted legs now, stopping at the last arrival."""
        key, reason = label(key), label(reason)
        if not manifests:
            raise ValueError("who is travelling?")
        c = self._session
        records = []
        for m in manifests:
            result = self.preview(key, m)
            if result is None:
                raise ValueError("this leg cannot carry its party under present conditions")
            records.append(replace(result, reason=reason))
        _distinct(b for m in manifests for b in m.bodies)
        _distinct(p for m in manifests for p in m.packs)
        _distinct(m.route for m in manifests)
        _distinct(self._routes[m.route] for m in manifests if m.route in self._routes)
        c.intervals.require_clear(max(r.arrival for r in records) - c.now)
        # Time advances only once for coincident legs. Earlier arrivals wait in place.
        for record in sorted(records, key=lambda r: r.arrival):
            m, leg = record.manifest, record.leg
            if record.arrival > c.now:
                c._advance(record.arrival - c.now)
            for body in m.active:
                c.atlas._spend_budget(body, leg.mode, leg.arrival - leg.departure)
            for body in m.bodies:
                c.atlas._locate(body, leg.destination)
            if m.route in self._routes:
                vehicle = self._routes[m.route]
                self._boats[vehicle] = (leg.destination, self._boats[vehicle][1])
            for pack in m.packs:
                lot = replace(c.harvest.lot(pack), place=leg.destination)
                c.harvest._record(pack, "carry", lot, reason)
            self._turns[key].append(record)
        self._log("cross", key, [asdict(m) for m in manifests], reason)
        return tuple(records)

    def _replay(self, event):
        match event:
            case ["organise", key, dict() as data]:
                self.organise(key, Trek(**data))
            case ["join", key, body, dict() as data]:
                entry = dict(data)
                for name in ("load", "share"):
                    entry[name] = _exact(entry[name])
                self.join(key, body, Traveller(**entry))
            case ["revise", key, body, dict() as data, reason]:
                entry = dict(data)
                for name in ("load", "share"):
                    entry[name] = _exact(entry[name])
                self.revise(key, body, Traveller(**entry), reason=reason)
            case ["dedicate", vehicle, place, routes, pilot]:
                self.dedicate(vehicle, place, routes, pilot=pilot)
            case ["outcome", key, body, result]:
                self.outcome(key, body, result)
            case ["issue", key, pack, bodies, days, reason]:
                self.issue(key, pack, bodies, _exact(days), reason=reason)
            case ["cross", key, list() as groups, reason]:
                if not all(isinstance(m, dict) for m in groups):
                    raise ValueError("expected one manifest per group")
                self.cross(key, *(Manifest(**dict(m, speed=_exact(m["speed"])))
                                  for m in groups), reason=reason)
            case _:
                raise ValueError("unknown expedition event")
