"""Body-local, directed passages. A working route is evidence, never a realm award."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass
from fractions import Fraction

from .geography import Number, _fields, _labels, label
from .routes import minutes


@dataclass(frozen=True, slots=True)
class Restriction:
    """What can still pass in spite of a specific problem."""

    kind: str
    limit: Number
    remaining: str
    aggravation: str
    care: str
    sign: str

    def __post_init__(self):
        _fields(self, required=("kind", "remaining", "aggravation", "care", "sign"))
        if self.kind not in ("fatigue", "restriction", "injury", "change"):
            raise ValueError("unknown restriction")
        object.__setattr__(self, "limit", minutes(self.limit, "remaining throughput"))


@dataclass(frozen=True, slots=True)
class Channel:
    """One passage in the local diagram, or an external means of release."""

    start: str
    end: str
    capacity: Number
    use: str
    opening: str = "closed"
    rhythm: str = ""
    traits: tuple[str, ...] = ()
    gifts: tuple[str, ...] = ()
    requires: tuple[str, ...] = ()
    conflicts: tuple[tuple[str, str], ...] = ()
    restriction: Restriction | None = None
    supply: str | None = None
    responses: tuple[str, ...] = ()

    def __post_init__(self):
        _fields(self, required=("start", "end", "use", "opening"),
                names=("traits", "gifts", "requires", "responses"))
        if self.opening not in ("closed", "assisted", "independent", "external"):
            raise ValueError("unknown opening")
        object.__setattr__(self, "capacity", minutes(self.capacity, "capacity"))
        if not isinstance(self.rhythm, str):
            raise TypeError("expected a description of the rhythm")
        if self.restriction is not None and (not isinstance(self.restriction, Restriction)
                                             or self.restriction.limit > self.capacity):
            raise ValueError("restriction cannot exceed capacity")
        if self.supply is not None:
            object.__setattr__(self, "supply", label(self.supply))
        if isinstance(self.conflicts, (str, bytes, Mapping)):
            raise TypeError("expected a collection of conflicting pairs")
        pairs = tuple(_labels(pair) for pair in self.conflicts)
        if any(len(pair) != 2 or pair[0] == pair[1] for pair in pairs):
            raise ValueError("each conflict needs two different modes")
        object.__setattr__(self, "conflicts", pairs)

    @property
    def limit(self):
        return self.restriction.limit if self.restriction else self.capacity


@dataclass(frozen=True, slots=True)
class Current:
    """One simultaneous demand. Its load crosses every named passage in order."""

    path: tuple[str, ...]
    load: Number
    mode: str = "steady"
    art: str | None = None

    def __post_init__(self):
        if not isinstance(self.path, (tuple, list)):
            raise TypeError("expected an ordered list or tuple of passages")
        _fields(self, required=("mode",), names=("path",))
        if not self.path:
            raise ValueError("name at least one passage")
        object.__setattr__(self, "load", minutes(self.load, "load", positive=True))
        if self.art is not None:
            object.__setattr__(self, "art", label(self.art))


@dataclass(frozen=True, slots=True)
class ChannelChange:
    when: Fraction
    channel: Channel
    reason: str


@dataclass(frozen=True, slots=True)
class Openings:
    independent: tuple[str, ...]
    assisted: tuple[str, ...]
    closed: tuple[str, ...]

    @property
    def total(self):
        return len(self.independent) + len(self.assisted) + len(self.closed)


@dataclass(frozen=True, slots=True)
class Circulation:
    when: Fraction
    currents: tuple[Current, ...]
    loads: tuple[tuple[str, Fraction], ...]
    costs: tuple[tuple[str, Fraction], ...]
    assisted: tuple[str, ...]
    loops: tuple[int, ...]
    issues: tuple[str, ...]

    @property
    def possible(self):
        return not self.issues


@dataclass(frozen=True, slots=True)
class ChannelUse:
    owner: str
    flow: Circulation
    reason: str
    guide: str | None
    conditions: tuple[str, ...]


def _number(value):
    if not isinstance(value, str):
        raise ValueError("expected an exact quantity")
    return Fraction(value)


def _costs(costs):
    if costs is None:
        return {}
    if not isinstance(costs, Mapping):
        raise TypeError("expected a mapping of reserves to quantities")
    result = {label(key): minutes(n, "cost") for key, n in costs.items()}
    if len(result) != len(costs):
        raise ValueError("duplicate source")
    return result


class Channels:
    def __init__(self, session):
        self._session = session
        self._roads: dict[str, dict[str, list[ChannelChange]]] = {}
        self._uses: dict[str, list[ChannelUse]] = {}

    def set(self, body: str, key: str, channel: Channel, *, reason: str) -> None:
        """Register or revise a single connection. Keep earlier limitations on file."""
        body, key, reason = map(label, (body, key, reason))
        self._session.people.owner(body)
        if not isinstance(channel, Channel):
            raise TypeError("expected a Channel")
        change = ChannelChange(self._session.now, channel, reason)
        self._roads.setdefault(body, {}).setdefault(key, []).append(change)
        self._session._journal.append(["channel", "set", body, key, asdict(channel), reason])

    def history(self, body: str, key: str) -> tuple[ChannelChange, ...]:
        return tuple(self._roads[body][key])

    def get(self, body: str, key: str) -> Channel:
        return self._roads[body][key][-1].channel

    def uses(self, body: str) -> tuple[ChannelUse, ...]:
        return tuple(self._uses.get(body, ()))

    def openings(self, body: str, keys=None) -> Openings:
        """Count established openings on a diagram, regardless of today's fatigue."""
        self._session.people.owner(body)
        names = self._roads.get(body, {}) if keys is None else dict.fromkeys(_labels(keys))
        groups = {"independent": [], "assisted": [], "closed": []}
        for key in names:
            state = self.get(body, key).opening
            if state in groups:
                groups[state].append(key)
        return Openings(*(tuple(group) for group in groups.values()))

    def _guide(self, body, guide):
        if guide is None:
            return False
        c = self._session
        life = c.people._active(guide)
        site = c.atlas.position(body)
        return (guide != c.people.owner(body)
                and any(c.atlas.position(b) == site for b in life.mind.focus))

    def preview(self, body: str, currents, *, conditions=(), guide=None,
                costs=None, consequence=None) -> Circulation:
        """Check a simultaneous use without changing the body, clock or journal."""
        c = self._session
        body = label(body)
        owner = c.people.owner(body)
        if not c.people._active(owner).mind.can_direct(body):
            raise ValueError("body cannot be directed")
        currents, conditions = tuple(currents), _labels(conditions)
        if not currents or not all(isinstance(item, Current) for item in currents):
            raise ValueError("supply one or more currents")
        if consequence is not None:
            consequence = label(consequence)
        guided = self._guide(body, None if guide is None else label(guide))
        charges = _costs(costs)
        loads, modes = {}, {}
        issues, assisted, loops = [], [], []
        if guide is not None and not guided:
            issues.append("the named guide must be a different person present here")
        for index, item in enumerate(currents):
            if item.art is not None:
                application = c.martial.assess(body, item.art, conditions=conditions)
                if not application.possible:
                    issues.append(f"{item.art} lacks a prerequisite")
            prior = None
            for key in item.path:
                road = self.get(body, key)
                if prior is not None and prior.end != road.start:
                    issues.append(f"no connection from {prior.end} to {road.start} at {key}")
                prior = road
                loads[key] = loads.get(key, 0) + item.load
                modes.setdefault(key, set()).add(item.mode)
            if prior.end == self.get(body, item.path[0]).start:
                loops.append(index)

        traits = c.people.body(body).traits
        expressions = c.gifts.expressions(body)
        responses = c.roots.responses(body)
        supplies = set()
        for key, amount in loads.items():
            road = self.get(body, key)
            if road.opening == "closed":
                issues.append(f"{key} is closed")
            elif road.opening == "assisted":
                assisted.append(key)
                if not guided:
                    issues.append(f"{key} needs a guide here")
            if amount > road.limit:
                issues.append(f"{key} can carry {road.limit}, asked for {amount}")
            for required, present in ((road.traits, traits), (road.gifts, expressions),
                                      (road.responses, responses),
                                      (road.requires, conditions)):
                issues.extend(f"{key} needs {name}" for name in required if name not in present)
            for a, b in road.conflicts:
                if a in modes[key] and b in modes[key]:
                    issues.append(f"{a} and {b} interfere at {key}")
            if road.supply:
                supplies.add(road.supply)
        # A disposable support used by several currents is spent once in this use.
        for name in sorted(supplies):
            if name in charges:
                raise ValueError("a built-in supply is already counted")
            if name == "qi" and c.energy.tracked(body):
                # One current passes through a chain of meridians. Separate currents add.
                charges[name] = sum(item.load for item in currents
                                    if any(self.get(body, k).supply == "qi" for k in item.path))
            else:
                charges[name] = Fraction(1)
        if consequence is not None and not any(charges.values()):
            raise ValueError("a spending consequence requires a positive cost")
        if charges:
            try:
                c.reserves.check(body, charges, consequence=consequence)
            except ValueError as exc:
                issues.append(str(exc))
        return Circulation(c.now, currents, tuple(loads.items()), tuple(charges.items()),
                           tuple(assisted), tuple(loops) if not issues else (), tuple(issues))

    def use(self, body: str, currents, *, reason: str, conditions=(), guide=None,
            costs=None, consequence=None) -> Circulation:
        """Commit only a verified circulation. The GM resolves its external effects."""
        c = self._session
        body, reason = label(body), label(reason)
        conditions, costs = _labels(conditions), _costs(costs)
        guide = None if guide is None else label(guide)
        consequence = None if consequence is None else label(consequence)
        flow = self.preview(body, currents, conditions=conditions, guide=guide,
                            costs=costs, consequence=consequence)
        if not flow.possible:
            raise ValueError(", ".join(flow.issues))
        event = ["channel", "use", body, [asdict(x) for x in flow.currents],
                 reason, conditions, guide, costs, consequence]
        entry = ChannelUse(c.people.owner(body), flow, reason, guide, conditions)
        if flow.costs:
            c.reserves._spend(body, dict(flow.costs), reason=reason, consequence=consequence)
        self._uses.setdefault(body, []).append(entry)
        c._journal.append(event)
        return flow

    def _replay(self, event):
        match event:
            case ["set", body, key, dict() as fields, reason]:
                data = dict(fields, capacity=_number(fields["capacity"]))
                if data.get("restriction") is not None:
                    limit = data["restriction"]
                    data["restriction"] = Restriction(**dict(limit, limit=_number(limit["limit"])))
                self.set(body, key, Channel(**data), reason=reason)
            case ["use", body, list() as currents, reason, conditions, guide,
                  dict() as costs, consequence]:
                paths = [Current(**dict(d, load=_number(d["load"]))) for d in currents]
                self.use(body, paths, reason=reason, conditions=conditions, guide=guide,
                         costs={k: _number(v) for k, v in costs.items()}, consequence=consequence)
            case _:
                raise ValueError("unknown channel event")
