"""Apply an accepted life through the same owners used in ordinary play."""

from random import Random

from . import beast_origins, dao_origins, other_life
from .armaments import GearProfile
from .arts import Ability
from .campaign import PLAYER, _LABELS
from .channels import Channel
from .cultivation_history import establish_npc, opening_qi, opening_rank, opening_stamina
from .combat_methods import CombatMethod
from .combat_expression import Release
from .energy import Constitution
from .geography import _labels, label
from .gifts import Gift
from .harvest import Crop, _count
from .identity import Body, Person, Practice
from .legacies import Legacy
from .lifetime_scale import life_scale
from .markets import SpiritStone, TradeNote, Ware
from .origin_houses import _PROVISIONS
from .origin_peoples import KIN, _lesson, body
from .personality import Temperament
from .protection import ProtectiveArt
from .realms import REALMS
from .reed_harbour import DATE
from .reserves import Reserve
from .starting_arts import _aptitudes
from .universal_rolls import object_fields


def arrive(c, p, b, family):
    wild = beast_origins.wild(b)
    base = beast_origins.physical(b, p["maturity"]) if wild else body(p)
    appearance = b.get("body", {})
    conditions = list(_labels(appearance.get("conditions", ())))
    if p["health"] != "Rested":
        conditions.append(p["health"])
    physical = Body(p["form_name"], senses=appearance.get("senses", base.senses),
                    needs=appearance.get("needs", base.needs),
                    traits=(p["appearance"], *_labels(appearance.get("traits", base.traits[1:]))),
                    conditions=conditions, travel_tags=appearance.get("travel_tags", base.travel_tags),
                    familiarity=appearance.get("familiarity", base.familiarity))
    home = ("hearth",) if family["name"] else ()
    age = int(p["age"])
    if wild:
        stage = p["maturity"]
        languages = tuple(b.get("languages", ()))
        work = (p["profession"],) if "profession" in b else ()
    else:
        kin = KIN[p["people"]]
        stage = ("Child" if age < int(kin.ages[0][0]) else "Youth" if age < kin.adult
                 else "Adult" if age < kin.elder else "Elder")
        languages = (p["language"], *b.get("languages", ()))
        work = (p["profession"],)
    person = Person(p["name"], homes=(p["site"],) if wild else ("home",), households=home,
                    communities=() if wild else ("locals", *home),
                    origin=p["birthplace"], ancestry=b.get("ancestry", (physical.form,)),
                    languages=languages, occupations=work, upbringing=(p["education"], p["standing"]),
                    familiar_skills=b.get("skills", ()), inherited=b.get("inherited", ()),
                    citizenship=b.get("citizenship", ()), faiths=b.get("faiths", ()),
                    development=b.get("development", stage))
    c.lives.arrive(PLAYER, person, physical, place=p["site"], age=age,
                   reason=("Life at " + p[p["site"]] if wild else "Local register at " + p["district"]))
    crossing = p["arrival"] == "transmigrated"
    public = {"Name": p["name"], "Age": p["age"], "Gender": p["gender"],
              "Form": physical.form, "Appearance": p["appearance"], "Spirit Root": "Untested"}
    if wild:
        public["Maturity"] = stage
    if languages:
        public["Language"] = ", ".join(languages) if wild else p["language"]
    public["Location"] = p[p["site"]] + " · " + p["district"]
    if physical.needs:
        public["Needs"] = ", ".join(physical.needs)
    if physical.conditions:
        public["Condition"] = ", ".join(physical.conditions)
    if crossing:
        entry = other_life.establish(c, p, memories=b.get("memories"))
        public["Arrival"] = entry["Arrival"]
    else:
        public.update({title: p[k] for k, title in _LABELS.items() if k in p})
        public["Standing"] = p["standing"]
        basis = "A continuous life since birth in " + p["birthplace"]
        if p["arrival"] == "reincarnated":
            # Historical rebirth predates this resident's registration. Do not stage
            # a second death at the present clock or overwrite years of local life.
            basis += ". Reborn from " + p.get("prior_name", "a former life")
            public["Arrival"] = "You have lived in this body since birth."
            for memory in b.get("memories", ["Another voice once answered to my name."]):
                c.tell(PLAYER, "before", "A fragment from before birth", memory)
        c.souls.trace(PLAYER, PLAYER, basis=basis)
    for i, _ in enumerate(c.known(PLAYER, "before")):
        field = "Carried memory" if not i else f"Carried memory {i + 1}"
        c.lives.pin(PLAYER, field, "before", index=i, evidence="known")
    c.background.protect(PLAYER)
    c.relationships.follow(PLAYER)
    c.directions.permit(PLAYER, limits="Only my explicit directions. Leave commitments to me.")
    return public


