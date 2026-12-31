"""XVI.15. The last ferry has arrived. The keeper's ledger counts two travellers."""

from .chronicle import Chronicle
from .geography import Place, Route
from .identity import Body, Person


def landing(c):
    """Reconstruct the established landing on a detached copy after checking the crossing."""
    c.harvest._present("traveller", "near")
    trip = c.atlas.plan("near", "far", actor="traveller", modes=("ferry",))
    if not trip:
        raise ValueError("check the original crossing")
    c.atlas.travel("traveller", trip.legs[0])
    c.tell("traveller", "room", "Grandfather Pu",
           "Eight coppers. I have one dry bed left, and the roof over it is almost sound.")
    c.tell("traveller", "pilot", "A dock boy",
           "The pilot's going to marry the woman who makes those umbrella ribs.")


def twice_paid():
    c = Chronicle()
    c.add_world("inlet", reading=1065)
    c.atlas.add_place("near", Place("inlet", "The last crossing"))
    c.atlas.add_place("far", Place("inlet", "A roof over the rope stairs"))
    c.atlas.add_route("last", Route("near", "far", "ferry", duration=15))
    for who, name, place in (("traveller", "Little Brass", "near"), ("host", "Pu", "far")):
        c.people.add_person(who, Person(name), Body("Human", senses=("sight", "hearing")),
                            place=place)
    c.establish("cause", "The ferry count is wrong. A single counter fell into the tray twice.")
    c.markets.fund("traveller", 31, "A glaze seller pays for a morning's work.")
    c.tell("traveller", "fare", "The ferry board", "One passenger, one seat. Twelve coppers.")
    for _ in range(2):
        c.markets.pay("traveller", "ferry", 12, "One seat on the last crossing.")
    landing(c)
    return c
