"""Package XXXVI. Reproducible personal interpretations and their safe presentation.

A historical attainment is a keeper premise. It does not fabricate an inquiry,
a technique, a law in force, a conviction or a breakthrough during play.
"""

from dataclasses import asdict
from random import Random

from .dao_scale import (AUTHORITY, DEGREES, HEART, INTENT, SOUL, STAGES, SUPPRESSION,
                        UNITY, dao_scale)
from .geography import label
from .paths import Dao
from .universal_rolls import object_fields


# Each entry is one direction a life could take, with a concrete transferable
# observation. Affinity, age and family prestige grant none of these on their own.
_LESSONS = (
    (("sword", "blade", "knife", "smith", "axe", "saber"), ("martial", "physical"),
     Dao("The Last Rivet", "A joint can be parted as its load changes hands.",
         "Cut an axle pin while the jack takes the load.", "A wheelwright's broken cart.",
         "The cut is unsafe while the pin still carries the wagon.")),
    (("sword", "guard", "soldier", "escort", "shield", "spear"), ("martial", "philosophical"),
     Dao("A Guest Behind the Blade", "One blade can leave a retreat open while closing pursuit.",
         "Parry around a moving passenger.", "Convoys crossing a narrow ridge.",
         "A second line of pursuit can exceed the escort's reach.")),
    (("healer", "medic", "herb", "grafter", "seed"), ("life", "craft"),
     Dao("Spring Beneath the Scab", "A wound closes from the last living margin.",
         "Coax new growth from frost-bitten stems.", "A coppice thought dead.",
         "A dead margin needs living material from elsewhere.")),
    (("glaze", "furnace", "charcoal", "alchemy", "refin", "smith"), ("elemental", "craft"),
     Dao("The Second Firing", "Heat held in a vessel can finish a change after the flames die.",
         "Finish a batch in cooling ash.", "A kiln opened too soon.",
         "A cracked vessel sheds heat faster than a sound one.")),
    (("ferry", "water", "spring", "rain", "tide", "river"), ("elemental", "natural"),
     Dao("The Borrowed Tide", "A current can return by another course and still repay its source.",
         "Return a diverted spring through a different channel.", "A drought at the landing.",
         "The receiving water must still have a route home.")),
    (("ferry", "storm", "cloud", "rain", "wind", "sail", "rigging"), ("natural", "physical"),
     Dao("Windward of the Rain", "The first drop shows where the crosswind has changed.",
         "Catch a falling bead on the leeward side of a sail.", "A storm over a salt flat.",
         "A second gust can turn the fall after the first reading.")),
    (("scribe", "archive", "copy", "seal", "memory", "name"), ("spiritual", "conceptual"),
     Dao("Ink on the Underside", "What has been erased can survive in the pressure it left behind.",
         "Read the impression of a letter in the leaf beneath.", "A damaged family register.",
         "A trace alone cannot supply the writer's motives.")),
    (("road", "survey", "courier", "space", "boundary", "herd"), ("cosmic", "physical"),
     Dao("The Shorter Bank", "The closest crossing changes with the traveller's burden.",
         "Find a passage both a laden cart and its driver can take.", "A washed-out road.",
         "A sound path for a messenger may fail the next traveller.")),
    (("weav", "basket", "trade", "merch", "teacher", "king"), ("civilisation", "craft"),
     Dao("The Weight of a Promise", "An obligation can be shared where each bearer accepts a part.",
         "Transfer a load between carriers without setting it down.", "The packers' night shift.",
         "A missing bearer leaves a real share of the weight to carry.")),
    (("music", "voice", "song", "bell", "echo", "chime", "chant"), ("spiritual", "craft"),
     Dao("The Unstruck Bell", "A hidden tension can answer a note from outside.",
         "Find the one note that stirs an untouched string.", "A musician's unused lute.",
         "A damped string may give no audible answer.")),
    (("tea", "brew", "cook", "bake", "scent", "glaze", "alkali"), ("craft", "elemental"),
     Dao("The Empty Cup", "The last drop leaves a trace that alters the next serving.",
         "Separate a bitter infusion from the old taste of a cup.", "The last service at an inn.",
         "A fresh vessel cannot hold the history of the one it replaced.")),
    (("beast", "beekeep", "animal", "herd", "mount", "scout"), ("life", "natural"),
     Dao("The Turn of the Flock", "A single change of direction can travel through a crowd.",
         "Watch where the last animal turns after the first changes course.", "A startled herd.",
         "The turn cannot reach a follower cut off from its neighbours.")),
    (("origin", "first", "world", "heaven", "bell", "time"), ("primordial", "cosmic"),
     Dao("A Bell Answered Twice", "One event can separate what came before from what follows.",
         "Hold the order of two notes when their echoes cross.", "Two bells in a fog.",
         "An interval cannot recover a lost first note.")),
)


