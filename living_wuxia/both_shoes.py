"""XVI.3. The south-bank pattern cutter's family lives above the shutters."""

from .chronicle import Chronicle
from .geography import Place, Route
from .identity import Body, Person


def both_shoes():
    c = Chronicle()
    c.add_world("banks", reading=393)
    c.atlas.add_place("loft", Place("banks", "Room over the cutting bench"))
    c.atlas.add_place("street", Place("banks", "Ink lane"))
    c.atlas.add_route("stairs", Route("loft", "street", duration=1))
    c.lives.begin("child", "Pattern cutters' households", concept="An untrained runner")
    c.lives.choose("child", "name", "He Xiaotao", reason="Family name and given name")
    c.lives.choose("child", "training", "Untrained", reason="The player requested this limit.")
    c.lives.enter("child", Person(
        "He Xiaotao", homes=("loft",), households=("He",), familiar_skills=("Drying paper",),
        upbringing=("Three summers carrying shoe patterns across the water.",),
        languages=("Ferry talk",), development="Small enough to slip through the shutters."),
        Body("Human", senses=("sight", "hearing")), place="loft", reason="School holiday")
    for who, name, where in (("grandmother", "Old Peach", "loft"),
                             ("mother", "He Lan", "street"), ("caller", "Young Wu", "street")):
        c.people.add_person(who, Person(name), Body("Human", senses=("hearing",)), place=where)
    c.establish("shoes", "Young Wu stitched a pressing flower into the second sole.")
    c.tell("child", "banks", "Grandmother's favourite complaint",
           "A week to cross in my day. Two coppers now, and the ferrymen sing insults for free.")
    c.tell("child", "patterns", "Three summers on the river",
           "Mother cuts the shapes. You carry them. She can size a foot from a wet print.")
    c.tell("child", "caller", "Under the shutters", "He. Xiao. Tao. Are you up?")
    c.tell("child", "caller", "Grandmother", "Oh, good. He's brought both shoes this time.")
    return c
