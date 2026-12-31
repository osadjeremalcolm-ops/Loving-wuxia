"""Scales IV and V. The keeper's opening estimates for the optional measured map."""

from .census import Census, Count
from .demography import CONTINENT_TOTALS, HABITATS, PEOPLES, SETTLEMENT_TYPES, WORLD_TOTAL
from .geography import Place
from .realm_map import LONG_LOOM, MARTIAL_SPLIT, MIDDLE_REACH, REED_SKY, WILLOWWAKE


def many_dawns(c):
    """Populate the initial two-shore example without manufacturing named people."""
    chart = "Present of Many Dawns · keeper's estimates"
    c.atlas.add_place("reed-sky", Place("sky", "Reed Sky"))
    c.atlas.add_place("river-city", Place("sky", "Regional river city", parent="middle-reach"))
    p = c.population

    def include(series, count, parent, boundary, place=None, settlements=None, *, regional=False):
        c.censuses.record(series, place or series, Census(count), boundary=boundary,
                          meaning="Usual residents, one per independent person", source=chart)
        p.link(series, parent, settlements=settlements, regional=regional, source=chart)

    include("reed-sky", WORLD_TOTAL, None, "Reed Sky, all inhabited layers")
    for key, count in HABITATS.items():
        include(key, count, "reed-sky", f"Primary residence · {key}", "reed-sky")
    for key, count in CONTINENT_TOTALS.items():
        include(key, count, "continental", f"Continental tier · {key}", "reed-sky")

    for key, total in (("long-loom", 360_000_000_000), ("rain-mirror", 90_000_000_000),
                       ("ember-stair", 95_000_000)):
        region = c.regions.get(key)
        include(key, total, region.tier, c.atlas.place(key).name + " · surface", regional=True)
    include("rain-mirror-below", 18_000_000_000, "underground",
            "Rain Mirror · inhabited floors below", "rain-mirror")
    include("orchard-sea", 36_000_000, "aquatic", "Orchard Sea · aquatic communities")
    include("tables", 240_000, "sky", "Crane Tables · travelling islands")
    include("nine-bends", Count(20_000_000_000, 40_000_000_000), "long-loom",
            "Dry land of the River of Nine Bends basin")
    include("middle-reach", 240_000, "nine-bends", "Middle reach · one hundred settlements",
            settlements=100)
    include("reach-villages", 60_000, "middle-reach", "Village lands", "middle-reach", 80)
    include("reach-towns", 72_000, "middle-reach", "Market towns", "middle-reach", 18)
    include("quay", 18_000, "middle-reach", "Shell Bell Quay", settlements=1)
    include("river-city", 90_000, "middle-reach", "Regional river city", settlements=1)
    include("willowwake", 4200, "reach-towns", "Market town and gardens", settlements=1)

    p.partition("reed-sky", "peoples", PEOPLES, source=chart)
    p.partition("reed-sky", "settlements", SETTLEMENT_TYPES, source=chart)
    p.partition("long-loom", "polities", {
        "great empires": 72_000_000_000, "imperial dynasties": 108_000_000_000,
        "independent kingdoms": 72_000_000_000, "smaller territories": 54_000_000_000,
        "autonomous peoples and communities": 54_000_000_000,
    }, units={"great empires": 3, "imperial dynasties": 60, "independent kingdoms": 2400,
              "smaller territories": 108_000}, source="Subordinate states stay within their parent")
    c.practitioners.classify("reed-sky", REED_SKY, source=chart, practice=MARTIAL_SPLIT)
    c.practitioners.classify("long-loom", LONG_LOOM, source=chart)
    c.practitioners.classify("middle-reach", MIDDLE_REACH, source=chart)
    c.practitioners.classify("willowwake", WILLOWWAKE, source="Local schools and private teachers")
    c.censuses.record("willow-martial", "willowwake", Census(Count(300, 450)),
                      boundary="Market town and gardens",
                      meaning="Trained conventional martial artists outside the cultivation rolls",
                      source="Practice yard estimates, already included among residents")
