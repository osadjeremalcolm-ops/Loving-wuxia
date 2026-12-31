"""Read-only keeper views of the Scale VIII opening comparisons."""

from decimal import Decimal

from .musters import FORMATIONS, KINGDOM_ARMY, MILITARY_RATES, military
from .organisation_scale import (
    AFFILIATIONS, KINGDOM_AFFILIATIONS, KINGDOM_CULTIVATORS, KINGDOM_THRESHOLDS,
    ORGANISATIONS, SECT_ROLLS, SECT_SCALES, WILLOWWAKE_PRESENCE,
)
from .realm_map import WILLOWWAKE
from .realms import realm


VIEWS = ("army", "scale", "reed-sky", "kingdom", "long-loom", "willowwake",
         "affiliations", *ORGANISATIONS)


def _number(value):
    # The reference fractions have terminating decimal expansions.
    return format(Decimal(value.numerator) / value.denominator, ",f")


def _size(size, more=False):
    if isinstance(size, str):
        return size
    if size is None:
        return "Individually established"
    return f"{size.low:,}–{size.high:,}" + ("+" if more else "")


def _area(band):
    if isinstance(band, str):
        return band
    low, high = band
    return f"{_number(low)}–{_number(high)} km²"


def _standings():
    print("Sect standings · typical direct members including branches")
    print("Compare strongest established experts. A visitor cannot establish a standing.")
    for row in SECT_SCALES:
        low, high = row.experts
        first = realm(low).name if low else "Ordinary martial masters"
        last = f" to {realm(high).name}" if high else " or higher, or exceptional equivalent"
        print(f"{row.standing} · {_size(row.members, row.open_membership)} · {first}{last}")
        print(f"  Influence · {row.reach}")
        print(f"  Headquarters · {_area(row.hq_km2)} · administration · {_area(row.territory_km2)}")
    print("Travelling or hidden institutions may have very little permanent land.")


def _roll(key):
    roll = SECT_ROLLS[key]
    name = {"reed-sky": "Reed Sky", "long-loom": "Long Loom",
            "kingdom": "Kingdom of 30,000,000"}[key]
    print(f"{name} · independent sects · each headquarters counted once")
    print("Direct membership estimates use the opening mean for each standing.")
    for i, (scale, n) in enumerate(zip(SECT_SCALES, roll.counts)):
        if scale.mean_members is None:
            print(f"{scale.standing} · {n:,} headquartered · individual membership")
            continue
        line = (f"{scale.standing} · {n:,} × {scale.mean_members:,} mean"
                f" · {n * scale.mean_members:,} direct")
        if key == "kingdom":
            line += f" · {KINGDOM_CULTIVATORS[i]:,} cultivators"
        print(line)
    print(f"Total · {roll.sects:,} independent sects · {roll.direct:,} direct members")
    print(f"Primary cultivating members · {roll.primary:,} of {roll.cultivators:,}"
          f" · {_number(roll.share * 100)}%")
    if key == "kingdom":
        print("Primary affiliation · cumulative thresholds · count each person once per column")
        print("Cultivators · " + " · ".join(realm(n).name + "+" for n in KINGDOM_THRESHOLDS[1:]))
        for group, row in KINGDOM_AFFILIATIONS.items():
            print(group, "·", " · ".join(f"{n:,}" for n in row))
        totals = map(sum, zip(*KINGDOM_AFFILIATIONS.values()))
        print("Total · " + " · ".join(f"{n:,}" for n in totals))


def show_organisations(key):
    if key == "army":
        _army()
    elif key == "scale":
        _standings()
    elif key in SECT_ROLLS:
        _roll(key)
    elif key == "willowwake":
        print(f"Willowwake · 4,200 residents · {sum(WILLOWWAKE):,} cultivators")
        print("Local presences can share premises, members and responsibilities.")
        for kind, count in WILLOWWAKE_PRESENCE.items():
            print(kind, "·", _size(count))
    elif key == "affiliations":
        print("Typical primary affiliation · one per cultivator · local proportions vary")
        for group, share in AFFILIATIONS.items():
            print(f"{group} · {share}%")
        print(f"Total · {sum(AFFILIATIONS.values())}%")
        print("The first category includes martial sects. Independent cultivation sects"
              " account for 7.8% of Reed Sky cultivators in the opening estimate.")
    else:
        print(f"{key.title()} · comparisons by population or membership")
        for row in ORGANISATIONS[key]:
            print(f"{row.name} · {_size(row.size, row.open_membership)} · {row.basis}")


def _rate(pair):
    lo, hi = (_number(100 * value) + "%" for value in pair)
    return lo if lo == hi else lo + "–" + hi


def _army():
    print("Share of usual residents · permanent personnel and additional trained reserves")
    for name, (standing, reserves) in MILITARY_RATES.items():
        print(f"{name.title()} · standing {_rate(standing)} · reserve {_rate(reserves)}")
    plan = military(30_000_000, "example")
    print(f"Kingdom · {plan.standing.low:,} standing · {plan.reserves.low:,} reserves")
    print(f"Standing roll · {KINGDOM_ARMY.conventional:,} conventional"
          f" · {KINGDOM_ARMY.cultivators:,} cultivators")
    for rank, count in enumerate(KINGDOM_ARMY.ranks, 1):
        if count:
            print(f"  {realm(rank).name} · {count:,}")
    print("Formations · compare available people, training, anchors and supply")
    for row in FORMATIONS:
        numbers = _size(row.participants) + " · " if row.participants else ""
        print(f"{row.name} · {numbers}{row.scope}")
