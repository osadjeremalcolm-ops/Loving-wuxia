"""Scale VII. Inner Worlds associated with resident practitioners.

Reference ranges describe possible interiors. Only an established world, its
clock, routes and surveys can tell us what a particular practitioner sustains.
"""

from dataclasses import dataclass
from fractions import Fraction

from .census import Count
from .realm_map import REED_SKY
from .realms import realm
from .standards import RealmDistribution


@dataclass(frozen=True, slots=True)
class InnerScale:
    """Area, inner time per outer unit and possible intelligent residents.

    None leaves a comparison unquantified. Even an exceptional rate requires
    independent support. No endpoint imposes a limit or grants an ability.
    """

    rank: int
    guidance: str
    area_km2: tuple[Fraction, Fraction] | None = None
    ordinary_rate: tuple[int, int] | None = None
    exceptional_rate: int | None = None
    residents: tuple[int, int] | None = None


def _measured(rank, area, ordinary_high, exceptional, residents, guidance):
    return InnerScale(rank, guidance, (Fraction(area[0]), Fraction(area[1])),
                      (1, ordinary_high), exceptional, residents)


INNER_SCALES = (
    InnerScale(1, "Refining the body establishes no independent Inner World."),
    InnerScale(2, "An open meridian carries a current. It has no independent territory."),
    InnerScale(3, "A gathered reserve alone provides no independent territory or clock."),
    InnerScale(4, "A durable foundation can support a seed. It has no independent interior."),
    InnerScale(5, "An Inner Seed holds the potential for a world. Establish a lasting "
                  "boundary and distinct places before treating it as one."),
    _measured(6, (Fraction(1, 10_000), 1), 1, 2, None,
              "The first bounded place might be a courtyard. Even a handful of permanent "
              "residents would need a lasting supply of air, water and food."),
    _measured(7, (1, 1_000), 2, 5, (10, 2_000),
              "Mist may flow between adjoining valleys while a village depends on a single "
              "return stream. Check what reaches both valleys in the dry season."),
    _measured(8, (100, 100_000), 3, 10, (1_000, 100_000),
              "A shared core may sustain several towns. Trace what happens to the outermost "
              "fields when the centre loses a season of rain."),
    _measured(9, (10_000, 10_000_000), 5, 25, (10_000, 10_000_000),
              "A world spirit may recognise a people's history. Establish who speaks for "
              "the settlements when their interests diverge from its own."),
    _measured(10, (1_000_000, 100_000_000), 10, 100, (1_000_000, 100_000_000),
              "A law that keeps rivers running uphill can support inland ports. Determine "
              "the fate of the fleets where that law fails."),
    _measured(11, (10_000_000, 1_000_000_000), 20, 250, (10_000_000, 1_000_000_000),
              "A domain may draw on entire watersheds. Identify who maintains the exchange "
              "and who bears the cost of projecting it outside."),
    _measured(12, (100_000_000, 10_000_000_000), 50, 500, (100_000_000, 10_000_000_000),
              "When an inner coast appears outside, establish which tides, harbours and "
              "passengers can cross and what remains when it withdraws."),
    _measured(13, (1_000_000_000, 100_000_000_000), 100, 1_000,
              (1_000_000_000, 100_000_000_000),
              "Entire civilisations may share one heaven yet reckon different seasons. "
              "Check which calendars govern each voyage and harvest."),
    _measured(14, (10_000_000_000, 1_000_000_000_000), 250, 5_000,
              (10_000_000_000, 1_000_000_000_000),
              "A distant nation may know its host only through old accounts. Trace how "
              "word of an approaching change could reach it."),
    _measured(15, (1_000_000_000_000, 100_000_000_000_000), 1_000, 10_000,
              (100_000_000_000, 100_000_000_000_000),
              "Whole histories may pass during a short absence. Establish which treaties, "
              "witnesses and institutions survive the interval."),
    _measured(16, (10_000_000_000_000, 1_000_000_000_000_000), 10_000, 100_000,
              (1_000_000_000_000, 1_000_000_000_000_000),
              "Intelligent populations can extend beyond a quadrillion. Establish the "
              "survey's reach and which peoples remain outside it."),
    InnerScale(17, "A Dao Lord may sustain one profound world or hundreds of connected "
                   "independent worlds. Several may be populated. Establish each clock "
                   "individually, potentially millions of times faster than the exterior."),
    InnerScale(18, "A Dao Sovereign may sustain world clusters or portions of a Star Sea, "
                   "with thousands of worlds or more. Civilisations can span clusters "
                   "with independent clocks and simultaneous histories."),
    InnerScale(19, "An Immortal may sustain a universe of galaxies and Star Seas, billions "
                   "or trillions of worlds and populations on a universal scale. Establish "
                   "independent cosmic chronologies and the reach of any change to them."),
    InnerScale(20, "A Transcendent may link universes or sustain independent multiverses "
                   "beyond conventional space and time. Population has no established "
                   "ceiling. Determine which temporal constraints still apply to each traveller."),
    InnerScale(21, "A well in an inner village can share a law with a spring outside. "
                   "Trace which way water flows if either source runs dry."),
    InnerScale(22, "An inner cluster may reroute grain through several stars. A second "
                   "route needs its own storehouses, carriers and local timetable."),
    InnerScale(23, "Harvests on worlds in different clusters can depend on the same "
                   "stellar tide. Name the communities affected by a diversion."),
    InnerScale(24, "Two Star Seas may use one calendar for trade. Residents still age "
                   "by local days even when the exchange rate between days changes."),
    InnerScale(25, "An inner universe can maintain its own law of refuge. Map where the "
                   "sanctuary ends and how residents can challenge a refusal."),
    InnerScale(26, "An inner multiverse may carry treaties across different laws. "
                   "Establish which claims each universe recognises on return."),
    InnerScale(27, "A library could survive the end of its universe. Distinguish the "
                   "survival of a register from the survival of those it describes."),
    InnerScale(28, "A chain of harbours can join separate multiverses. Each shore keeps "
                   "its own survey and visitors must be counted only once in a shared census."),
    InnerScale(29, "A seed in the Unformed Expanse might establish succession before "
                   "distance. Verify air, time and shelter before placing residents inside."),
    InnerScale(30, "A heaven can found a daughter heaven without involving the original "
                   "practitioner. Independent descendants can refuse a census or close a road."),
)


