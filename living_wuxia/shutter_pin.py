"""XVII.3–7. A partial repair buys time. The next job is the player's choice."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .markets import Ware
from .rulings import Factor


def shutter_pin():
    c = Chronicle()
    c.add_world("port", reading=1095)
    c.atlas.add_place("shed", Place("port", "The rain shed"))
    for body, name in (("fitter", "Four"), ("aunt", "Aunt White")):
        c.people.add_person(body, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="shed")
    c.markets.register("latch", Ware("Painted latch", "Missing its pin", "shed", "aunt",
                                     "aunt"), "Aunt White fitted it before the great rains.")
    c.advance(4)
    c.tell("fitter", "pin", "Trial fitting", "A whole pin fits with a nail's breadth to spare.")
    c.rulings.frame("pin", "fitter", "Restore free movement", difficulty=13,
                    obstacle="The socket sits in a cramped recess",
                    scale="The socket is intact and the fitting stays dry under the eave.",
                    stake="The shutter may have to stay closed until morning.",
                    partial="Pin holds it closed but will not turn.",
                    danger="A poor angle can jam the latch.",
                    terms=(Factor("skill", 2, "Independent joinery"),
                           Factor("preparation", 1, "Trial fitting with this pin")))
    c.rulings.draw("pin", face=9)
    c.advance(1)
    effect = "The shutter holds. The pin will not turn."
    c.markets.mend("latch", "aunt", effect, "Four seats the pin while White holds the latch.")
    c.rulings.settle("pin", effect)
    c.tell("fitter", "pin", "Your hand on the shutter", effect)
    c.scenes.say("offer", "aunt", "work", "I've a lamp and two eggs. Stay and try the other side?",
                 source="Aunt White", to=("fitter",))
    c.scenes.pause("fitter", effect + " Rainwater runs off the eaves in ropes.",
                   location="The rain shed", last="work")
    return c
