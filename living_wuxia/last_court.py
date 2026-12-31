"""XIV.14 into XV.11. The returned map can be read by playing the game."""

from .empty_shelf import empty_shelf, open_sleeve
from .leads import Opportunity
from .surveys import Site


def after_wrestling(c):
    """Continue a saved library visit without issuing another parcel."""
    if (c.markets.ware("parcel").condition != "Sleeve open" or
            not c.forces.history("return") or not c.known("child", "game")):
        raise ValueError("play through the opening of the sleeve first")
    c.leads.offer("play", Opportunity("tower", "An", "The last road has come home.",
                  "Find out where a lost city went.", "Three missing counters.", "game"))
    c.surveys.describe("tower", Site(
        "A signal station now lending books.", "Oil from the district.",
        "The morning readers", "Three little dents on the stamping board.",
        "A child can enter a sleeping landscape without a guide."),
        reason="An fits the board to the empty shelf.")
    c.tell("child", "board", "A girl with six teeth",
           "We can play with the beans in my pocket. Only one of them is cooked.")
    return c


def last_court():
    c = empty_shelf()
    open_sleeve(c)
    return after_wrestling(c)


def first_move(c, *, move):
    c.harvest._present("child", "tower")
    if c.leads.meetings("play"):
        raise ValueError("the opening move stands")
    c.leads.encounter("play", "child", approach=move,
                      outcome="A street appears on the inside of the bronze sleeve.")
    c.tell("child", "game", "The sleeve",
           "The tiny baker opens a blue door. A loaf hardly bigger than a tooth rolls out.")
