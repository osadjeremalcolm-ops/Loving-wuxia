"""Scale V. Usual residents in the Present of Many Dawns.

Each tuple counts people at their current realm, in REALMS order. The same
person appears in each enclosing territory. These opening estimates carry no
implication of availability, willingness to teach or chances of advancing.
"""

from fractions import Fraction
from math import ceil, floor
from types import MappingProxyType

from .census import Count
from .continents import TIERS
from .demography import WORLD_TOTAL, apportion
from .geography import label
from .realms import REALMS
from .standards import RealmDistribution


REED_SKY = (
    90_000_000_000_000, 24_000_000_000_000, 5_400_000_000_000, 540_000_000_000,
    54_000_000_000, 4_800_000_000, 960_000_000, 216_000_000, 22_800_000,
    960_000, 204_000, 32_400, 3_240, 324, 27, 7, 1, 1, 0, 0,
) + (0,) * (len(REALMS) - 20)
WILLOWWAKE = (300, 52, 7, 1) + (0,) * (len(REALMS) - 4)
MIDDLE_REACH = (18_000, 4_800, 1_080, 108, 10, 2) + (0,) * (len(REALMS) - 6)

# The continent's estimate gives thresholds. Use eleven at Manifestation
# or above and one at Heavenly Domain or above for this opening scenario.
_LOOM_THRESHOLDS = (
    36_000_000_000, 9_000_000_000, 1_800_000_000, 180_000_000, 18_000_000,
    1_800_000, 360_000, 72_000, 7_200, 360, 72, 11, 1,
) + (0,) * (len(REALMS) - 13)
LONG_LOOM = tuple(n - above for n, above in zip(_LOOM_THRESHOLDS, _LOOM_THRESHOLDS[1:] + (0,)))

MARTIAL_SPLIT = MappingProxyType(apportion(WORLD_TOTAL, {
    "neither": 82, "martial only": 8, "cultivation only": 6, "both": 4,
}))

# Separate the two continental populations to preserve clustering. At most
# one additional continent can be occupied per expert living outside a centre.
CENTRES = 180
HEAVENLY_DOMAIN = MappingProxyType({
    "centres": 1_440, "other continental": 720, "aquatic": 720,
    "underground": 360, "island": 180, "sky": 180,
})
MIN_CONTINENTS_WITHOUT = (sum(t.count for t in TIERS if t.category == "continent")
                          - CENTRES - HEAVENLY_DOMAIN["other continental"])

# Exact shares. The last two denominators cover a species and a membership
# respectively, even when a school recruits from a much larger kingdom.
PREVALENCE = MappingProxyType({
    name: (Fraction(low, 100_000), Fraction(high, 100_000))
    for name, low, high in (
        ("spiritually depleted", 1, 100),
        ("isolated mortal", 100, 1_000),
        ("traditional martial kingdoms", 1_000, 5_000),
        ("established mixed kingdoms", 5_000, 15_000),
        ("prosperous cultivation kingdoms", 15_000, 30_000),
        ("advanced cultivation empires", 30_000, 60_000),
        ("ancient cultivation civilisations", 50_000, 85_000),
        ("exceptional spiritual territories", 70_000, 100_000),
        ("naturally cultivating species", 80_000, 100_000),
        ("dedicated cultivation sects", 90_000, 100_000),
    )
})


def cultivation_estimate(group: str, total: int | Count) -> Count:
    """Round projections outwards so a tiny community can have zero practitioners."""
    low, high = PREVALENCE[label(group)]
    people = total if isinstance(total, Count) else Count(total)
    return Count(floor(people.low * low), ceil(people.high * high))


def rarity(distribution: RealmDistribution, rank: int | str, *,
           or_higher: bool = False) -> tuple[Fraction, Fraction] | None:
    """Bounds on the resident share, undefined if the census may be empty."""
    if type(or_higher) is not bool:
        raise TypeError("choose an exact realm or a threshold")
    count = distribution.at_least(rank) if or_higher else distribution.at(rank)
    people = distribution.census.totals.residents
    if not people.low:
        return None
    return Fraction(count.low, people.high), Fraction(count.high, people.low)
