"""XV.6 and 11. A text can pass through a household without bringing its debt."""

from .chronicle import Chronicle
from .geography import Place, Route
from .identity import Body, Community, Person
from .legacies import Legacy
from .markets import Ware


def last_print() -> Chronicle:
    c = Chronicle()
    c.add_world("canal")
    c.atlas.add_place("shop", Place("canal", "The room behind the vinegar shop"))
    c.atlas.add_place("quay", Place("canal", "Steps to the book boat"))
    c.atlas.add_route("lane", Route("shop", "quay", duration=7))
    c.people.add_community("press", Community("The Lin press", places=("shop",)),
                           reason="Four printers still share one block.")
    for key, name in (("lin", "Lin Qiu"), ("buyer", "White Plum"), ("finder", "Rei")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "touch")),
                            place="shop")
    c.households.owe("share", "press", "finder", 15, unit="copper",
                     terms="Half the agreed thirty on the sale of the last print.",
                     evidence="A docket in the vinegar ledger.")
    c.markets.fund("buyer", 30, "The book boat's winter purse.")
    c.markets.register("leaf", Ware("Two inks", "Rubbed at the fold", "shop", "lin", "lin"),
                       "Lin kept the first proof for the buyer.")
    c.legacies.preserve("ink", Legacy(
        "How water remembers", "The four printers", "Cast type on an unsteady boat",
        "Save the setting of a type case", "The book boat's next apprentice",
        "A word in the margin", "The second ink lasts until the first wash.",
        ("margin", "method")), place="shop", ware="leaf")
    c.legacies.access("ink", "buyer", "margin", by="lin", granted=True,
                      reason="Lin offers a reading before the sale.")
    c.establish("block", "The old block now wedges a window open for the next tenant.")
    c.tell("buyer", "proof", "Lin", "Thirty. You can read the margin before you decide.")
    c.tell("buyer", "stain", "A sleeve turned inside out",
           "Every stroke of the second hand has the colour of blue vinegar.")
    return c


def sell(c):
    """The representative puts the proceeds into the press account."""
    amount = c.markets.sell("leaf", "lin", "buyer", 30, "The last print, as examined.")
    c.markets.pay("lin", "press", amount, "Lin deposits the takings with the household.")
    return amount
