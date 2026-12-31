"""Scale V. Private creation draws from a stated comparison group.

A threshold includes every rarer grade. Projections retain fractional
expectations even in a village. The keeper's draw uses disjoint integer bins
and the ordinary life history, with no changes to an existing person's gifts.
"""

from dataclasses import dataclass
from fractions import Fraction
from math import lcm
from types import MappingProxyType

from .geography import label
from .harvest import _count
from .roots import ROOT_GRADES
from .routes import minutes


# Exceptional convergences and unique gifts need an individual account.
GENERATIONS = MappingProxyType({
    "declining": (Fraction(1, 10), Fraction(1, 2)),
    "spiritually weak": (Fraction(1, 2), Fraction(9, 10)),
    "ordinary": (1, 1),
    "prosperous": (Fraction(3, 2), 3),
    "golden": (3, 10),
    "great golden": (10, 30),
    "competing prodigies": (30, 100),
})


@dataclass(frozen=True, slots=True)
class Cohort:
    """Cumulative shares of one trait in one eligible pool, least rare first."""

    name: str
    shares: tuple[tuple[str, Fraction], ...]

    def __post_init__(self):
        rows = tuple((label(k), minutes(v, "share")) for k, v in self.shares)
        if not rows or rows[0][1] != 1 or len(dict(rows)) != len(rows):
            raise ValueError("begin with the whole group and name each grade once")
        if any(a < b for (_, a), (_, b) in zip(rows, rows[1:])):
            raise ValueError("a rarer threshold must fit in the preceding group")
        object.__setattr__(self, "name", label(self.name))
        object.__setattr__(self, "shares", rows)

    def project(self, size, *, generation="ordinary", threshold=None, factor=1):
        """Expected count at each grade or higher, never a quota.

        The chosen threshold and all rarer grades keep their relative mix.
        The immediately lower grade supplies or receives the difference.
        Where that would be impossible, use a locally established distribution.
        """
        size = _count(size, zero=True)
        factor = minutes(factor, "frequency factor", positive=True)
        band = GENERATIONS.get(label(generation))
        if not band or not band[0] <= factor <= band[1]:
            raise ValueError("choose a factor inside the named generation band")
        rates = dict(self.shares)
        if threshold is None:
            if factor != 1:
                raise ValueError("specify which trait is emerging or being discovered")
        else:
            threshold = label(threshold)
            if threshold not in rates or threshold == self.shares[0][0]:
                raise ValueError("choose a named threshold inside the eligible pool")
            grades = tuple(rates)
            start = grades.index(threshold)
            if rates[threshold] * factor > rates[grades[start - 1]]:
                raise ValueError("the adjusted group exceeds the enclosing grade")
            for grade in grades[start:]:
                rates[grade] *= factor
        return {grade: size * rate for grade, rate in rates.items()}

    def weights(self, **context):
        """Exact single-grade bins, omitting grades that have no tickets."""
        rates = self.project(1, **context)
        total = lcm(*(v.denominator for v in rates.values()))
        cutoffs = [int(total * v) for v in rates.values()] + [0]
        return tuple((grade, a - b) for grade, a, b in zip(rates, cutoffs, cutoffs[1:])
                     if a > b)

    def weigh(self, lives, who, *, field, pool, generation="ordinary", threshold=None,
              factor=1, depends=()):
        """Save one table before drawing. Name the discipline and peers in pool."""
        weights = self.weights(generation=generation, threshold=threshold, factor=factor)
        basis = f"{self.name} · {label(pool)} · {label(generation)}"
        if threshold is not None:
            basis += f" · {label(threshold)} or higher ×{factor}"
        return lives.weigh(who, field, weights, basis=basis, depends=depends)


ROOTS = Cohort("Spirit root quality among cultivators", tuple(zip(ROOT_GRADES, (
    1, Fraction(3, 5), Fraction(1, 5), Fraction(1, 100), Fraction(1, 5_000),
    Fraction(1, 500_000), Fraction(1, 50_000_000), Fraction(1, 5_000_000_000),
    Fraction(1, 500_000_000_000), Fraction(1, 20_000_000_000_000)), strict=True)))

TALENT = Cohort("Comparative aptitude", (
    ("Typical or below", 1),
    ("Above average", Fraction(1, 4)),
    ("Talented", Fraction(1, 10)),
    ("Highly talented", Fraction(1, 100)),
    ("Exceptional talent", Fraction(1, 1_000)),
    ("Genius", Fraction(1, 10_000)),
    ("Great genius", Fraction(1, 100_000)),
    ("Regional prodigy", Fraction(1, 1_000_000)),
    ("National prodigy", Fraction(1, 10_000_000)),
    ("Peerless genius", Fraction(1, 100_000_000)),
    ("Continental genius", Fraction(1, 10_000_000_000)),
    ("Heaven-defying genius", Fraction(1, 1_000_000_000_000)),
    ("Era-defining genius", Fraction(1, 100_000_000_000_000)),
))

CONSTITUTIONS = Cohort("Constitution", (
    ("No special constitution", 1),
    ("Minor beneficial", Fraction(1, 100)),
    ("Uncommon", Fraction(1, 1_000)),
    ("Rare", Fraction(1, 10_000)),
    ("Extraordinary", Fraction(1, 1_000_000)),
    ("Heavenly", Fraction(1, 100_000_000)),
    ("Saint", Fraction(1, 10_000_000_000)),
    ("Divine", Fraction(1, 1_000_000_000_000)),
    ("Immortal", Fraction(1, 100_000_000_000_000)),
))

BLOODLINE = Cohort("Ancestral expression in the example family", (
    ("Ancestry", 1),
    ("Detectable inherited characteristics", Fraction(1, 5)),
    ("Useful supernatural trait", Fraction(1, 50)),
    ("Substantial ancestral ability", Fraction(1, 1_000)),
    ("Powerful ancestral expression", Fraction(1, 20_000)),
    ("Recovered ancient progenitor ability", Fraction(1, 2_000_000)),
))
