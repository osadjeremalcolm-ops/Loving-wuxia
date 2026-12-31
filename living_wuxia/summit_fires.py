"""XIV.9. Six copies from the ferry fair and a correction on the far stair."""

from .chronicle import Chronicle
from .geography import Place, Route
from .identity import Body, Person


COPIES = tuple(f"sheet-{i}" for i in range(6))


def summit_fires() -> Chronicle:
    c = Chronicle()
    c.add_world("ridge")
    c.atlas.add_place("fair", Place("ridge", "The fair of returning lamps"))
    c.atlas.add_place("hall", Place("ridge", "The governor's hall"))
    c.atlas.add_route("stairs", Route("fair", "hall", duration=45))
    for who, name in (("runner", "Liu"), ("servant", "Little Cap"), ("merchant", "Third Xu"),
                      ("governor", "Ying"), ("guest", "Sun"), ("printer", "Elder Fan")):
        c.people.add_person(who, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="hall" if who in ("governor", "guest") else "fair")
    c.establish("fires", "The abbot has revived the rite for pilgrims returning from the sea.")
    l = c.letters
    l.write("alarm", "merchant", "summit", "The summit fires are lit. I remember the invasion.",
            source="Third Xu")
    l.deliver("alarm", ("printer", "servant"))
    for key, district in zip(COPIES, ("Red", "Blue", "East", "West", "Upper", "Far")):
        l.write(key, "printer", "summit", "The fires are lit. An army is coming.",
                source=f"The {district} Market sheet", previous="alarm", carrier="runner")
    c.atlas.travel("runner", l.preview(COPIES[0], "hall").legs[0])
    for key in COPIES:
        l.deliver(key, ("governor",))
    c.diplomacy.brief("governor", "summit", COPIES, credibility="Six matching district sheets.",
                      action="Call the watch to the drum and close the night market.")
    c.atlas.set_route_conditions("stairs", delay=15, reason="The watch is on the stair.")
    l.write("list", "servant", "summit", "I wrote the guest list. The fires welcome pilgrims.",
            source="Little Cap", previous="alarm", correction=True)
    c.tell("guest", "watch", "A girl carrying onions", "Six drums. Why is everyone packing?")
    c.tell("guest", "night", "The gate watch", "Market's off. If you see a red cap, send him up.")
    return c


def bring_list(c):
    trip = c.letters.preview("list", "hall")
    if not trip or not trip.legs or trip.legs[0].destination != "hall":
        raise ValueError("the direct path up the stair is blocked")
    c.atlas.travel(c.letters.carrier("list"), trip.legs[0])
    c.letters.deliver("list", ("governor",))
    return c.diplomacy.brief("governor", "summit", (*COPIES, "list"),
                             credibility="Ask the abbot to show the colour of the old signal.",
                             action="Keep the watch but let the sellers back in.")
