"""Local geography. All distances are km and times are local minutes."""

from __future__ import annotations

from bisect import bisect_left
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from fractions import Fraction
from heapq import heappop, heappush
from itertools import count

from .routes import minutes

Number = int | Fraction


def label(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("expected nonempty text")
    return value.strip()


def _labels(values: Iterable[str]) -> tuple[str, ...]:
    if isinstance(values, (str, bytes, Mapping)):
        raise TypeError("expected a collection of names")
    return tuple(label(v) for v in values)


def _fields(obj, *, required=(), names=()) -> None:
    for key in required:
        object.__setattr__(obj, key, label(getattr(obj, key)))
    for key in names:
        object.__setattr__(obj, key, _labels(getattr(obj, key)))
    if not isinstance(getattr(obj, "description", ""), str):
        raise TypeError("description must be text")


@dataclass(frozen=True, slots=True)
class Place:
    world: str
    name: str
    parent: str | None = None
    aliases: tuple[str, ...] = ()
    elevation: int | None = None
    description: str = ""
    landmarks: tuple[str, ...] = ()

    def __post_init__(self):
        _fields(self, required=("world", "name"), names=("aliases", "landmarks"))
        if self.parent is not None:
            object.__setattr__(self, "parent", label(self.parent))
        if self.elevation is not None and type(self.elevation) is not int:
            raise TypeError("elevation must be signed integer metres")


@dataclass(frozen=True, slots=True)
class Claim:
    """An overlapping interest in a place. Does not determine the lawful winner."""
    place: str
    holder: str
    interest: str
    layer: str = "surface"
    description: str = ""

    def __post_init__(self):
        _fields(self, required=("place", "holder", "interest", "layer"))


@dataclass(frozen=True, slots=True)
class Conditions:
    closed: bool = False
    delay: Number = 0

    def __post_init__(self):
        if type(self.closed) is not bool:
            raise TypeError("closed must be a boolean")
        object.__setattr__(self, "delay", minutes(self.delay, "delay"))


@dataclass(frozen=True, slots=True)
class Environment:
    """A continuing local condition. Only the explicitly listed routes are affected."""
    place: str
    kind: str
    sign: str
    cause: str
    routes: tuple[str, ...] = ()
    closed: bool = False
    delay: Number = 0

    def __post_init__(self):
        _fields(self, required=("place", "kind", "sign", "cause"), names=("routes",))
        object.__setattr__(self, "delay", Conditions(self.closed, self.delay).delay)


@dataclass(frozen=True, slots=True)
class Route:
    """One directed leg. A missing duration requires a demonstrated speed."""
    origin: str
    destination: str
    mode: str = "walk"
    duration: Number | None = None
    distance: Number | None = None
    departures: tuple[Number, ...] = ()
    period: Number | None = None
    requires: tuple[str, ...] = ()
    excludes: tuple[str, ...] = ()
    capacity: Number | None = None
    description: str = ""

    def __post_init__(self):
        _fields(self, required=("origin", "destination", "mode"),
                names=("requires", "excludes"))
        if self.origin == self.destination:
            raise ValueError("a route needs distinct endpoints")
        if self.duration is None and self.distance is None:
            raise ValueError("supply a duration or distance")
        for key in ("duration", "distance", "period", "capacity"):
            value = getattr(self, key)
            if value is not None:
                object.__setattr__(self, key, minutes(value, key, positive=True))
        if set(self.requires).intersection(self.excludes):
            raise ValueError("contradictory travel requirements")
        if not isinstance(self.departures, (tuple, list)):
            raise TypeError("expected departure times")
        times = tuple(minutes(x, "departure") for x in self.departures)
        if (times != tuple(sorted(set(times))) or
                (self.period is not None and (not times or times[-1] >= self.period))):
            raise ValueError("departures must increase within a nonempty schedule")
        object.__setattr__(self, "departures", times)

    def next_departure(self, at: Number) -> Fraction | None:
        """Exact boarding counts. Without a period the listed sailings run once."""
        now = minutes(at)
        if not self.departures:
            return now
        offset = now % self.period if self.period else now
        i = bisect_left(self.departures, offset)
        if i < len(self.departures):
            return now - offset + self.departures[i]
        if self.period is not None:
            return now - offset + self.period + self.departures[0]
        return None


@dataclass(frozen=True, slots=True)
class Leg:
    route: str
    origin: str
    destination: str
    mode: str
    departure: Fraction
    arrival: Fraction

    def __post_init__(self):
        _fields(self, required=("route", "origin", "destination", "mode"))
        for key in ("departure", "arrival"):
            object.__setattr__(self, key, minutes(getattr(self, key), key))
        if self.arrival <= self.departure:
            raise ValueError("leg must take positive time")


@dataclass(frozen=True, slots=True)
class Journey:
    world: str
    start: Fraction
    legs: tuple[Leg, ...]
    actor: str | None = None

    @property
    def arrival(self) -> Fraction:
        return self.legs[-1].arrival if self.legs else self.start

    @property
    def waiting(self) -> Fraction:
        moving = sum((leg.arrival - leg.departure for leg in self.legs), Fraction())
        return self.arrival - self.start - moving


def mode_values(values, *, positive=False):
    if values is None:
        return {}
    if not isinstance(values, Mapping):
        raise TypeError("expected a mapping keyed by travel mode")
    result = {}
    for key, value in values.items():
        key = label(key)
        if key in result:
            raise ValueError("duplicate travel mode")
        result[key] = minutes(value, key, positive=positive)
    return result


def earliest(world, origin, destination, start, edges, *, modes=("walk",),
             tags=(), speeds=None, limits=None, allowed_routes=None, load=1) -> Journey | None:
    """Earliest feasible arrival in one clock domain, including service waits.

    At each node keep a later arrival if it saves some limited resource.
    Waiting is allowed and departures are FIFO, so a path that arrives no
    earlier and has spent no less of every budget can safely be discarded.
    """
    load = minutes(load, "load", positive=True)
    modes, tags = set(_labels(modes)), set(_labels(tags))
    allowed = None if allowed_routes is None else set(_labels(allowed_routes))
    speeds, limits = mode_values(speeds, positive=True), mode_values(limits)
    adjacency = {}
    for key, route, conditions in edges:
        if conditions.closed or route.mode not in modes:
            continue
        if allowed is not None and key not in allowed:
            continue
        if route.capacity is not None and load > route.capacity:
            continue
        if not tags.issuperset(route.requires) or tags.intersection(route.excludes):
            continue
        duration = route.duration
        if duration is None:
            speed = speeds.get(route.mode)
            if speed is None:
                continue
            duration = 60 * route.distance / speed
        adjacency.setdefault(route.origin, []).append((key, route, duration + conditions.delay))

    order = count()
    zero = (Fraction(),) * len(limits)
    frontier = {origin: [(start, *zero)]}
    queue = [(start, next(order), origin, zero, ())]
    while queue:
        at, _, node, used, legs = heappop(queue)
        if (at, *used) not in frontier[node]:
            continue
        if node == destination:
            return Journey(world, start, legs)
        for key, route, span in adjacency.get(node, ()):
            departure = route.next_departure(at)
            if departure is None:
                continue
            spent = tuple(x + span if mode == route.mode else x
                          for x, mode in zip(used, limits))
            if any(x > budget for x, budget in zip(spent, limits.values())):
                continue
            arrival = departure + span
            state = (arrival, *spent)
            best = frontier.setdefault(route.destination, [])
            if any(all(x <= y for x, y in zip(old, state)) for old in best):
                continue
            best[:] = [old for old in best
                       if not all(x <= y for x, y in zip(state, old))]
            best.append(state)
            leg = Leg(key, node, route.destination, route.mode, departure, arrival)
            heappush(queue, (arrival, next(order), route.destination, spent, legs + (leg,)))
    return None
