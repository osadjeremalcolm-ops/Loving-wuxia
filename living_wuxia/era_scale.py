"""Scale IX.1–6. The Long Loom reckoning at the first morning of 51 OF.

A signed offset in local minutes increases towards the future. A number of
years ago increases into the past. Neither advances a campaign clock.
"""

from dataclasses import dataclass
from fractions import Fraction
from types import MappingProxyType

from .calendar import shift_year, years_between
from .census import Count
from .geography import Number
from .realm_map import REED_SKY
from .routes import minutes
from .standards import RealmDistribution


AGES = MappingProxyType({
    "Unformed Expanse": None,
    "Many Shores": None,
    "Oldest surviving multiverses": 100_000_000_000_000_000_000,
    "Reed Sky's multiverse": 4_200_000_000_000_000,
    "Oldest surviving universes": 3_000_000_000_000_000,
    "Reed Sky's universe": 12_800_000_000_000,
    "Local Star Sea": 320_000_000_000,
    "Local world cluster": 47_000_000_000,
    "Reed Sky": 18_600_000_000,
})
AGE_NOTES = MappingProxyType({
    "Unformed Expanse": "Beyond conventional time",
    "Many Shores": "Unknown, possibly without beginning",
    "Oldest surviving multiverses": "At least",
    "Oldest surviving universes": "At least",
})
ANCIENT_CIVILISATIONS = Count(100_000_000, 500_000_000)

# Lifetimes are comparisons for a history, never automatic destruction dates.
WORLD_LIFETIMES = MappingProxyType({
    "Temporary pocket dimension": "Minutes to 10,000 years",
    "Unstable secret realm": "100 to 1 million years",
    "Stable secret realm": "10,000 to 100 million years",
    "Small subsidiary world": "1 million to 1 billion years",
    "Lesser independent world": "100 million to 10 billion years",
    "Ordinary independent world": "1 to 100 billion years",
    "Greater independent world": "10 billion to 1 trillion years",
    "Grand World": "10 billion to 10 trillion years",
    "Primordial World": "1 trillion to 1 quadrillion years or more",
    "Star Sea": "100 billion to 100 trillion years",
    "Universe": "1 trillion to 10 quadrillion years",
    "Multiverse": "1 quadrillion to 100 quintillion years or more",
    "Self-renewing existence": "Potentially indefinite",
})

DAY = 24 * 60
YEAR = 365 * DAY
CAMPAIGN_YEAR = 51
COSMIC_YEARS = MappingProxyType({
    "Great Cycle": 10_000, "Minor Epoch": 100_000, "Epoch": 1_000_000,
    "Great Epoch": 10_000_000, "Lesser Kalpa": 100_000_000, "Kalpa": 1_000_000_000,
    "Great Kalpa": 10_000_000_000,
})
TIME_UNITS = MappingProxyType({
    "Second": Fraction(1, 60), "Minute": 1, "Hour": 60, "Day": DAY,
    "Week": 7 * DAY, "Standard month": 30 * DAY, "Standard year": YEAR,
    "Decade": 10 * YEAR, "Century": 100 * YEAR, "Millennium": 1_000 * YEAR,
    "Ten millennia": 10_000 * YEAR, "Hundred millennia": 100_000 * YEAR,
    "Million years": 1_000_000 * YEAR,
    **{name: span * YEAR for name, span in COSMIC_YEARS.items()},
})


def _signed(value):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise TypeError("use exact integer or fractional time")
    return Fraction(value)


@dataclass(frozen=True, slots=True)
class ReedDate:
    """Months and days start at one. Month None means one of five festival days."""

    year: int
    month: int | None
    day: int
    minute: Number = 0

    def __post_init__(self):
        shift_year(self.year, 0)  # Apply the same year labels as every OF chronology.
        if self.month is not None and (type(self.month) is not int or not 1 <= self.month <= 12):
            raise ValueError("use months 1 to 12 or None for festival days")
        if type(self.day) is not int or not 1 <= self.day <= (5 if self.month is None else 30):
            raise ValueError("choose an existing day of the month or festival")
        value = minutes(self.minute)
        if value >= DAY:
            raise ValueError("time must lie within the day")
        object.__setattr__(self, "minute", value)


def reed_date(elapsed: Number = 0, *, first_year=CAMPAIGN_YEAR) -> ReedDate:
    """Read a signed local offset from the first day of any chosen OF year."""
    years, within = divmod(_signed(elapsed), YEAR)
    days, minute = divmod(within, DAY)
    month, day = divmod(days, 30)
    return ReedDate(shift_year(first_year, years), month + 1 if month < 12 else None,
                    day + 1, minute)


def reed_minutes(date: ReedDate, *, first_year=CAMPAIGN_YEAR) -> Fraction:
    """The inverse of reed_date, including dates before ratification."""
    if not isinstance(date, ReedDate):
        raise TypeError("expected a ReedDate")
    month = 12 if date.month is None else date.month - 1
    years = years_between(first_year, date.year)
    return years * YEAR + (month * 30 + date.day - 1) * DAY + date.minute


