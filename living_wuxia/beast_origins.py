"""Free-living origins and animal residents use the same identity and beast ledgers.

A species describes a way of living. The senses, body, current habitat, history
and demonstrated functions belong to an individual. No rank follows from age.
"""

from dataclasses import dataclass, replace

from .beast_cultivation import NativeBody
from .beasts import Beast, Species
from .campaign import PLAYER, _equal
from .cultivation_history import player_history
from .geography import _labels, label
from .harvest import _count
from .identity import Body
from .origin_peoples import KIN
from .realms import REALMS


@dataclass(frozen=True, slots=True)
class Habitat:
    name: str
    diet: str
    senses: tuple[str, ...]
    needs: tuple[str, ...]
    movement: str
    centre: str
    point: str
    home: str
    encounter: str
    tag: str = ""
    pace: int = 4


_NATIVE = {
    "wolf": Habitat(
        "Wolf", "Wild game and carrion", ("sight", "hearing", "smell", "touch"),
        ("food", "water", "sleep"), "Follow a wind-borne trail across broken ground.",
        "rib cage", "forepaw", "The windward ridge",
        "A warm trail doubles back under the pines. A second scent crosses it against the wind."),
    "carp": Habitat(
        "River carp", "River plants and small water creatures",
        ("water vibration", "sight", "taste", "pressure"), ("fresh water", "food", "shelter"),
        "Swim through shallow water and hold position against a current.",
        "belly", "tail fin", "The willow shallows",
        "Water presses gently against your flank. Then every small ripple stops at once.", "swim"),
    "fox": Habitat(
        "Fox", "Small prey and seasonal fruit", KIN["fox"].senses, KIN["fox"].needs,
        "Balance on narrow ledges and track scent across stone.", "chest hollow", "leading forepaw",
        "The old root den", "The smell of fresh earth runs through the den. A second exit has opened.",
        "narrow-footing", 5),
    "crane": Habitat(
        "Marsh crane", "Fish, grain and small marsh creatures", KIN["crane"].senses,
        KIN["crane"].needs, "Wade in the shallows and ride rising air above the reeds.",
        "keel", "outer wing joint", "The reed islands",
        "A long shadow passes over the shallows. A reed island drifts away from the others.", "flight"),
    "eel": Habitat(
        "River eel", "Small fish and river insects", KIN["eel"].senses,
        ("water", "food", "shelter"), "Slip through gaps and coil around submerged roots.",
        "belly coil", "tail fin", "The drowned roots",
        "A pulse travels down the flooded roots. Whatever made it is still moving.", "swim", 3),
}
_RESIDENTS = {"fox", "crane", "eel"}
_FIELDS = {"mode", "species", "habitat", "nourishment", "perception", "movement", "rest",
           "renewal", "learning", "qi", "instincts", "centre", "point", "maturity",
           "intelligence", "history", "aim", "fear", "bloodline", "potential", "core", "territory",
           "native"}


def wild(b):
    return b.get("spirit_beast", {}).get("mode") == "wild"


def configure(b):
    """Apply defaults to a detached blueprint only. Never extend the resident draw globally."""
    kind = b.get("people")
    if "spirit_beast" not in b and kind not in ("wolf", "carp", "river carp", "river-carp"):
        return
    spec = b.setdefault("spirit_beast", {})
    mode = spec.setdefault("mode", "wild")
    if mode not in ("none", "resident", "wild") or set(spec) - _FIELDS:
        raise ValueError("check spirit_beast fields and choose wild, resident or none")
    for key, value in spec.items():
        if key == "native":
            if not isinstance(value, dict) or set(value) - NativeBody.__dataclass_fields__.keys():
                raise ValueError("supply native organ settings")
        elif key in ("instincts", "territory"):
            if not isinstance(value, list):
                raise ValueError("supply a list for " + key)
            _labels(value)
        else:
            label(value)
    if mode == "none":
        if len(spec) != 1:
            raise ValueError("cannot supply a life for a disabled beast record")
        return
    if "maturity" in spec and b.get("development", spec["maturity"]) != spec["maturity"]:
        raise ValueError("give one consistent development and maturity")
    if mode == "resident":
        if "maturity" in spec:
            b.setdefault("development", spec["maturity"])
        if kind not in KIN:
            raise ValueError("a resident needs a known people, optionally with an authored body")
        return
    if kind is None:
        kind = b["people"] = label(spec.get("species", b.get("body", {}).get("form")))
    if kind in ("river carp", "river-carp"):
        kind = b["people"] = "carp"
    if kind not in _NATIVE:
        spec.setdefault("species", b.get("body", {}).get("form", kind))
    for key in ("family", "clan", "sect"):
        if b.setdefault(key, {"kind": "none"}) != {"kind": "none"}:
            raise ValueError("use a resident origin for a household, clan or sect register")
    if b.setdefault("site", "beyond") not in ("home", "market", "beyond"):
        raise ValueError("choose home, market or beyond")
    b.setdefault("coins", 0)
    b.setdefault("items", [])
    loc = b.setdefault("location", {})
    if not {"land", "tier", "habitat"} & loc.keys():
        if kind in ("carp", "eel"):
            loc.update(habitat="aquatic", tier="inland")
        elif kind in _NATIVE:
            loc.update(habitat="continental")
    if kind in _NATIVE:
        loc.setdefault("biome", "river" if kind in ("carp", "crane", "eel") else "forest")
        loc.setdefault("beyond", _NATIVE[kind].home)


