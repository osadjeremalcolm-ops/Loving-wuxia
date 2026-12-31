"""Scale IX.13–19. Broad durations, dated generations and the years inside a retreat.

The keeper establishes the cause, clock and people concerned. Historical
comparisons do not grant standing, advance time, settle wars or roll gifts.
"""

from dataclasses import dataclass
from fractions import Fraction
from types import MappingProxyType

from .cohorts import GENERATIONS, TALENT
from .era_scale import YEAR
from .geography import Number, label
from .institutions import STANDINGS
from .routes import minutes


@dataclass(frozen=True, slots=True)
class EpochScale:
    """A duration or recurrence in the years of the society concerned."""

    name: str
    duration: str
    years: tuple[int, int] | None = None

    def compare(self, years):
        span = minutes(years, "years")
        if self.years is None:
            return "individual"
        low, high = self.years
        return "shorter" if span < low else "longer" if span > high else "within"

    def cycles(self, years):
        """Equivalent spans, including fractions. Never a count of actual events."""
        span = minutes(years, "years")
        if self.years is None:
            return None
        low, high = self.years
        return span / high, span / low


def _years(name, low, high):
    return EpochScale(name, f"{low:,}–{high:,} years", (low, high))


# The keys are the generation names used for Scale V creation draws.
GENERATION_LENGTHS = MappingProxyType({
    "declining": _years("Spiritual decline", 100, 100_000),
    "spiritually weak": _years("Weak generation", 20, 500),
    "ordinary": _years("Ordinary generation", 20, 100),
    "prosperous": _years("Prosperous generation", 30, 300),
    "golden": _years("Golden generation", 50, 500),
    "great golden": _years("Great golden generation", 100, 2_000),
    "competing prodigies": _years("Age of competing prodigies", 100, 5_000),
})


