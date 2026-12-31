"""Scale III. Descriptive ranges for the keeper, independent of danger and power."""

from dataclasses import dataclass
from fractions import Fraction as F

from .routes import minutes


@dataclass(frozen=True, slots=True)
class ScaleBand:
    name: str
    low: int | F
    high: int | F | None

    def overlaps(self, low, high):
        # Lower edges are inclusive. A broad survey can touch several bands.
        return (self.high is None or low < self.high) and high >= self.low


def _steps(edges, *names):
    return tuple(ScaleBand(name, lo, hi) for name, lo, hi in
                 zip(names, edges, (*edges[1:], None), strict=True))


# Length, height and depth in km. Areas in km². Stepped scales stay open above.
LINEAR = {
    "sky": _steps((0, 10, 50, 200, 1000, 10_000), "Lower sky", "Cloud territories",
                  "Upper sky", "Heavenly winds", "High celestial territories",
                  "Outer spiritual atmosphere"),
    "submerged": _steps((0, F(1, 5), 2, 10, 30, 100, 300, 1000),
                        "Coastal shallows", "Continental shelf", "Upper ocean", "Middle ocean",
                        "Deep ocean", "Abyssal plain", "Trench", "Primordial abyss"),
    "underground": _steps((0, F(1, 2), 5, 50, 200, 1000, 10_000),
                          "Shallow ground", "Upper underground", "Middle underground",
                          "Deep underground", "Subterranean kingdoms", "Ancient domains",
                          "Primordial depths"),
    "cavern": _steps((F(1, 100), 10, 100, 1000, 10_000, 500_000), "Ordinary cavern",
                     "Great cavern", "Valley", "Territory", "Underground continent",
                     "Primordial world"),
    "mountain": _steps((F(1, 20), 1, 5, 15, 50, 200, 1000), "Hill", "Ordinary mountain",
                       "Great mountain", "Colossal mountain", "Heaven-reaching mountain",
                       "World mountain", "Primordial mountain"),
    "range": _steps((20, 500, 5000, 30_000, 200_000, 1_000_000), "Local range",
                    "Regional range", "Great range", "Continental range",
                    "Supercontinental range", "Primordial range"),
    "river": (ScaleBand("Stream", 1, 100), ScaleBand("Local river", 50, 1000),
              *_steps((1000, 10_000, 50_000, 300_000, 1_000_000),
                      "Regional river", "Great river", "Continental river",
                      "Supercontinental river", "Primordial river system")),
    "tree": _steps((F(3, 1000), F(1, 20), F(3, 20), F(1, 2), 2, 20, 200, 2000),
                   "Ordinary tree", "Great tree", "Giant tree", "Colossal tree",
                   "Ancient spirit tree", "Heavenly tree", "World tree", "Primordial tree"),
    "vein": _steps((F(1, 10), 10, 100, 5000, 50_000, 500_000, 10_000_000),
                   "Minor branch", "Local vein", "Regional vein", "Great vein",
                   "Continental vein", "World vein", "Primordial vein"),
    "lake-depth": (ScaleBand("Ordinary basin", F(1, 200), F(1, 5)),
                   ScaleBand("Great basin", F(1, 5), 2), ScaleBand("Tectonic hollow", 2, 10),
                   ScaleBand("Inland sea", F(1, 2), 15), ScaleBand("Supernatural basin", 10, None)),
    "ice": (ScaleBand("Ordinary thickness", F(1, 10), 5),
            ScaleBand("Exceptional thickness", 10, 100)),
    "canyon": (ScaleBand("Ordinary depth", F(1, 10), 3),
               ScaleBand("Exceptional depth", 10, 500)),
}


def _breadths(primary, spans):
    return tuple(ScaleBand(b.name, low, high)
                 for b, (low, high) in zip(LINEAR[primary], spans, strict=True))


LINEAR["mountain-base"] = _breadths("mountain", (
    (F(1, 2), 10), (5, 50), (20, 200), (100, 1000), (500, 5000), (2000, 30_000), (10_000, None)))
LINEAR["range-width"] = _breadths("range", (
    (5, 100), (50, 500), (200, 2000), (1000, 20_000), (10_000, 100_000), (50_000, None)))
LINEAR["river-width"] = _breadths("river", (
    (F(1, 1000), F(1, 50)), (F(1, 100), F(1, 5)), (F(1, 10), 2), (F(1, 2), 10),
    (1, 50), (10, 200), (50, None)))


def _landscape(start, end, exceptional):
    return (ScaleBand("Common extent", start, end), ScaleBand("Intermediate extent", end, exceptional),
            ScaleBand("Exceptional extent", exceptional, None))


AREAL = {
    "desert": _landscape(10_000, 5_000_000, 100_000_000_000),
    "grassland": _landscape(10_000, 10_000_000, 80_000_000_000),
    "savannah": _landscape(10_000, 5_000_000, 30_000_000_000),
    "wetland": _landscape(100, 500_000, 10_000_000_000),
    "tundra": _landscape(10_000, 10_000_000, 100_000_000_000),
    "glacier": _landscape(1000, 10_000_000, 200_000_000_000),
    "plateau": _landscape(1000, 5_000_000, 50_000_000_000),
    "volcanic": _landscape(100, 500_000, 5_000_000_000),
    "island": (ScaleBand("Islet", 0, 1), ScaleBand("Small island", 1, 100),
               ScaleBand("Lesser island", 100, 10_000), ScaleBand("Major island", 10_000, 100_000),
               ScaleBand("Greater island", 100_000, 1_000_000),
               ScaleBand("Colossal island", 1_000_000, 10_000_000),
               ScaleBand("Continental island", 10_000_000, 50_000_000)),
    "floating": _steps((0, F(1, 100), 10, 1000, 100_000, 10_000_000, 1_000_000_000),
                       "Platform", "Small floating island", "Floating island", "Great floating island",
                       "Floating territory", "Floating continent", "Primordial sky continent"),
    "lake": _steps((0, 10, 1000, 100_000, 1_000_000, 50_000_000, 1_000_000_000),
                   "Pond", "Ordinary lake", "Great lake", "Colossal lake", "Inland sea",
                   "Greater inland sea", "Continental inland ocean"),
    "forest": _steps((1, 500, 50_000, 1_000_000, 20_000_000, 500_000_000, 5_000_000_000),
                     "Local woodland", "Regional forest", "Great forest", "Ancient forest",
                     "Vast wilderness", "Continental forest", "Primordial forest"),
    "exclusion": _steps((0, 10, 1000, 100_000, 10_000_000, 1_000_000_000, 100_000_000_000),
                        "Local anomaly", "Minor zone", "Regional zone", "Great zone",
                        "Ancient zone", "Continental zone", "Primordial exclusion"),
}


def terrain_bands(kind: str, low, high=None) -> tuple[str, ...]:
    """Possible descriptions at a measured scale. Requires a chosen feature type."""
    lo = minutes(low, "lower measure")
    hi = lo if high is None else minutes(high, "upper measure")
    if lo > hi:
        raise ValueError("upper measure below lower measure")
    bands = LINEAR[kind] if kind in LINEAR else AREAL[kind]
    return tuple(band.name for band in bands if band.overlaps(lo, hi))
