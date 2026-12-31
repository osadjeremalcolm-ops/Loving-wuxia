"""XV.6. A conservatory behind a whistle receives an unexpected job applicant."""

from .chronicle import Chronicle
from .gates import Gate
from .geography import Place
from .identity import Body, Community, Person
from .interiors import Interior
from .legacies import Legacy
from .markets import Ware
from .routes import Passage


def reed_palace() -> Chronicle:
    c = Chronicle()
    c.add_world("court")
    c.add_world("reed", 3, parent="court")
    c.atlas.add_place("porch", Place("court", "The music porch"))
    c.atlas.add_place("choir", Place("reed", "The city beneath the whistle"))
    c.people.add_community("wards", Community(
        "The seven singing wards", places=("choir",),
        customs=("Every ward sends its youngest singer to hear the candidates.",)),
        reason="The city has elected its own tutors for a century.")
    for key, name, place in (("founder", "Master Lan", "porch"), ("heir", "Teal", "porch"),
                             ("steward", "Brook", "porch"),
                             ("child", "Drift", "choir")):
        c.people.add_person(key, Person(name), Body("Human", senses=("hearing", "touch", "sight")),
                            place=place)
    c.interiors.found("reed", Interior(
        "choir", "The unplayed note", "The founder sounds the evening call.",
        governments=("wards",)), founder="founder", reason="He wished to keep a single echo.")
    c.interiors.release("reed", support="The seven wards sing in succession.",
                        reason="Their bells rang through the founder's illness.")
    c.people.set_state("founder", "ended", reason="The old musician dies at the music porch.")
    c.martial.recognise("wards", "heir", "public tutor", accepted=False,
                       source="The last vote", reason="A candidate must first teach in the city.")
    c.markets.register("tooth", Ware("A reed tooth", "Stolen", "porch", "heir", "heir"),
                       "The tooth was taken from Lan's locked drawer.")
    c.markets.fund("steward", 1, "A copper to redeem the tooth for the porch.")
    c.legacies.preserve("lock", Legacy(
        "The last fingering", "Lan", "Built the sounding porch", "Let the next tutor in.",
        "The one named by my family", "An exact fit at the fourth hole",
        "The catch only tests the width of the tooth.", ("catch",)), place="porch")
    c.legacies.preserve("harmony", Legacy(
        "The unheard voice", "Singers of the lower ward", "Keep a note through seven handovers",
        "Leave no voice alone.", "A willing guest", "Invitation by a resident",
        "One ward remembers its own entrance.", ("entry",)), place="choir")
    for key, start, end, here, there, minute in (
        ("in", "court", "reed", "porch", "choir", 0),
        ("out", "reed", "court", "choir", "porch", 20),
    ):
        c.link(key, Passage(start, end, first_opening=minute, period=60, opening_duration=1,
                            transit_duration=2))
        c.gates.open(key, Gate(here, there, ("body",), capacity=1),
                     reason="One traveller fits through the open note.")
    c.establish("repair", "Drift's class is filing a new latch for the other side.")
    c.tell("heir", "return", "The porch inscription",
           "The answering note begins twenty minutes after the first, by our clock.")
    c.tell("heir", "catch", "The steward",
           "Your uncle named you tutor. I'll pay one copper to have the tooth back.")
    return c


def sound(c):
    """Test the catch. Either keep the tooth or make an arrangement for its custody."""
    c.markets._held("tooth", "heir")
    if (c.legacies.decisions("lock", "heir", "catch") or c.legacies.loss("lock", "catch")
            or "touch" not in c.people.body("heir").senses):
        raise ValueError("the catch has already been tested")
    c.legacies.access("lock", "heir", "catch", granted=True, token="tooth",
                      reason="The fourth hole admits the stolen tooth.")
    return c.legacies.study("lock", "heir", "catch", sense="touch",
                            observation="The reed closes on the tooth.",
                            meaning="The lip lifts the full width of a finger.")


def enter(c):
    if ("catch" not in c.legacies.understood("lock", "heir")
            or not c.legacies.admitted("lock", "heir", "catch")
            or c.legacies.loss("lock", "catch")):
        raise ValueError("the porch route requires the open catch")
    c.markets._held("tooth", "steward")
    return c.gates.cross("in", "heir", anchor="The tooth remains in the porch catch.",
                         exit_plan="Find the answering note at the ward bell.",
                         reason="Apply for a lesson.")
