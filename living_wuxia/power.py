"""Scale VI. Measured uses of a particular body under established conditions.

The reference supplies comparisons. The keeper chooses the demonstrated
method, its source and costs. Time to reach a mark never settles a contest.
"""

from dataclasses import asdict, dataclass
from fractions import Fraction
from types import MappingProxyType

from .channels import _costs
from .geography import Leg, label
from .kinetics import kinetics, transit_minutes
from .reach import reach
from .realms import realm
from .reserves import _exact
from .routes import minutes
from .training import _distinct


STAGES = MappingProxyType({"newly advanced": (40, 65), "early": (60, 85),
                           "middle": (85, 120), "late": (120, 180), "peak": (180, 300)})
_MINOR = ("Experience, technique, compatibility, condition and equipment matter.",
          "A meaningful difference that a good answer can overcome.",
          "A considerable disadvantage within the realm.",
          "Difficult even for a gifted practitioner. Establish an outstanding advantage.")
_MAJOR = ("A serious disadvantage. Identify an exceptional advantage.",
          "An extraordinary result calls for substantial preparation, counters or circumstances.",
          "Look for an exceptional external advantage or a specific vulnerability.",
          "A direct victory is highly unlikely without a means of bypassing the difference.")
_RANGES = ("attack", "detail", "detection", "domain", "prepared")
_US = 60_000_000


def stage_band(stage, reference):
    """An optional comparison for ONE positive capability, never a blanket buff."""
    value = minutes(reference, "reference", positive=True)
    low, high = STAGES[label(stage)]
    return value * low / 100, value * high / 100


def opposition(first, second, *, first_stage="middle", second_stage="middle"):
    """Symmetric advice for the disadvantaged party. No roll or imposed winner."""
    difference = abs(realm(first).rank - realm(second).rank)
    # Newly advanced is the entry condition of Early, not a fifth minor stage.
    a, b = (max(0, tuple(STAGES).index(label(s)) - 1) for s in (first_stage, second_stage))
    return _MAJOR[min(4, difference) - 1] if difference else _MINOR[abs(a - b)]


def benchmark(rank, kind):
    """Reference interval in kg, km/h, microseconds or metres. None needs evidence."""
    row = kinetics(rank)
    if kind == "lift":
        return row.lift_kg
    if kind == "reinforced":
        return row.reinforced_kg
    if kind in _RANGES or kind == "impact":
        return reach(rank).band(kind)
    fields = {"burst": row.burst_kmh, "sustained": row.sustained_kmh, "reaction": row.reaction_us}
    if kind not in fields:
        raise ValueError("unknown measure")
    value = fields[kind]
    return None if value is None else (value, value)


@dataclass(frozen=True, slots=True)
class Measure:
    body: str
    owner: str
    rank: int
    stage: str
    kind: str
    value: Fraction
    basis: str
    function: str | None
    costs: tuple[tuple[str, Fraction], ...]
    uses: tuple[str, ...]
    burst_m: Fraction | None
    mode: str | None
    attainment: int
    form: int
    support_world: str | None = None


@dataclass(frozen=True, slots=True)
class Race:
    """Both courses are completed. A positive margin puts the responder there first."""
    first_us: Fraction
    response_us: Fraction
    warning_us: Fraction
    reaction_us: Fraction

    @property
    def margin_us(self):
        return self.warning_us + self.first_us - self.reaction_us - self.response_us

    @property
    def elapsed_us(self):
        return max(self.warning_us + self.first_us, self.reaction_us + self.response_us)


@dataclass(frozen=True, slots=True)
class Exertion:
    when: Fraction
    method: str
    demand: Fraction
    radius_m: Fraction
    result: str


