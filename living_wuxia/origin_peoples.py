"""Kinds of body, local age rolls and prior study for the six regional openings.

An age is measured from this person's independent beginning. The rolls describe
this pool of residents, not the lifespan or census of a whole people. Household,
language and legal standing come from the region and the player's own history.
"""

from dataclasses import dataclass

from .channels import Channel
from .geography import label
from .identity import Body, Person, Practice
from .reserves import Reserve
from .starting_arts import _aptitudes, _check_entry


@dataclass(frozen=True, slots=True)
class Kin:
    name: str
    appearances: tuple[str, ...]
    ages: tuple[tuple[str, int], ...]
    adult: int
    elder: int
    teacher: int
    seasons: tuple[str, str, str]
    senses: tuple[str, ...]
    needs: tuple[str, ...]
    movement: str
    tag: str
    minutes_per_effort: int
    centre: str
    point: str


def _ages(first, last):
    # Thin out the longest histories, retaining a ticket for every year.
    return tuple((str(year), 1 + 4 * (last - year) // (last - first))
                 for year in range(first, last + 1))


KIN = {
    "human": Kin(
        "Human", ("Deep brown eyes and a scatter of freckles", "A widow's peak and fine brows",
                  "A long jaw with a dimple in the chin", "Broad shoulders and close curls"),
        _ages(12, 80), 18, 60, 30,
        ("Still growing into an adult reach", "Full reach and stride",
         "Older adult with a longer warm-up before lifting"),
        ("sight", "hearing", "touch", "smell", "taste"), ("food", "water", "sleep"),
        "You can carry a load in both hands over a long stretch of level road.",
        "", 6, "lower field", "heel"),
    "fox": Kin(
        "Speaking fox", ("Rust fur with one white forepaw", "A black brush with a silver tip",
                         "Wheat fur with a russet throat", "Dark ear tips and pale socks"),
        _ages(12, 160), 20, 110, 32,
        ("First full brush, still learning to sort layered scents", "Mature coat and scent",
         "Older coat with a slow winter moult"),
        ("sight", "hearing", "touch", "scent trails"), ("food", "water", "sleep", "coat care"),
        "Four paws fit a narrow ledge. A mouthful of luggage hinders speech.",
        "narrow-footing", 5, "chest hollow", "leading forepaw"),
    "crane": Kin(
        "High Nest crane", ("Slate wings and a white crown", "A red brow over a black bill",
                            "White primaries edged in charcoal", "Gold flecks along the neck"),
        _ages(14, 220), 24, 150, 36,
        ("Fledged and flying short routes", "Full flight feathers",
         "Older flier with longer stops between climbs"),
        ("sight", "hearing", "touch", "air pressure"), ("grain", "fish", "water", "roost space"),
        "You can cross a gap on the wing. You need space to spread your wings and land.",
        "flight", 4, "keel", "outer wing joint"),
    "eel": Kin(
        "River eel", ("A gold stripe down a dark back", "Pearl spots along the jaw",
                      "Grey flanks and a blue fin", "A cream belly under green scales"),
        _ages(12, 125), 18, 86, 30,
        ("First seasons breathing air on the bank", "Mature gills and air sacs",
         "Older skin needing more frequent soaking"),
        ("sight", "hearing", "touch", "water vibration"),
        ("food", "damp wrappings", "clean soaking water"),
        "You swim or coil along the ground. Long dry roads call for stops to wet your skin.",
        "swim", 3, "belly coil", "tail fin"),
    "ember": Kin(
        "Travelling ember", ("A forked flame in a blue brazier", "A green fringe over red coals",
                              "A white flame behind copper mesh", "Amber sparks in a clay hood"),
        _ages(15, 180), 22, 120, 34,
        ("Newly steady in a travelling stove", "An even flame through changes of fuel",
         "An old banked fire that takes time to kindle after rest"),
        ("sight", "hearing", "radiant heat", "draught"),
        ("dry fuel", "air", "shelter from rain"),
        "Your hooded brazier steps on iron feet and folds to enter a flue. Keep the ash dry.",
        "ember-flue", 4, "coal bed", "flame tip"),
    "sapling": Kin(
        "Walking sapling", ("Pale bark and heart-shaped leaves", "Red stems and a forked crown",
                            "Silver leaves on a twisting trunk", "Green bark with white ridges"),
        _ages(16, 260), 28, 170, 40,
        ("Young walking roots since separation", "A settled crown and independent root system",
         "An old crown with walking roots in their second growth"),
        ("sight", "hearing", "touch", "ground vibration", "soil moisture"),
        ("light", "water", "soil", "time to root"),
        "You grip a steep bank with walking roots. Each step on paving needs a fresh hold.",
        "root-grip", 3, "heartwood", "leading root"),
}


def _resident(people, age):
    if isinstance(age, str) and age.isdecimal():
        age = int(age)
    kin = KIN.get(people)
    if (kin is None or type(age) is not int
            or not int(kin.ages[0][0]) <= age <= int(kin.ages[-1][0])):
        raise ValueError("choose an age on this people's resident roll")
    return kin, age


def development(people, age):
    kin, age = _resident(people, age)
    if age < kin.adult:
        return "Youth · " + kin.seasons[0]
    if age < kin.elder:
        return "Adult · " + kin.seasons[1]
    return "Elder · " + kin.seasons[2]


def training_weights(people, age):
    """Ten thousand local tickets. A retained current takes years of adult practice."""
    kin, age = _resident(people, age)
    if age < kin.adult:
        return (("untrained", 8860), ("initiate", 1090), ("practitioner", 50))
    teacher = 40 if age >= kin.teacher else 0
    adept = 3 if age >= kin.adult + 6 else 0
    rows = (("untrained", 8100), ("initiate", 940), ("practitioner", 960 - teacher - adept),
            ("teacher", teacher), ("adept", adept))
    return tuple((stage, weight) for stage, weight in rows if weight)


def body(profile):
    """A player's own description cannot add a travel tag or a sense."""
    kin = KIN[profile["people"]]
    return Body(kin.name, senses=kin.senses, needs=kin.needs,
                traits=(label(profile["appearance"]), kin.movement),
                travel_tags=(kin.tag,) if kin.tag else (),
                familiarity="Accustomed to speaking and moving in this form.")


_ART = "Second Chime"
_CAPACITY = {"untrained": 12, "initiate": 13, "practitioner": 16, "teacher": 18, "adept": 18}


def _lesson(stage, kin):
    """Balance through a missed beat. The exercise fits the body of the learner."""
    if stage == "untrained":
        return (0, (), "No cultivation lessons yet.",
                "Shift your weight between two taps on a bowl. Listen for an uneven scrape.")
    if stage == "initiate":
        return (0, (), f"You can steady your {kin.point} while a guide taps out the beat.",
                "Keep your balance when the guide leaves the second beat silent.")
    balance = f"Even after a season away, your {kin.point} holds steady through a missed beat."
    if stage == "practitioner":
        return (1, ("tempered balance",), balance,
                f"Try to return a pulse from your {kin.point} without another tap.")
    circuit = (f"{balance} You can send a pulse from your {kin.centre} to your {kin.point} "
               "and bring it back unaided.")
    if stage == "teacher":
        return (2, ("tempered balance", "chime return"),
                f"{circuit} You taught the return for three springs. Your current fades at rest.",
                "Set the bowl aside and try to retain a gathered current until the next watch.")
    return (3, ("tempered balance", "chime return", "gather and retain qi"),
            f"{circuit} After years of dawn drills you gathered and refined your own qi, "
            "left the spring and drew on it after a night away.",
            "Break the rhythm once and test whether the pattern restores itself without a cue.")


def _student(c, who, profile):
    pupil = "former-pupil"
    c.people.add_person(pupil, Person(
        "Shi Lan", occupations=("Market bell keeper",), languages=(profile["language"],),
        familiar_skills=("Second Chime balance drill",)),
        Body("Human", senses=("sight", "hearing", "touch")), place="market",
        reason="Lan took the early bell shift last spring.")
    c.longevity.register(pupil, 23, reason="Market employment roll")
    c.tell(pupil, "chime", profile["name"], "Leave the second beat silent. Let the bowl settle.")
    c.social.record(pupil, who, "instruction", "Remembers your patience with the cracked bowl.",
                    reason="Three springs of drills before the bell shift.")
    return "Shi Lan now keeps the market bell. She still has your cracked practice bowl."


def establish(c, who, profile):
    """Record a resident's demonstrated history and return only what they know."""
    people, stage = profile["people"], profile["training"]
    if stage not in dict(training_weights(people, profile["age"])):
        raise ValueError("this training history takes more years")
    _check_entry(c, who, profile, locality="district")
    if (c.people.body(who) != body(profile)
            or profile["language"] not in c.people.person(who).languages):
        raise ValueError("keep the resident's form and local speech")
    kin = KIN[people]
    rank, functions, history, goal = _lesson(stage, kin)
    state = _aptitudes(c, who, profile, rank, functions, history,
                       profession=f"Compare familiar work while {label(profile['work'])}.")
    capacity = _CAPACITY[stage]
    c.reserves.set(who, "stamina", Reserve(capacity, capacity, 2),
                   reason="A rested morning after this history of work and training.")
    c.atlas.set_budget(who, "walk", capacity * kin.minutes_per_effort, reason=kin.movement)
    c.training.begin("foundation", who, goal, target=rank + 1 if stage != "untrained" else None,
                     steps=("settle", "shift", "recover"))
    public = {"Stamina": f"{capacity}/{capacity}",
              "Realm": state.current.name if rank else "Before Body Tempering",
              "Cultivation Progress": history, "Opening exercise": goal}
    if stage != "untrained":
        c.people.set_practice(who, _ART,
                              Practice(rank > 0, teaching=stage == "teacher", notes=history),
                              reason="Earlier lessons in Second Chime")
        public["Martial Arts"] = _ART
    if stage == "teacher":
        public["Former pupil"] = _student(c, who, profile)
    if stage == "adept":
        c.reserves.set(who, "qi", Reserve(2, 3, 1, centre=kin.centre), reason=history)
        public["Qi"] = "2/3"
    if stage in ("teacher", "adept"):
        for key, start, end in (("chime-out", kin.centre, kin.point),
                                ("chime-return", kin.point, kin.centre)):
            c.channels.set(who, key, Channel(start, end, 1, _ART, "independent",
                                            supply="qi" if stage == "adept" else "stamina"),
                           reason=history)
    return public
