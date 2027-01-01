"""Tern Harbour. Private aptitude, past training and the next piece of work.

A profile supplies recorded results from Lives. Only the public lines returned by
establish belong in the opening. Root examinations remain separate acts in play.
"""

from .channels import Channel
from .cohorts import ROOTS, TALENT
from .identity import Body, Person, Practice
from .roots import Potential, SpiritRoot


# These are local relative weights. A response describes a possible stimulus for
# an examination. It grants neither a known technique nor an extra sense.
_RESPONSES = {
    "Water": (220000, "The undertow where fresh water meets the tide."),
    "Wood": (160000, "New shoots springing from a half-submerged piling."),
    "Earth": (150000, "Silt settling out of a stirred pan."),
    "Fire": (140000, "The first return of heat through a bank of ash."),
    "Metal": (130000, "Tension changing in a bronze wire."),
    "Wind": (60000, "A gust folding around an empty sail."),
    "Ice": (20000, "The boundary between frozen brine and clear ice."),
    "Light": (12000, "A glint passing through a row of hanging glass beads."),
    "Darkness": (12000, "The deepening shade beneath a hull at noon."),
    "Yin": (9000, "Dew condensing on the sheltered side of a stone."),
    "Yang": (9000, "The sudden lift of steam from a sunlit roof."),
    "Lightning": (4500, "Discharge between two wet mast rings."),
    "Sound": (4000, "A second tone answering the first across a reed bed."),
    "Blood": (1500, "The interval between pulses at a closed fist."),
    "Life": (1000, "The moment a cut stem begins to seal."),
    "Death": (1000, "The last warmth leaving a fallen blossom."),
    "Poison": (900, "Bitter sap crossing a cut in a leaf."),
    "Illusion": (600, "The double shoreline in a veil of warm mist."),
    "Soul": (500, "A personal imprint left on a well-used object."),
    "Sword": (200, "The line a blade holds as its point changes direction."),
    "Saber": (200, "A single edge carrying momentum through the end of a cut."),
    "Space": (12, "The changing interval between two opening shutters."),
    "Time": (8, "A pulse that returns a fraction later with each stroke."),
    "Heaven": (5, "A passing change of pressure before the sky clears."),
    "Void": (2, "The gap left in a formation after a mark is erased."),
    "Chaos": (1, "The moment several currents lose their separate forms."),
    "Water and Sound": (500, "A submerged chime resolves clearly until rain breaks the surface."),
    "Fire and Lightning": (40, "A spark splits into a flash and a slower eddy of heat."),
    "Five Element": (15, "A sequence through wood, fire, earth, metal and water."),
}

_COMBINATIONS = {
    "Water and Sound": ("Water", "Sound"),
    "Fire and Lightning": ("Fire", "Lightning"),
    "Five Element": ("Wood", "Fire", "Earth", "Metal", "Water"),
}

_REFINEMENT = {
    "Mortal": "Needs a quiet source and careful repetition to distinguish a response.",
    "Common": "Can sustain an ordinary guided exercise with a suitable source.",
    "Good": "The response holds against small changes of temperature or rhythm.",
    "Excellent": "Can distinguish traces even when two sources overlap.",
    "Earth": "Can couple to a recurring local cycle while it remains accessible.",
    "Heaven": "Diffuse sources can answer before the body is ready for the influx.",
    "Saint": "Can retain the finer pattern in a current through several refinements.",
    "Divine": "May respond to an underlying principle across different expressions.",
    "Immortal": "Can retain a coherent pattern through changes of medium given a path.",
    "Primordial": "Early forms of an influence may answer before its properties separate.",
}

# Domain, field in the creation record and a future opportunity to reassess it.
_DOMAINS = (
    ("overall", "potential", "Compare learning across different tasks over a season."),
    ("cultivation", "talent", "Repeat an exercise after a night away from the source."),
    ("comprehension", "comprehension", "Explain an unfamiliar variation without a model."),
    ("combat", "combat", "Read a change of reach under controlled pressure."),
    ("profession", "profession_potential", "Compare two samples under the same conditions."),
    ("weapon", "weapon_potential", "Repeat the exercise with a different balance point."),
    ("dao", "dao", "Look for the same principle at work in a different setting."),
    ("leadership", "leadership", "Observe how a crew handles an unexpected delay."),
    ("beast", "beast", "Observe how a wary animal responds over several meetings."),
)

TABLES = {
    "root": tuple((name, weight) for name, (weight, _) in _RESPONSES.items()),
    "quality": ROOTS.weights(),
    "weapon": (("Staff", 25), ("Spear", 20), ("Sword", 12), ("Saber", 15),
               ("Bow", 10), ("Rope dart", 3), ("Unarmed", 15)),
    **{field: TALENT.weights() for _, field, _ in _DOMAINS},
}
BASES = {
    "root": "Tern Harbour affinity estimates for ordinary local households.",
    "quality": "Scale V cultivator distribution adopted as a local estimate for latent grades.",
    "weapon": "Ease with movement patterns in local drills, irrespective of prior access.",
    **{field: f"Scale V {domain} estimate among peers of similar age and opportunity."
       for domain, field, _ in _DOMAINS},
}

TRAINING = ("untrained", "initiate", "practitioner", "teacher")


def training_weights(age):
    """Past access to harbour training, in a local sample of working families.

    Only practitioners and teachers have a lasting attainment. The age boundary
    for teachers reflects this particular teaching history.
    """
    if isinstance(age, str) and age.isdecimal():
        age = int(age)
    if type(age) is not int or not 12 <= age <= 60:
        raise ValueError("choose an age from 12 to 60 for this harbour roll")
    if age < 18:
        return tuple(zip(TRAINING, (866, 104, 30)))
    if age < 30:
        return tuple(zip(TRAINING, (811, 99, 90)))
    return tuple(zip(TRAINING, (798, 82, 116, 4)))