EPOCH_SCALES = MappingProxyType({
    "schools": (
        _years("Local martial school", 10, 300),
        _years("Established martial lineage", 100, 2_000),
        _years(STANDINGS[0], 20, 500),
        _years(STANDINGS[1], 50, 1_000),
        _years(STANDINGS[2], 200, 3_000),
        _years(STANDINGS[3], 500, 10_000),
        _years(STANDINGS[4], 2_000, 50_000),
        _years(STANDINGS[5], 10_000, 500_000),
        _years(STANDINGS[6], 50_000, 2_000_000),
        _years(STANDINGS[7], 100_000, 10_000_000),
        _years(STANDINGS[8], 1_000_000, 100_000_000),
        EpochScale(STANDINGS[9], "Entire cosmological cycles"),
    ),
    "families": (
        _years("Ordinary documented household", 50, 300),
        _years("Established merchant family", 100, 1_000),
        _years("Noble house", 200, 3_000),
        _years("Cultivation family", 300, 10_000),
        _years("Great cultivation family", 2_000, 50_000),
        _years("Ancient family", 10_000, 500_000),
        _years("Sacred bloodline", 100_000, 5_000_000),
        _years("Immortal lineage", 1_000_000, 100_000_000),
        EpochScale("Primordial lineage", "Hundreds of millions to billions of years"),
    ),
    "states": (
        _years("Village community", 50, 3_000),
        _years("Independent city-state", 100, 2_000),
        _years("Mortal dynasty", 50, 600),
        _years("Cultivation kingdom", 300, 5_000),
        _years("Great dynasty", 1_000, 20_000),
        _years("Cultivation empire", 3_000, 100_000),
        _years("Ancient empire", 20_000, 1_000_000),
        _years("Continental civilisation", 100_000, 10_000_000),
        _years("Interworld civilisation", 500_000, 100_000_000),
        EpochScale("Primordial civilisation", "Potentially billions of years"),
    ),
    "conditions": (*GENERATION_LENGTHS.values(),
                   EpochScale("Great cultivation age", "10,000 to 1 million years or longer")),
    "generations": (
        _years("Local martial community", 100, 500),
        _years("Individual sect", 200, 2_000),
        _years("Kingdom", 500, 5_000),
        _years("Empire", 2_000, 20_000),
        _years("Continent", 10_000, 100_000),
        _years("Continental group", 50_000, 500_000),
        _years("Reed Sky-wide", 500_000, 10_000_000),
        _years("Multiple connected worlds", 10_000_000, 500_000_000),
        EpochScale("Universe-wide", "Billions of years or longer"),
    ),
    "wars": (
        EpochScale("Personal feud", "Days to generations"),
        EpochScale("Martial school conflict", "Weeks to 20 years"),
        _years("Clan feud", 1, 100),
        EpochScale("Sect war", "Months to 200 years"),
        _years("Kingdom war", 1, 50),
        _years("Dynastic struggle", 5, 100),
        _years("Imperial war", 10, 500),
        _years("Continental conflict", 20, 2_000),
        _years("Great cultivation war", 100, 10_000),
        _years("Interworld war", 500, 100_000),
        EpochScale("War between ancient sovereigns", "Thousands to millions of years"),
        EpochScale("Cosmological conflict", "Potentially entire epochs"),
    ),
    "recovery": (
        _years("Village reconstruction", 1, 20),
        _years("Town development", 5, 100),
        _years("Establishing a major city", 20, 500),
        _years("Kingdom economic recovery", 10, 200),
        _years("Restoration of a depleted spiritual vein", 10, 10_000),
        _years("Recovery of a regional ecosystem", 50, 100_000),
        _years("Rebuilding a destroyed cultivation civilisation", 1_000, 1_000_000),
        _years("Restoration of a damaged continent", 10_000, 10_000_000),
        EpochScale("Recovery of a severely damaged Grand World", "100,000 to billions of years"),
    ),
    "geology": (
        EpochScale("River changing course", "Years to 10,000 years"),
        EpochScale("Formation of major settlements along a new river", "Decades to centuries"),
        _years("Growth of ancient forests", 100, 100_000),
        _years("Formation of major spiritual forests", 1_000, 1_000_000),
        _years("Development of spirit mines", 10_000, 100_000_000),
        _years("Formation of major spiritual veins", 100_000, 100_000_000),
        _years("Formation of mountain ranges", 1_000_000, 500_000_000),
        _years("Formation of inland seas", 100_000, 100_000_000),
        _years("Significant continental displacement", 10_000_000, 1_000_000_000),
        EpochScale("Formation or disappearance of oceans", "100 million to billions of years"),
        EpochScale("Supercontinental formation and fragmentation",
                   "Hundreds of millions to billions of years"),
    ),
    "events": (
        _years("Local martial tournament", 1, 5),
        _years("Regional cultivation competition", 5, 30),
        _years("Major sect recruitment", 1, 20),
        _years("Kingdom cultivation gathering", 10, 100),
        _years("Rare regional secret realm opening", 10, 1_000),
        _years("Great auction of regional treasures", 5, 100),
        _years("Major beast tide", 10, 500),
        _years("Dynastic replacement", 100, 3_000),
        _years("Major ancient inheritance discovery", 100, 10_000),
        _years("Major ancient expert awakening", 500, 50_000),
        _years("Continental calamity", 1_000, 100_000),
        _years("Continental cultivation renaissance", 10_000, 500_000),
        _years("Reed Sky-wide spiritual transformation", 100_000, 10_000_000),
        _years("Grand World-threatening catastrophe", 10_000_000, 1_000_000_000),
        _years("Entire Star Sea transformation", 100_000_000, 10_000_000_000),
        EpochScale("Universe-threatening event", "Billions to trillions of years"),
        EpochScale("Multiversal transformation", "Trillions to quadrillions of years or longer"),
    ),
    "activities": (
        EpochScale("Conversation", "Seconds to hours"),
        EpochScale("Ordinary shopping", "Minutes to hours"),
        EpochScale("Martial practice", "Minutes to days"),
        EpochScale("Crafting", "Minutes to years"),
        EpochScale("Local journey", "Hours to weeks"),
        EpochScale("Sect education", "Months to decades"),
        EpochScale("Cultivation retreat", "Days to millennia"),
        EpochScale("Major research undertaking", "Months to thousands of years"),
        EpochScale("Establishing a sect", "Years to centuries"),
        EpochScale("Building an empire", "Decades to millennia"),
        EpochScale("Developing an Inner World civilisation", "Centuries to millions of internal years"),
        EpochScale("Studying profound cosmic laws", "Years to entire epochs"),
    ),
})


def epoch_scale(category, name):
    """Select a single comparison without conflating local and world frequencies."""
    name = label(name)
    for row in EPOCH_SCALES[label(category)]:
        if row.name == name:
            return row
    raise KeyError(name)


