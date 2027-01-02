"""Keeper-authored constraints and independent, reproducible Reed Sky draws."""

import json
from random import Random

from . import beast_origins
from .campaign import PLAYER, _COMMON, _equal
from .cohorts import CONSTITUTIONS
from .cultivation_history import opening_rank
from .geography import label
from .harvest import _count
from .origin_houses import COINS
from .origin_peoples import KIN, training_weights
from .origin_rolls import _EDUCATION
from .realms import REALMS
from .starting_arts import TABLES

# These weights describe opportunities in a fictional opening population. They
# are deliberately separate from the planet's demographic and rarity accounts.
_NAMES = ("An", "Bai", "Cui", "Du", "Fu", "Ge", "He", "Jiang", "Kang", "Lin",
          "Meng", "Nie", "Qin", "Ruan", "Shen", "Tang", "Wu", "Yao", "Zhu")
_GIVEN = ("Yun", "Shan", "Ming", "Qi", "Lan", "Mei", "Yue", "Ren", "Ning",
          "Fei", "Xing", "Jian", "Xia", "Hai", "Yu", "Qiao", "Chen", "Huan")
_WORK = {
    "orchard": ("root grafter", "beekeeper", "scent distiller"),
    "steppe": ("herd scout", "saddle fitter", "well keeper"),
    "tidal": ("tide reader", "pearl grader", "nursery warden"),
    "kiln": ("glaze mixer", "charcoal buyer", "furnace hand"),
    "heights": ("rigging apprentice", "wind recorder", "relay courier"),
    "forest": ("sap collector", "canopy guide", "seed archivist"),
    "river": ("ferry pilot", "basket weaver", "embankment surveyor"),
    "karst": ("echo surveyor", "fungus grower", "lamp maker"),
}
_STATUSES = (("common", 68), ("merchant", 14), ("noble", 3), ("sect", 5), ("wild", 10))
_STAGE = {"untrained": 0, "initiate": 0, "practitioner": 1, "teacher": 2, "adept": 3}
NUMBERS = {"age", "coins", "rank", "stamina", "stamina_outlet", "qi", "qi_capacity",
           "qi_outlet", "clan_size", "prior_rank"}
TEXT = {"surname", "name", "address", "gender", "personality", "voice", "ambition",
        "appearance", "profession", "education", "birthplace", "standing", "health",
        "arrival", "memory", "prior_name", "prior_history", "history", "method", "goal",
        "reputation", "circumstance", "site", "keeper", "people", "training", "development",
        "constitution", "birth", "founding", "school", "qi_centre", *TABLES}
OBJECTS = {"spirit_beast", "cultivation", "defence", "energy", "career", "location", "family", "clan", "sect", "weights", "body", "scene", "debt", "economy", "estates"}
LISTS = {"functions", "items", "memories", "gifts", "arts", "daos", "contacts", "languages",
         "ancestry", "faiths", "skills", "citizenship", "inherited"}
FIELDS = TEXT | NUMBERS | OBJECTS | LISTS


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True,
                      separators=(",", ":"))


def object_fields(value, allowed, name):
    if not isinstance(value, dict) or set(value) - set(allowed):
        raise ValueError(f"check {name} fields against {', '.join(sorted(allowed))}")
    return value


def bind(choices, key, value):
    """Accept dotted CLI keys and the original clan and school shorthand."""
    key, _, part = label(key).partition(".")
    if key not in FIELDS:
        raise ValueError(f"unknown origin choice {key}")
    if part:
        if key not in OBJECTS or "." in part or part in choices.get(key, {}):
            raise ValueError(f"invalid or repeated choice {key}.{part}")
        if part in {"members", "rank", "order", "treasury", "siblings", "walk", "haul",
                    "population", "area_km2", "pace", "total", "principal", "due",
                    "refinement", "achievement", "integration", "aptitude",
                    "parents", "years_ago", "festival_day", "teacher_age", "attained", "years"}:
            if isinstance(value, str) and value.isdecimal():
                value = int(value)
        if part == "grandparent" and value in ("true", "false"):
            value = value == "true"
        value = {**choices.get(key, {}), part: value}
    elif key in choices:
        raise ValueError(f"already supplied {key}")
    if key in NUMBERS:
        value = _count(int(value) if isinstance(value, str) and value.isdecimal() else value,
                       zero=key in {"age", "coins", "qi", "rank", "prior_rank"})
    elif key in TEXT:
        value = label(value)
    elif key in OBJECTS:
        if key == "clan" and isinstance(value, str):
            value = {"name": label(value)}
        if not isinstance(value, dict):
            raise ValueError(f"{key} requires named fields")
    elif not isinstance(value, list):
        raise ValueError(f"{key} requires a list")
    choices[key] = json.loads(encode(value))


