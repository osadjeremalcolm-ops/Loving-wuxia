"""Scale III. Local surveys, their uncertainty and vertical ways through a landscape."""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .atlas import _route
from .geography import Number, Route, label
from .landforms import LINEAR, terrain_bands
from .routes import minutes


@dataclass(frozen=True, slots=True)
class Extent:
    """An interval in one unit. Equal endpoints are an adopted working value."""

    low: Fraction
    high: Fraction
    unit: str
    when: Fraction
    reason: str

    def bands(self, kind: str) -> tuple[str, ...]:
        """Which scale descriptions fit this survey, including uncertain values?"""
        if self.unit != ("km" if kind in LINEAR else "km²"):
            raise ValueError("the survey and comparison must use the same unit")
        return terrain_bands(kind, self.low, self.high)

    def minutes_at(self, per_hour: Number) -> tuple[Fraction, Fraction]:
        """Continuous travel in km/h or survey coverage in km²/h, without stops."""
        if self.unit not in ("km", "km²"):
            raise ValueError("use a distance or an area")
        rate = minutes(per_hour, "rate per hour", positive=True)
        return 60 * self.low / rate, 60 * self.high / rate

    @property
    def exact(self) -> Fraction:
        if self.low != self.high:
            raise ValueError("take a local measurement before committing a journey")
        return self.low


class Terrain:
    """Feature surveys never add area to the world's primary regional accounts."""

    def __init__(self, session):
        self._session = session
        self._extents: dict[tuple[str, str], list[Extent]] = {}
        self._vertical: dict[str, Fraction] = {}

    def measure(self, place: str, aspect: str, low: Number, high: Number | None = None,
                *, unit="km", reason: str) -> Extent:
        """Record a dimension at an existing site, keeping older observations."""
        place, aspect, reason = map(label, (place, aspect, reason))
        world = self._session.atlas.place(place).world
        self._session.surface._live(world)
        lo = minutes(low, "lower measure")
        hi = lo if high is None else minutes(high, "upper measure")
        if unit not in ("km", "km²", "count") or hi < lo:
            raise ValueError("use an increasing interval in km, km² or counts")
        if unit == "count" and (lo.denominator != 1 or hi.denominator != 1):
            raise ValueError("a count needs whole numbers")
        key = place, aspect
        if key in self._extents and self.get(*key).unit != unit:
            raise ValueError("a revision must keep the same unit")
        entry = Extent(lo, hi, unit, self._session.now, reason)
        self._extents.setdefault(key, []).append(entry)
        self._session._journal.append(["terrain", "measure", place, aspect, str(lo),
                                       str(hi), unit, reason])
        return entry

    def get(self, place, aspect) -> Extent:
        return self._extents[label(place), label(aspect)][-1]

    def history(self, place, aspect) -> tuple[Extent, ...]:
        return tuple(self._extents[label(place), label(aspect)])

    def profile(self, place) -> dict[str, Extent]:
        """Private, current measurements for one feature. Never reveals them to a PC."""
        place = label(place)
        self._session.atlas.place(place)
        return {aspect: entries[-1] for (key, aspect), entries in self._extents.items()
                if key == place}

    def stratum(self, place: str) -> str:
        """Interpret a surveyed height relative to the local surface or waterline."""
        site = self._session.atlas.place(place)
        layer = self._session.surface.point(place).layer
        if layer not in ("sky", "submerged", "underground") or site.elevation is None:
            raise ValueError("use a measured altitude or depth with a local datum")
        offset = site.elevation if layer == "sky" else -site.elevation
        return terrain_bands(layer, Fraction(offset, 1000))[0]

    def vertical(self, key: str, origin: str, destination: str, *, mode: str,
                 reach_m: Number, reason: str, **options) -> Route:
        """Rig one directed line with an explicit reach and common elevation datum.

        Speed, schedule, load, permission, hazards and return are separate issues.
        Height comes from the atlas. Wind can take an island off the line.
        """
        if "distance" in options or "duration" in options:
            raise ValueError("a measured vertical route uses actual height and speed")
        distance = self._height_difference(origin, destination)
        route = Route(origin, destination, mode=mode, distance=distance, **options)
        return self._rig(key, route, reach_m, reason)

    def _height_difference(self, origin, destination):
        atlas = self._session.atlas
        a, b = atlas.place(origin).elevation, atlas.place(destination).elevation
        self._validate_level(origin, a)
        self._validate_level(destination, b)
        return self._length(a, b)

    def _validate_level(self, site, height):
        layer = self._session.surface.point(site).layer
        if (height is None or (layer == "sky" and height < 0) or
                (layer in ("underground", "submerged") and height > 0)):
            raise ValueError("verify the elevation and layer against the local datum")

    def is_vertical(self, key):
        return key in self._vertical

    def _rig(self, key, route, reach_m, reason):
        reach = minutes(reach_m, "reach in metres", positive=True)
        reason = label(reason)
        surface = self._session.surface
        pair = route.origin, route.destination
        if surface.distance(*pair) or any(surface.point(p).layer == "fold" for p in pair):
            raise ValueError("a vertical line needs coincident sites in ordinary space")
        if route.duration is not None or route.distance != self._height_difference(*pair):
            raise ValueError("the line must follow the surveyed height")
        key = self._session.atlas._insert_route(key, route)
        self._vertical[key] = reach
        self._session._journal.append(["terrain", "vertical", key, asdict(route),
                                      str(reach), reason])
        return route

    @staticmethod
    def _length(a, b):
        if a is None or b is None or a == b:
            raise ValueError("establish two different heights above the same datum")
        return Fraction(abs(a - b), 1000)

    def _out_of_reach(self, key):
        if key not in self._vertical:
            return False
        route = self._session.atlas.route(key)
        world = self._session.atlas.place(route.origin).world
        if not self._session.interiors.active(world):
            return True
        return (route.distance * 1000 > self._vertical[key] or
                self._session.surface.distance(route.origin, route.destination) != 0)

    def _remeasure(self, site, height):
        """Keep a vertical leg in step with its endpoints, even while closed."""
        atlas = self._session.atlas
        updates = {}
        for key in self._vertical:
            route = atlas.route(key)
            if site in (route.origin, route.destination):
                self._validate_level(site, height)
                other = route.destination if site == route.origin else route.origin
                updates[key] = self._length(height, atlas.place(other).elevation)
        atlas._resurvey(updates)

    def _detach(self, key):
        self._vertical.pop(key, None)

    def _replay(self, event):
        match event:
            case ["measure", site, aspect, str() as lo, str() as hi, unit, reason]:
                self.measure(site, aspect, Fraction(lo), Fraction(hi), unit=unit, reason=reason)
            case ["vertical", key, dict() as data, str() as reach, why]:
                self._rig(key, _route(data), Fraction(reach), why)
            case _:
                raise ValueError("unknown terrain event")