def nature(b):
    """No anatomy or speech is inferred from an unfamiliar species name."""
    spec = b["spirit_beast"]
    base = _NATIVE.get(b["people"])
    if not base:
        base = Habitat(spec["species"], "Local nourishment",
                       (), (), "Move through familiar terrain.", "vital centre", "outer channel",
                       "", "Something has disturbed your usual resting place.")
    return replace(base, **{k: spec[k] for k in ("centre", "point", "movement") if k in spec},
                   name=spec.get("species", base.name))


def settle(b, p, roll, fix):
    """Supply the animal's identity using the same recorded draw as other origins."""
    spec, kin = b["spirit_beast"], nature(b)
    form = b.get("body", {})
    if set(form) - {"form", "pace", "senses", "traits", "needs", "conditions", "travel_tags",
                    "familiarity"}:
        raise ValueError("unknown field in beast body")
    fix("people", b["people"])
    fix("form_name", label(form.get("form", kin.name)))
    fix("pace", _count(form.get("pace", kin.pace)))
    age = int(roll("age", _equal("0", "1", "2", "4", "7", "12"), free=True, depends=("people",)))
    fix("maturity", spec.get("maturity", b.get("development", "Newborn" if not age else "Growing"
                                               if age < 3 else "Mature")))
    roll("gender", _equal("Female", "Male"), free=True)
    roll("name", _equal("Dawn", "Little Rain", "Frost", "White Spot", "Pebble"), free=True)
    fix("birthplace", b.get("birthplace", p[b["site"]]))
    fix("voice", b.get("voice", "No spoken words."))
    roll("personality", _equal("Slow to trust an unfamiliar presence.",
                               "Curious about changes close to home.",
                               "Returns to the same shelter after a fright."), free=True)
    roll("appearance", _equal("A pale marking on one side", "A dark line along the back"), free=True)
    roll("health", (("Rested", 8), ("Short of sleep", 2)), free=True)
    fix("standing", b.get("standing", "wild"))
    fix("coins", b["coins"])
    fix("education", b.get("education", spec.get("learning", "Instinct and observation.")))
    fix("profession", b.get("profession", "Free-ranging life"))
    fix("ambition", b.get("ambition", spec.get("aim", "Find a safe resting place.")))
    for field in ("address", "surname"):
        if field in b:
            fix(field, b[field])
    return age


def physical(b, maturity):
    kin = nature(b)
    if kin.tag == "flight" and maturity == "Newborn":
        kin = replace(kin, tag="", movement="Test your footing before the first flight.")
    return Body(kin.name, senses=kin.senses, needs=kin.needs, traits=(kin.name, kin.movement),
                travel_tags=(kin.tag,) if kin.tag else (),
                familiarity="Accustomed to the movements of this form.")


