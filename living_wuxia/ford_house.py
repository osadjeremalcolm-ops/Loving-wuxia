"""The Lan household at Warm Ford. The district appoints its own keepers."""

from dataclasses import replace

from .identity import Body, Community, Person, Practice
from .lifetime_scale import assess_lifetime


HOUSE = "lan-house"
DUTY = "Granary measures"
SEAL = "Custody of the Lan seal"
ORIGIN = "lan-first-notch"

_NAMES = ("Shu", "Ping", "Mei", "Xun", "Tao", "Ling", "He", "Qiu", "Zhi")
# An oral account of the nick on the levelling stick, in order of transmission.
_LINES = (
    "I nicked the handle myself. The boy at the sacks knew the mark by touch.",
    "The boy couldn't see the scales. Shu cut him a mark he could feel.",
    "A blind porter used to check our stick with his thumb.",
    "The porters say a blind man caught a clerk swapping sticks.",
    "One little nick saved a whole boatload, so the story goes.",
    "My elders swore a blind man saved the grain. I never found his name.",
    "There was a porter in the story once. Ask the boatmen what they remember.",
    "Some say he caught a thief. All I can show you is where we copy the nick.",
)
# Resolved lives in this history. A physician's estimate never triggers a death.
_DEATHS = (
    (74, "A winter cough took Shu."),
    (83, "Ping died in sleep beside the hearth."),
    (78, "Mei died after a fall on the stone steps."),
    (71, "A summer fever took Xun."),
    (87, "Tao died at home after a long decline."),
    (76, "Ling died of a sudden seizure."),
    (82, "Lan He died in sleep on the morning of the count."),
)


def stewards(c) -> tuple[str, ...]:
    """The public succession, including retired and deceased holders."""
    return tuple(row.keeper for row in c.districts.succession("ford", DUTY))


def _enter(c, number, parent=None):
    key = f"lan-{number}"
    person = Person(f"Lan {_NAMES[number - 1]}", homes=("ford",),
                    households=(HOUSE,), communities=(HOUSE,))
    body = Body("Human", senses=("sight", "hearing", "touch"))
    if parent is None:
        c.people.add_person(key, person, body, place="ford", reason="An experienced mill clerk")
    else:
        c.lives.begin(key, HOUSE, concept="A child born in the rooms over the granary")
        c.lives.enter(key, person, body, place="ford", reason="The midwife signs the birth sheet.")
        c.households.recognise(HOUSE, key, parent, "child", evidence="Both names on the sheet")
    c.longevity.register(key, 30 if parent is None else 0, reason="Warm Ford birth sheets")
    c.progression.establish(key, 0, basis="Ordinary human without lasting refinement")
    c.souls.trace(key, key, basis="One life in the Lan family register")
    return key


def _work(c, who, occupation, practice, reason):
    profile = replace(c.people.person(who), occupations=(occupation,))
    c.people.revise_person(who, profile, reason=reason)
    c.people.set_practice(who, DUTY, practice, reason=reason)


def _appoint(c, number, keeper, elder=None):
    name = c.people.person(keeper).name
    if elder is None:
        c.establish(ORIGIN, "Shu cut a notch for a sighted boy checking sticks in a dark hold.")
        c.history.record(ORIGIN, "sky", place="ford", source="The granary's first tally")
        c.history.witness(ORIGIN, keeper, "I saw him run his finger over the fresh cut.",
                          evidence="Shu handed the stick to the boy at the hatch.")
    else:
        _work(c, elder, "Retired steward", Practice(True), "Returned the district measure.")
        c.scenes.say(f"{elder}-story", elder, ORIGIN, _LINES[number - 2],
                     source=c.people.person(elder).name, to=(keeper,))
    c.households.divide(HOUSE, {SEAL: keeper}, evidence="The house enters the new seal holder.")
    _work(c, keeper, "Granary steward", Practice(True, teaching=True, available=True),
          "Levelled three blind samples to the same weight.")
    assess_lifetime(c, keeper, 80, reason="The district physician found a steady pulse at entry.")
    c.districts.assign("ford", DUTY, keeper, evidence="The council witnessed the sample test.")
    subject = f"{keeper}-appointment"
    c.establish(subject, f"The council put {name} in charge of the granary measures.")
    c.history.record(subject, "sky", place="ford", source="Warm Ford appointment book")
    c.history.witness(subject, keeper, "I saw the clerk write my name beside the measure.",
                      evidence="Signed the counterfoil at the granary.")


def house(c, year) -> str:
    """Call once at each local anniversary, 0 through 240. Return this year's steward.

    Children begin assisting at sixteen and take the test at thirty. The elder
    retires at sixty. No part of the household history moves the clock or stock.
    """
    if type(year) is not int or not 0 <= year <= 240:
        raise ValueError("use a whole Warm Ford year from 0 through 240")
    roll = c.districts.succession("ford", DUTY)
    term, offset = divmod(year, 30)
    if year == 0:
        c.people.add_community(HOUSE, Community(
            "The Lan household", places=("ford",), sustenance="Mill work and grain tallying",
            customs=("Copy the old nick onto each new levelling stick.",)),
            reason="The family settles above the granary.")
        keeper = _enter(c, 1)
        _appoint(c, 1, keeper)
    else:
        if len(roll) != (year + 29) // 30 or c.history.elapsed("sky", roll[0].when) != year:
            raise ValueError("keep the household on Warm Ford's local anniversaries")
        keeper = roll[-1].keeper
        if not offset:
            elder, keeper = keeper, f"lan-{term + 1}"
            _appoint(c, term + 1, keeper, elder)
    if not offset and year < 240:
        _enter(c, term + 2, keeper)
    if offset == 16:
        _work(c, f"lan-{term + 2}", "Tally apprentice", Practice(False),
              "The steward takes a second pair of hands at the sacks.")
    if 1 <= term <= len(_DEATHS):
        age, cause = _DEATHS[term - 1]
        if 60 + offset == age:
            c.souls.die(roll[-2].keeper, cause=cause, remains="Buried above the flood line.")
    return keeper
