"""XVI.14 and 19. A hand at the theatre door, and a choice still open."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .markets import Ware


def ash_case():
    c = Chronicle()
    c.add_world("stage", reading=1273)
    c.atlas.add_place("porch", Place("stage", "Ash over the theatre door"))
    for who, name in (("visitor", "Tuo"), ("actor", "Small Wren")):
        c.people.add_person(who, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="porch")
    c.markets.register("case", Ware("Case with a black crane", "Sealed", "porch", "actor", "actor"),
                       "Small Wren bought the case in the ash market.")
    c.establish("crest", "The seal was forged from a stage stamp at the western theatre.")
    c.tell("visitor", "case", "Small Wren",
           "Do you recognise this crest? Look at the little bird's foot.")
    return c


def answer(c, words):
    """The visitor can answer without taking or opening the case."""
    c.markets._held("case", "actor")
    c.harvest._present("visitor", "porch")
    c.harvest._present("actor", "porch")
    c.people.perceive("actor", "hearing", "answer", "Tuo", words)
