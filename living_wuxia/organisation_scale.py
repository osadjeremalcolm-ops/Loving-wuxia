"""Scale VIII. Comparisons for independent institutions and their headquarters.

A resident can have many roles. The primary affiliation estimate counts a
cultivator once. Direct membership includes branch rolls and conventional
members. A branch, an ally or an inner civilisation adds no headquarters.
"""

from dataclasses import dataclass
from fractions import Fraction
from types import MappingProxyType

from .census import Count
from .demography import apportion
from .geography import label
from .institutions import STANDINGS
from .realm_map import LONG_LOOM, REED_SKY
from .realms import realm
from .standards import RealmDistribution


@dataclass(frozen=True, slots=True)
class SectScale:
    """Typical direct members and strongest established resident expert.

    Rank zero represents a conventional master. The final two standings
    permit institutions beyond the usual numerical comparisons.
    """

    standing: str
    members: Count | None
    experts: tuple[int, int | None]
    reach: str
    hq_km2: tuple[Fraction, Fraction] | str
    territory_km2: tuple[Fraction, Fraction] | str
    worldwide: int
    mean_members: int | None

    @property
    def open_membership(self):
        return self.standing == "Immortal Sect"


def _area(a, b):
    return Fraction(a), Fraction(b)


SECT_SCALES = (
    SectScale(STANDINGS[0], Count(10, 300), (0, 3), "Village, town or city district",
              _area(Fraction(1, 1000), 1), "Individual properties and local grounds",
              60_000_000_000, 80),
    SectScale(STANDINGS[1], Count(100, 1_000), (2, 4), "Several towns or counties",
              _area(Fraction(1, 10), 20), _area(10, 1_000), 12_000_000_000, 400),
    SectScale(STANDINGS[2], Count(500, 10_000), (4, 6), "Cities or a province",
              _area(5, 500), _area(500, 50_000), 1_200_000_000, 3_000),
    SectScale(STANDINGS[3], Count(5_000, 100_000), (6, 8), "Provinces or a kingdom",
              _area(100, 5_000), _area(10_000, 1_000_000), 120_000_000, 15_000),
    SectScale(STANDINGS[4], Count(30_000, 500_000), (8, 10), "Kingdoms or an imperial region",
              _area(1_000, 100_000), _area(100_000, 20_000_000), 4_000_000, 100_000),
    SectScale(STANDINGS[5], Count(20_000, 2_000_000), (9, 11),
              "Multiple empires and historical territories",
              _area(10_000, 1_000_000), _area(1_000_000, 100_000_000), 120_000, 350_000),
    SectScale(STANDINGS[6], Count(100_000, 5_000_000), (10, 12), "Major continental regions",
              _area(100_000, 10_000_000), _area(10_000_000, 1_000_000_000), 7_200, 1_000_000),
    SectScale(STANDINGS[7], Count(250_000, 20_000_000), (12, 14), "Continental or intercontinental",
              _area(1_000_000, 100_000_000), _area(100_000_000, 10_000_000_000),
              360, 3_000_000),
    SectScale(STANDINGS[8], Count(1_000_000, 100_000_000), (13, 16),
              "Multiple continents and independent worlds",
              "Multiple immense territories", "Continental and interworld territories",
              12, 20_000_000),
    SectScale(STANDINGS[9], None, (16, None), "Multiple worlds or cosmological networks",
              "Individually established", "Potentially numerous independent worlds",
              0, None),
)


def sect_scale(standing: str) -> SectScale:
    """Use the same ten public titles as an XI.4 assessment."""
    return SECT_SCALES[STANDINGS.index(label(standing))]


def sect_bands(members: int | Count, *, strongest=None) -> tuple[str, ...]:
    """Keep all overlapping comparisons. Never grant standing from size.

    Compare Transcendent institutions individually. An Immortal Sect can
    exceed its upper reference. A visiting expert belongs outside this test.
    """
    size = members if isinstance(members, Count) else Count(members)
    rank = None
    if strongest is not None:
        rank = 0 if type(strongest) is int and strongest == 0 else realm(strongest).rank
    return tuple(row.standing for row in SECT_SCALES
                 if row.members and row.members.low <= size.high
                 and (row.open_membership or size.low <= row.members.high)
                 and (rank is None or row.experts[0] <= rank <= row.experts[1]))


