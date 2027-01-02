"""Local relatives in a wider world. Descent, recognised kin and access stay separate."""

from random import Random
import re

from . import dao_origins
from .background import Rehearse
from .cultivation_history import (establish_npc, opening_history, opening_rank,
                                  opening_stamina)
from .geography import label
from .identity import Community, Person, Practice
from .institutions import Institution
from .origin_peoples import KIN, body
from .personality import Goal, Temperament
from .realms import REALMS


# A household's fortunes affect its stores and current obligations. They never
# deposit money in a player's purse or determine anyone's spiritual potential.
_FORTUNES = {
    "declining": (6, "The last tenant left a key wound in a strip of the old lease.",
                  "Recover the terms of the lease from the district copy."),
    "established": (24, "A public kitchen still keeps the family's measures of grain.",
                    "Check the worn measures against the district weights."),
    "rising": (48, "A run of urgent commissions paid for a second workroom.",
               "Find out which materials the new room still lacks."),
    "displaced": (2, "The family carried its records here in a single sealed jar.",
                  "Find a dry place for the old papers."),
}
_PARENTS = ("parent", "second-parent")
_KIN = (*_PARENTS, "grandparent")
_MEMBER_FIELDS = {"role", "name", "relation", "age", "people", "state", "profession",
                  "rank", "ambition", "exercise", "attitude", "career", "daos"}
_FAMILY_FIELDS = {"kind", "name", "status", "history", "belief", "duty", "treasury",
                  "order", "ordinal", "siblings", "members", "parents", "grandparent"}
_WORK = ("road surveyor", "weaver", "lamp maker", "animal keeper", "copyist", "courier")
_PROJECTS = (
    ("family", "Reconstruct a missing entry from the old register.", "collating faded names"),
    ("livelihood", "Earn a place on the next supply run.", "balancing two uneven loads"),
    ("independence", "Qualify for a workshop of my own.", "estimating the cost of materials"),
    ("craft", "Win the district prize for fine work.", "cutting a seal in reverse"),
)


def _number(value, key, minimum=0, maximum=None):
    if type(value) is not int or value < minimum or (maximum is not None and value > maximum):
        raise ValueError(f"invalid family {key}")
    return value


def _overrides(entries):
    if type(entries) is not list:
        raise ValueError("family members must be a list")
    result = {}
    for row in entries:
        if type(row) is not dict or set(row) - _MEMBER_FIELDS:
            raise ValueError("invalid family member or unknown field")
        role = label(row.get("role"))
        if role not in _KIN and not re.fullmatch(r"sibling-[1-9][0-9]*|kin-[\w-]+", role):
            raise ValueError("choose a family role or use a unique kin- identifier")
        if role in result:
            raise ValueError("duplicate family role")
        if role.startswith("kin-") and "relation" not in row:
            raise ValueError("give additional kin a relationship")
        if "exercise" in row and "ambition" not in row:
            raise ValueError("give a relative's exercise a matching ambition")
        if "age" in row:
            _number(row["age"], "age")
        result[role] = {k: v if k in ("rank", "age", "career", "daos") else label(v) for k, v in row.items()}
    return result


