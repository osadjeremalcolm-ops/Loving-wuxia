"""Local charters for a life anywhere on the Reed Sky.

Generate a local instructor, a surviving practice, and the wider roll. The
keeper can change each independently or supply a complete new martial art.
An affiliation carries exactly the rights recorded at the opening.
"""

from dataclasses import asdict, replace
from random import Random

from . import dao_origins, ruined_grounds
from .birth_clans import CLAN, INNER, OUTER, _LINES
from .cultivation_history import (establish_npc, opening_history, opening_rank,
                                  opening_stamina)
from .geography import label
from .identity import Community, Person, Practice
from .institutions import Institution
from .legacies import Legacy
from .lifetime_scale import life_scale
from .martial import Art
from .organisations import MemberGroup
from .origin_peoples import KIN, body
from .personality import Temperament
from .realms import REALMS
from .standards import _count
from .training import _distinct


def _name(rng):
    colour = rng.choice(("Pearl", "Black", "Saffron", "Green", "Copper", "Hollow", "Vermilion"))
    emblem = rng.choice(("Lion", "Bell", "Orchid", "Rain", "Carp", "Dragon", "Needle", "Lotus"))
    return f"{colour} {emblem} Sect"


def _founder(rng, spec):
    ground = spec.get("grounds", "ruined")
    if ground not in ("open", "ruined") or _count(spec.get("members", 0)):
        raise ValueError("a new school has open or ruined grounds and zero other members")
    result = dict(kind="founder", name=label(spec.get("name", _name(rng))),
                  members=0, grounds=ground)
    if ground == "ruined":
        old = _name(rng)
        if old.casefold() == result["name"].casefold():
            old = "Old " + old
        result["previous"] = label(spec.get("previous", old))
        if result["name"].casefold() == result["previous"].casefold():
            raise ValueError("name the new school separately from the previous charter")
        result["trace"] = label(spec.get("trace", rng.choice((
            "The threshold has worn away except for two narrow ridges.",
            "A faded line of children's heights runs up the gatepost.",
            "An abacus bead sits in every hollow of the old name board.",
            "Someone has laid a new wreath at the foot of a broken statue."))))
    return result


def _art(value, line):
    if isinstance(value, str):
        return replace(line.art, name=label(value))
    if not isinstance(value, dict):
        raise ValueError("supply the art name or a complete martial art")
    try:
        return Art(**value)
    except TypeError as error:
        raise ValueError(f"invalid art specification: {error}") from error


def _branch(rng, spec, kind, p, *, survey):
    clan = kind != "disciple"
    mundane = kind == "mundane"
    name = f"{p['surname']} Clan" if clan else _name(rng)
    count = _count(spec.get("members", rng.randint(18, 240 if clan else 120)))
    if count < 2:
        raise ValueError("include both the instructor and player on the register")
    age = _count(spec.get("teacher_age", KIN[p["people"]].teacher))
    rank = _count(opening_rank(spec, age, 0 if mundane else rng.choice((1, 2, 2, 3))))
    if (rank > len(REALMS) or (mundane and rank) or
            (kind == "cultivation" and not rank)):
        raise ValueError("the instructor's rank must fit the kind of tradition")
    line = rng.choice(tuple(_LINES.values()))
    art = _art(spec.get("art", line.art.name), line)
    access = spec.get("access", "outer")
    if access not in ("closed", "outer", "full"):
        raise ValueError("choose closed, outer or full access")
    powers = spec.get("powers", ["consult the birth register"] if clan else [])
    if not isinstance(powers, list):
        raise ValueError("supply a list of role authorities")
    teacher = (p["surname"] if clan else rng.choice(("He", "Wen", "Guo", "Mu")))
    teacher += " " + rng.choice(("Qian", "Sha", "Feng", "Yue", "Dan", "Ye", "Huai", "Min"))
    if teacher == p["name"]:
        teacher = "Elder " + teacher
    history = rng.choice((
        f"The first ledger in {p['district']} lists refugees and their sponsors in pairs.",
        f"A dispute over tuition at {p['home']} split the register into funded and free places.",
        f"The teaching seat moved to {p['district']} when the old toll road closed.",
        f"The youngest branch at {p['home']} still owes the elders three years of tuition."))
    support = rng.choice(("A share of the district freight toll.", "Contributions at each lesson.",
                          "A levy on regional branches.", "A dwindling endowment."))
    reserve = count * (5 if mundane else 12) if survey else count // 10
    return dict(kind=kind, name=label(spec.get("name", name)), members=count, rank=rank,
                treasury=_count(spec.get("treasury", rng.randint(3, 40) + reserve)),
                teacher=label(spec.get("teacher", teacher)), history=label(spec.get("history", history)),
                support=label(spec.get("support", support)), art=asdict(art), access=access,
                role=label(spec.get("role", "registered kin" if clan else "outer disciple")),
                duty=label(spec.get("duty", f"Set out the equipment for {art.name}.")),
                powers=list(_distinct(powers)))