@dataclass(frozen=True, slots=True)
class SectRoll:
    """Regional counts of independent sects and primary cultivating members."""

    counts: tuple[int, ...]
    cultivators: int
    primary: int

    def __post_init__(self):
        counts = tuple(Count(n).low for n in self.counts)
        if len(counts) != len(SECT_SCALES) or counts[-1]:
            raise ValueError("supply ten tiers, handling Transcendent institutions individually")
        object.__setattr__(self, "counts", counts)
        if Count(self.primary).low > min(Count(self.cultivators).low, self.direct):
            raise ValueError("primary practitioners must fit both rolls")

    @property
    def sects(self):
        return sum(self.counts)

    @property
    def direct(self):
        """Apply the global means to each tier with a stated population."""
        return sum(n * row.mean_members for n, row in zip(self.counts, SECT_SCALES, strict=True)
                   if n)

    @property
    def non_primary(self):
        """Cultivators with a different primary affiliation."""
        return self.cultivators - self.primary

    @property
    def share(self):
        return Fraction(self.primary, self.cultivators) if self.cultivators else None


# §1 includes martial sects. §3 counts a narrower primary affiliation.
# Each comparison is a separate view on the same people.
AFFILIATIONS = MappingProxyType({
    "Cultivation and martial sects": 10,
    "Cultivation clans and ancient families": 15,
    "Governments, courts and military institutions": 8,
    "Academies, religious institutions and independent schools": 12,
    "Merchant organisations, guilds and professional associations": 15,
    "Independent cultivators and ordinary households": 40,
})


def primary_affiliations(distribution: RealmDistribution, weights=AFFILIATIONS):
    """A single exact scenario. Local surveys can replace the generic split."""
    return apportion(distribution.at_least(1), weights)


KINGDOM_CULTIVATORS = (60_000, 96_000, 96_000, 48_000, 0, 0, 0, 0, 0, 0)
SECT_ROLLS = MappingProxyType({
    "reed-sky": SectRoll(tuple(row.worldwide for row in SECT_SCALES),
                         sum(REED_SKY), 9_360_000_000_000),
    "long-loom": SectRoll((18_000_000, 3_600_000, 360_000, 36_000, 1_200, 36, 2, 0, 0, 0),
                          sum(LONG_LOOM), 2_808_000_000),
    "kingdom": SectRoll((2_000, 400, 40, 4, 0, 0, 0, 0, 0, 0),
                        3_000_000, sum(KINGDOM_CULTIVATORS)),
})


@dataclass(frozen=True, slots=True)
class SectEstimate:
    """Exact expectations from one model. These do not create local institutions."""

    counts: tuple[tuple[Fraction, Fraction], ...]
    sects: tuple[Fraction, Fraction]
    direct: tuple[Fraction, Fraction]
    primary: tuple[Fraction, Fraction]


def sect_estimate(distribution: RealmDistribution, *, model="reed-sky") -> SectEstimate:
    """Apply the selected mix to one dated roll, retaining fractional expectations.

    Bounds reflect the census alone. In particular, an expectation below one
    cannot rule out an actual headquarters, visiting expert or local branch.
    """
    ref = SECT_ROLLS[label(model)]
    people = distribution.at_least(1)

    def project(n):
        rate = Fraction(n, ref.cultivators)
        return people.low * rate, people.high * rate

    return SectEstimate(tuple(map(project, ref.counts)), project(ref.sects),
                        project(ref.direct), project(ref.primary))


# These overlapping presences include offices, households and individuals.
# The figures are never added to the resident population or one another.
WILLOWWAKE_PRESENCE = MappingProxyType({
    "Martial schools": Count(3, 6),
    "Small martial and cultivation households": Count(8, 15),
    "Recognised Mortal Sects": Count(1, 3),
    "Minor Sect branches or representatives": Count(0, 1),
    "Escort yards or offices": Count(1, 2),
    "Merchant associations": Count(1, 3),
    "Craft associations": Count(3, 6),
    "Temples and religious institutions": Count(2, 5),
    "Pharmacies and medical establishments": Count(2, 5),
    "Independent martial instructors": Count(5, 12),
    "Local constables and permanent watch": Count(15, 30),
    "Trained local militia": Count(60, 150),
    "Informal criminal groups": Count(1, 4),
    "Visiting cultivation organisations": "Seasonal",
})


@dataclass(frozen=True, slots=True)
class OrganisationBand:
    """A comparison in its own units. Contacts may belong to several networks."""

    name: str
    size: Count | str
    basis: str
    open_membership: bool = False


def _bands(basis, rows):
    return tuple(OrganisationBand(name, size, *(extra or [basis]))
                 for name, size, *extra in rows)