def _relative(seed, p, role, row, kind, age, relation, taken):
    rng = Random(f"{seed}/kin/{role}")
    people = row.get("people", p["people"])
    if people not in KIN:
        raise ValueError("unknown people for a relative")
    kin = KIN[people]
    age = _number(row.get("age", age), "age")
    state = row.get("state", rng.choice(("home", "home", "away")))
    if role in _PARENTS and kind == "orphan":
        state = row.get("state", "deceased")
        if state != "deceased":
            raise ValueError("an orphan's parents must be deceased")
    elif "state" not in row:
        if "exercise" in row:
            state = "home"
        elif age > int(kin.ages[-1][0]) and not {"age", "rank", "career"} & row.keys():
            state = "deceased"
            age = rng.randint(kin.elder, int(kin.ages[-1][0]))
        elif role == "parent":
            state = "home"
        elif role == "grandparent" and rng.randrange(3) == 0:
            state = "deceased"
    if state not in ("home", "away", "deceased"):
        raise ValueError("invalid family member state")
    name = row.get("name")
    if name is None:
        prefix = rng.choice(("An", "Xiu", "Yan", "Zhi", "He", "Lu", "Yun", "Mei", "Ren"))
        end = rng.choice(("li", "shan", "jun", "ying", "yan", "wen", "hai", "ning", "zhu"))
        name = f"{p['surname']} {prefix}{end}".strip()
        if name in taken:
            # A crowded roll can have namesakes. Distinguish them without
            # exposing an internal person ID on the public sheet.
            ordinal = 2
            while f"{name} {ordinal}" in taken:
                ordinal += 1
            name += f" {ordinal}"
    taken.add(name)
    young = age < kin.adult
    rank = rng.choice((0, 0, 1, 2) if p.get("clan") else (0, 0, 0, 1))
    motive, ambition, exercise = rng.choice(_PROJECTS)
    if young and age < 10:
        motive, ambition, exercise = "learning", "Read a name without help.", "tracing strokes"
    if "ambition" in row:
        # An authored objective may not be something a rehearsal can advance.
        motive, ambition, exercise = "personal", row["ambition"], row.get("exercise", "")
    if "exercise" in row and (state == "deceased" or age < 5):
        raise ValueError("the relative cannot pursue a practice session")
    view = rng.choice(("Trusts their judgement.", "Questions their reliability.",
                       "Feels protective.", "Wants to outdo them."))
    trades = _WORK + (p.get("profession", "copyist").removeprefix("Student of a "),)
    rank = _number(opening_rank(row, age, 0 if young else rank), "rank", maximum=len(REALMS))
    opening_history(row, age, rank)
    return dict(role=role, name=name, people=people, age=age, state=state,
                relation=row.get("relation", relation), appearance=rng.choice(kin.appearances),
                profession=row.get("profession", "learner" if young else rng.choice(trades)),
                rank=rank, **{k: row[k] for k in ("career", "daos") if k in row},
                motive=motive, ambition=ambition, exercise=exercise,
                attitude=row.get("attitude", view))


