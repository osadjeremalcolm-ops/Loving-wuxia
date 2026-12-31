"""XV.12. The seal was bundled with the laundry. Its location can change again."""

from .chronicle import Chronicle
from .discoveries import Discovery
from .geography import Place, Route
from .identity import Body, Person
from .markets import Ware
from .surveys import Site
from .traces import SignOfPassage


def returning_steam():
    c = Chronicle()
    c.add_world("springs")
    c.atlas.add_place("house", Place("springs", "The House of Returning Steam"))
    for key, name in (("alcove", "West alcove"), ("yard", "Washing yard")):
        c.atlas.add_place(key, Place("springs", name, parent="house"))
    c.atlas.add_route("wet", Route("alcove", "yard", duration=6))
    c.atlas.add_route("dry", Route("yard", "alcove", duration=4))
    c.surveys.describe("house", Site(
        "Steam the creases from folded court robes.", "Water from an old well.",
        "The laundry families", "Small shoes drying under a cart.",
        "Footprints vanish in a breath on the hot stones."), reason="Inspection day.")
    for key, name, place in (("visitor", "Lin", "alcove"), ("clerk", "Uncle Wan", "alcove"),
                              ("worker", "Aunt Fu", "yard")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "touch", "hearing")),
                            place=place)
    c.markets.register("ivory", Ware("Ivory seal", "Inside a knotted towel", "yard",
                                    "worker", "worker"), "Fu lent Wan her stamp this morning.")
    c.markets.register("needle", Ware("Jade needle", "Wrapped in copper", "alcove",
                                      "clerk", "clerk"), "A gauge for pressing sleeve seams.")
    c.traces.leave("linen", "alcove", SignOfPassage(
        "Shelf", "Every towel has the afternoon knot.", "sight",
        "The old bundle left for the yard.", requires=("lift the edge",)))
    c.tell("visitor", "stamp", "Wan", "I set it on the blue towel. Perhaps the shelf ate it.")
    c.tell("visitor", "shelf", "Above the warming stone",
           "Six blue towels. A thread of steam crawls along the back of the shelf.")
    return c


def search_shelf(c, *, thorough):
    c.harvest._present("visitor", "alcove")
    return c.surveys.examine(
        "visitor", "Ivory seal", kind="ware", target="ivory", extent="West alcove",
        method="Unfold everything" if thorough else "Look along the edge",
        senses=("sight",), examined=("linen",), context=("lift the edge",) if thorough else (),
        spent=8 if thorough else 1, decisive=thorough,
        basis="Empty shelves, bare walls and floor." if thorough else "Folded towels obstruct sight.")


def ask(c):
    for body in ("visitor", "clerk"):
        c.harvest._present(body, "alcove")
    c.tell("visitor", "linen", "Wan", "Fu takes the old ones to the yard. Shall I call her?")


def bring_back(c):
    c.markets._held("ivory", "worker")
    trip = c.atlas.plan("yard", "alcove", actor="worker", allowed_routes=("dry",))
    if (not trip or not trip.legs or c.markets.listing("ivory") is not None
            or c.markets.ware("ivory").owner != c.people.owner("worker")):
        raise ValueError("Fu needs the dry path and her seal")
    c.atlas.travel("worker", trip.legs[0])
    c.markets.carry("ivory", "worker", "The stamp catches on a nail as Fu shakes the towel out.")


def copper_echo(c):
    """An established response to a specific wrapping. The signal gives no direction."""
    c.harvest._present("visitor", "alcove")
    c.markets._held("needle", "clerk")
    c.harvest._present("clerk", "alcove")
    if ("hearing" not in c.people.body("visitor").senses
            or not c.people.mind("visitor").can_sense("visitor")):
        raise ValueError("Lin must be able to hear the response")
    c.discoveries.record("hum", Discovery(
        "Copper hum", "alcove", "visitor", "The needle replies to one brass fork.",
        "Strike once, then listen for the second note."))
    c.discoveries.trial("hum", "alcove", body="visitor", success=True,
                        outcome="A single echo.", evidence="Wan tries the fork at every door.")
    return c.surveys.calibrate("hum", kind="ware", target="needle", area="house",
                               sense="hearing", evidence="The same needle answers in each room.")
