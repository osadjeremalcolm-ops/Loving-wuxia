"""Spring household rolls for the six playable districts of the Reed Sky.

Rows count independent residents eligible for these openings, once each. Years
of age, opportunities for instruction and personal details are local estimates
overlaid on the roll. None is a partition of the planet's population.
"""

from .campaign import _FREE, _distribution as _shared, _equal
from .census import Census
from .origin_houses import COINS, STANDINGS
from .origin_peoples import KIN, training_weights
from .origin_regions import REGIONS
from .starting_arts import TABLES


# Counts in STANDINGS order (repair circles, merchants, noble branches, lodges, camps).
ROLLS = {
    "quince": {"human": (425, 120, 12, 35, 48), "fox": (260, 68, 9, 28, 35),
               "crane": (24, 18, 2, 4, 12)},
    "basin": {"human": (160, 84, 8, 16, 212), "fox": (35, 21, 2, 6, 56),
              "crane": (32, 33, 1, 8, 46)},
    "crown": {"human": (315, 170, 15, 52, 48), "eel": (442, 169, 23, 66, 100)},
    "roof": {"human": (480, 140, 10, 56, 34), "ember": (275, 68, 4, 40, 13),
             "sapling": (45, 14, 1, 6, 14)},
    "tables": {"human": (84, 61, 3, 18, 14), "crane": (390, 176, 9, 73, 72),
               "ember": (34, 14, 1, 7, 4)},
    "grove": {"human": (138, 48, 3, 17, 54), "sapling": (203, 61, 6, 38, 132),
              "eel": (28, 12, 1, 5, 14)},
}

# A day on the public way. The extra minutes apply in both directions.
MORNINGS = {
    "quince": ("Orchard hands sweep a lane between the fallen blossoms.",
               "Every graft cart has stopped for inspection at the arch.", 5),
    "basin": ("The last foal clears the crossing and the herders lower the rope.",
              "A mare has slipped her halter. Ropes close half the crossing.", 6),
    "crown": ("All three leaf bridges lie flat on the water.",
              "Two leaf bridges stand on end to let a funeral boat through.", 7),
    "roof": ("The kiln shutters open one after another along the street.",
             "The kiln watch is sweeping hot grit off the paving stones.", 5),
    "tables": ("An empty freight cradle swings clear of the public stair.",
               "A split freight cradle blocks one side of the public stair.", 4),
    "grove": ("The roots on either side of the road have settled for the day.",
              "The nursery has moved. The path winds around a fresh bed of roots.", 6),
}

_HOUSE_NAMES = {
    "quince": ("Pearl Graft", "Three Seeds", "Golden Rind"),
    "basin": ("Salt Mane", "Blue Felt", "Last Well"),
    "crown": ("Broken Oar", "Deep Current", "Silver Fin"),
    "roof": ("Cloud Glaze", "Clear Smoke", "White Ash"),
    "tables": ("East Wing", "Mile Bell", "Split Reed"),
    "grove": ("Spring Branch", "Distant Shade", "Twinned Leaf"),
}
_SUFFIX = {"common": "Repair Circle", "merchant": "Caravan", "noble": "House",
           "sect": "Sect Lodge", "wild": "Camp"}
_EDUCATION = {
    "common": "Reading makers’ marks and keeping a tally of the jobs still waiting.",
    "merchant": "Checking the tare of a scale and the seals on a consignment.",
    "noble": "Reading memorial tablets and comparing copies of a family register.",
    "sect": "Keeping watch by the water clock and counting strokes of the bell.",
    "wild": "Reading a trail cut in reverse and keeping a record of shared supplies.",
}

# These are independent commitments. A member of a cultivation clan can grow
# up at a merchant hearth, and the occupant of an old court can be a native.
PREMISES = {"birth": "cultivation-clan", "arrival": "transmigrated", "founding": "ruined-sect"}
DETAILS = {"clan": "birth", "clan_size": "birth", "school": "founding", "memory": "arrival"}
_CLANS = {
    "quince": ("Red Graft", "Hollow Comb", "Winter Pollen"),
    "basin": ("Nine Wells", "Tethered Moon", "Ashen Mane"),
    "crown": ("Returning Foam", "Green Keel", "Pearl Diver"),
    "roof": ("Cloud Kiln", "Blue Smoke", "Singing Glaze"),
    "tables": ("Split Feather", "Far Bell", "Hanging Stair"),
    "grove": ("Listening Bark", "Crooked Reed", "Wandering Root"),
}
_SCHOOLS = ("One Lantern Sect", "Spring Without Rain Sect", "Three Knocks Sect",
            "Unfinished Bridge Sect", "Quiet Thunder Sect", "Pine Shadow Sect")
DEPENDENCIES = {
    "clan": ("birth", "origin"), "clan_size": ("birth",), "school": ("founding",),
    "people": ("origin",), "standing": ("origin", "people"), "age": ("people",),
    "training": ("people", "age"), "appearance": ("people",), "coins": ("standing",),
    "name": ("origin",), "birthplace": ("origin",), "work": ("origin",),
    "household": ("origin", "standing"), "education": ("standing",),
    "morning": ("origin",),
}
CONSTRAINTS = ("origin", "people", "standing", "age", "training")
FIELDS = ("origin", "people", "standing", "age", "name", "address", "gender", "appearance",
          "birthplace", "personality", "voice", "household", "education", "work", "coins",
          "training", "morning", *TABLES)