class Power:
    def __init__(self, session):
        self._session = session
        self._measures = {}
        self._races = {}
        self._uses = {}

    def _log(self, *fields):
        self._session._journal.append(["power", *fields])

    def calibrate(self, key, body, kind, *, basis, value=None, function=None,
                  costs=None, uses=(), burst_m=None, stage="middle", mode=None,
                  support_world=None):
        """Adopt a demonstrated value, or explicitly accept the lower reference.

        A key records one method. The stage is descriptive. Faster specialists
        and weaker practitioners can use their own evidence at every rank.
        Name a support world only when this method needs that living source.
        """
        key, body, kind, basis, stage = map(label, (key, body, kind, basis, stage))
        if key in self._measures or stage not in STAGES:
            raise ValueError("use a fresh method and a known stage")
        c = self._session
        c.reserves._body(body)
        owner = c.people.owner(body)
        rank = c.progression.get(owner).rank
        band = benchmark(rank, kind)
        if value is None:
            if band is None:
                raise ValueError("establish this method's individual measurement")
            value = band[0]
        value = minutes(value, kind, positive=kind not in _RANGES)
        if function is not None:
            function = label(function)
            c.progression.available_until(owner, function)
        if (kind == "burst") != (burst_m is not None):
            raise ValueError("only a combat burst requires a demonstrated distance")
        if burst_m is not None:
            burst_m = minutes(burst_m, "burst distance", positive=True)
        if (kind == "sustained") != (mode is not None):
            raise ValueError("bind a sustained speed to a travel mode")
        if mode is not None:
            mode = label(mode)
            if function is None:
                raise ValueError("name the function that enables this route")
        costs, uses = _costs(costs), _distinct(uses)
        if kind == "reaction" and costs:
            raise ValueError("charge the response move for deliberate expenditure")
        if kind == "impact" and (not any(costs.values()) or function is None):
            raise ValueError("a broad release needs a demonstrated function and active cost")
        if kind == "reinforced" and (not any(costs.values()) or function is None):
            raise ValueError("a reinforced lift needs a working method and its active cost")
        if support_world is not None:
            support_world = label(support_world)
            if not c.cosmos.supported(support_world):
                raise ValueError("this method needs a working source")
        entry = Measure(body, owner, rank, stage, kind, value, basis, function, tuple(costs.items()),
                        uses, burst_m, mode, len(c.progression.history(owner)),
                        len(c.people.body_history(body)), support_world)
        self._measures[key] = entry
        source = () if support_world is None else (support_world,)
        self._log("calibrate", key, body, kind, basis, value, function, costs, uses,
                  burst_m, stage, mode, *source)
        return entry

    def get(self, key):
        return self._measures[label(key)]

    def _ready(self, key, *, duration=0, consequence=None):
        m, c = self.get(key), self._session
        if (c.people.owner(m.body) != m.owner or len(c.progression.history(m.owner)) != m.attainment
                or len(c.people.body_history(m.body)) != m.form):
            raise ValueError("reassess the method after a change of body or attainment")
        uses = (m.kind, *m.uses) + tuple(v for v in (m.function, m.mode) if v)
        c.endurance.require(m.body, *dict.fromkeys(uses))
        if not c.interiors.active(c.atlas.place(c.atlas.position(m.body)).world):
            raise ValueError("the world is no longer accessible")
        if m.support_world is not None and not c.cosmos.supported(m.support_world):
            raise ValueError("the method has lost its supporting world")
        if m.function:
            until = c.progression.available_until(m.owner, m.function)
            if until is not None and until < c.now + duration:
                raise ValueError("the borrowed function expires during the effort")
        c.reserves.check(m.body, dict(m.costs), consequence=consequence)
        return m

    def _duration(self, body, local):
        c = self._session
        world = c.atlas.place(c.atlas.position(body)).world
        duration = c.reference_duration(world, local)
        c.intervals.require_clear(duration)
        return duration

    def footprint(self, key, distance_m, *, radius_m=0):
        """Geometric coverage only. No free observations or target knowledge."""
        m = self.get(key)
        return reach(m.rank).assess(m.kind, distance_m, radius_m=radius_m, limit_m=m.value)

    def at_place(self, key, place, *, radius_m=0):
        """Measure a surveyed separation on the same surface."""
        c = self._session
        origin = c.atlas.position(self.get(key).body)
        return self.footprint(key, c.surface.course_distance(origin, place) * 1000, radius_m=radius_m)

    def check(self, key, demand, *, radius_m=0, consequence=None):
        """Verify a single release or lift. Reach applies to the whole requested area."""
        m = self._ready(key, consequence=consequence)
        demand, radius_m = minutes(demand, "demand"), minutes(radius_m, "radius")
        if m.kind in ("lift", "reinforced"):
            if radius_m or not demand or demand > m.value:
                raise ValueError("supply a supported positive load in kg")
        elif m.kind == "impact":
            if radius_m or not demand or demand > m.value:
                raise ValueError("establish a positive physical impact radius within the demonstrated limit")
        elif m.kind in _RANGES:
            if self.footprint(key, demand, radius_m=radius_m).at_high != "full":
                raise ValueError("the established reach cannot cover the whole request")
        else:
            raise ValueError("use a timed movement for speed or reaction")
        return m

    def exert(self, use, key, demand, *, result, radius_m=0, consequence=None):
        """Pay once for an adjudicated discrete effort. Results stay private."""
        use, key, result = map(label, (use, key, result))
        if use in self._uses:
            raise ValueError("already accounted for")
        if consequence is not None:
            consequence = label(consequence)
        m = self.check(key, demand, radius_m=radius_m, consequence=consequence)
        row = Exertion(self._session.now, key, Fraction(demand), Fraction(radius_m), result)
        self._session.reserves._spend(m.body, dict(m.costs), reason=result, consequence=consequence)
        self._uses[use] = row
        self._log("exert", use, key, row.demand, row.radius_m, result, consequence)
        return row

    def invoke(self, use, key, art, distance_m, *, target, result, radius_m=0,
               conditions=(), duration=0, consequence=None):
        """Apply a measured reach to a learned art. Arts owns the one activation."""
        m = self.get(key)
        c = self._session
        if (m.kind not in _RANGES or not m.function or
                m.function not in c.arts.ability(art).functions):
            raise ValueError("use a range established for this art's function")
        self.check(key, distance_m, radius_m=radius_m, consequence=consequence)
        return c.arts.invoke(use, art, m.body, target=target, result=result,
                             conditions=conditions, costs=dict(m.costs), duration=duration,
                             consequence=consequence)

    def exertion(self, use):
        return self._uses[label(use)]

    def preview_race(self, first, response, reaction, *, first_m, response_m, warning_us=0):
        """Time an observed cue and two short approaches within one scene."""
        a, b, r = (self.get(k) for k in (first, response, reaction))
        c = self._session
        if (a.kind, b.kind, r.kind) != ("burst", "burst", "reaction"):
            raise ValueError("use two bursts and the responder's reaction")
        if (a.owner == b.owner or b.body != r.body or
                c.atlas.position(a.body) != c.atlas.position(b.body)):
            raise ValueError("use two distinct participants at the same site")
        first_m = minutes(first_m, "first course", positive=True)
        response_m = minutes(response_m, "response course", positive=True)
        if first_m > a.burst_m or response_m > b.burst_m:
            raise ValueError("the distance exceeds demonstrated burst travel")
        race = Race(transit_minutes(first_m, a.value) * _US,
                    transit_minutes(response_m, b.value) * _US,
                    minutes(warning_us, "prior warning"), r.value)
        elapsed = self._duration(a.body, race.elapsed_us / _US)
        for key, end in ((first, race.warning_us + race.first_us),
                         (response, race.reaction_us + race.response_us), (reaction, r.value)):
            self._ready(key, duration=elapsed * end / race.elapsed_us)
        return race

    def race(self, key, first, response, reaction, *, first_m, response_m, evidence,
             warning_us=0, bout=None):
        """Commit both courses at one clock reading. The next action stays open."""
        key, first, response, reaction, evidence = map(label, (key, first, response, reaction, evidence))
        if key in self._races:
            raise ValueError("movement already resolved")
        race = self.preview_race(first, response, reaction, first_m=first_m,
                                 response_m=response_m, warning_us=warning_us)
        a, b, c = self.get(first), self.get(response), self._session
        duration = self._duration(a.body, race.elapsed_us / _US)
        if bout is not None:
            bout = label(bout)
            contest = c.bouts.get(bout)
            if set(contest.parties[:2]) != {a.owner, b.owner}:
                raise ValueError("the entrants differ from the bout")
            if not c.atlas.contains(contest.terms.place, c.atlas.position(a.body)):
                raise ValueError("the competing bodies must be at the venue")
            c.bouts._exchange(bout, "move", evidence, actor=None, position=None, witnesses=())
        for m in (a, b):
            c.reserves._spend(m.body, dict(m.costs), reason=evidence)
        c._advance(duration)
        self._races[key] = race
        self._log("race", key, first, response, reaction, Fraction(first_m), Fraction(response_m),
                  race.warning_us, evidence, bout, race.margin_us, race.elapsed_us)
        return race

    def race_result(self, key):
        return self._races[label(key)]

    def plan(self, key, route, *, tags=(), load=1):
        """Preview one existing, speed-based route, including delays and local budgets."""
        c, m = self._session, self._ready(key)
        route = label(route)
        road = c.atlas.route(route)
        if m.kind != "sustained" or m.mode != road.mode or road.duration is not None:
            raise ValueError("use sustained movement on a matching speed-based route")
        if c.expeditions.vehicle(route) is not None:
            raise ValueError("use the expedition manifest for dedicated transport")
        if c.atlas.position(m.body) != road.origin:
            raise ValueError("traveller is elsewhere")
        trip = c.atlas.plan(road.origin, road.destination, actor=m.body, modes=(m.mode,),
                            allowed_routes=(route,), speeds={m.mode: m.value}, tags=tags, load=load)
        if trip is not None:
            self._ready(key, duration=self._duration(m.body, trip.arrival - trip.start))
        return trip

    def travel(self, key, leg, *, tags=(), load=1):
        """Recheck the measured method, route, time and cost together on replay."""
        if not isinstance(leg, Leg):
            raise TypeError("expected one travel leg")
        key, tags, load = label(key), _distinct(tags), minutes(load, "load", positive=True)
        trip = self.plan(key, leg.route, tags=tags, load=load)
        if trip is None or trip.legs != (leg,):
            raise ValueError("route or clock changed, replan")
        m, c = self.get(key), self._session
        c.people._check_travel(m.body)
        elapsed = c.atlas._commit_leg(trip, record=False)
        if m.costs:
            c.reserves._spend(m.body, dict(m.costs), reason=f"{key} via {leg.route}")
        self._log("travel", key, m.body, asdict(leg), tags, load, dict(m.costs), elapsed)

    def _replay(self, event):
        match event:
            case ["calibrate", key, body, kind, basis, value, function, dict() as costs,
                  list() as uses, burst, stage, mode, *source] if len(source) <= 1:
                self.calibrate(key, body, kind, basis=basis, value=_exact(value), function=function,
                               costs={k: _exact(v) for k, v in costs.items()}, uses=uses,
                               burst_m=None if burst is None else _exact(burst), stage=stage, mode=mode,
                               support_world=label(source[0]) if source else None)
            case ["exert", use, key, demand, radius, result, consequence]:
                self.exert(use, key, _exact(demand), radius_m=_exact(radius), result=result,
                           consequence=consequence)
            case ["travel", key, body, dict() as fields, list() as tags, load, dict() as costs, elapsed]:
                m = self.get(key)
                if body != m.body or dict(m.costs) != {k: _exact(v) for k, v in costs.items()}:
                    raise ValueError("different traveller or cost on replay")
                data = fields.copy()
                for field in ("departure", "arrival"):
                    data[field] = _exact(data[field])
                start = self._session.now
                self.travel(key, Leg(**data), tags=tags, load=_exact(load))
                if self._session.now - start != _exact(elapsed):
                    raise ValueError("different travel time on replay")
            case ["race", key, first, response, reaction, a, b, warning, evidence, bout, margin, elapsed]:
                race = self.race(key, first, response, reaction, first_m=_exact(a), response_m=_exact(b),
                                 warning_us=_exact(warning), evidence=evidence, bout=bout)
                if (race.margin_us, race.elapsed_us) != (_exact(margin), _exact(elapsed)):
                    raise ValueError("movement timing differs from the saved result")
            case _:
                raise ValueError("unknown power event")
