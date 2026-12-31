"""XV.14. A boat can reach the foot of a path. The people may have climbed it."""

from .chronicle import Chronicle
from .expeditions import Manifest, Traveller, Trek
from .geography import Place, Route
from .identity import Body, Person


GUIDES = ("aunt", "niece")


def reed_quarry() -> Chronicle:
    c = Chronicle()
    c.add_world("pit", reading=700)
    for key, name in (("home", "Stone steps"), ("low", "The quarry floor"),
                      ("shelf", "The dry shelf"), ("hook", "Old winch landing")):
        c.atlas.add_place(key, Place("pit", name))
    for key, start, end in (("out", "home", "low"), ("homeward", "low", "home"),
                             ("hookward", "home", "hook"), ("from-hook", "hook", "home")):
        c.atlas.add_route(key, Route(start, end, "row", duration=20, capacity=3))
    c.atlas.add_route("climb", Route("low", "shelf", duration=10))
    c.atlas.add_route("winch", Route("shelf", "hook", duration=12, requires=("brake released",)))
    e = c.expeditions
    e.organise("reed", Trek("Bring the cutter home.", "The low bank until high water.",
                            "Twice on the winch means look for us above the water."))
    for who, name, place, aim, limit in (
        ("pilot", "Tao", "home", "Keep everyone afloat.", "Three standing places."),
        ("aunt", "Fen", "home", "See her niece home.", "Cannot swim."),
        ("niece", "Bai", "home", "Retrieve the brake key.", "No dive alone."),
        ("cutter", "Zhu", "low", "Reach his brother.", "Keep the leg straight."),
        ("brother", "Yong", "home", "Keep a dry blanket ready.", "I stay ashore."),
    ):
        c.people.add_person(who, Person(name), Body(
            "Human", senses=("sight", "hearing"),
            conditions=("broken leg",) if who == "cutter" else ()), place=place)
        if who not in ("cutter", "brother"):
            e.join("reed", who, Traveller(aim, limit))
    e.dedicate("skiff", "home", ("out", "homeward", "hookward", "from-hook"), pilot="pilot")
    e.cross("reed", Manifest("out", ("pilot",), GUIDES), reason="Row to the low bank.")
    e.join("reed", "cutter", Traveller("Reach his brother.", "Keep the leg straight.",
                                      load=2, carried=True))
    c.establish("chain", "The fourth landing has a steam brake. Bai knows its release song.")
    c.tell("pilot", "leg", "Zhu", "No sitting up, please. My brother can carry me at the steps.")
    c.tell("pilot", "flood", "The gauge", "Noon. High water expected at twelve forty.")
    c.tell("pilot", "shelf", "Fen", "Ten minutes up. The skiff won't reach us there.")
    c.tell("aunt", "flood", "The white stake", "Two handspans to the red paint.")
    c.tell("niece", "song", "A faint vibration", "The winch is still under steam.")
    return c


def evacuate(c, *, climb):
    """After Zhu agrees to leave and the guides have chosen their own course."""
    if type(climb) is not bool:
        raise TypeError("choose the guides' action")
    groups = [Manifest("homeward", ("pilot",), ("cutter",))]
    if climb:
        groups.append(Manifest("climb", GUIDES))
    return c.expeditions.cross("reed", *groups, reason="Zhu lies across two mats.")


def handover(c):
    e = c.expeditions
    if e.results("reed", "cutter"):
        raise ValueError("Zhu has already been carried ashore")
    for body in ("pilot", "brother", "cutter"):
        c.harvest._present(body, "home")
    c.advance(c.reference_duration("pit", 10))
    e.outcome("reed", "cutter", "Yong takes his brother under the eaves.")
    c.tell("brother", "return", "Zhu", "Leave the dry blanket for Fen.")
