"""Shared comparison in refined qi. All continuous rates are per local second."""

from dataclasses import dataclass
from fractions import Fraction
from types import MappingProxyType

from .realms import realm

# Before cultivation and Body Tempering use vital effort. Meridian Opening
# circulates a small charge. A lasting refined store begins at Qi Gathering.
_POWERS = (None, None, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 14, 15, 17, 19, 21,
           24, 27, 30, 33, 36, 39, 42, 45, 48, 51, 54, 57, 60, 63)
# Intense endurance, dry, in local seconds. Later examples apply only to an
# embodied practitioner actively supporting a physical manifestation.
_SECONDS = (0, 0, 900, 2400, 7200, 12600, 21600, 39600, 86400, 172800, 302400,
            500000, 1209600, 2419200, 7776000, 15552000, 63072000)
# Nominal spending in millionths of the reference store. One cycle for a
# release, one second for continuous work. Small early pools use whole costs.
_RATES = MappingProxyType({
    "perception": Fraction(1, 200), "reinforcement": Fraction(1, 4),
    "negligible": Fraction(1, 10), "major": 1000, "supreme": 50000,
    "movement": 1, "ordinary": 5, "advanced": 50, "defence": 250,
    "domain": 5000, "upkeep": 15, "signature": 15000,
    "ultimate": 100000, "forbidden": 400000, "breakthrough": 25000,
    "projection": 10000, "creation": 50000,
})
CONTINUOUS = ("perception", "reinforcement", "movement", "upkeep", "intense")


def capacity(rank):
    rank = 0 if type(rank) is int and rank == 0 else realm(rank).rank
    return 10 ** _POWERS[rank] if rank >= 2 else 0


@dataclass(frozen=True, slots=True)
class EnergyScale:
    rank: int
    capacity: int
    outlet: int
    ordinary: int
    intense_per_second: Fraction
    regeneration_per_second: Fraction
    absorption_per_second: Fraction

    def cost(self, kind):
        if kind == "intense":
            return self.intense_per_second
        if kind not in _RATES:
            raise ValueError("choose a known expenditure or give a measured price")
        if not self.capacity:
            return 0
        raw = Fraction(self.capacity * _RATES[kind], 1_000_000)
        if kind in CONTINUOUS:
            return max(raw, self.intense_per_second * _RATES[kind] / 2)
        if kind == "ordinary":
            return self.ordinary
        floor = {"advanced": 2, "defence": 3, "signature": 5, "ultimate": 10,
                 "forbidden": 20}.get(kind, 1)
        return max(floor, int(raw))


def energy_scale(rank):
    """Reference for a middle-stage practitioner. No assignment or free refill."""
    rank = 0 if type(rank) is int and rank == 0 else realm(rank).rank
    total = capacity(rank)
    if total == 0:
        return EnergyScale(rank, 0, 0, 0, Fraction(), Fraction(), Fraction())
    seconds = _SECONDS[min(16, rank)]
    draw = Fraction(total, seconds)
    return EnergyScale(rank, total, max(10, total // 20), max(1, total // 200_000),
                       draw, draw / 4, draw * 2)
