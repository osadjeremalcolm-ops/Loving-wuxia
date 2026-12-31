"""Scale IX.7–12. Compare a life against history without awarding time or abilities.

All comparisons use 365-day years. Only an individual, evidenced assessment
writes to Longevity. Actual forecasts retain each body's registered year.
"""

from dataclasses import dataclass
from fractions import Fraction
from types import MappingProxyType
from typing import NamedTuple

from .era_scale import ANCHORS, ERAS, TIME_UNITS, YEAR
from .geography import Number, label
from .longevity import Forecast, Renewal, RenewalChange
from .realms import realm
from .routes import minutes


Span = tuple[Number, Number] | str

SPECIES_LIFESPANS = MappingProxyType({
    "Human": (70, 90),
    "Short-lived intelligent beast": (20, 60),
    "Ordinary intelligent beast": (60, 180),
    "Fox": (150, 400),
    "Tiger or lion": (100, 250),
    "Crane": (200, 600),
    "Serpent": (150, 500),
    "Turtle": (500, 3_000),
    "Giant": (200, 800),
    "Long-lived humanoid": (300, 1_500),
    "Lesser dragon": (1_000, 5_000),
    "True dragon": (5_000, 30_000),
    "Ancient dragon": (30_000, 300_000),
    "Ordinary plant": (200, 2_000),
    "Ancient awakened tree": (5_000, 100_000),
    "Fungal collective": (100, 10_000),
    "Lesser elemental": (100, 1_000),
    "Greater elemental": (1_000, 20_000),
    "Mountain or river spirit": (10_000, 1_000_000),
    "Celestial": (500, 10_000),
    "Demonic": (80, 10_000),
    "Constructed intelligent being": "Depends on maintenance",
    "Independent deceased being": "Depends on spiritual continuity",
    "Lantern whale": (100_000, 10_000_000),
    "Primordial being": "Millions to billions of years or longer",
})


class AttainmentAges(NamedTuple):
    practitioner: Number
    genius: Number
    prodigy: Number


@dataclass(frozen=True, slots=True)
class LifeScale:
    """The three attainment ages are separate illustrative life histories."""

    rank: int
    name: str
    lifespan: Span
    progression: Span | None
    attainment: AttainmentAges | None
    obstacle: str

    def differences(self, age: Number) -> AttainmentAges | None:
        """Signed years compared with each example at an established crossing."""
        age = minutes(age, "age")
        if self.attainment is not None:
            return AttainmentAges(*(age - n for n in self.attainment))
        return None


_UPPER = {
    16: "Millions of years through world renewal",
    17: "Potentially hundreds of millions or billions of years",
    18: "Potentially successive lifetimes of entire worlds",
    19: "No natural death through ordinary ageing under the attained conditions",
    20: "Potentially beyond conventional temporal existence",
}


def _stage(rank, progression, ages, obstacle):
    entry = realm(rank)
    return LifeScale(rank, entry.name, entry.age_band or _UPPER[rank], progression,
                     AttainmentAges(*ages) if ages else None, obstacle)


LIFE_SCALES = (
    LifeScale(0, "Ordinary human", SPECIES_LIFESPANS["Human"], None, None, ""),
    _stage(1, (Fraction(6 * TIME_UNITS["Standard month"], YEAR), 5), (14, 10, 7),
           "Retaining refinement through a change of load"),
    _stage(2, (2, 15), (22, 15, 9), "Creating dependable circulation"),
    _stage(3, (5, 35), (40, 21, 12), "Independently sustaining spiritual reserves"),
    _stage(4, (15, 80), (85, 32, 16), "Establishing a stable cultivation foundation"),
    _stage(5, (30, 120), (155, 55, 22), "Holding the potential for independent existence"),
    _stage(6, (50, 200), (270, 90, 32), "Stabilising an actual internal reality"),
    _stage(7, (100, 350), (450, 145, 48), "Sustaining distinct regions in exchange"),
    _stage(8, (150, 600), (780, 250, 75), "Integrating developing systems"),
    _stage(9, (300, 1_200), (1_350, 480, 130), "Independent spiritual responsiveness"),
    _stage(10, (500, 2_500), (2_700, 900, 250), "Establishing a functioning law"),
    _stage(11, (1_000, 5_000), (5_400, 1_700, 500), "Holding authority across a boundary"),
    _stage(12, (2_500, 10_000), (10_800, 3_200, 1_000), "Externalising internal existence"),
    _stage(13, (5_000, 25_000), (22_000, 6_500, 2_500), "Sustaining an external order"),
    _stage(14, (10_000, 60_000), (45_000, 15_000, 6_000), "Independent support"),
    _stage(15, (30_000, 150_000), (90_000, 35_000, 15_000), "Coordinating world-scale cycles"),
    _stage(16, (100_000, 600_000), (240_000, 90_000, 40_000), "Governing a functioning world"),
    _stage(17, "Hundreds of thousands to millions of years", (2_000_000, 500_000, 180_000),
           "Applying a principle across realities"),
    _stage(18, "Millions to hundreds of millions of years", (80_000_000, 12_000_000, 2_000_000),
           "Establishing new fundamental relationships"),
    _stage(19, "Hundreds of millions to billions of years", (2_600_000_000, 300_000_000, 30_000_000),
           "Enduring continuity"),
    _stage(20, "Entire cosmic ages or an exceptional moment", None,
           "Overcoming a fundamental condition"),
)


def life_scale(rank: int | str) -> LifeScale:
    """Rank zero supplies the ordinary human comparison beside the twenty realms."""
    if type(rank) is int and rank == 0:
        return LIFE_SCALES[0]
    return LIFE_SCALES[realm(rank).rank]