def resolve(seed, clan, sect, p, *, survey=True):
    result = {}
    for field, spec in (("clan", clan), ("sect", sect)):
        if not isinstance(spec, dict):
            raise ValueError(f"supply a {field} object")
        rng = Random(f"{seed}/institutions/{field}")
        if field == "clan":
            chance = 30 if p["standing"] == "noble" or int(p["rank"]) else 8
            draw = rng.randrange(100)
            default = "cultivation" if spec or draw < chance else (
                "mundane" if draw < chance + 20 else "none")
            allowed = ("none", "cultivation", "mundane")
        else:
            eligible = int(p["age"]) >= 12 and (int(p["rank"]) or p["standing"] == "sect")
            roll = rng.randrange(4)
            default = "disciple" if spec or (eligible and roll == 0) else "none"
            allowed = ("none", "disciple", "founder")
        kind = spec.get("kind", default)
        if kind not in allowed:
            raise ValueError(f"unknown {field} kind")
        if kind == "none":
            record = {}
        elif kind == "founder":
            record = _founder(rng, spec)
        else:
            record = _branch(rng, spec, kind, p, survey=survey)
            for key in ("teacher_age", "career", "daos"):
                if key in spec:
                    record[key] = spec[key]
            opening_history(record, _teacher_age(record, KIN[p["people"]]), record["rank"])
            if field == "clan" and "relatives" in spec:
                if not isinstance(spec["relatives"], list):
                    raise ValueError("supply household roles for the clan roll")
                record["relatives"] = list(_distinct(spec["relatives"]))
                if len(record["relatives"]) > record["members"] - 2:
                    raise ValueError("the clan roll has too few seats for these relatives")
        if set(spec) - {"kind"} - set(record):
            raise ValueError(f"unsupported {field} options for {kind}")
        result[field] = record
    return result


def _teacher_age(branch, kin):
    if "teacher_age" in branch:
        return branch["teacher_age"]
    rank = branch["rank"]
    age = kin.teacher + rank * 2
    return max(age, life_scale(rank).attainment.practitioner) if rank else age


def _instructor(c, key, branch, p, art):
    who = key + "/teacher"
    species = p["people"]
    kin = KIN[species]
    reason = "Witnessed instruction at the local branch."
    person = Person(branch["teacher"], homes=("home",), communities=(key,),
                    households=(key,) if key == CLAN else (), languages=(p["language"],),
                    occupations=("branch instructor",), familiar_skills=(art.name,))
    c.people.add_person(who, person, body(dict(people=species, appearance=kin.appearances[-1])),
                        place="home", reason=reason)
    age = _teacher_age(branch, kin)
    c.longevity.register(who, age, reason=reason)
    c.souls.trace(who, who, basis=reason)
    c.relationships.follow(who)
    c.tell(who, key + "/branch", branch["name"], branch["history"])
    c.tell(who, key + "/practice", art.name, art.drill)
    values = ("preservation", "teaching") if branch["access"] == "closed" else (
        "teaching", "preservation")
    c.personality.set(who, Temperament(values), reason=reason)
    c.people.set_practice(who, art.name, Practice(True, teaching=True, available=True),
                          reason=reason)
    story = establish_npc(c, who, branch, age, branch["rank"], reason, (art.name,))
    dao_origins.origins(c, who, p, branch, story, method=art.name)
    dao_origins.features(c, who, branch)
    c.reserves.set(who, "stamina", opening_stamina(branch["rank"], 16), reason="Rested before the first lesson.")
    c.energy.adopt(who, centre=kin.centre, evidence=reason)
    return who


def _kin(c, branch, teacher):
    """Descent survives death. An active seat requires a living, registered relative."""
    parents = [who for who, degree in c.lineages.ancestors("player").items() if degree == 1]
    for who in parents:
        c.households.recognise(CLAN, who, "player", "birth parent",
                               evidence="The clan copied the original parentage entry.")
    if "relatives" in branch:
        roles = branch["relatives"]
    else:
        roles = [who for who in parents if c.people.experience(who).state == "active"]
        roles = roles[:1] if branch["members"] > 2 else []
    if not roles:
        return
    household = set()
    if "hearth" in c.people.person("player").households:
        for tie in c.households.kin("hearth", "player"):
            household.add(tie.relative if tie.person == "player" else tie.person)
    for who in roles:
        if who not in household or c.people.experience(who).state != "active":
            raise ValueError("select living household relatives for the clan roll")
        member = c.people.person(who)
        reason = "The branch records this household member on its active roll."
        c.people.revise_person(who, replace(
            member, communities=(*member.communities, CLAN),
            households=(*member.households, CLAN)), reason=reason)
        c.institutions.grant(CLAN, who, "registered kin", by=teacher, reason=reason)
        c.organisations.affiliate(who, CLAN, evidence=reason)