def inner_scale(rank: int | str) -> InnerScale:
    """Look up a comparison by canonical rank or exact realm name."""
    return INNER_SCALES[realm(rank).rank - 1]


@dataclass(frozen=True, slots=True)
class WorldBand:
    """Opening model for one host rank. The final row includes every higher rank."""

    rank: int
    primary: int
    inhabited: int
    mean_residents: int

    @property
    def share(self) -> Fraction:
        """Share of primary worlds with permanent intelligent communities."""
        return Fraction(self.inhabited, self.primary)

    @property
    def residents(self) -> int:
        return self.inhabited * self.mean_residents


# One primary interior per resident host. Additional and nested worlds are
# outside this projection. Interior residents stay separate from Reed Sky's roll.
PRIMARY_WORLDS = tuple(
    WorldBand(rank, REED_SKY[rank - 1] if rank < 16 else sum(REED_SKY[15:]),
              inhabited, mean)
    for rank, inhabited, mean in (
        (6, 480_000, 8),
        (7, 4_800_000, 100),
        (8, 4_320_000, 10_000),
        (9, 1_140_000, 100_000),
        (10, 96_000, 5_000_000),
        (11, 30_600, 50_000_000),
        (12, 8_100, 500_000_000),
        (13, 1_080, 5_000_000_000),
        (14, 162, 50_000_000_000),
        (15, 12, 5_000_000_000_000),
        (16, 3, 40_000_000_000_000),
    )
)
PRIMARY_TOTAL = sum(row.primary for row in PRIMARY_WORLDS)
INHABITED_TOTAL = sum(row.inhabited for row in PRIMARY_WORLDS)
INNER_RESIDENTS = sum(row.residents for row in PRIMARY_WORLDS)


@dataclass(frozen=True, slots=True)
class InnerEstimate:
    """Model based on host counts. Fractions are expectations, never a census.

    Bounds propagate uncertainty in the host roll only. Actual communities
    and residents can fall outside these intervals.
    """

    primary: Count
    inhabited: tuple[Fraction, Fraction]
    residents: tuple[Fraction, Fraction]


def estimate_inner_worlds(distribution: RealmDistribution) -> InnerEstimate:
    """Apply Reed Sky's opening shares to a dated distribution without changing it."""
    def projection(weight):
        # Adjacent rank populations share a threshold. Collect its coefficient
        # before bounding the sum so we never assign two values to one count.
        # The inhabited share falls at rank 16, so a coefficient can be negative.
        low = high = previous = Fraction()
        for row in PRIMARY_WORLDS:
            count = distribution.at_least(row.rank)
            current = weight(row)
            delta = current - previous
            ends = delta * count.low, delta * count.high
            low += min(ends)
            high += max(ends)
            previous = current
        return low, high

    return InnerEstimate(distribution.at_least(6), projection(lambda r: r.share),
                         projection(lambda r: r.share * r.mean_residents))