def prepare(c, p, b):
    wild = beast_origins.wild(b)
    rank = int(p["rank"])
    kin = beast_origins.nature(b) if wild else KIN[p["people"]]
    stage = p["training"]
    story = beast_origins.history(b, int(p["age"]), rank)
    if wild:
        defaults, history, goal = beast_origins.practice(kin, rank, story)
    elif stage == "meridians":
        defaults = ("tempered balance", "chime return")
        history = f"You can guide a pulse to your {kin.point} and bring it back unaided."
        goal = "Test whether you can retain a gathered current through rest."
    elif rank <= 3:
        _, defaults, history, goal = _lesson(stage, kin)
        if int(p["age"]) < 6 and stage == "untrained":
            goal = "Notice the rhythm of a familiar voice."
    else:
        defaults = (story.function,) if story else ()
        history = b.get("history")
        goal = REALMS[rank - 1].question if story else (
            "Test the limits of " + b["functions"][0] + " under unfamiliar conditions.")
    if story:
        history = story.proof
        if rank and rank <= 3 and "functions" not in b and not wild:
            defaults = (*defaults, story.function)
        story.record(c, PLAYER)
    functions = tuple(b.get("functions", defaults))
    if "functions" in b and (("history" not in b and not story) or (rank and not functions)):
        raise ValueError("supply evidence for the retained functions")
    history, goal = b.get("history", history), b.get("goal", goal)
    state = _aptitudes(c, PLAYER, p, rank, functions, history,
                       profession="Compare independent work as " + p["profession"])
    rested = opening_stamina(rank, min(18, 12 + 2 * rank + (stage == "initiate")))
    capacity = b.get("stamina", int(rested.capacity))
    amount = max(1, capacity - (2 if p["health"] == "Short of sleep" else 0))
    outlet = b.get("stamina_outlet", min(int(rested.outlet), capacity))
    if outlet > capacity:
        raise ValueError("the stamina outlet exceeds capacity")
    c.reserves.set(PLAYER, "stamina", Reserve(amount, capacity, outlet), reason=history)
    c.atlas.set_budget(PLAYER, "walk", amount * int(p["pace"]), reason="Opening travel allowance.")
    c.training.begin("foundation", PLAYER, goal, target=rank + 1 if rank < len(REALMS) else None,
                     steps=("settle", "shift", "recover"))
    public = {"Realm": state.current.name if rank else "Before Body Tempering",
              "Stamina": f"{amount}/{capacity}", "Cultivation Progress": history,
              "Opening exercise": goal}
    centre = b.get("qi_centre", kin.centre)
    constitution = Constitution(**b.get("energy", {}))
    default = opening_qi(rank, centre, constitution) if rank >= 2 else None
    qi = b.get("qi", min(default.amount, b.get("qi_capacity", default.amount)) if default else 0)
    if rank < 2 and (qi or {"qi_capacity", "qi_outlet", "qi_centre"} & b.keys()):
        raise ValueError("circulating qi needs demonstrated Meridian Opening")
    if default:
        capacity = b.get("qi_capacity", max(default.capacity, qi))
        outlet = b.get("qi_outlet", min(default.outlet, capacity))
        if outlet > capacity:
            raise ValueError("the qi outlet exceeds capacity")
        c.reserves.set(PLAYER, "qi", Reserve(qi, capacity, outlet, centre=centre), reason=history)
        public["Qi"] = f"{qi}/{capacity}"
    c.energy.adopt(PLAYER, constitution=constitution, centre=centre, evidence=history)
    if stage != "untrained" or "method" in b:
        default_method = (kin.name + " circulation" if wild else
                          "Second Chime" if rank <= 3 else functions[0])
        method = b.get("method", default_method)
        c.people.set_practice(PLAYER, method, Practice(rank > 0, teaching=stage == "teacher",
                                                      notes=history), reason=history)
        public["Martial Arts"] = method
        if rank >= 2 and "functions" not in b:
            for key, start, end in (("chime-out", centre, kin.point),
                                    ("chime-return", kin.point, centre)):
                c.channels.set(PLAYER, key, Channel(start, end, max(1, outlet),
                               method, "independent",
                               supply="qi"), reason=history)
    if p["constitution"] != "No special constitution":
        gift = Gift("Listening Marrow", "constitution", p["constitution"], kin.centre,
                    "A second rhythm trails exertion.", "Separate a false beat from the pulse.",
                    "Only the bearer’s own rhythms.", "Compare rest and exertion without a guide.",
                    expressions=("distinguish a false beat",), dormant="The rhythms coincide.")
        c.gifts.grant("origin/constitution", PLAYER, gift, reason="Latent opening constitution.")
    for i, gift in enumerate(b.get("gifts", [])):
        c.gifts.grant(f"origin/gift/{i}", PLAYER, Gift(**gift), reason="Keeper-established gift.")
    dao_origins.origins(c, PLAYER, p, b, story, method=b.get("method", ""))
    public.update(_arts(c, PLAYER, "origin", b))
    return public