# One reference career for a primary path. Scope and live support are still
# checked by DaoWorld before an expression can govern an actual place.
_AUTHORITY = ((3, 3), (5, 3), (8, 4), (10, 6), (11, 6), (16, 7), (17, 8),
              (21, 10), (29, 11))


def _key(person):
    return ("origin" if person == "player" else person) + "/dao"


def draw(seed, person, rank, *, occupation="", method="", evidence):
    """Private, editable proposal for one prior discovery. Does not alter a campaign."""
    person, evidence = label(person), label(evidence)
    scale = dao_scale(rank)
    rng = Random(f"origin/dao/{seed}/{person}")
    # User-authored method and occupation take precedence over a generic career.
    for clue in (method, occupation, evidence):
        candidates = [entry for entry in _LESSONS if any(s in clue.casefold() for s in entry[0])]
        if candidates:
            break
    _, families, dao = rng.choice(candidates or _LESSONS)
    # Explicit draws can include a mortal insight. A mundane career alone
    # never requests one. Hold Intent until the first expressive stage.
    stage = max(1, rng.randint(*scale.stage))
    intent = rng.randint(*scale.intent) if stage >= 3 else 0
    demonstration = (
        "The learner could recognise the pattern in an unfamiliar example.",
        "The practitioner kept the pattern intact under an unexpected change of medium.",
        "The practitioner resolved a collision with an independently sustained law.",
        "When the original conditions failed, the keeper rebuilt the pattern in a new order.",
    )[(stage - 1) // 3]
    authority = sum(rank >= r and stage >= s for r, s in _AUTHORITY)
    return dict(path=_key(person), authority=authority,
                dao=asdict(dao), families=list(families), forms=["personal"],
                stage=stage, degree=rng.randint(1, 4), intent=intent,
                affinity=rng.randint(0, 3), sensitivity=rng.randint(0, 3),
                compatibility=rng.choice((-1, 0, 1, 2)),
                evidence=f"{evidence} {dao.principle} {demonstration}")


def origins(c, person, p, spec, story, *, method=""):
    """Install the player's, a relative's, an instructor's or a contact's past."""
    state = c.progression.get(person)
    crossing = person == "player" and p["arrival"] == "transmigrated"
    automatic = state.rank >= 4 and story and story.route != "inheritance" and not crossing
    entries = spec.get("daos", [{"generate": True}] if automatic else [])
    if not isinstance(entries, list):
        raise ValueError("supply a list of personal Dao histories")
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("give named fields for each Dao history")
        row = entry.copy()
        visible = row.pop("visible", person == "player" and not crossing)
        if type(visible) is not bool:
            raise ValueError("choose whether the practitioner recognises this path")
        # The complete set of paths and learned forms is needed to validate both.
        row.pop("properties", None)
        row.pop("relations", None)
        if "generate" in row:
            if len(row) != 1 or row["generate"] is not True:
                raise ValueError("generate one opening path or give its full history")
            row = draw(p["world-seed"], person, state.rank, method=method,
                       occupation=" ".join(c.people.person(person).occupations), evidence=state.basis)
        path = label(row.pop("path", None))
        evidence = label(row.pop("evidence", None))
        stage = row.pop("stage", None)
        try:
            if "dao" in row:
                c.paths.define(path, Dao(**row.pop("dao")))
            if "families" in row:
                c.dao.classify(path, row.pop("families"), forms=row.pop("forms", ()), evidence=evidence)
            object_fields(row, ("degree", "intent", "heart", "soul", "unity", "authority",
                                "affinity", "sensitivity", "compatibility", "conviction",
                                "condition", "demon", "pursuit"), "daos")
            c.dao.establish(person, path, stage, evidence=evidence, **row)
        except (KeyError, TypeError) as exc:
            raise ValueError(f"check the definition and personal history of {path}") from exc
        if visible:
            c.dao.disclose(person, path, evidence="Recognised at entry.")


def features(c, person, spec):
    """Install acquired properties once their potential supporting arts exist."""
    for entry in spec.get("daos", ()):
        path = _key(person) if "generate" in entry else entry["path"]
        links = entry.get("relations", [])
        if not isinstance(links, list):
            raise ValueError("supply a list of contextual Dao relationships")
        for link in links:
            object_fields(link, ("other", "kind", "context", "evidence"), "relationship")
            try:
                c.dao.relate(path, link["other"], link["kind"],
                             context=link["context"], evidence=link["evidence"])
            except (TypeError, KeyError) as exc:
                raise ValueError("check the related paths and their context") from exc
        items = entry.get("properties", [])
        if type(items) is not list:
            raise ValueError("supply a list of acquired properties")
        for item in items:
            object_fields(item, ("name", "kind", "effect", "evidence", "degree", "art",
                                 "trait", "sense", "strike", "guard", "repair"), "property")
            try:
                c.dao.develop(person, path, **item)
            except (TypeError, KeyError) as exc:
                raise ValueError("check the acquired property and its supporting art") from exc


def bind_art(c, key, ability, spec, evidence):
    """Optional terms on an ability that already has a teaching and evidence."""
    options = object_fields(spec, ("path", "stage", "intent", "heart", "soul", "unity",
                                   "authority", "scar", "strike", "guard", "repair",
                                   "refine", "properties", "minimums", "law", "partner", "context"),
                            "art Dao").copy()
    path = label(options.pop("path", ability.path))
    if ability.path and path != ability.path:
        raise ValueError("the technique and its Dao requirements must agree")
    c.dao.bind(key, path, evidence=evidence, **options)


def grades(record):
    """Only the names of attained grades. Evidence, aptitude and conviction stay private."""
    grade = f"{record.stage} · {STAGES[record.stage]}"
    if record.degree:
        grade += " · " + DEGREES[record.degree]
    yield "Comprehension", grade
    for title, names in (("Intent", INTENT), ("Heart", HEART), ("Soul", SOUL),
                         ("Unity", UNITY), ("Authority", AUTHORITY)):
        level = getattr(record, title.lower())
        if level:
            yield title, f"{level} · {names[level]}"


def dao_brief(c, participants):
    """Keeper only. Respect the cast selected for this particular decision."""
    for person in dict.fromkeys(participants):
        for record in c.dao.records(person):
            path = c.paths.get(record.path)
            levels = ", ".join(f"{k} {v}" for k, v in grades(record))
            yield f"{c.people.person(person).name} · {path.name} · {levels}"
            yield f"{path.principle} Limit · {path.limit}"
            yield f"Practice · {path.practice}"
            if pressure := c.dao.pressure(person, record.path):
                yield f"Suppression · {SUPPRESSION[pressure]}"
            if record.heart:
                yield f"Heart · {record.condition} · {record.conviction}"
            if record.pursuit:
                yield f"Pursuit · {record.pursuit}"
            if record.demon:
                yield f"Heart demon · {record.demon}"
            for link in c.people.mind(person).bodies:
                for feature in c.dao.properties(link.body):
                    if feature.path == record.path:
                        yield (f"{link.body} · {feature.name} · {feature.kind} "
                               f"{feature.degree} · {feature.effect}")
            for deed in c.dao_world.deeds(person):
                if deed.path == record.path and c.dao_world.active(deed.key):
                    yield f"{deed.place} · {deed.scope} · {deed.law}"
            if history := c.paths.history(person, record.path):
                inquiry = history[-1]
                yield f"Last inquiry · {inquiry.finding} · {inquiry.interpretation}"