def institution_span(c, school, *, earlier_years=0, year_minutes=YEAR, world=None):
    """Elapsed years of the charter, including any attested prior span.

    Use reference years by default. For a local comparison, use both
    historical readings on the named clock, even if the seat moved.
    """
    records = c.institutions.history(school)
    start = records[0].when
    end = c.now if c.institutions.active(school) else records[-1].when
    if world is not None:
        start, end = c.history.reading_at(world, start), c.history.reading_at(world, end)
    year = minutes(year_minutes, "length of year", positive=True)
    return minutes(earlier_years, "prior span") + (end - start) / year


# S9.17 comparisons use equal-length years on each side of the boundary.
INNER_YEARS = tuple((outer, rate, outer * rate) for outer, rate in (
    (1, 2), (10, 5), (50, 10), (100, 50), (500, 100), (1_000, 250),
    (10_000, 1_000), (100_000, 10_000), (1_000_000, 10_000),
))


@dataclass(frozen=True, slots=True)
class InnerSpan:
    """A full projection and the possible part through the next question."""

    since_survey: Fraction
    relative_rate: Fraction
    projected_years: Fraction
    until_review: Fraction
    due: tuple[str, ...]


def inner_span(c, world, outer_years, *, exterior, outer_year_minutes=YEAR, year_minutes=YEAR):
    """Preview an exterior wait. Keep surveys, clocks and delegated limits intact."""
    world, exterior = label(world), label(exterior)
    outer = minutes(outer_years, "outer years")
    length = minutes(outer_year_minutes, "outer year", positive=True)
    year = minutes(year_minutes, "inner year", positive=True)
    report = c.inner_worlds.report(world, exterior=exterior)
    if world == exterior or not report.supported or not c.cosmos.supported(exterior):
        raise ValueError("compare two distinct supported worlds")
    request = c.reference_duration(exterior, outer * length)
    cap = request
    if c.intervals.current() is not None:
        cap = min(cap, c.intervals.preview().duration)
    delay, due = c.intervals.intersections(cap)
    local_year = c.reference_duration(world, year)
    return InnerSpan(report.local_since_survey / year, report.relative_rate,
                     request / local_year, delay / local_year, due)


@dataclass(frozen=True, slots=True)
class GenerationWindow:
    """One keeper-confirmed influence at a place and its districts.

    Start is inclusive and end exclusive in absolute local minutes. The
    keeper supplies the relevant birth, education or discovery cohort.
    The weighted draw records its basis in Lives. Nobody already established
    acquires new gifts from the passage of time.
    """

    place: str
    start: Number
    end: Number
    cause: str
    generation: str
    threshold: str
    factor: Number

    def __post_init__(self):
        for field in ("place", "cause", "generation", "threshold"):
            object.__setattr__(self, field, label(getattr(self, field)))
        for field in ("start", "end", "factor"):
            object.__setattr__(self, field, minutes(getattr(self, field), field))
        if self.start >= self.end:
            raise ValueError("choose a nonempty local interval")
        band = GENERATIONS.get(self.generation)
        if band is None or not band[0] <= self.factor <= band[1]:
            raise ValueError("use the Scale V factor for this generation")

    def _sample(self, c, site, at):
        site = self.place if site is None else label(site)
        world = c.atlas.place(self.place).world
        if c.atlas.place(site).world != world or not c.cosmos.supported(world):
            raise ValueError("use one supported local clock")
        now = c.reading(world)
        stamp = now if at is None else minutes(at, "cohort date")
        if stamp > now:
            raise ValueError("choose an observed cohort")
        context = {}
        if self.start <= stamp < self.end and c.atlas.contains(self.place, site):
            context = dict(generation=self.generation, threshold=self.threshold, factor=self.factor)
        return site, stamp, context

    def project(self, c, size, *, cohort=TALENT, site=None, at=None):
        """Expected counts for that sample, including its rarer nested grades."""
        _, _, context = self._sample(c, site, at)
        return cohort.project(size, **context)

    def weigh(self, c, who, *, field, pool, cohort=TALENT, site=None, at=None, depends=()):
        """Set one private creation table. The ordinary draw remains separate."""
        site, stamp, context = self._sample(c, site, at)
        basis = f"{label(pool)} · {site} at local minute {stamp}"
        if context:
            basis += f" · {self.cause} · {self.place} [{self.start}, {self.end})"
        return cohort.weigh(c.lives, who, field=field, pool=basis, depends=depends, **context)
