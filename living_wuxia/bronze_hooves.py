"""XV.3 and XV.5. Rain tells three different stories at a disused gate."""

from dataclasses import replace

from .chronicle import Chronicle
from .geography import Place, Route
from .identity import Body, Person
from .leads import Opportunity
from .surveys import Site
from .traces import SignOfPassage


def bronze_hooves():
    c = Chronicle()
    c.add_world("wall")
    c.atlas.add_place("gate", Place("wall", "The north gate"))
    c.atlas.add_place("tank", Place("wall", "A horse bath below the paving", parent="gate"))
    c.atlas.add_route("hatch", Route("gate", "tank", duration=3))
    c.atlas.set_route_conditions("hatch", closed=True, reason="A ring hidden by paving.")
    for key, name in (("boy", "Nine"), ("clerk", "Wei"), ("scholar", "Gu"), ("guest", "Bao")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="gate")
    c.surveys.describe("gate", Site(
        "Drain the cavalry yard into a reservoir.", "The old catchment above the city.",
        "The stable boys keep their shoes here.", "A bronze lip worn smooth at ankle height.",
        "The cistern roof has sunk beneath the left horse."), reason="An autumn storm.")
    for key, source, detail, sense, needs in (
        ("gulp", "Between the hooves", "A hollow swallow follows every splash.", "hearing", ()),
        ("swirl", "Wet paving", "A leaf circles the right hoof and disappears.", "sight", ()),
        ("ring", "Under the moss", "A folding brass ring lifts the paving.", "sight", ("bare slab",)),
    ):
        c.traces.leave(key, "gate", SignOfPassage(source, detail, sense,
                       "The cistern draws through the hoof.", requires=needs),
                       life=None if key == "ring" else 60)
    c.leads.offer("drinking", Opportunity("gate", "Nine", "Rain reaches the old drain.",
                  "Find what is drinking.", "Moss and an unsafe roof.", "horses"), closes=60)
    c.tell("guest", "horses", "Nine", "Hear it? The bronze horses drink after rain.")
    c.tell("guest", "horses", "Wei", "The paving dried before my sleeves.")
    c.tell("guest", "horses", "Gu", "The emperor's cavalry has come back to us.")
    return c


def look(c, *, bare=False):
    return c.traces.search("guest", "gate", method="Follow the water",
                           senses=("sight", "hearing"), examined=("gulp", "swirl", "ring"),
                           context=("bare slab",) if bare else (), spent=5 if bare else 1)


def raise_slab(c, by, *, method):
    """A keeper-confirmed opening can follow a discovery or an effective shortcut."""
    c.harvest._present(by, "gate")
    if not c.atlas.conditions("hatch").closed:
        raise ValueError("the hatch is already open")
    c.atlas.set_route_conditions("hatch", reason=method)
    if c.traces.intact("ring"):
        c.traces.erase("ring", reason="The folded ring came away with the paving.")
    previous = c.surveys.history("gate")[-1].state
    return c.surveys.describe("gate", replace(previous, traces="An open hatch in the paving."),
                              reason=method)