DAWNS = (30, 100)


@dataclass(frozen=True, slots=True)
class Era:
    """Most recent proposed onset and earliest onset, in years before the opening."""

    name: str
    years_ago: int

    @property
    def earliest(self):
        return DAWNS[1] if self == ERAS[-1] else self.years_ago


ERAS = (
    Era("The Unmeasured Dark", AGES["Reed Sky"]),
    Era("The First Returning Pulse", 17_800_000_000),
    Era("The Formation of Heaven and Earth", 16_200_000_000),
    Era("The Great Grazing", 14_200_000_000),
    Era("The Primordial Wilderness", 11_000_000_000),
    Era("The Age of the First Spirits", 7_800_000_000),
    Era("The Dominion of Ancient Beasts", 4_600_000_000),
    Era("The Awakening of the Many Peoples", 2_400_000_000),
    Era("The First Civilisations", 960_000_000),
    Era("The Age of Spiritual Discovery", 480_000_000),
    Era("The First Great Cultivation Age", 210_000_000),
    Era("The Age of a Thousand Races", 120_000_000),
    Era("The Age of World Builders", 64_000_000),
    Era("The Great Age of Divine Courts", 38_000_000),
    Era("The War of Innumerable Heavens", 21_000_000),
    Era("The Age of Artificers", 12_000_000),
    Era("The Reign of the Ancient Sovereigns", 7_500_000),
    Era("The Great Golden Age", 3_800_000),
    Era("The Breaking of the Great Inheritances", 1_600_000),
    Era("The Age of Borrowed Breaths", 740_000),
    Era("The Hundred Paths", 180_000),
    Era("The Court of Ten Thousand Eaves", 42_000),
    Era("The War of Empty Roofs and its aftermath", 3_040),
    Era("The Present of Many Dawns", DAWNS[0]),
)


def era_at(years_ago: Number, *, dawn: Number = DAWNS[0]) -> Era | None:
    """Use a selected local onset. Return None for dates before the Reed Sky."""
    age, dawn = _signed(years_ago), _signed(dawn)
    if not DAWNS[0] <= dawn <= DAWNS[1]:
        raise ValueError("select a local onset 30 to 100 years before 51 OF")
    if age <= dawn:
        return ERAS[-1]
    return next((era for era in reversed(ERAS[:-1]) if age <= era.years_ago), None)


def era_candidates(years_ago: Number) -> tuple[Era, ...]:
    """Keep both readings at the disputed transition, in historical order."""
    early, late = (era_at(years_ago, dawn=edge) for edge in DAWNS)
    if early is None:
        return ()
    return (early,) if early == late else (early, late)


# The Long Thinning is approximate. Supplement the Scale IX anchors with events
# already dated in I.14 on the same reach. Ratification is year 1 OF.
ANCHORS = MappingProxyType({
    "Age of Borrowed Breaths": ERAS[19].years_ago,
    "Hundred Paths": ERAS[20].years_ago,
    "Court of Ten Thousand Eaves": ERAS[21].years_ago,
    "War of Empty Roofs": ERAS[22].years_ago,
    "Long Thinning": 2_700,
    "Last public Court connection": 2_190,
    "Last great lift stationary": 1_983,
    "Walking Masters gathering": 1_466,
    "First dependable restored district well": 234,
    "Towpath and storehouse": years_between(-68, CAMPAIGN_YEAR),
    "Ash Rains": years_between(-11, CAMPAIGN_YEAR),
    "Public crossings close": years_between(-9, CAMPAIGN_YEAR),
    "Reciprocal passes": years_between(-3, CAMPAIGN_YEAR),
    "Treaty of Open Ferries": years_between(1, CAMPAIGN_YEAR),
    "First public review": years_between(4, CAMPAIGN_YEAR),
})


GOLDEN_POPULATION = Count(4_000_000_000_000_000, 6_000_000_000_000_000)
# Only attested comparisons. Nested thresholds do not add to a population.
GOLDEN_THRESHOLDS = MappingProxyType({
    1: Count(900_000_000_000_000), 6: Count(180_000_000_000), 8: Count(12_000_000_000),
    10: Count(120_000_000), 12: Count(4_000_000), 13: Count(500_000), 14: Count(60_000),
    15: Count(6_000), 16: Count(600), 17: Count(80), 18: Count(12), 19: Count(1, 3),
    20: None,
})


@dataclass(frozen=True, slots=True)
class Comparison:
    rank: int
    present: Count
    peak: Count | None


def golden_comparison(distribution: RealmDistribution | None = None) -> tuple[Comparison, ...]:
    """Compare a measured roll or the S5 opening with the Golden Age peak."""
    def current(rank):
        if distribution is None:
            return Count(sum(REED_SKY[rank - 1:]))
        return distribution.at_least(rank)

    return tuple(Comparison(rank, current(rank), peak) for rank, peak in GOLDEN_THRESHOLDS.items())