SOCIAL_AGES = (
    (10, 20, "Young disciple, student or emerging talent"),
    (20, 40, "Young martial artist or promising cultivator"),
    (40, 80, "Experienced practitioner, still young in many cultivation circles"),
    (80, 150, "Respected senior within ordinary society"),
    (150, 300, "Sect elder or established family ancestor"),
    (300, 800, "Grand elder, founder or longstanding regional figure"),
    (800, 2_000, "Ancient expert within most kingdoms"),
    (2_000, 5_000, "Living historical figure"),
    (5_000, 20_000, "Ancient master known across numerous generations"),
    (20_000, 100_000, "Remnant of older civilisations"),
    (100_000, 1_000_000, "Living witness to entire historical ages"),
    (1_000_000, 100_000_000, "Ancient sovereign or world-spanning existence"),
    (100_000_000, 1_000_000_000, "Witness to the rise and disappearance of civilisations"),
    (1_000_000_000, None, "Potentially primordial historical witness"),
)


def social_age(age: Number) -> tuple[str, ...]:
    """Show both comparisons at a shared boundary. Local customs take precedence."""
    age = minutes(age, "age")
    return tuple(text for low, high, text in SOCIAL_AGES
                 if low <= age and (high is None or age <= high))


class Witness(NamedTuple):
    """A favourable human comparison at the opening date, assuming ordinary elapsed time."""

    event: str
    years_ago: int
    rank: int

    @property
    def name(self):
        return life_scale(self.rank).name


WITNESSES = (
    Witness("Treaty of Open Ferries", ANCHORS["Treaty of Open Ferries"], 0),
    Witness("Ash Rains", ANCHORS["Ash Rains"], 0),
    Witness("First restored district well", ANCHORS["First dependable restored district well"], 4),
    Witness("Gathering of the Walking Masters", ANCHORS["Walking Masters gathering"], 7),
    Witness("Closure of the Court road", ANCHORS["Last public Court connection"], 8),
    Witness("Beginning of the War of Empty Roofs", ANCHORS["War of Empty Roofs"], 9),
    Witness("Foundation of the Court", ANCHORS["Court of Ten Thousand Eaves"], 12),
    Witness("Beginning of the Hundred Paths", ANCHORS["Hundred Paths"], 14),
    Witness("Age of Borrowed Breaths", ANCHORS["Age of Borrowed Breaths"], 15),
    Witness("Beginning of the Great Golden Age", ERAS[17].years_ago, 16),
    Witness("First great cultivation civilisations", ERAS[10].years_ago, 17),
)


@dataclass(frozen=True, slots=True)
class LifeReport:
    """Years on each clock, attainment and an existing private prognosis.

    The forecast itself uses the original registration units. Reference tenure
    starts at the recorded rank change or opening record. No training, age at
    attainment or memory is inferred from that interval.
    """

    scale: LifeScale | None
    highest: int | None
    age: Fraction
    mind_years: Fraction | None
    active_years: Fraction | None
    reference_tenure: Fraction | None
    forecast: Forecast | None
    reference_remaining: Fraction | None
    species_lifespan: Span | None
    social_age: tuple[str, ...]


def life_report(c, body: str, *, species: str | None = None) -> LifeReport:
    """Project remaining reference years at today's rate if the body stays here.

    Choose a species comparison explicitly. A new form can conceal an older
    lineage and a person's original body can be younger than the conscious self.
    """
    body = label(body)
    exposure = c.longevity.exposure(body)
    forecast = c.longevity.forecast(body)
    age = exposure.age * exposure.year_minutes / YEAR
    lifespan = None if species is None else SPECIES_LIFESPANS[label(species)]
    scale = highest = tenure = remaining = mind = active = None
    if exposure.owner is not None:
        mind, active = exposure.mind_elapsed / YEAR, exposure.mind_active / YEAR
        try:
            history = c.progression.history(exposure.owner)
        except KeyError:
            history = ()
        if history:
            current = history[-1]
            scale, highest = life_scale(current.rank), current.highest
            if exposure.state != "ended":
                since = current.when
                for entry in reversed(history):
                    if entry.rank != current.rank:
                        break
                    since = entry.when
                tenure = (c.now - since) / YEAR
        if exposure.state != "ended" and forecast is not None and forecast.remaining is not None:
            world = c.atlas.place(c.atlas.position(body)).world
            remaining = c.reference_duration(world, forecast.remaining * exposure.year_minutes) / YEAR
    return LifeReport(scale, highest, age, mind, active, tenure, forecast, remaining,
                      lifespan, social_age(age))


def assess_lifetime(c, body: str, total: Number | None, *, reason: str, loss=None,
                    depends_on=None, decline=None, horizon=None) -> RenewalChange:
    """Record the keeper's total from birth, loss and horizon in 365-day years.

    None for total means an open estimate. Omitted losses and supports carry
    forward. Keep an existing decline's remaining horizon when reassessing the
    same process. Use Longevity.rejuvenate for an actual restoration.
    """
    body = label(body)
    age = c.longevity.exposure(body)
    prior = c.longevity.forecast(body)
    old = prior.renewal if prior else Renewal()

    def convert(years):
        return minutes(years, "years") * YEAR / age.year_minutes

    total = None if total is None else convert(total)
    loss = old.loss if loss is None else convert(loss)
    depends_on = old.depends_on if depends_on is None else depends_on
    decline = old.decline if decline is None else decline
    if horizon is not None:
        horizon = convert(horizon)
    elif old.horizon is not None and decline == old.decline:
        horizon = prior.remaining
    renewal = Renewal(total, loss, depends_on, decline, horizon)
    return c.longevity.revise(body, renewal, reason=reason)
