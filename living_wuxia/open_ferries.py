"""XIV.8. The owner of a ferry counts people while a clerk counts states."""

from .chronicle import Chronicle
from .diplomacy import Compact, Mandate
from .geography import Place, Route
from .identity import Body, Person
from .institutions import Institution


def open_ferries() -> Chronicle:
    c = Chronicle()
    c.add_world("river")
    c.atlas.add_place("slip", Place("river", "Willowwake ferry"))
    c.atlas.add_place("steps", Place("river", "The painted steps"))
    c.atlas.add_route("rope", Route("slip", "steps", duration=16))
    for key, name in (("pilot", "Bian"), ("monk", "Bei"), ("envoy", "Min"),
                      ("reader", "Sister Wu")):
        c.people.add_person(key, Person(name), Body("Human", senses=("hearing", "sight")),
                            place="slip")
    for key, person, title, aim in (
        ("banks", "pilot", "The Twelve Pilots", "Keep the crossing solvent."),
        ("high", "envoy", "The Hill of Sleeves", "Reopen the high road."),
    ):
        c.institutions.found(key, Institution(
            title, "Council", "slip", aim, "Winter fares", "The villages along the rope",
            "A knot in the ferry rope records each promise."),
            founder=person, powers=("passage",), reason="The two banks meet for the first tide.")
    d = c.diplomacy
    d.draft("pilgrims", Compact(
        "While the ferry is safe, ordinary pilgrims cross on the usual terms.",
        ("slip",), ("pilgrim",), "Compare the two fare boards.",
        "Repay the excess at the toll hearing.", requires=("safe",), exceptions=("armed escort",)),
        (Mandate("banks", "passage", "Equal fares", "Keep the rope crew", "Free water"),
         Mandate("high", "passage", "Open road", "Keep the shrine fair", "Accept the new landing")))
    d.sign("pilgrims", "banks", by="pilot", basis="The winter meeting.")
    d.sign("pilgrims", "high", by="envoy", basis="A letter from the hill.")
    c.markets.fund("monk", 4, "A single fare.")
    c.establish("contents", "The first chest holds robes. The second carries a court in exile."
                " A city of lamp spirits lives in the seal, under the last regent.")
    c.tell("pilot", "cargo", "The porter",
           "Twelve pilgrims and two sealed chests. When I put down the second one, somebody sneezed.")
    c.tell("pilot", "passage", "Min", "We go together. Our robes are in there.")
    c.tell("pilot", "fare", "Bei", "Sister, how much for just me?")
    return c


def one_fare(c):
    """One traveller accepts separate passage after the pilot finds the water safe."""
    d = c.diplomacy
    if not d.covers("pilgrims", "slip", "pilgrim", conditions=("safe",)):
        raise ValueError("no current entitlement")
    if {c.atlas.position(who) for who in ("monk", "pilot")} != {"slip"}:
        raise ValueError("meet on the slip")
    trip = c.atlas.plan("slip", "steps", actor="monk", allowed_routes=("rope",))
    if not trip:
        raise ValueError("the ferry cannot cross")
    c.people._active("pilot")
    c.people._check_travel("monk")
    c.markets.pay("monk", "pilot", 4, "An ordinary fare for the rope ferry.")
    c.atlas.travel("monk", trip.legs[0])
    return d.inspect("pilgrims", "banks", witness="pilot",
                     evidence="Four copper and one torn ticket.", finding="The usual fare.",
                     response="Keep the second half of the ticket for the autumn count.")