def _arts(c, person, prefix, b):
    """Use the same provenance and measured combat terms for both sides."""
    public = {}
    for i, record in enumerate(b.get("arts", [])):
        object_fields(record, ("ability", "costs", "evidence", "combat", "release",
                               "energy", "protection", "pierce", "disruptive", "dao"), "arts")
        key = f"{prefix}/art/{i}"
        ability = Ability(**record["ability"])
        c.arts.define(key, ability, costs=record.get("costs"))
        c.arts.learn(person, key, evidence=record["evidence"])
        if "combat" in record:
            c.methods.define(key, CombatMethod(**record["combat"]), evidence=record["evidence"])
        if "release" in record:
            c.expressions.bind(key, Release(**record["release"]), evidence=record["evidence"])
        if "energy" in record:
            c.energy.method(key, evidence=record["evidence"], **record["energy"])
        if "disruptive" in record:
            c.regeneration.disruptive(key, **record["disruptive"], evidence=record["evidence"])
        if "dao" in record:
            dao_origins.bind_art(c, key, ability, record["dao"], record["evidence"])
        public[f"Known art {i + 1}"] = ability.name
    dao_origins.features(c, person, b)
    return public


def standing_orders(c, blueprint):
    """Wait until every potential dependent and item exists."""
    people = [(PLAYER, "origin", blueprint)]
    people.extend((f"contact/{i}", f"contact/{i}", contact)
                  for i, contact in enumerate(blueprint.get("contacts", ())))
    for _, prefix, entry in people:
        for i, record in enumerate(entry.get("arts", ())):
            if "protection" in record:
                c.protection.define(f"{prefix}/art/{i}", ProtectiveArt(**record["protection"]),
                                    evidence=record["evidence"])
    for person, prefix, entry in people:
        arts = []
        for i, record in enumerate(entry.get("arts", ())):
            if "protection" in record:
                arts.append(f"{prefix}/art/{i}")
            if "pierce" in record:
                c.protection.pierce(f"{prefix}/art/{i}", **record["pierce"], evidence=record["evidence"])
        policy = object_fields(entry.get("defence", {}),
                               ("keep", "minimum", "conserve", "zones", "allies", "reserve_flow"), "defence")
        if arts:
            c.protection.attune(person, *arts, evidence="Standing order at entry", **policy)
        elif policy:
            raise ValueError("a defensive order requires a learned protective art")


def belongings(c, p, b):
    site, coins = p["site"], int(p["coins"])
    if coins:
        c.markets.fund(PLAYER, coins, "Personal purse at entry.")
    public, names = {}, []
    if "debt" in b:
        loan = object_fields(b["debt"], {"principal", "total", "due", "terms", "creditor"}, "debt")
        creditor = label(loan.get("creditor", "vendor"))
        try:
            active = c.people.experience(creditor).state == "active"
        except KeyError:
            active = False
        if creditor == PLAYER or not active:
            raise ValueError("choose a living independent creditor")
        principal = _count(loan["principal"])
        terms = label(loan["terms"])
        # Only the outstanding obligation survives into play. The proceeds have
        # already been spent, so the agreed purse is the actual opening balance.
        c.markets.fund(creditor, principal, "Historical loan capital.")
        c.markets.advance("origin/debt", TradeNote(creditor, PLAYER, principal, loan["total"],
                          "sky", c.reading("sky") + _count(loan["due"]), terms, loan=True))
        c.markets.pay(PLAYER, "origin/expenses", principal, "Proceeds spent before entry.")
        if p["arrival"] != "transmigrated":
            public["Debt"] = f"{loan['total']} copper owed to {c.people.person(creditor).name}. {terms}"
    if "items" not in b:
        provision = _PROVISIONS[p["people"]][1]
        kit = Random("kit/" + p["world-seed"]).choice(
            ("waxed cord", "ink cakes", "bamboo tally sticks", "copper needles"))
        for key, item, unit, count in (("kit", kit, "piece", 2), ("breakfast", provision, "portion", 1)):
            c.harvest.reap(key, Crop(item, unit, site, PLAYER, 1, count, p["district"],
                                     "Local stores", PLAYER, "No claim", "Personal effects.", weight=1))
            names.append(f"{count} × {item}")
    for i, item in enumerate(b.get("items", [])):
        object_fields(item, ("name", "condition", "source", "stone", "legacy", "gear"), "items")
        key = f"origin/item/{i}"
        stone = SpiritStone(**item["stone"]) if "stone" in item else None
        ware = Ware(item["name"], item.get("condition", "Sound"), site, PLAYER, PLAYER, stone)
        c.markets.register(key, ware, reason=item.get("source", "Personal property."))
        if "gear" in item:
            c.armaments.survey(key, GearProfile(**item["gear"]),
                               evidence=item.get("source", "Observed personal equipment."))
        if "legacy" in item:
            c.legacies.preserve(key, Legacy(**item["legacy"]), place=site, ware=key)
        names.append(ware.name)
    public["Important Items"] = ", ".join(names) if names else "No personal effects."
    return public