def normalise(fixed):
    b = json.loads(encode(fixed))

    def lock(group, key, value):
        if b.setdefault(group, {}).setdefault(key, value) != value:
            raise ValueError(f"contradictory choices for {group}.{key}")

    if "birth" in b:
        if b["birth"] != "cultivation-clan":
            raise ValueError("use cultivation-clan for birth")
        lock("clan", "kind", "cultivation")
    if "clan_size" in b:
        lock("clan", "members", b["clan_size"])
    if "founding" in b:
        if b["founding"] not in ("ruined-sect", "open-sect"):
            raise ValueError("choose ruined-sect or open-sect")
        lock("sect", "kind", "founder")
        lock("sect", "grounds", b["founding"].split("-")[0])
    if "school" in b:
        lock("sect", "name", b["school"])
    if "memory" in b:
        if "memories" in b:
            raise ValueError("choose memory or memories")
        b["memories"] = [b["memory"]]
    for key in LISTS - {"gifts", "arts", "daos", "items", "contacts"}:
        if key in b:
            b[key] = [label(t) for t in b[key]]
    if "cultivation" in b:
        obj = object_fields(b["cultivation"], {"path", "stage", "evidence", "refinement",
                                                "achievement", "integration", "aptitude"}, "cultivation")
        for key in ("path", "stage", "evidence"):
            label(obj.get(key))
        if obj["stage"] not in {"newly advanced", "early", "middle", "late", "peak"}:
            raise ValueError("choose an internal cultivation stage")
        for key in ("refinement", "achievement", "integration"):
            _count(obj.get(key, 0), zero=True)
        if not 80 <= _count(obj.get("aptitude", 100)) <= 200:
            raise ValueError("cultivation aptitude must be between 80 and 200 percent")
    beast_origins.configure(b)
    return b


def _instruction(people, age):
    if age < 6:
        return (("untrained", 1),)
    ages = KIN[people].ages
    return training_weights(people, min(max(int(ages[0][0]), age), int(ages[-1][0])))


def settle(c, seed, b, tickets, *, survey=True):
    from . import universal_map, universal_kin, universal_institutions
    loc = universal_map.resolve(seed, b.get("location", {}))
    p = {}
    weights = dict(b.get("weights", {}))
    pending = dict(tickets)

    def fix(field, value, why="Consequence of the opening circumstances."):
        value = label(str(value))
        if field in b and field not in OBJECTS | LISTS:
            why = "Fixed by the player or keeper."
        c.lives.choose(PLAYER, field, value, reason=why)
        p[field] = value
        return value

    def roll(field, bins, *, free=False, depends=()):
        if field in b:
            if not free and str(b[field]) not in dict(bins):
                raise ValueError(f"unsupported {field} for these circumstances")
            return fix(field, b[field])
        basis = "Opening estimate for this Reed Sky life."
        if field in weights:
            chosen = object_fields(weights.pop(field), dict(bins), field)
            bins = tuple((k, chosen[k]) for k, n in bins if k in chosen)
            basis = "Keeper's conditional weights for this concept."
        table = c.lives.weigh(PLAYER, field, bins, basis=basis, depends=depends)
        ticket = (pending.pop(field) if field in pending
                  else Random(f"world/{seed}/{field}").randint(1, table.total))
        p[field] = c.lives.draw(PLAYER, field, ticket=_count(ticket)).value
        return p[field]

    fix("origin", "world")
    for field in ("habitat", "land", "district", "language", "home", "market", "beyond",
                  "biome", "polity", "settlement"):
        fix(field, loc[field])
    arrival = fix("arrival", b.get("arrival", "native"))
    if arrival not in ("native", "transmigrated", "reincarnated"):
        raise ValueError("choose native, transmigrated or reincarnated")
    if arrival == "native" and {"memories", "prior_name", "prior_rank", "prior_history"} & b.keys():
        raise ValueError("choose a prior life for these memories")
    if b.get("prior_rank", 0) > len(REALMS):
        raise ValueError("prior rank must belong to the cultivation ladder")
    free_living = beast_origins.wild(b)
    if free_living:
        age = beast_origins.settle(b, p, roll, fix)
        people = p["people"]
    else:
        age, people = _resident_identity(b, p, roll, fix)
    for key in ("ambition", "keeper", "prior_name", "prior_rank", "prior_history"):
        if key in b and key not in p:
            fix(key, b[key])
    stages = dict(_STAGE, meridians=2) if free_living else _STAGE
    rank = opening_rank(b, age, None) if "training" not in b else b.get("rank")
    if rank is not None:
        if rank > len(REALMS) or ("training" in b and stages.get(b["training"]) != rank):
            raise ValueError("give a supported rank consistent with any training label")
        fix("training", b.get("training", ("untrained", "practitioner", "meridians", "adept")[rank]
                              if rank <= 3 else "established"))
    else:
        if free_living:
            bins = (("untrained", 1),)
            if age and (people != "carp" or "training" in weights):
                bins = (("untrained", 90), ("practitioner", 7), ("meridians", 2), ("adept", 1))
        else:
            bins = _instruction(people, age)
            if b.get("clan", {}).get("kind") == "cultivation":
                bins = tuple((k, n if k == "untrained" else n * 5) for k, n in bins)
        rank = stages[roll("training", bins, free=b.get("training") in stages,
                           depends=("age", "people"))]
    beast_origins.history(b, age, rank)  # Validate the whole premise before accepting the draw.
    fix("rank", rank)
    for key, bins in TABLES.items():
        roll(key, bins)
    roll("constitution", CONSTITUTIONS.weights())
    org = universal_institutions.resolve(seed, b.get("clan", {}), b.get("sect", {}), p,
                                         survey=survey)
    if org["clan"]:
        fix("clan", org["clan"]["name"])
        fix("clan_size", org["clan"]["members"])
        if org["clan"]["kind"] == "cultivation":
            fix("birth", "cultivation-clan")
    if org["sect"]:
        fix("school", org["sect"]["name"])
        if org["sect"]["kind"] == "founder":
            fix("founding", org["sect"]["grounds"] + "-sect")
    family = universal_kin.resolve(seed, b.get("family", {}), dict(p, clan=p.get("clan", "")))
    if family["name"]:
        fix("household", family["name"])
    site = b.get("site", "beyond" if "founding" in p else "home")
    if site not in ("home", "market", "beyond") or ("founding" in p and site != "beyond"):
        raise ValueError("choose home, market or beyond. Founders start at their grounds")
    fix("site", site)
    if weights or pending:
        raise ValueError("weights or tickets given for fixed or unknown fields")
    for group, value in (("location", loc), ("family", family), ("institutions", org)):
        fix("resolved/" + group, encode(value), "Recorded before entry for review and replay.")
    return p