ORGANISATIONS = MappingProxyType({
    "martial": _bands("members", (
        ("Private martial household", Count(3, 30)),
        ("Neighbourhood martial school", Count(10, 100)),
        ("Established martial hall", Count(50, 500)),
        ("Great martial school", Count(500, 5_000)),
        ("Regional martial lineage", Count(1_000, 30_000)),
        ("Major martial association", Count(10_000, 500_000), "affiliated practitioners"),
        ("National martial alliance", Count(100_000, 5_000_000), "affiliated practitioners"),
        ("Imperial martial confederation", Count(1_000_000, 50_000_000),
         "affiliated practitioners"),
        ("International martial society", "Millions", "affiliated practitioners"),
    )),
    "academy": _bands("students", (
        ("Local academy", Count(50, 500)),
        ("Municipal academy", Count(500, 5_000)),
        ("Regional academy", Count(2_000, 20_000)),
        ("Provincial academy", Count(10_000, 100_000)),
        ("Royal academy", Count(50_000, 500_000)),
        ("Imperial academy", Count(100_000, 2_000_000)),
        ("Great cultivation academy", Count(500_000, 10_000_000)),
        ("Continental academy", Count(1_000_000, 50_000_000)),
        ("Interworld academy", "Individually established"),
    )),
    "clan": _bands("recognised members", (
        ("Ordinary household", Count(2, 20)),
        ("Extended household", Count(10, 100)),
        ("Small clan", Count(50, 500)),
        ("Established local clan", Count(500, 5_000)),
        ("Major regional clan", Count(5_000, 100_000)),
        ("Great cultivation clan", Count(50_000, 1_000_000)),
        ("Noble house with extensive branches", Count(100_000, 5_000_000)),
        ("Royal cultivation family", Count(100_000, 10_000_000)),
        ("Ancient cultivation clan", Count(1_000_000, 100_000_000)),
        ("Imperial bloodline network", Count(10_000_000, 1_000_000_000)),
        ("Sacred ancestral lineage", Count(100_000_000, 10_000_000_000)),
        ("Primordial lineage", "Potentially billions or trillions scattered across worlds"),
    )),
    "merchant": _bands("direct personnel", (
        ("Family business", Count(2, 30)),
        ("Established merchant house", Count(20, 300)),
        ("Local trading company", Count(100, 2_000)),
        ("City merchant association", Count(1_000, 20_000)),
        ("Regional trading company", Count(5_000, 100_000)),
        ("National merchant conglomerate", Count(50_000, 1_000_000)),
        ("Imperial trading organisation", Count(500_000, 10_000_000)),
        ("Continental merchant network", Count(5_000_000, 100_000_000)),
        ("Intercontinental commercial alliance", Count(50_000_000, 1_000_000_000),
         "direct personnel", True),
        ("Interworld merchant organisation", "Individually established"),
    )),
    "underworld": _bands("members", (
        ("Small criminal group", Count(3, 30)),
        ("Local gang", Count(20, 200)),
        ("Bandit stronghold", Count(50, 1_000)),
        ("Established criminal association", Count(200, 5_000)),
        ("City underworld organisation", Count(1_000, 20_000)),
        ("Regional criminal syndicate", Count(5_000, 100_000)),
        ("Major assassin organisation", Count(100, 10_000), "active specialists"),
        ("National intelligence organisation", Count(10_000, 500_000), "personnel"),
        ("Imperial shadow organisation", Count(50_000, 2_000_000), "personnel"),
        ("Continental information network", "Millions", "personnel and associates"),
    )),
    "beast": _bands("population or membership", (
        ("Small spirit beast pack", Count(5, 100)),
        ("Established beast clan", Count(100, 10_000)),
        ("Great ancestral beast family", Count(1_000, 1_000_000)),
        ("Beast territory", Count(10_000, 10_000_000)),
        ("Beast kingdom", Count(1_000_000, 1_000_000_000)),
        ("Great beast empire", Count(1_000_000_000, 100_000_000_000)),
        ("Ancient dragon lineage", "Hundreds to millions", "recognised members"),
        ("Intelligent insect civilisation", "Millions to trillions"),
        ("Spiritual forest collective", "Hundreds to billions", "independent minds"),
        ("Oceanic beast confederation", "Millions to tens of billions"),
        ("Primordial beast sovereignty", "Individually established"),
    )),
})


def organisation_bands(family: str, size: int | Count) -> tuple[OrganisationBand, ...]:
    """Compare only quantified bands. Preserve the unit of each proposed match."""
    people = size if isinstance(size, Count) else Count(size)
    return tuple(row for row in ORGANISATIONS[label(family)]
                 if isinstance(row.size, Count) and row.size.low <= people.high
                 and (row.open_membership or people.low <= row.size.high))


# Each column counts those at or above its threshold. A World Core master
# appears in all six columns but only one primary affiliation.
KINGDOM_THRESHOLDS = (1, 4, 5, 6, 7, 8)
KINGDOM_AFFILIATIONS = MappingProxyType(dict(zip(AFFILIATIONS, (
    (300_000, 3_000, 600, 80, 18, 3),
    (450_000, 3_000, 300, 30, 6, 1),
    (240_000, 2_000, 180, 12, 2, 1),
    (360_000, 2_000, 180, 9, 2, 0),
    (450_000, 1_500, 90, 7, 0, 0),
    (1_200_000, 3_500, 150, 12, 2, 1),
), strict=True)))