def contacts(c, p, b):
    result = {}
    for i, contact in enumerate(b.get("contacts", [])):
        object_fields(contact, ("name", "people", "age", "site", "role", "view", "history",
                                "priorities", "rank", "secret", "career", "functions", "energy",
                                "arts", "defence", "daos"), "contacts")
        key = f"contact/{i}"
        species = label(contact.get("people", "human"))
        if species not in KIN:
            raise ValueError("choose a known contact form")
        person = Person(contact["name"], occupations=(contact["role"],), languages=(p["language"],))
        physical = body({"people": species, "appearance": KIN[species].appearances[0]})
        site = label(contact.get("site", p["site"]))
        if site not in ("home", "market", "beyond"):
            raise ValueError("place a contact in this district")
        history = label(contact["history"])
        c.people.add_person(key, person, physical, place=site, reason=history)
        age = contact.get("age", KIN[species].adult)
        rank = life_scale(opening_rank(contact, age, 0)).rank
        if "age" not in contact and rank:
            age = max(age, life_scale(rank).attainment.practitioner)
        c.longevity.register(key, age, reason=history)
        c.souls.trace(key, key, basis=history)
        story = establish_npc(c, key, contact, age, rank, history, contact.get("functions", ()))
        if story or rank:
            c.reserves.set(key, "stamina", opening_stamina(rank, 12), reason="Rested on arrival.")
            c.energy.adopt(key, constitution=Constitution(**contact.get("energy", {})),
                           centre=KIN[species].centre, evidence=story.proof if story else history)
        dao_origins.origins(c, key, p, contact, story)
        _arts(c, key, key, contact)
        c.personality.set(key, Temperament(contact.get("priorities", ("livelihood", "safety"))),
                          reason=history)
        c.relationships.follow(key)
        c.social.record(key, PLAYER, contact["role"], contact["view"], reason=history)
        c.tell(key, "acquaintance", person.name, history)
        if "secret" in contact:
            c.tell(key, "confidence", person.name, contact["secret"])
        if p["arrival"] != "transmigrated":
            c.tell(PLAYER, "acquaintance", person.name, history)
        if site == p["site"]:
            result[key] = person.name
    return result


def _incident(p, loc, family, lines):
    if "founding" in p:
        issue = ("A drip from the broken rafters is spreading across the fresh ink."
                 if p["founding"] == "ruined-sect" else "The first register lies open on a bare table.")
        return (f"{lines['Grounds']} The register of {p['school']} lists just one name, "
                f"{p['name']}, founding master. {issue}", "Is this where I leave the petition?")
    if p["arrival"] == "transmigrated":
        return ("A shard of mirror goes dark. The slip sewn into your coat bears a name, "
                f"{p['name']}, and a district seal.", "Can you hear me? You went very still.")
    if int(p["age"]) < 6:
        return ("Morning light trembles on a bowl of water. A bell chimes very close by.",
                "Can you hear the little bell?")
    if p["site"] == "market":
        return (f"The first customers at {p['market']} are comparing two different price lists.",
                "Do you remember what this cost before the fair?")
    if p["site"] == "beyond":
        return (f"{loc['path']} A set of wet footprints stops halfway along it.",
                "Did you see who came by?")
    options = [(f"A parcel marked for {p['market']} sits outside the door of {p['home']}. "
                "Someone has scratched out the sender's name.", "Is that your mark under the wax?"),
               (f"Two apprentices from {p['district']} have left a practice bowl on the step. "
                "A crack runs from the lip to the foot.", "Do you think it will still ring?")]
    if family["name"]:
        options.append((f"The duty slips for {family['name']} are laid out in a row. "
                        "Two of them bear the same thumbprint.", "Which one was here last night?"))
    if "clan" in p:
        options.append((f"On the teaching board of {p['clan']}, a new hand has written "
                        "‘Visitors welcome’ beneath a much older prohibition.",
                        "Who do you suppose gave them permission?"))
    return Random("scene/" + p["world-seed"]).choice(options)