def _resident_identity(b, p, roll, fix):
    if "body" in b and "people" not in b:
        b["people"] = "human"
    typical = {"aquatic": "eel", "sky": "crane", "underground": "ember"}.get(p["habitat"])
    def eligible(key, kin):
        if "age" not in b or "people" in b:
            return True
        if b["age"] < int(kin.ages[0][0]) and key != "human":
            return False
        if "rank" in b or "training" not in b:
            return True
        return b["training"] in dict(_instruction(key, b["age"]))

    # Preserve the usual conditional draw. An unusual request may have no entries
    # at all in those tables, so it needs a fallback population.
    if "training" in b and not any(eligible(k, kin) for k, kin in KIN.items()):
        b.setdefault("people", "human")
    kinds = tuple((k, 60 if k == typical else 40 if k == "human" else 3)
                  for k, kin in KIN.items() if eligible(k, kin))
    people = roll("people", kinds, depends=("habitat",))
    kin = KIN[people]
    form = object_fields(b.get("body", {}), {"form", "pace", "senses", "traits", "needs",
                                             "conditions", "travel_tags", "familiarity"}, "body")
    fix("form_name", label(form.get("form", kin.name)))
    fix("pace", _count(form.get("pace", kin.minutes_per_effort)))
    ages = kin.ages
    if "training" in b and "rank" not in b:
        ages = tuple((year, n) for year, n in ages
                     if b["training"] in dict(training_weights(people, year)))
    age = int(roll("age", ages, free=True, depends=("people",)))
    ordinal = b.get("family", {}).get("ordinal")
    gender = {"son": "Male", "daughter": "Female"}.get(ordinal)
    roll("gender", _equal(gender) if gender else _COMMON["gender"], free=True)
    if "name" in b and "surname" not in b:
        fix("surname", b["name"].split()[0])
    else:
        roll("surname", _equal(*_NAMES), free=True)
    name = roll("name", _equal(*(p["surname"] + " " + given for given in _GIVEN)),
                free=True, depends=("surname",))
    fix("address", b.get("address", name.split()[-1]))
    fix("birthplace", b.get("birthplace", p["district"]))
    for field in ("voice", "personality"):
        roll(field, _COMMON[field], free=True)
    roll("appearance", _equal(*kin.appearances), free=True, depends=("people",))
    roll("health", (("Rested", 8), ("Short of sleep", 2)), free=True)
    standing = roll("standing", _STATUSES, free=True)
    roll("coins", COINS.get(standing, COINS["common"]), free=True, depends=("standing",))
    education = ("No formal schooling yet." if age < 6 else
                 _EDUCATION.get(standing, "Local customs and measures."))
    fix("education", b.get("education", education))
    trades = _WORK[p["biome"]] + ("healer", "scribe", "tea seller")
    if age < 6:
        trades = ("dependent child",)
    elif age < kin.adult:
        trades = tuple("Student of a " + t for t in trades)
    work = roll("profession", _equal(*trades), free=True, depends=("biome", "age"))
    fix("work", work)
    return age, people
