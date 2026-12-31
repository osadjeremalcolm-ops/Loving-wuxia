"""XII.12. The apprentices disagree about what a cold pulse feels like."""

from .chronicle import Chronicle
from .creation import Design, Finish, Material, Preparation
from .geography import Place
from .harvest import Crop
from .identity import Body, Person


def frost_broth() -> Chronicle:
    c = Chronicle()
    c.add_world("terrace", 2)
    c.atlas.add_place("pot", Place("terrace", "The kitchen under the eaves"))
    for who, name, traits in (("chef", "Little Pan", ()), ("wen", "Wen", ("fire breath",)),
                              ("xia", "Xia", ("fire breath", "turning pulse"))):
        c.people.add_person(who, Person(name), Body("Human", traits=traits), place="pot")
    c.harvest.reap("pears", Crop("Pears of the north wall", "fruit", "pot", "chef", 1, 6,
                                 "Sister Tang", "Orchard porters", "Little Pan",
                                 "Return the basket", "Last season's winter in each pit"))
    c.harvest.allocate("pears", "dessert", 2, holder="chef", reason="Sweet but warm in transit.")
    c.creation.plan("broth", "chef", Design(
        "Winter in fire broth", "Fire students", ("separate two currents",),
        "A pulse of winter divides the returning breath.",
        "Four cold fruit. A copper pot. A chilled bowl if the ice boat comes."))
    c.establish("turn", "Xia has spent a year learning the stutter of a cold pulse by ear.")
    c.tell("chef", "basket", "Your knuckles",
           "Four pears sting. The other two would be sweet on a cake.")
    c.tell("chef", "lesson", "Wen", "The boat's late. Can we eat before the drill?")
    return c


def cook(c, *, chilled=False):
    f = c.creation
    f.apply("broth", "pears", 4, Material(
        "Retains winter through one heating", "Frost on the pit", "Early warming",
        "One fruit per portion", "The drained flesh sweetens the cook's tea"))
    c.advance(c.reference_duration("terrace", 15))
    pulse = "Even cooling" if chilled else "Uneven pulse at the turn"
    f.finish("broth", Finish("Clear winter broth", pulse, 4 if chilled else 2, "Uncommon"))
    return f.prepare("broth", Preparation(
        "Clear with no loose pits", "One fruit's winter", "Show two returning currents",
        "Cold bowl" if chilled else "Hot copper", "The surface stops misting",
        "Distraction at the turn", "Keep covered until evening",
        "Compare the new pulse with any that remains.", traits=("fire breath",)),
        "pears", 4, shelf_life=240, onset=2, duration=16, losses="No cold portion lost.")