_EXERCISES = {
    "ferry": "a pail of live fry",
    "kiln": "a board of wet cups",
    "clinic": "a tray of filled spoons",
}


def _lesson(stage, load):
    """Return attainment, lasting functions, evidence and prospective exercise."""
    if stage == "untrained":
        return (0, (), "No cultivation lessons yet.",
                f"Carry {load} around a corner without tipping it.")
    if stage == "initiate":
        return (0, (), "You learnt Reed Balance on a rocking plank. The steadiness fades "
                "when the guide lets go.",
                f"Keep {load} level once the guiding pressure leaves your wrist.")
    if stage == "practitioner":
        return (1, ("tempered footing",),
                "You learnt Reed Balance with a line tied around the waist. Even after "
                "a week away, your feet settle on the rolling plank without the line.",
                f"Return a pulse through the heel while turning with {load}.")
    return (2, ("tempered footing", "heel return"),
            "After years on the plank you could send a current into either heel and "
            "return it unaided. A snapped line cost you a season. You rebuilt the "
            "exercise in short steps and taught it on flat ground. The current still "
            "disperses when you rest.",
            f"Carry {load}, put it down and try to retain a gathered current.")


def _teach(c, who, name):
    """A former student remembers one useful correction and has work of her own."""
    pupil = "former-pupil"
    c.people.add_person(pupil, Person(
        "Fan Zhi", occupations=("Courier for the market weighhouse",),
        familiar_skills=("Reed Balance on flat ground",), languages=("Harbour speech",)),
        Body("Human", senses=("sight", "hearing", "touch")), place="market",
        reason="Zhi left the plank school for paid work last spring.")
    c.longevity.register(pupil, 21, reason="Weighhouse hiring roll")
    c.tell(pupil, "balance", name, "Let your heel touch before the parcel starts to swing.")
    c.social.record(pupil, who, "instruction", "Trusts the short steps but fears the plank.",
                    reason="A season of lessons kept the medicine parcels dry.")
    return "Fan Zhi left your class last spring. She now carries parcels for the weighhouse."


def establish(c, who, profile):
    """Install one completed harbour draw on a newly entered, age-registered person."""
    stage = profile["training"]
    if stage not in dict(training_weights(profile["age"])):
        raise ValueError("the selected training history does not fit this age")
    _check_entry(c, who, profile)
    load = _EXERCISES[profile["household"]]
    rank, functions, history, goal = _lesson(stage, load)
    state = _aptitudes(c, who, profile, rank, functions, history,
                       profession=f"Begin with familiar work carrying {load}.")
    c.training.begin("foundation", who, goal, target=rank + 1 if stage != "untrained" else None,
                     steps=("settle", "shift", "recover"))
    if stage != "untrained":
        c.people.set_practice(who, "Reed Balance",
                              Practice(rank > 0, teaching=stage == "teacher", notes=history),
                              reason="Previous work on the training plank")
    public = {"Realm": state.current.name if rank else "Before Body Tempering",
              "Cultivation Progress": history}
    if stage == "teacher":
        # A single pulse draws on physical effort. Keeping qi through rest is
        # still an open question for this teacher.
        for key, start, end in (("reed-step", "lower field", "heel"),
                                ("reed-return", "heel", "lower field")):
            c.channels.set(who, key, Channel(start, end, 1, "Reed Balance", "independent",
                                            supply="stamina"), reason=history)
        public["Former pupil"] = _teach(c, who, profile["name"])
    return public


def _check_entry(c, who, profile, *, locality="harbour"):
    """Validate the identity and common aptitude records before any new entry."""
    if (c.people.owner(who) != who or c.people.person(who).name != profile["name"]
            or c.longevity.exposure(who).age != int(profile["age"])):
        raise ValueError("apply this draw to its original person at entry")
    if any(profile[field] not in dict(weights) for field, weights in TABLES.items()):
        raise ValueError(f"unrecognised {locality} aptitude")
    if c.roots.history(who) or any(c.roots.appraisals(who, d) for d, _, _ in _DOMAINS):
        raise ValueError("keep the existing root and appraisals")
    try:
        c.training.get("foundation")
    except KeyError:
        pass
    else:
        raise ValueError("this campaign already has a foundation exercise")
    if profile["training"] == "teacher":
        c.atlas.place("market")
        try:
            c.people.owner("former-pupil")
        except KeyError:
            pass
        else:
            raise ValueError("the pupil already has a history")


def _aptitudes(c, who, profile, rank, functions, history, *, profession):
    """Keep the same private scale and recorded evidence across the opening regions."""
    affinity, grade = profile["root"], profile["quality"]
    affinities = _COMBINATIONS.get(affinity, (affinity,))
    weight, expression = _RESPONSES[affinity]
    root = SpiritRoot(affinities, grade, _REFINEMENT[grade], expression,
                      scarcity=f"{weight} of {sum(n for _, n in TABLES['root'])} local tickets",
                      responses=affinities)

    state = c.progression.establish(who, rank, basis=history, functions=functions)
    c.roots.set_root(who, root, cause="Inherited affinity at the start of the campaign.")
    for domain, field, outlook in _DOMAINS:
        conditions = "Compare like opportunities with the same instruction."
        if domain == "weapon":
            conditions = f"First comparison with {profile['weapon']} movement."
        elif domain == "profession":
            conditions = profession
        potential = Potential(
            profile[field], history if domain == "cultivation" else "No formal assessment yet.",
            ", ".join(functions) if domain == "cultivation" and functions else "To be observed.",
            conditions, outlook)
        c.roots.set_potential(who, domain, potential, reason=BASES[field])
    return state