def resolve(seed, config, p):
    """Fill unnamed places on the roll. Supplying one person's name consumes no other draws."""
    if type(config) is not dict or set(config) - _FAMILY_FIELDS:
        raise ValueError("invalid family configuration or unknown field")
    rng = Random(f"{seed}/hearth")
    rows = _overrides(config.get("members", []))
    kinds = ["birth", "birth", "birth"]
    if not p.get("clan") and "ordinal" not in config:
        kinds.append("adopted")
    if all(rows.get(k, {}).get("state", "deceased") == "deceased" and
           "exercise" not in rows.get(k, {}) for k in _PARENTS):
        kinds.append("orphan")
    kind = label(config.get("kind", rng.choice(kinds)))
    if kind == "none":
        if len(config) != 1:
            raise ValueError("a life without a family cannot also specify a household")
        return dict(kind=kind, name="", members=[])
    if kind not in ("birth", "adopted", "orphan"):
        raise ValueError("unknown kind of family")
    size = _number(config.get("parents", 2 if "second-parent" in rows or kind == "orphan"
                              else rng.choice((1, 2, 2, 2))), "parents", 1, 2)
    elder = config.get("grandparent", "grandparent" in rows or rng.choice((True, False)))
    if type(elder) is not bool or ("grandparent" in rows and not elder) or (
            "second-parent" in rows and size < 2):
        raise ValueError("relative conflicts with the named generations")
    ordinal = label(config.get("ordinal", "child"))
    genders = {"son": ("male", "boy", "man"), "daughter": ("female", "girl", "woman")}
    if ordinal != "child" and p["gender"].lower() not in genders.get(ordinal, ()):
        raise ValueError("family ordinal conflicts with gender")
    # Bound explicit local lives. Distant branches belong on the clan census.
    age = int(p["age"])
    siblings = {int(key[8:]): row for key, row in rows.items() if key.startswith("sibling-")}
    oldest_index = max(siblings, default=0)
    lower = 1
    upper = _number(config.get("siblings", 99), "siblings", oldest_index, 99) + 1
    if not age:
        lower = config["siblings"] + 1 if "siblings" in config else oldest_index + 1
    for i, sibling in siblings.items():
        if "age" in sibling and sibling.get("state") != "deceased":
            if sibling["age"] > age:
                lower = max(lower, i + 1)
            else:
                upper = min(upper, i)
    for key in _PARENTS:
        parent = rows.get(key, {})
        if "age" in parent and parent.get("state") != "deceased" and kind != "orphan":
            upper = min(upper, parent["age"] - age)
    default = max(lower, min(upper, rng.choice((1, 1, 2, 3))))
    order = _number(config.get("order", default), "order", lower, upper)
    minimum = max(order - 1, oldest_index)
    count = _number(config.get("siblings", minimum + rng.randint(0, min(age, 2, 99 - minimum))),
                    "siblings", minimum, 99)
    if count >= order and not age:
        raise ValueError("a newborn has no younger siblings")

    members, taken = [], {p["name"], *(r["name"] for r in rows.values() if "name" in r)}

    def add(role, years, tie):
        person = _relative(seed, p, role, rows.get(role, {}), kind, years, tie, taken)
        members.append(person)
        return person

    oldest = age
    for i in range(1, count + 1):
        older = i < order
        years = age + order - i if older else max(0, age - (i - order + 1) * 2)
        tie = {"son": "brother", "daughter": "sister"}.get(ordinal, "sibling") if older else "sibling"
        sibling = add(f"sibling-{i}", years, ("older " if older else "younger ") + tie)
        if sibling["state"] != "deceased":
            if (older and sibling["age"] <= age) or (not older and sibling["age"] >= age):
                raise ValueError("sibling age conflicts with order")
            oldest = max(oldest, sibling["age"])

    def senior(role, younger, tie):
        people = rows.get(role, {}).get("people", p["people"])
        if people not in KIN:
            raise ValueError("unknown people for a relative")
        entry = add(role, younger + KIN[people].adult + rng.randrange(12), tie)
        if entry["state"] != "deceased" and entry["age"] <= younger:
            raise ValueError("a parent must be older than their children")
        return entry["age"]

    parent_tie = "adoptive parent" if kind == "adopted" else "birth parent"
    first = senior("parent", oldest, parent_tie)
    if size == 2:
        senior("second-parent", oldest, parent_tie)
    if elder:
        senior("grandparent", first, "grandparent")
    for key in sorted(rows):
        if key.startswith("kin-"):
            add(key, age + rng.randrange(20), rows[key]["relation"])
    members.sort(key=lambda m: _KIN.index(m["role"]) if m["role"] in _KIN else len(_KIN))
    frequent = {"noble": "established", "merchant": "rising", "wild": "displaced"}
    choices = (*_FORTUNES, frequent.get(p.get("standing"), "established"))
    status = label(config.get("status", rng.choice(choices)))
    coins, history, duty = _FORTUNES.get(status, (12, f"The {p['district']} roll records the "
                                               f"family as {status}.", "Tend the household roll."))
    return dict(kind=kind, name=label(config.get("name", f"{p['surname']} household")),
                status=status, history=label(config.get("history", history)),
                duty=label(config.get("duty", duty)),
                belief=label(config["belief"]) if "belief" in config else "",
                treasury=_number(config.get("treasury", coins), "treasury"),
                order=order, ordinal=ordinal, members=members)


def community(c, p, family):
    if family["kind"] != "none":
        c.people.add_community("hearth", Community(
            family["name"], places=("home",), languages=(p["language"],),
            beginnings=family["history"], sustenance="Pooled earnings of the household",
            households=family["status"], customs=(family["duty"],)),
            reason="The household roll at " + p["district"] + ".")