def register(c, p, b):
    """Register this exact player, without a second creature, owner or inferred core."""
    key = p["people"]
    spec = b.get("spirit_beast", {})
    if spec.get("mode") == "none" or (not spec and (
            key not in _RESIDENTS or p["form_name"] != KIN[key].name)):
        return
    animal = c.people.body(PLAYER)
    natural = wild(b)
    template = _NATIVE.get(key)
    species = Species(
        name=spec.get("species", animal.form),
        nourishment=spec.get("nourishment", template.diet if template else "Local nourishment"),
        perception=spec.get("perception", ", ".join(animal.senses) or "No established sense"),
        movement=spec.get("movement", template.movement if template else "Move through familiar terrain."),
        rest=spec.get("rest", "Rest in a sheltered place"),
        renewal=spec.get("renewal", "Recover through rest and nourishment"),
        learning=spec.get("learning", p["education"]),
        qi=spec.get("qi", "Any circulation must be demonstrated."),
        instincts=spec.get("instincts", ()), habitat=spec.get("habitat", p[p["site"]]))
    person = c.people.person(PLAYER)
    maturity = spec.get("maturity", person.development)
    c.beasts.describe(key, species)
    c.beasts.identify(PLAYER, Beast(
        key, maturity, spec.get("intelligence", "Recognises familiar patterns"),
        p["personality"], spec.get("history", "Born at " + p["birthplace"] + "."),
        spec.get("aim", p.get("ambition", "Keep a familiar shelter.")),
        spec.get("fear", "Loss of safe ground"), bloodline=spec.get("bloodline", ""),
        potential=spec.get("potential", ""), core=spec.get("core", ""), standing=p["standing"],
        territory=spec.get("territory", (p["site"],) if natural else ())))


def history(b, age, rank):
    """A prior natural crossing need not invent schooling or a debt to a stranger."""
    story = player_history(b, age, rank)
    if not wild(b) or not story:
        return story
    options = b.get("career", {})
    if 1 <= rank <= 3 and "history" not in b and not options.get("proof") and not b.get("functions"):
        functions, proof, _ = practice(nature(b), rank, story)
        story = replace(story, proof=proof, function=functions[-1])
    return replace(story, cause=options.get("cause", {
        "inheritance": "An inherited pattern settled into this body before conscious study.",
        "practice": "The current returned through the same route in successive seasons.",
        "seclusion": "The shelter ran on a different clock from the country beyond it.",
    }[story.route]), price=options.get("price", "Test the pattern beyond familiar ground."))


def practice(kin, rank, story):
    if rank > 3:
        return ((story.function,) if story else (), story.proof if story else "",
                REALMS[rank].question if rank < len(REALMS) else "Discover a new lasting adaptation.")
    functions = (f"steady {kin.point}", "return a pulse", "retain refined qi")[:rank]
    proofs = ("No lasting refinement established.", f"The {kin.point} held steady after exertion.",
              f"A pulse returned from the {kin.point} to the {kin.centre} without help.",
              "The refined current remained after leaving its source.")
    goals = (f"Steady your {kin.point} under a changing load.",
             f"Guide a pulse to your {kin.point} and back.", "Retain a current while resting.",
             "Recover circulation after an interruption.")
    return functions, proofs[rank], goals[rank]


def enrol(c, p, b, arts):
    """Use one progression record, a real reserve and the pre-entry body clock."""
    spec = b.get("spirit_beast", {})
    native = wild(b) or "native" in spec
    rank = int(p["rank"])
    if "cultivation" in b:
        c.cultivation.begin(PLAYER, **b["cultivation"])
    elif native:
        c.cultivation.begin(PLAYER, path="A beast’s own cultivation",
                            stage="middle" if rank else "early",
                            evidence=c.progression.get(PLAYER).basis)
    if native:
        age = c.longevity.exposure(PLAYER)
        kind = p["people"]
        centre = nature(b).centre if wild(b) else KIN[kind].centre
        settings = dict(spec.get("native", {}))
        pool = settings.setdefault("pool", "qi" if rank >= 2 else "stamina")
        if pool not in ("stamina", "qi") or pool == "qi" and rank < 2:
            raise ValueError("choose an available reserve for native practice")
        outlet = c.reserves.get(PLAYER, pool).outlet
        settings.setdefault("organ", b.get("qi_centre", centre))
        settings.setdefault("grows", pool == "qi" and not {"intake", "outlet"}.intersection(settings))
        settings.setdefault("outlet", outlet)
        settings.setdefault("intake", c.energy.profile(PLAYER).absorption_per_second * 60
                            if pool == "qi" else 1)
        anatomy = NativeBody(**settings)
        c.instinct.settle(PLAYER, anatomy, evidence=c.beasts.get(PLAYER).history,
                          age=age.age * age.year_minutes)
    if rank >= 2 and (native or "cultivation" in b):
        # Stage adoption may resize a store. Extra room starts empty.
        pool = c.reserves.get(PLAYER, "qi")
        arts["Qi"] = f"{pool.amount}/{pool.capacity}"
