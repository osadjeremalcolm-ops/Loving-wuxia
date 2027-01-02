"""Private Scale IX comparisons. These commands never open a campaign."""

from decimal import Decimal

from .cohorts import GENERATIONS
from .epoch_scale import EPOCH_SCALES, GENERATION_LENGTHS, INNER_YEARS
from .era_scale import (AGES, AGE_NOTES, ANCHORS, ERAS, GOLDEN_POPULATION, TIME_UNITS,
                        WORLD_LIFETIMES, YEAR, golden_comparison, reed_date)
from .lifetime_scale import LIFE_SCALES, SOCIAL_AGES, SPECIES_LIFESPANS, WITNESSES, life_scale

VIEWS = ("ages", "calendar", "eras", "timeline", "golden", "lifespans", "realms",
         "witnesses", "society", "inner", *EPOCH_SCALES, *(str(s.rank) for s in LIFE_SCALES))


def _n(value):
    if value.denominator == 1:
        return f"{value.numerator:,}"
    if value.denominator in (2, 5, 10):
        return format(Decimal(value.numerator) / value.denominator, ",f")
    return str(value)


def _pair(lo, hi):
    return _n(lo) if lo == hi else f"{_n(lo)}–{_n(hi)}"


def _span(value):
    return value if isinstance(value, str) else _pair(*value) + " years"


def _population(band):
    return "Unknown" if band is None else _pair(band.low, band.high)


def _realm(row):
    print(f"{row.rank} · {row.name} · {_span(row.lifespan)}")
    if isinstance(row.lifespan, str):
        print("  Review continuing support ·", _span(row.review_band), "from birth")
    if row.progression:
        print("  Pursuit ·", "6 months to 5 years" if row.rank == 1 else _span(row.progression))
        print("  Question of mastery ·", row.obstacle)
    if row.attainment:
        print("  Sample ages at attainment · " + " / ".join(map(_n, row.attainment)))


def show_history(key):
    if key == "ages":
        print("Ages at the reference present")
        for name, years in AGES.items():
            note = AGE_NOTES.get(name, "About")
            print(name, "·", note if years is None else f"{note} {years:,} years")
        print("Typical lifetimes under the stated conditions")
        for name, span in WORLD_LIFETIMES.items():
            print(name, "·", span)
    elif key == "calendar":
        print("Twelve months of thirty days and five festival days · No year zero")
        for name, length in TIME_UNITS.items():
            print(name, "·", _n(length), "minutes")
    elif key == "eras":
        print("Approximate onsets before the opening of 51 OF")
        for index, row in enumerate(ERAS, 1):
            print(f"{index} · {row.name} · {_pair(row.years_ago, row.earliest)} years ago")
    elif key == "timeline":
        print("Long Loom · Historical comparisons on the first morning of 51 OF")
        for name, ago in ANCHORS.items():
            year = reed_date(-ago * YEAR).year
            label = f"{year} OF" if year > 0 else f"{-year:,} before opening"
            qualifier = "around " if name == "Long Thinning" else ""
            print(f"{name} · {qualifier}{ago:,} years ago · {label}")
    elif key == "golden":
        print("Great Golden Age ·", _population(GOLDEN_POPULATION), "intelligent inhabitants")
        print("Cumulative thresholds · Present of Many Dawns · Golden Age peak")
        for row in golden_comparison():
            print(f"{life_scale(row.rank).name}+ · {_population(row.present)} · {_population(row.peak)}")
    elif key == "lifespans":
        print("Natural lifespans · use local and individual evidence")
        for name, duration in SPECIES_LIFESPANS.items():
            print(name, "·", _span(duration))
    elif key == "witnesses":
        print("Possible witnesses under favourable ordinary time · verify presence and memory")
        for row in WITNESSES:
            print(f"{row.event} · {row.years_ago:,} years · {row.name}")
    elif key == "society":
        print("Possible social perceptions · ages in years")
        for low, high, perception in SOCIAL_AGES:
            print(f"{low:,}+" if high is None else _pair(low, high), "·", perception)
    elif key == "inner":
        print("Exterior years · rate · internal years under constant conditions")
        for outer, rate, inner in INNER_YEARS:
            print(f"{outer:,} · {rate:,}× · {inner:,}")
    elif key in EPOCH_SCALES:
        print(key.title(), "· reference ranges, subject to local conditions")
        factors = {row.name: GENERATIONS[k] for k, row in GENERATION_LENGTHS.items()}
        for row in EPOCH_SCALES[key]:
            factor = f" · {_pair(*factors[row.name])}× rare emergence" if row.name in factors else ""
            print(f"{row.name} · {row.duration}{factor}")
    else:
        print("Lifespan and progression · illustrative comparisons")
        print("Ages · long-term practitioner / genius / prodigy")
        for row in LIFE_SCALES if key == "realms" else (life_scale(int(key)),):
            _realm(row)