def _register(c, p, family, member, index):
    key, name = member["role"], member["name"]
    place = "market" if member["state"] == "away" else "home"
    kin = KIN[member["people"]]
    evidence = f"{family['name']} records {name} as {member['relation']} of {p['name']}."
    person = Person(name, homes=("home",), communities=("locals", "hearth"),
                    households=("hearth",), occupations=(member["profession"],),
                    languages=(p["language"],), ancestry=(kin.name,))
    c.people.add_person(key, person, body(member), place=place, reason=evidence)
    c.longevity.register(key, member["age"], reason="Age at the last household entry.")
    c.souls.trace(key, key, basis=evidence)
    story = establish_npc(c, key, member, member["age"], member["rank"],
                          "Household record of prior cultivation.")
    dao_origins.origins(c, key, p, member, story)
    dao_origins.features(c, key, member)
    c.households.recognise("hearth", key, "player", member["relation"], evidence=evidence)
    c.social.record(key, "player", "kinship", member["attitude"], reason=evidence)
    if family["belief"]:
        c.social.record(key, "player", "family opinion", family["belief"], reason=evidence)
    c.tell(key, "hearth", family["name"], family["history"])
    c.tell(key, "ambition", name, member["ambition"])
    if member["state"] == "deceased":
        c.souls.die(key, cause="Recorded as deceased before this opening.",
                    remains="Memorial entry in the household register.")
        return

    c.relationships.follow(key)
    if member["age"] >= kin.adult:
        c.people.set_practice(key, member["profession"], Practice(True, available=True),
                              reason="Practises this trade for the household.")
    c.reserves.set(key, "stamina", opening_stamina(member["rank"], 12), reason="Rested at the start of the day.")
    if member["rank"]:
        c.energy.adopt(key, centre=kin.centre, evidence=story.proof if story else evidence)
    priorities = (member["motive"], "safety")
    c.personality.set(key, Temperament(priorities), reason=member["ambition"])
    if member["age"] >= 5 and member["exercise"]:
        course = "hearth/" + key
        c.training.begin(course, key, member["ambition"], steps=("attempt", "review"))
        trial = Rehearse(course, member["exercise"], 5, "attempt")
        goal = Goal(member["ambition"], member["motive"], (trial,), target=1)
        c.personality.pursue(course, key, place, (goal,), first=c.reading("sky") + 10 + index,
                             reason="A private project before the day's work.")


def establish(c, p, family):
    if family["kind"] == "none":
        return {}
    members = family["members"]
    for index, member in enumerate(members):
        _register(c, p, family, member, index)
    evidence = f"The family register of {family['name']}."
    roles = [m["role"] for m in members]
    if "grandparent" in roles:
        c.lineages.record("parent", ("grandparent",), reason=evidence)
    if family["kind"] != "adopted":
        parents = tuple(k for k in roles if k in _PARENTS)
        for key in ["player", *(k for k in roles if k.startswith("sibling-"))]:
            c.lineages.record(key, parents, reason=evidence)

    keeper = next((m["role"] for m in members if m["state"] != "deceased"
                   and m["age"] >= KIN[m["people"]].adult), None)
    c.households.divide("hearth", {"treasury": keeper, "consult roll": "player"}, evidence=evidence)
    if family["treasury"]:
        c.markets.fund("hearth", family["treasury"], evidence)
    if keeper:
        c.institutions.found("house-roll", Institution(
            family["name"], "household", "home", "Maintain the family's common interests.",
            c.people.community("hearth").sustenance, "Recognised relatives", family["duty"],
            community="hearth"), founder=keeper, reason=evidence, powers=("appoint",))
        c.institutions.grant("house-roll", "player", "registered kin", by=keeper,
                             duties=(family["duty"],), reason=evidence)

    if p.get("arrival") == "transmigrated":
        return {}
    names = ", ".join(f"{m['name']} ({m['relation']}, {m['state']})" for m in members)
    return {"Family": f"{family['name']} · {family['status']} · {family['ordinal']} "
                      f"number {family['order']}. {names}.",
            "Family history": family["history"], "Home duties": family["duty"]}
