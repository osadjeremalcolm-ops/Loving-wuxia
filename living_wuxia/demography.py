"""Scale IV. Keeper's comparisons at the Present of Many Dawns.

Each table counts a population once along a different dimension. A household's
residence, community and settlement are separate questions. Ratios supply
optional estimates only where the keeper lacks a more specific observation.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from types import MappingProxyType

from .census import Count
from .continents import TIERS
from .geography import Number, label
from .routes import minutes


WORLD_TOTAL = 1_200_000_000_000_000
HABITATS = MappingProxyType({
    "continental": 720_000_000_000_000,
    "island": 120_000_000_000_000,
    "aquatic": 240_000_000_000_000,
    "underground": 96_000_000_000_000,
    "sky": 24_000_000_000_000,
})
CONTINENT_TOTALS = MappingProxyType({
    "primordial": 90_000_000_000_000,
    "greater": 270_000_000_000_000,
    "major": 216_000_000_000_000,
    "lesser": 144_000_000_000_000,
})


def _shares(**percent):
    return MappingProxyType({key: WORLD_TOTAL * share // 100 for key, share in percent.items()})


PEOPLES = _shares(human=30, beast=24, embodied=20, spirit=10, plant=8,
                  artificial=3, undead=2, unresolved=3)
SETTLEMENT_TYPES = _shares(isolated=10, village=45, town=20, city=15, metropolis=8, capital=2)


def apportion(total: int | Count, weights: Mapping[str, Number] = PEOPLES) -> dict[str, int]:
    """Allocate one exact scenario by largest remainder. Ties follow supplied order."""
    count = total if isinstance(total, Count) else Count(total)
    if count.low != count.high:
        raise ValueError("choose an exact count for each scenario")
    if not isinstance(weights, Mapping):
        raise TypeError("supply named weights")
    values = {}
    for key, weight in weights.items():
        key = label(key)
        if key in values:
            raise ValueError("use each group once")
        values[key] = minutes(weight, "population weight")
    denominator = sum(values.values())
    if not denominator:
        raise ValueError("at least one weight must be positive")
    quotas = {key: count.low * weight / denominator for key, weight in values.items()}
    result = {key: int(quota) for key, quota in quotas.items()}
    left = count.low - sum(result.values())
    order = sorted(quotas, key=lambda key: quotas[key] - result[key], reverse=True)
    for key in order[:left]:
        result[key] += 1
    return result


LAND_AREA_KM2 = sum(t.area_km2 for t in TIERS if t.category in ("continent", "island"))
LAND_RESIDENTS = HABITATS["continental"] + HABITATS["island"]
LAND_DENSITY = Fraction(LAND_RESIDENTS, LAND_AREA_KM2)


@dataclass(frozen=True, slots=True)
class LandBand:
    name: str
    area_km2: int
    residents: int

    @property
    def density(self) -> Fraction:
        return Fraction(self.residents, self.area_km2)


# Area shares in hundredths, resident shares in thousandths of dry land.
LAND_BANDS = tuple(
    LandBand(name, LAND_AREA_KM2 * area // 100, LAND_RESIDENTS * population // 1000)
    for name, area, population in (
        ("dense", 8, 680), ("rural", 17, 290), ("frontier", 25, 25), ("wilderness", 50, 5))
)


@dataclass(frozen=True, slots=True)
class Band:
    """Inclusive estimates. The final tier may extend above its reference high."""

    name: str
    low: int
    high: int | None
    min_km2: int | None = None
    max_km2: int | None = None
    reference_high: int | None = None

    def matches(self, count: Count, area: Fraction | None) -> bool:
        return (count.high >= self.low and (self.high is None or count.low <= self.high)
                and (area is None or self.min_km2 is None or self.min_km2 <= area <= self.max_km2))


SETTLEMENTS = (
    Band("Hamlet", 30, 200),
    Band("Small village", 200, 800),
    Band("Established village", 800, 3_000),
    Band("Large village", 3_000, 10_000),
    Band("Small town", 3_000, 15_000),
    Band("Established town", 15_000, 50_000),
    Band("Large town", 50_000, 150_000),
    Band("Great market town", 100_000, 300_000),
    Band("Small city", 50_000, 250_000),
    Band("Established city", 250_000, 1_000_000),
    Band("Large city", 1_000_000, 5_000_000),
    Band("Great city", 5_000_000, 20_000_000),
    Band("Metropolis", 20_000_000, 100_000_000),
    Band("Imperial metropolis", 100_000_000, 500_000_000),
    Band("Grand cultivation city", 500_000_000, 2_000_000_000),
    Band("Continental metropolis", 2_000_000_000, 10_000_000_000),
    Band("Exceptional ancient capital", 10_000_000_000, None, reference_high=50_000_000_000),
)

POLITIES = (
    Band("Independent village territory", 100, 10_000, 10, 1_000),
    Band("Small lordship", 10_000, 200_000, 500, 10_000),
    Band("Major lordship", 200_000, 2_000_000, 5_000, 100_000),
    Band("City-state", 50_000, 5_000_000, 1_000, 100_000),
    Band("Principality", 500_000, 10_000_000, 20_000, 500_000),
    Band("Small kingdom", 1_000_000, 10_000_000, 50_000, 500_000),
    Band("Established kingdom", 10_000_000, 50_000_000, 200_000, 2_000_000),
    Band("Great kingdom", 50_000_000, 300_000_000, 1_000_000, 10_000_000),
    Band("Imperial dynasty", 300_000_000, 3_000_000_000, 5_000_000, 100_000_000),
    Band("Great empire", 3_000_000_000, 30_000_000_000, 50_000_000, 1_000_000_000),
    Band("Continental hegemony", 30_000_000_000, 300_000_000_000, 500_000_000, 10_000_000_000),
    Band("Supercontinental civilisation", 300_000_000_000, None, reference_high=5_000_000_000_000),
)


def settlement_bands(residents: int | Count) -> tuple[str, ...]:
    """Retain every plausible settlement description across a census range."""
    count = residents if isinstance(residents, Count) else Count(residents)
    return tuple(b.name for b in SETTLEMENTS if b.matches(count, None))


def polity_bands(residents: int | Count, area_km2: Number | None = None) -> tuple[str, ...]:
    """Compare approximate population and, when known, exact territorial area."""
    count = residents if isinstance(residents, Count) else Count(residents)
    area = None if area_km2 is None else minutes(area_km2, "area in km²", positive=True)
    return tuple(b.name for b in POLITIES if b.matches(count, area))
