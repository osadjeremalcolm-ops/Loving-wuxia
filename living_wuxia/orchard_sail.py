"""Scale III. One skiff, two shores and the brief song of an orchard."""

from .chronicle import Chronicle
from .examples import reed_sky
from .expeditions import Manifest, Traveller, Trek
from .harvest import Crop
from .identity import Body, Person


def orchard_sail() -> Chronicle:
    """Open at dawn. The pilot has the baskets and is still free to stay ashore."""
    c = reed_sky(cosmology=True)
    c.advance(6 * 60)
    for key, name, place in (("pilot", "Pilot", "loom-pier"),
                             ("ru", "Aunt Ru", "loom-pier"),
                             ("an", "An", "mirror-pier")):
        body = Body("Human", senses=("sight", "hearing"),
                    travel_tags=("pilot",) if key == "pilot" else ())
        c.people.add_person(key, Person(name), body, place=place)
    c.expeditions.organise("pears", Trek("Carry the singing pears", "Rain Mirror pier",
                                         "Look for An with the wooden bowls"))
    c.expeditions.join("pears", "pilot", Traveller("Find An", "One winding of the sail"))
    c.expeditions.dedicate("lark", "loom-pier", ("orchard-out",), pilot="pilot")
    c.atlas.set_budget("pilot", "sail", 30 * 60, reason="Wind wound into the Lark's sail")
    c.atlas.report("pilot", "orchard-out", "The pilots' morning chart")
    c.harvest.reap("fruit", Crop("Singing pears", "basket", "loom-pier", "pilot", 1, 3,
                                 "Aunt Ru", "Ru and her nephews", "Aunt Ru", "An's order",
                                 "On loan to the pilot", shelf_life=30 * 60, weight=1))
    c.establish("bowls", "An wants to teach his young apprentices to tune their bowls by ear.")
    km = c.atlas.route("orchard-out").distance
    c.tell("pilot", "course", "The pilot's log",
           f"{km} km of open water to Rain Mirror. The Lark has thirty hours of wind.")
    c.scenes.say("ru-offer", "ru", "pears",
                 "An needs them singing. At noon tomorrow they go quiet. Will you wait "
                 "for the noon fleet or take that little boat across alone?",
                 source="Aunt Ru", to=("pilot",))
    c.scenes.pause("pilot", "Each time the hull knocks against the pier, three baskets "
                   f"of pears hum in harmony. At her usual pace the Lark can make the {km} km "
                   "to Rain Mirror in a day. Her sail holds thirty hours of wind.",
                   location=c.atlas.place("loom-pier").name, company=(("ru", "Aunt Ru"),),
                   last="pears")
    return c


def passage(c, *, speed=40):
    """Preview a single uninterrupted leg at the speed the keeper has established."""
    return c.expeditions.preview("pears", Manifest(
        "orchard-out", ("pilot",), packs=("fruit",), speed=speed))


def _ready(c, duration):
    c.scenes.resume("pilot")
    if c.atlas.position("pilot") != "loom-pier":
        raise ValueError("return to the departure pier first")
    if c.intervals.intersections(duration)[0] < duration:
        raise ValueError("resolve the intervening event before continuing")


def wait_for_company(c):
    """Stay on Long Loom for the fleet. The pilot still chooses whether to join it."""
    if c.reading("sky") != 6 * 60:
        raise ValueError("start the wait from the dawn opening")
    duration = c.reference_duration("sky", 6 * 60)
    _ready(c, duration)
    c.scenes._listener("pilot", "sight")
    c.advance(duration)
    c.tell("pilot", "fleet", "From the pier", "The first junk unfurls its yellow sail.")
    return c.scenes.pause("pilot", "The fleet is ready. A deckhand on the last fishing "
                          "boat holds out a towline.",
                          location=c.atlas.place("loom-pier").name, last="fleet")


def sail(c, *, speed=40, expected=None):
    """Commit a chosen crossing. Optionally require the exact preview shown earlier."""
    trip = passage(c, speed=speed)
    if trip is None or trip.leg.destination != "mirror-pier" or (
            expected is not None and trip != expected):
        raise ValueError("reconsider the crossing under the current conditions")
    _ready(c, trip.arrival - c.now)
    c.scenes._listener("pilot", "hearing")
    c.expeditions.cross("pears", trip.manifest, reason="One winding across the Orchard Sea")
    note = ("Only wicker creaks as the hull touches the pier."
            if c.harvest.spoiled("fruit") else "The pears sing back to the landing bell.")
    c.tell("pilot", "pears", "Aboard the Lark", note)
    company = (("an", "An"),) if c.atlas.position("an") == "mirror-pier" else ()
    day = trip.leg.arrival // 1440 - trip.leg.departure // 1440
    landing = ("On the second day the Lark noses up to the pier at Rain Mirror."
               if day == 1 else "The Lark has reached Rain Mirror.")
    return c.scenes.pause("pilot", landing + " Wooden bowls stand upside down on the boards.",
                          location=c.atlas.place("mirror-pier").name, company=company, last="pears")
