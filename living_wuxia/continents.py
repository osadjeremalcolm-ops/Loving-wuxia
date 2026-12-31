"""Scale III. Account for the Reed Sky's primary surface as places enter play.

Only named allocations get records. A sea inside an ocean or a forest on a
continent can have its own survey without spending the same area twice.
"""

from dataclasses import dataclass
from fractions import Fraction

from .cosmology import REED_SKY
from .geography import Number, label
from .routes import minutes
from .surface import REED_GLOBE


@dataclass(frozen=True, slots=True)
class Tier:
    """Total square kilometres, with optional size guidance in Earth surfaces."""

    key: str
    name: str
    category: str
    count: int | None
    area_km2: int
    low_earths: Number | None = None
    high_earths: Number | None = None

    @property
    def average_km2(self) -> int | None:
        return self.area_km2 // self.count if self.count else None


TIERS = (
    Tier("primordial", "Primordial Supercontinent", "continent", 12,
         12 * 2_550_000_000_000, 3_000, 12_000),
    Tier("greater", "Greater Continent", "continent", 108,
         108 * 510_000_000_000, 300, 3_000),
    Tier("major", "Major Continent", "continent", 480, 480 * 76_500_000_000, 50, 300),
    Tier("lesser", "Lesser Continent", "continent", 3_000, 3_000 * 10_200_000_000,
         Fraction(1, 10), 50),
    Tier("island", "Islands", "island", None, 25_500_000_000_000),
    Tier("world-ocean", "Great World Ocean", "ocean", 4, 4 * 30_600_000_000_000),
    Tier("greater-ocean", "Greater Ocean", "ocean", 12, 12 * 12_750_000_000_000),
    Tier("lesser-ocean", "Lesser Ocean", "ocean", 20, 20 * 2_550_000_000_000),
    Tier("inland", "Inland water", "inland", None, 5_100_000_000_000),
)


@dataclass(frozen=True, slots=True)
class Region:
    place: str
    tier: str
    area_km2: Fraction
    when: Fraction
    reason: str


@dataclass(frozen=True, slots=True)
class Balance:
    """One immutable entry per tier. A named archipelago uses a single record."""

    tier: Tier
    named_count: int
    named_km2: Fraction

    @property
    def remaining_count(self) -> int | None:
        return None if self.tier.count is None else self.tier.count - self.named_count

    @property
    def remaining_km2(self) -> Fraction:
        return self.tier.area_km2 - self.named_km2

    @property
    def remaining_average_km2(self) -> Fraction | None:
        return self.remaining_km2 / self.remaining_count if self.remaining_count else None

    def _adjust(self, count, area):
        updated = Balance(self.tier, self.named_count + count, self.named_km2 + area)
        left, peers = updated.remaining_km2, updated.remaining_count
        if left < 0 or (peers is not None and peers < 0):
            raise ValueError("area and remaining places must fit the tier total")
        # Unusual sizes are possible. Keep some area for every unnamed peer.
        if peers is not None and (peers == 0) != (left == 0):
            raise ValueError("only the last region may exhaust the tier area")
        return updated


_UNMAPPED = tuple(Balance(t, 0, Fraction()) for t in TIERS)


class Regions:
    """Private area accounts. Atlas ancestry identifies the containing region."""

    def __init__(self, session):
        self._session = session
        self._history: dict[str, list[Region]] = {}
        self._balances: dict[str, tuple[Balance, ...]] = {}

    def get(self, place: str) -> Region:
        return self._history[label(place)][-1]

    def history(self, place: str) -> tuple[Region, ...]:
        return tuple(self._history[label(place)])

    def containing(self, place: str) -> Region | None:
        key = label(place)
        while key is not None:
            if key in self._history:
                return self.get(key)
            key = self._session.atlas.place(key).parent
        return None

    def _check_parent(self, key, parent):
        """Check an atlas move before it places one allocation inside another."""
        if self._history and parent and self.containing(parent):
            if any(self._session.atlas.contains(key, other) for other in self._history):
                raise ValueError("primary regions cannot overlap by containment")

    def _check_layer(self, place, layer):
        """A floating or buried site's projection cannot add primary area."""
        if place in self._history and layer != "surface":
            raise ValueError("primary regions must stay on the surface")

    def report(self, world: str) -> tuple[Balance, ...]:
        """Account for named places once, leaving unnamed peers implicit."""
        world = label(world)
        c = self._session
        if c.surface.globe(world) != REED_GLOBE or c.cosmos.history(world)[0].profile != REED_SKY:
            raise ValueError("these areas apply only to the measured Reed Sky")
        return self._balances.get(world, _UNMAPPED)

    def register(self, place: str, tier: str, area_km2: Number, *, reason: str) -> Region:
        return self._put("register", place, tier, area_km2, reason)

    def revise(self, place: str, tier: str, area_km2: Number, *, reason: str) -> Region:
        return self._put("revise", place, tier, area_km2, reason)

    def _put(self, action, place, tier, area_km2, reason):
        place, tier, reason = map(label, (place, tier, reason))
        area = minutes(area_km2, "area in square kilometres", positive=True)
        c = self._session
        world = c.atlas.place(place).world
        if not c.interiors.active(world):
            raise ValueError("a lost world keeps its history")
        if (action == "revise") != (place in self._history):
            raise ValueError("register once, then revise an established region")
        if action == "register":
            if self.containing(place) or any(c.atlas.contains(place, k) for k in self._history):
                raise ValueError("count a region and its features only once")
            try:
                point = c.surface.point(place)
            except KeyError:
                pass  # A region can be named before its position is surveyed.
            else:
                if point.layer != "surface":
                    raise ValueError("only a surface site can use primary area")

        balances = {b.tier.key: b for b in self.report(world)}
        if tier not in balances:
            raise ValueError("unknown geographical tier")
        if action == "revise":
            old = self.get(place)
            balances[old.tier] = balances[old.tier]._adjust(-1, -old.area_km2)
        balances[tier] = balances[tier]._adjust(1, area)
        entry = Region(place, tier, area, c.now, reason)
        if action == "revise":
            c.population._retier(place, tier, reason)
        self._balances[world] = tuple(balances.values())
        self._history.setdefault(place, []).append(entry)
        c._journal.append(["region", action, place, tier, str(area), reason])
        return entry

    def _replay(self, event):
        match event:
            case [("register" | "revise") as action, place, tier, str() as area, why]:
                self._put(action, place, tier, Fraction(area), why)
            case _:
                raise ValueError("unknown region event")