def _charter(c, key, p, branch):
    clan = key == CLAN
    form = "clan" if clan else "sect"
    name, history = branch["name"], branch["history"]
    art = Art(**branch["art"])
    custom = "Enter every permission to read the inner leaf under the teacher's own seal."
    c.people.add_community(key, Community(
        name, places=("home", "region"), beginnings=history, sustenance=branch["support"],
        learning=art.name, languages=(p["language"],), customs=(custom,), institutions=(key,)),
        reason=history)
    teacher = _instructor(c, key, branch, p, art)
    reason = f"{name} entered the birth on its register." if clan else (
        f"{name} lists the holder on its teaching roll.")
    resident = c.people.person("player")
    c.people.revise_person("player", replace(
        resident, communities=(*resident.communities, key),
        households=(*resident.households, key) if clan else resident.households,
        ancestry=(*resident.ancestry, name) if clan else resident.ancestry), reason=reason)
    c.institutions.found(key, Institution(
        name, form, "home", "Maintain instruction in " + art.name, branch["support"],
        "Registered branches", custom, teaching=art.name, community=key, origins=history),
        founder=teacher, powers=("appoint", "spend"), reason="The local branch renews its charter.")
    c.institutions.grant(key, teacher, "instructor", by=teacher, powers=("teach",), reason=history)
    c.institutions.grant(key, "player", branch["role"], by=teacher, duties=(branch["duty"],),
                         powers=branch["powers"], reason=reason)
    if clan:
        _kin(c, branch, teacher)
    if branch["treasury"]:
        c.markets.fund(key, branch["treasury"], branch["support"])
    remaining = branch["members"] - len(c.institutions.members(key))
    pupils = remaining // (8 if clan else 3) if branch["rank"] else 0
    groups = (("branch kin" if clan else "attendants", 0, remaining - pupils),
              ("junior practitioners", 1, pupils))
    c.organisations.census(key, tuple(MemberGroup(role, rank, n, "region")
                                       for role, rank, n in groups if n),
                           source="Regional roll excluding named members.")
    c.organisations.affiliate(teacher, key, evidence=history)
    c.organisations.affiliate("player", key, evidence=reason)

    manual = key + "/manual"
    c.martial.teach(key + "/form", art, origin=name)
    c.martial.demonstrate(teacher, key + "/form", art.strength, level="Skilled")
    c.legacies.preserve(manual, Legacy(
        art.name, name, art.purpose, art.drill, "Registered members", "The local register",
        f"Two leaves under the seal of {branch['teacher']}.", (OUTER, INNER)), place="home")
    if clan:
        c.households.divide(key, {"ancestral seal": teacher, "legacy/" + manual: teacher},
                            evidence="The instructor holds the seal and manual in trust.")
    grants = {"closed": (), "outer": (OUTER,), "full": (OUTER, INNER)}
    for part in (OUTER, INNER):
        c.legacies.access(manual, teacher, part, granted=True, by=teacher, reason=custom)
        c.legacies.access(manual, "player", part, granted=part in grants[branch["access"]],
                          by=teacher, reason=custom)
    return {
        "Family · Birth clan" if clan else "Sect": f"{name} · {branch['role']}",
        "Household rights · Clan" if clan else "Sect standing":
            f"{branch['teacher']} teaches {art.name}. Manual access · {branch['access']}.",
        "Home duties · Clan" if clan else "Sect duty": branch["duty"],
    }


def establish(c, p, institutions):
    """The school, if present, takes precedence for demographic counting only."""
    lines = {}
    if clan := institutions["clan"]:
        lines.update(_charter(c, CLAN, p, clan))
    if sect := institutions["sect"]:
        if sect["kind"] == "founder":
            ruined = sect["grounds"] == "ruined"
            old = (sect["previous"], sect["trace"]) if ruined else None
            lines.update(ruined_grounds.establish(
                c, dict(p, school=sect["name"]), predecessor=old, ruined=ruined))
        else:
            lines.update(_charter(c, "sect", p, sect))
    return lines