def opening(c, p, b, loc, family, lines, cast, brief):
    scene = object_fields(b.get("scene", {}), ("moment", "speaker", "words", "awaiting",
                                              "company"), "scene")
    if p["site"] == "home":
        cast.update((m["role"], m["name"]) for m in family["members"] if m["state"] == "home")
        if "clan" in p:
            cast["birth-clan/teacher"] = c.people.person("birth-clan/teacher").name
        if "school" in p:
            cast["sect/teacher"] = c.people.person("sect/teacher").name
    elif p["site"] == "market":
        for role in ("vendor", "carrier", "steward"):
            cast[role] = c.people.person(role).name
        cast.update((m["role"], m["name"]) for m in family["members"] if m["state"] == "away")
    if "company" in scene:
        if not isinstance(scene["company"], list) or not set(scene["company"]) <= cast.keys():
            raise ValueError("choose observed company from people present")
        cast = {key: cast[key] for key in scene["company"]}
    wild = beast_origins.wild(b)
    if wild:
        moment = beast_origins.nature(b).encounter
        senses = c.people.body(PLAYER).senses
        if "senses" in b.get("body", {}) or not moment or not senses:
            moment = "Something has broken your usual rhythm of rest."
        words = ""
    else:
        moment, words = _incident(p, loc, family, lines)
    if "circumstance" in b and "moment" in scene:
        raise ValueError("supply one opening moment")
    moment = label(scene.get("moment", b.get("circumstance", moment)))
    reputation = b.get("reputation", "No reputation established." if wild else
                       f"Known in {p['district']} as a {p['profession']}.")
    private = [c.lives.concept(PLAYER)[1], p["name"], p["arrival"], p["profession"], reputation]
    private.extend(p[k] for k in ("household", "clan", "school") if k in p)
    for field in ("prior_name", "prior_rank", "prior_history", "keeper"):
        if field in p:
            private.append(f"{field} · {p[field]}")
    c.establish("origin", " · ".join(private))
    c.establish("reputation", reputation)
    if p["arrival"] != "transmigrated" and not wild:
        c.tell(PLAYER, "reputation", "Word around the district", reputation)
        c.lives.pin(PLAYER, "Reputation", "reputation", index=0, evidence="reported")
    c.tell(PLAYER, "clock", "Season" if wild else "District almanac", DATE)
    crossing = p["arrival"] == "transmigrated"
    if crossing:
        cast = {key: f"Unfamiliar figure {i}" for i, key in enumerate(cast, 1)}
    heard = "hearing" in c.people.body(PLAYER).senses
    authored = "moment" in scene or "circumstance" in b
    speaker = scene.get("speaker")
    if not wild and not speaker and not authored and heard:
        too_young = {m["role"] for m in family["members"] if m["age"] < 5}
        speaker = next((role for role in cast if role not in too_young), None)
    if "speaker" in scene or "words" in scene:
        if not heard or speaker not in cast or "words" not in scene:
            raise ValueError("give a present speaker and audible words")
        if wild and not set(c.people.person(PLAYER).languages).intersection(
                c.people.person(speaker).languages):
            raise ValueError("establish a shared language for spoken dialogue")
    if speaker:
        c.scenes.say("first-words", speaker, "morning", scene.get("words", words),
                     source=cast[speaker], to=(PLAYER,), about=("origin",))
    start = [DATE]
    if not brief:
        if crossing:
            start.append(lines["Evidence"])
        elif wild:
            start.append(f"{p['name']} · {p['form_name']} · {p['maturity']}")
        else:
            start.append(f"You are {p['name']}, aged {p['age']}. {p['district']} lies in "
                         f"{p['polity']}, on {p['land']}.")
            if not authored and "clan" in p:
                start.append(f"Your birth is recorded in the register of {p['clan']}.")
        start.extend(account.statement for account in c.known(PLAYER, "before"))
    start.append(moment)
    c.scenes.pause(PLAYER, "\n\n".join(start), location=p[p["site"]] + " · " + p["district"],
                   company=tuple(cast.items()), last="morning" if speaker else None,
                   awaiting=scene.get("awaiting", "What do you do?"))
