"""XI.17. Two sets of footsteps under one voice and a wood that kept growing."""

from .chronicle import Chronicle
from .discoveries import Discovery
from .identity import Body, Person, Practice
from .lantern_court import lantern_court

_SCREEN = ("wick", "reed screen")
_OLD = "The old interval"
_NEW = "The breathing interval"


def western_room() -> Chronicle:
    c = lantern_court()
    for who, name, work in (("musician", "Silver Mouth", "Lute player"),
                            ("reader", "Uncle Ban", "Retired pay clerk")):
        c.people.add_person(who, Person(name, occupations=(work,)),
                            Body("Human", senses=("hearing", "sight")), place="yard")
    c.institutions.grant("court", "reed", "tablet tender", by="keeper",
                         duties=("Air the old verses each autumn.",),
                         reason="Reed can tell the lamp oils apart by the colour of the flame.")
    c.people.set_practice("reed", "lantern steps", Practice(True),
                          reason="Reed has learnt the ordinary step and the safety turn.")
    c.establish("tablet", "One walker hid the lamp under every third footfall of the other.")
    c.establish("wood", "The split mulberry grew across the old third mark.")
    c.tell("reed", "verse", "The wick under a verse tablet",
           "One voice recites the safe way. Under every third step, something scuffs twice.")
    c.tell("reed", "tree", "Shi", "A tree stands where the verse tells me to put my foot.")
    c.tell("reed", "bench", "Sui",
           "The visiting musician is still here. Uncle Ban has the winter pay books out. "
           "I've found a screen small enough to carry.")
    c.social.propose("pair", "sui", ("reed", "sui"),
                     "Walk the near fork together. Reed takes the lamp. Sui takes the screen.")
    c.social.answer("pair", "sui", "accept")
    return c


def _present(c, who, sense):
    c.people._check_travel(who)
    if c.atlas.position(who) != "yard" or sense not in c.people.body(who).senses:
        raise ValueError("the witness needs a usable sense at the Western Room")


def consult(c: Chronicle, expert: str):
    """These accounts are independently obtainable, in either order."""
    if expert == "reader":
        subject, sense = "wages", "sight"
        clue = "One verse fee, two walking wages. A little sun by one name, a square by the other."
    elif expert == "musician":
        subject, sense = "beat", "hearing"
        clue = "The heavy foot drags when the other skips. Listen to them breathe. Two walkers."
    else:
        raise ValueError("seek the pay clerk or the musician")
    _present(c, expert, sense)
    _present(c, "reed", "hearing")
    c.people.perceive(expert, sense, subject, "In the Western Room", clue)
    c.people.perceive("reed", "hearing", subject, c.people.person(expert).name, clue)


def walk_interval(c: Chronicle, *, follow_breath: bool):
    """A field trial at the near fork in the yard. A new interval can also be found independently."""
    _present(c, "reed", "sight")
    _present(c, "sui", "sight")
    if type(follow_breath) is not bool or not c.social.agreed("pair"):
        raise ValueError("the partners have to agree on the walk")
    d = c.discoveries
    if "reed" not in c.people.specialists("lantern steps"):
        raise ValueError("this continuation uses the trained lamp step")
    if follow_breath:
        try:
            d.get("breath")
        except KeyError:
            pass
        else:
            raise ValueError("the new interval was already discovered here")
    try:
        origin = d.get("screen")
    except KeyError:
        d.record("screen", Discovery(
            _OLD, "yard", "reed", "The wick clicks twice over the same word.",
            "Dim the lamp at every third step.", materials=_SCREEN, skill="lantern steps",
            compact="pair",
        ))
        d.trial("screen", "yard", success=False, body="reed", materials=_SCREEN,
                outcome="The false road moves as the lamp dims. The third mark ends in bark.",
                evidence="A tuft of Sui's fur on the trunk.")
        c.people.perceive("reed", "sight", "old trial", "Past the screen",
                          "The false fork moved. Your foot came down against a root.")
    else:
        if origin.discovery.name != _OLD or not d.trials("screen"):
            raise ValueError("resolve the earlier screen trial first")
    if not follow_breath:
        return d.trials("screen")[-1]
    d.record("breath", Discovery(
        _NEW, "yard", "sui", "The third breath is longer on the rise past the new root.",
        "Shade on the lamp bearer's exhale after the root.", materials=_SCREEN,
        skill="lantern steps", compact="pair",
    ), parent="screen")
    result = d.trial("breath", "yard", success=True, body="reed", materials=_SCREEN,
                     outcome="The path opens wide enough for the practice litter.",
                     evidence="Two fresh sets of prints emerge beside the court well.")
    c.people.perceive("reed", "sight", "crossing", "Beyond the root", result.outcome)
    return result


def offer_copy(c: Chronicle):
    """An authored sheet needs a carrier and a reader. Publication confers no skill."""
    evidence = c.discoveries.trials("breath")
    if not evidence or not evidence[-1].success:
        raise ValueError("no successful demonstration to describe")
    _present(c, "reed", "sight")
    notes = ["Reed and Sui, at the near fork only. Shade after the root on the exhale."]
    if c.known("reed", "beat"):
        notes.append("Silver Mouth heard two walkers.")
    if c.known("reed", "wages"):
        notes.append("Uncle Ban found the paired wages.")
    return c.letters.write("sheet", "reed", "interval", " ".join(notes),
                           source="First sheet of the Western Room")
