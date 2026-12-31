"""Scale II. Private spherical surveys and open-air visibility.

Positions are exact degrees. Trigonometry is confined to estimating lengths,
rounded once to metres. Travel, clocks and resources use rational arithmetic.
"""

from dataclasses import asdict, dataclass
from fractions import Fraction
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt

from .cosmology import REED_SKY
from .geography import Number, label
from .routes import minutes


def _exact(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise TypeError(f"{name} needs an integer or Fraction")
    return Fraction(value)


def _km(distance):
    return Fraction(round(distance * 1000), 1000)


@dataclass(frozen=True, slots=True)
class Bearing:
    """Latitude north and longitude east in degrees from the adopted meridian."""

    latitude: Number
    longitude: Number

    def __post_init__(self):
        for field, bound in (("latitude", 90), ("longitude", 180)):
            value = _exact(getattr(self, field), field)
            if abs(value) > bound:
                raise ValueError(f"{field} outside the globe")
            object.__setattr__(self, field, value)


@dataclass(frozen=True, slots=True)
class Globe:
    """A world's ordinary conditions. The local laws set gravity independently."""

    radius_km: int
    day_minutes: int = 1440
    year_days: int = 365
    gravity_g: Number = 1

    def __post_init__(self):
        for n in (self.radius_km, self.day_minutes, self.year_days):
            if type(n) is not int or n <= 0:
                raise ValueError("radius, minutes per day and days per year must be positive integers")
        object.__setattr__(self, "gravity_g", minutes(self.gravity_g, "surface gravity", positive=True))

    @property
    def diameter_km(self):
        return 2 * self.radius_km

    @property
    def circumference_km(self):
        return pi * self.diameter_km

    @property
    def area_km2(self):
        return 4 * pi * self.radius_km**2

    @property
    def surface_earths(self):
        return Fraction(self.radius_km, 6371)**2

    @property
    def volume_earths(self):
        return Fraction(self.radius_km, 6371)**3

    @property
    def reference_area_km2(self):
        """The campaign's rounded area for allocating territory."""
        return self.surface_earths * 510_000_000

    def longitude_span(self, km: Number) -> Fraction:
        """An equatorial arc in degrees, for laying out a known local survey."""
        angle = minutes(km, "arc length") / self.radius_km
        if angle > pi:
            raise ValueError("use at most half a circumference for a shortest arc")
        return Fraction(degrees(angle)).limit_denominator(10**12)

    def distance(self, start: Bearing, end: Bearing) -> Fraction:
        """Short great-circle arc, stable at the seam and near either antipode."""
        if not isinstance(start, Bearing) or not isinstance(end, Bearing):
            raise TypeError("two bearings required")
        # Use identical arithmetic in both directions, even at half-metre ties.
        if (start.latitude, start.longitude) > (end.latitude, end.longitude):
            start, end = end, start
        a, b = radians(start.latitude), radians(end.latitude)
        d = radians((end.longitude - start.longitude + 180) % 360 - 180)
        cross = hypot(cos(b) * sin(d), cos(a) * sin(b) - sin(a) * cos(b) * cos(d))
        dot = sin(a) * sin(b) + cos(a) * cos(b) * cos(d)
        return _km(self.radius_km * atan2(cross, dot))

    def horizon(self, height_m: Number) -> Fraction:
        """Surface arc to tangency above a smooth reference level, without refraction."""
        h = minutes(height_m, "height") / 1000
        r = self.radius_km
        return _km(r * atan2(sqrt(h * (2*r + h)), r))


REED_GLOBE = Globe(6_371_000)


@dataclass(frozen=True, slots=True)
class SurveyPoint:
    when: Fraction
    position: Bearing
    layer: str
    reason: str


@dataclass(frozen=True, slots=True)
class Sight:
    distance_km: Fraction
    horizon_km: Fraction
    clarity_km: Fraction | None
    blocked: bool

    @property
    def possible(self) -> bool:
        """Clear geometry alone never identifies a target or gives anyone a report."""
        return (not self.blocked and self.distance_km <= self.horizon_km
                and (self.clarity_km is None or self.distance_km <= self.clarity_km))


@dataclass(frozen=True, slots=True)
class SolarReading:
    """Projection from the world's own epoch. Elapsed years start at zero."""

    elapsed_years: int
    day_of_year: int
    minute_of_day: Fraction


def _read_number(value):
    if not isinstance(value, str):
        raise ValueError("expected exact rational text")
    return Fraction(value)


class Surface:
    """One globe per measured world. Clocks and membership remain independent."""

    def __init__(self, session):
        self._session = session
        self._globes: dict[str, Globe] = {}
        self._points: dict[str, list[SurveyPoint]] = {}
        self._courses: set[str] = set()

    def _log(self, *fields):
        self._session._journal.append(["surface", *fields])

    def measure(self, world: str, globe: Globe | None = None):
        """Adopt a sphere explicitly for one charted world, including an old save."""
        world = label(world)
        original = self._session.cosmos.history(world)[0]
        if not self._session.interiors.active(world) or world in self._globes:
            raise ValueError("select a living world without an existing measurement")
        if globe is None:
            if original.profile != REED_SKY:
                raise ValueError("give this world its own measurements")
            globe = REED_GLOBE
        if not isinstance(globe, Globe):
            raise TypeError("expected a Globe")
        self._globes[world] = globe
        self._log("measure", world, asdict(globe))

    def globe(self, world: str) -> Globe:
        return self._globes[label(world)]

    def history(self, place: str) -> tuple[SurveyPoint, ...]:
        return tuple(self._points[label(place)])

    def point(self, place: str) -> SurveyPoint:
        return self._points[label(place)][-1]

    def _live(self, world):
        if not self._session.interiors.active(world):
            raise ValueError("the survey is historical")
        return self.globe(world)

    def pin(self, place: str, position: Bearing, *, layer="surface", reason: str):
        """Register one site. A coincident site in another layer keeps its own key."""
        if label(place) in self._points:
            raise ValueError("revise the existing survey")
        return self._locate(place, position, layer, reason, "pin")

    def resurvey(self, place: str, position: Bearing, *, reason: str):
        """Update a location and its explicitly measured courses in one event."""
        return self._locate(place, position, self.point(place).layer, reason, "resurvey")

    def _locate(self, place, position, layer, reason, action):
        place, reason = label(place), label(reason)
        if not isinstance(position, Bearing):
            raise TypeError("expected a Bearing")
        if layer not in ("surface", "sky", "underground", "submerged", "fold"):
            raise ValueError("unknown physical layer")
        self._session.regions._check_layer(place, layer)
        atlas = self._session.atlas
        globe = self._live(atlas.place(place).world)
        entry = SurveyPoint(self._session.now, position, layer, reason)
        updates = {}
        if action == "resurvey":
            for key in self._courses:
                route = atlas.route(key)
                if place in (route.origin, route.destination):
                    other = route.destination if route.origin == place else route.origin
                    updates[key] = globe.distance(position, self.point(other).position)
        # Validate the full set first. A zero-length leg cannot enter the atlas.
        atlas._resurvey(updates)
        self._points.setdefault(place, []).append(entry)
        self._log(action, place, str(position.latitude), str(position.longitude), layer, reason)
        return entry

    def _pair(self, origin, destination):
        atlas = self._session.atlas
        a, b = atlas.place(origin), atlas.place(destination)
        if a.world != b.world:
            raise ValueError("different worlds need a passage")
        return self._live(a.world), self.point(origin), self.point(destination)

    def distance(self, origin: str, destination: str) -> Fraction:
        """Map separation only. A shaft can have zero separation and a long descent."""
        globe, start, end = self._pair(origin, destination)
        return globe.distance(start.position, end.position)

    def course_distance(self, origin: str, destination: str) -> Fraction:
        """Only the primary surface can supply the length of a level course."""
        globe, a, b = self._pair(origin, destination)
        if a.layer != "surface" or b.layer != "surface":
            raise ValueError("supply an actual path through other layers")
        return globe.distance(a.position, b.position)

    def follow(self, route: str, *, reason: str):
        """Bind a surveyed surface course to its endpoints. Never create a road."""
        route, reason = label(route), label(reason)
        edge = self._session.atlas.route(route)
        if (route in self._courses or self._session.terrain.is_vertical(route) or
                edge.duration is not None or
                edge.distance != self.course_distance(edge.origin, edge.destination)):
            raise ValueError("choose an unbound direct surface course with matching distance")
        self._courses.add(route)
        self._log("follow", route, reason)

    def _detach(self, key):
        """An explicit atlas revision supplies its own length and timing again."""
        self._courses.discard(key)

    def sight(self, origin: str, destination: str, *, eye_m: Number, target_m: Number = 0,
              clarity_km: Number | None = None, blocked: bool = False) -> Sight:
        """Open-air limit between two surveyed sites. Offsets are above each site."""
        globe, a, b = self._pair(origin, destination)
        if a.layer not in ("surface", "sky") or b.layer not in ("surface", "sky"):
            raise ValueError("resolve a covered or folded sight line on its local map")
        if type(blocked) is not bool:
            raise TypeError("supply a boolean obstruction")
        if clarity_km is not None:
            clarity_km = minutes(clarity_km, "clarity")
        horizon = Fraction()
        for key, offset in ((origin, eye_m), (destination, target_m)):
            elevation = self._session.atlas.place(key).elevation
            if elevation is None:
                raise ValueError("establish both elevations above a common level")
            horizon += globe.horizon(elevation + minutes(offset, "height above site"))
        return Sight(globe.distance(a.position, b.position), horizon, clarity_km, blocked)

    def solar(self, place: str) -> SolarReading:
        """Optional mean solar time. The existing world clock still owns all schedules."""
        world = self._session.atlas.place(place).world
        globe = self._live(world)
        lon = self.point(place).position.longitude
        reading = self._session.reading(world) + globe.day_minutes * lon / 360
        days, minute = divmod(reading, globe.day_minutes)
        years, day = divmod(days, globe.year_days)
        return SolarReading(years, day + 1, minute)

    def _replay(self, event):
        match event:
            case ["measure", world, dict() as data]:
                if data.keys() != {"radius_km", "gravity_g", "day_minutes", "year_days"}:
                    raise ValueError("incomplete globe measurement")
                self.measure(world, Globe(**{**data, "gravity_g": _read_number(data["gravity_g"])}))
            case ["pin", place, lat, lon, layer, why]:
                self.pin(place, Bearing(_read_number(lat), _read_number(lon)), layer=layer, reason=why)
            case ["resurvey", place, lat, lon, layer, why] if self.point(place).layer == layer:
                self.resurvey(place, Bearing(_read_number(lat), _read_number(lon)), reason=why)
            case ["follow", key, why]:
                self.follow(key, reason=why)
            case _:
                raise ValueError("unknown surface event")
