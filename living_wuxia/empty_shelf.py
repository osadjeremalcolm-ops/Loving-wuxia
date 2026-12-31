"""XIV.14. The small obligations that survive a vanished garrison."""

from .chronicle import Chronicle
from .forces import Command, Objective
from .geography import Claim, Place
from .identity import Body, Person
from .markets import Ware


def empty_shelf() -> Chronicle:
    c = Chronicle()
    c.add_world("bank")
    c.atlas.add_place("tower", Place("bank", "Library of the Blue Bell",
                                     landmarks=("An empty shelf at a child's height",)))
    for key, name in (("child", "Shu"), ("porter", "Old An"), ("librarian", "Teacher Red")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="tower")
    c.atlas.set_claim("court", Claim("tower", "The court in exile", "Keep the maps.", "archive"),
                      reason="The peace reserved a shelf for the old maps.")
    c.atlas.set_claim("door", Claim("tower", "The library", "Admit any reader.", "entry"),
                      reason="The district supplies the lamp oil.")
    c.forces.commission("watch", Command(
        "Descendants of the east guard", "Return the books seized by the watch.",
        "A receipt from the district.", "The receipt must name no living family.",
        "One retired porter still knows the old release sign.", "The soldiers' winter fund."),
        promised=0)
    c.forces.ask("return", Objective("tower", "Has the last map come home?", ("watch",),
                                    "Its old catalogue names it as a book of games."))
    c.markets.register("parcel", Ware("A book in a brass sleeve", "Closed", "tower",
                                      "librarian", "librarian"), "A soldier's grandson sent it.")
    c.establish("map", "The stamping game preserves the court's last road through a guardian's dream."
                " The sleeve bears no names.")
    c.tell("child", "match", "Teacher Red", "Go fetch An. He's judging a wrestling match in the yard.")
    c.tell("child", "request", "The note with the parcel",
           "Please tell me whether the losing team still gets to choose the next court.")
    c.tell("child", "shelf", "A shelf label", "Our Very Last Game. Three counters missing.")
    return c


def open_sleeve(c: Chronicle):
    if c.forces.history("return") or c.markets.ware("parcel").holder != "librarian":
        raise ValueError("bring the closed parcel and its recipient")
    for body in ("librarian", "porter", "child"):
        c.harvest._present(body, "tower")
    c.markets.mend("parcel", "librarian", "Sleeve open", "An taps the heel of his shoe twice.")
    c.forces.assess("return", "The book is here.", reason="The stamp fits the empty shelf.",
                    consequence="The court still needs a person able to play the road.")
    c.tell("child", "game", "Old An",
           "The losers choose the next court. You start here. Where would you like to wake up?")
