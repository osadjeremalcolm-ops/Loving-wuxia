"""XIV.13. A current reading, a changed gauge and a proposal for late summer."""

from .chronicle import Chronicle
from .forces import Command, Objective, Standing
from .geography import Claim, Place
from .identity import Body, Person
from .veins import Vein


DAY = 1440


def hanging_lake() -> Chronicle:
    c = Chronicle()
    c.add_world("peaks")
    a, f = c.atlas, c.forces
    a.add_place("terrace", Place("peaks", "Hanging Lake",
                                 landmarks=("A great chain reflected in the tiled roofs",)))
    a.add_place("chamber", Place("peaks", "The first link", parent="terrace"))
    a.add_place("stair", Place("peaks", "The old stair beneath the lake"))
    a.set_claim("keys", Claim("chamber", "The monastery", "Admit appointed readers.", "entry"),
                reason="The oldest promise of the two valleys.")
    a.add_vein("chain", "chamber", Vein(60 * DAY, 60 * DAY, 2, 3))
    a.set_draw("chain", {"upper": 1, "lower": 1}, reason="The old sluice settings.")
    c.establish("gauge", "A reader cut the replacement stroke one thumb above the old mark."
                " The chain is sound. The new draw would exhaust its reserve in sixty days.")
    for key, name in (("carrier", "Zi"), ("apprentice", "Qiao"), ("visitor", "Lady Vine")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="terrace")
    for key, leader, aim, terms, private in (
        ("upper", "The reed captain", "Win a second draw for the town.",
         "A reading before autumn.", "Keep the public baths in business."),
        ("lower", "King of Tiles", "Keep the chain from falling.",
         "Daily measurements with both seals.", "Prove that the old reader lied."),
    ):
        f.commission(key, Command(leader, aim, terms, "Water on the roof tiles.",
                                  "Escort trained to hold a gate.", "Grain from the third valley.",
                                  private), promised=12)
        f.muster(key, [f"{key}{i}" for i in range(12)], "terrace", reason="The inspection begins.")
    for key, place, question, constraint in (
        ("access", "terrace", "Who holds the terrace?", "Both escorts have arrived."),
        ("proof", "chamber", "Will both courts accept the reading?", "The senior reader is dead."),
        ("draw", "chamber", "Can the new draw last ninety days?", "The new mark reads higher."),
    ):
        f.ask(key, Objective(place, question, ("upper", "lower"), constraint))
    c.tell("carrier", "soup", "The cook", "I packed a third bowl. Someone must have come to read.")
    c.tell("carrier", "mark", "Qiao", "I saw that hand on my first lesson. Where is the old copy?")
    c.tell("carrier", "brace", "Lady Vine",
           "Three hours on one link. After that I'm carrying my aunt home, with or without a seal.")
    return c


def take_terrace(c: Chronicle):
    """One possible occupation after an uncontested retreat."""
    marks = sorted(c.forces.present("lower", "terrace", ready=True))
    if len(marks) != 12 or not c.forces.present("upper", "terrace", ready=True):
        raise ValueError("this withdrawal assumes two intact watches on the terrace")
    c.forces.account("lower", marks, Standing("present", "stair"),
                     evidence="Twelve shields on the stair below.")
    c.atlas.set_claim("watch", Claim("terrace", "The reed captain", "Guard the gate.", "watch"),
                      reason="The other escort agrees to watch from below.")
    c.forces.assess("access", "Upper watch.", reason="The lower king leaves the stair clear.",
                    consequence="The monastery still decides whom it will recognise.")
    c.forces.assess("proof", "Disputed.", reason="Qiao can identify the hand alone.",
                    consequence="The grain merchants offer a hall for a second reading.")


def extra_draw(c: Chronicle):
    c.atlas.set_draw("chain", {"upper": 2, "lower": 1}, reason="The town opens a second sluice.")
    return c.atlas.preview_flow("chain", 90 * DAY)
