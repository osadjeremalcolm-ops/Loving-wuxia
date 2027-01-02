"""Shared scale for creations. A realm band describes usual working conditions."""

from dataclasses import dataclass
from fractions import Fraction

from .creation import POWER, QUALITY

DIVISIONS = ("Low", "Middle", "High", "Peak")
BANDS = ((0, 3), (2, 4), (3, 5), (4, 7), (6, 9), (8, 11), (10, 14),
         (13, 17), (16, 21), (19, 25), (23, 30))
SCARCITY = ("Abundant", "Common", "Local", "Uncommon", "Rare", "Scarce",
            "Restricted", "Singular", "Unique", "Lost")


@dataclass(frozen=True, slots=True)
class Grade:
    index: int
    major: int
    division: int
    name: str
    realms: tuple[int, int]

    @property
    def market_factor(self):
        return Fraction((100, 119, 141, 168)[self.division - 1] * 2 ** (self.major - 1), 100)


def grade(index: int) -> Grade:
    if type(index) is not int or not 1 <= index <= 44:
        raise ValueError("creation grade must be an integer from 1 to 44")
    major, division = divmod(index - 1, 4)
    return Grade(index, major + 1, division + 1, f"{DIVISIONS[division]} {POWER[major]}",
                 BANDS[major])


def finish_factors(quality: int) -> tuple[Fraction, Fraction, Fraction]:
    """Eligible output, durability and expenditure for a quality-sensitive function."""
    if type(quality) is not int or quality not in range(1, len(QUALITY) + 1):
        raise ValueError("quality must be 1 to 5")
    return tuple(Fraction(row[quality - 1], 100) for row in
                 ((60, 80, 100, 115, 130), (50, 75, 100, 130, 165), (150, 120, 100, 90, 80)))


@dataclass(frozen=True, slots=True)
class CreationGuide:
    power: Grade
    realm: int
    quality: int
    fit: str
    qi: int
    outlet: int
    prepared_m: tuple[int, int] | None
    output: Fraction
    durability: Fraction
    cost: Fraction


def creation_guide(index, rank, quality=3):
    """Compare an intended design with a reference practitioner, before any personal fit."""
    from .energy_scale import energy_scale
    from .reach import reach
    from .realms import realm

    if type(rank) is not int:
        raise ValueError("use a numeric realm rating")
    rank = realm(rank).rank
    power = grade(index)
    low, high = power.realms
    fit = "underpowered" if rank > high else "outside ordinary reach" if rank < low else "typical"
    scale = energy_scale(rank)
    return CreationGuide(power, rank, quality, fit, scale.capacity, scale.outlet,
                         reach(rank).prepared_m, *finish_factors(quality))