FREE = _FREE | {"household", "work"}


def record(c, origin):
    """Install the entire local sample, including neighbours outside the concept."""
    rows = ROLLS[origin]
    source = "Spring household roll of " + REGIONS[origin].name
    groups = {key: sum(counts) for key, counts in rows.items()}
    c.censuses.record("spring-roll", "district", Census(sum(groups.values())),
                      boundary="Participating households of " + REGIONS[origin].name,
                      meaning="Eligible residents counted once at their primary hearth.",
                      source=source)
    c.population.partition("spring-roll", "people", groups, source=source)
    c.population.partition("spring-roll", "standing",
                           dict(zip(STANDINGS, map(sum, zip(*rows.values())))), source=source)
    c.population.partition("spring-roll", "households",
                           {kind + "/" + role: count for kind, counts in rows.items()
                            for role, count in zip(STANDINGS, counts)}, source=source)


def _eligible(kind, age, training):
    years = KIN[kind].ages
    if age is not None and not (int(years[0][0]) <= int(age) <= int(years[-1][0])):
        return False
    # Every local training history, once possible, remains possible at older ages.
    return training is None or training in dict(training_weights(kind, age or years[-1][0]))


def _rows(facts):
    for origin, rows in ROLLS.items():
        if facts.get("origin", origin) != origin:
            continue
        for kind, counts in rows.items():
            if facts.get("people", kind) != kind:
                continue
            if not _eligible(kind, facts.get("age"), facts.get("training")):
                continue
            for standing, count in zip(STANDINGS, counts, strict=True):
                if facts.get("standing", standing) == standing:
                    yield {"origin": origin, "people": kind, "standing": standing}, count


def possible(facts):
    return next(_rows(facts), None) is not None


def distribution(field, facts):
    depends = DEPENDENCIES.get(field, ())
    for key in depends:
        if key not in facts:
            raise ValueError(f"settle {key} before drawing {field}")
    region = REGIONS.get(facts.get("origin"))
    if field == "clan":
        bins = _equal(*(name + " Clan" for name in _CLANS[facts["origin"]]))
        basis = "Names on cultivation family registers in this district."
    elif field == "clan_size":
        bins = (("64", 40), ("136", 35), ("291", 17), ("789", 6), ("2048", 2), ("7500", 1))
        basis = "Example family rolls across all branches. Smaller families are more common here."
    elif field == "school":
        bins, basis = _equal(*_SCHOOLS), "Names chosen by first-generation founders."
    elif field in ("origin", "people", "standing"):
        groups = {}
        for row, count in _rows(facts):
            key = row[field]
            groups[key] = groups.get(key, 0) + count
        bins = tuple(groups.items())
        basis = "Spring roll across the six districts, restricted to eligible households."
    elif field == "age":
        kind = facts["people"]
        bins = tuple((age, n) for age, n in KIN[kind].ages
                     if _eligible(kind, age, facts.get("training")))
        basis = "Years since independent life, allowing for any fixed history of training."
    elif field == "training":
        bins = training_weights(facts["people"], facts["age"])
        basis = "Prior access to instruction among residents of this age and form."
    elif field == "name":
        bins, basis = _equal(*region.names), "Familiar names in the district."
    elif field == "appearance":
        bins, basis = _equal(*KIN[facts["people"]].appearances), "Features of this form."
    elif field == "birthplace":
        bins = ((region.name, 8), (region.beyond, 1), (region.market, 1))
        basis = "The household's account of the first independent season."
    elif field == "work":
        bins, basis = _equal(*region.work), "Familiar work in this district."
    elif field == "voice":
        bins = _equal("Careful with names and quick with a joke.", "A low, carrying voice.",
                      "Pauses to listen between short phrases.", "An easy, musical lilt.")
        basis = "Habits of speech."
    elif field == "education":
        bins = ((_EDUCATION[facts["standing"]], 3),
                ("An itinerant tutor taught you to read by exchanging letters.", 1))
        basis = "Access to informal instruction."
    elif field == "household":
        bins = _equal(*(s + " " + _SUFFIX[facts["standing"]] for s in _HOUSE_NAMES[facts["origin"]]))
        basis = "Names used by local households of this standing."
    elif field == "coins":
        bins, basis = COINS[facts["standing"]], "Spending money held personally at dawn."
    elif field == "morning":
        bins = (("clear", 3), ("delayed", 1))
        basis = "Condition of the public way at the first market bell in " + region.name
    elif field == "root":
        bins, basis = TABLES[field], "Common affinity estimates shared by the six districts."
    elif field == "personality":
        bins = _equal("Quick to laugh when surprised.", "Quiet around an unfamiliar voice.",
                      "Restless when kept waiting.", "Inclined to ask how a thing works.",
                      "A habit of counting the beats between sounds.")
        basis = "First impressions, independent of form and standing."
    elif field in TABLES or field in ("gender", "address"):
        return _shared(field, facts)
    else:
        raise ValueError("unknown creation field")
    return bins, basis, depends, None
