"""XII.14. A new rule begins in the space above a fish."""

from .chronicle import Chronicle
from .creation import Design, Finish
from .geography import Place
from .identity import Body, Person


def clay_fish() -> Chronicle:
    c = Chronicle()
    c.add_world("bank")
    c.atlas.add_place("yard", Place("bank", "The drawing yard"))
    for who, name in (("retired", "Old Qiao"), ("reader", "Tuan"), ("cutter", "Aunt Tao")):
        c.people.add_person(who, Person(name), Body("Human"), place="yard")
    f = c.creation
    f.plan("game", "retired", Design(
        "A wooden heron tries to pass a row of clay fish", "New players",
        ("find a gap", "play without a teacher"), "Turn a defensive line into a game.",
        "Clay, a carved bird and a single leaf of rules",
        rights="The pupils can copy the rules. Tao keeps the printing blocks."))
    f.finish("game", Finish("One leaf, large type", "The novice reads it unaided.", 3, "Common"))
    c.letters.write("leaf", "retired", "game", "Pass the last fish to win.",
                    source="The instructor's leaf")
    c.letters.deliver("leaf", ("reader",))
    f.test("game", "First independent pair", met=("play without a teacher",),
           failed=("find a gap",), evidence="Tuan lifts the heron over all five fish.",
           witnesses=("reader", "cutter"))
    c.establish("stall", "The cavalry tutor wants a jumping game for mounted scouts.")
    c.tell("reader", "game", "Tao", "You won in one move. Show me where it says you can't.")
    c.tell("reader", "choice", "Old Qiao", "Shall we cut a new block or teach them to jump?")
    return c


def draw(c):
    """Keep both readings in circulation. The diagram changes the rules in one edition."""
    return c.letters.write("two feet", "reader", "game",
                           "Two footprints slide through the gap. Both stay on the ground.",
                           source="Tuan's drawing", previous="leaf", correction=True)
