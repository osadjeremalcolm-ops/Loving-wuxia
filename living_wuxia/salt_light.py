"""Scale II. A waterline signal and an evening's wages on the salt steps."""

from .chronicle import Chronicle
from .examples import ordinary_air, reed_sky
from .geography import Place, Route
from .identity import Body, Person
from .intervals import Turning
from .surface import Bearing, REED_GLOBE


def salt_light() -> Chronicle:
    """Two minutes to the flash. The watcher has made no promise to Lan."""
    c = reed_sky(cosmology=True)
    c.advance(18 * 60 + 55)
    west = 60
    east = west + REED_GLOBE.longitude_span(240)
    for key, name, height, longitude in (
            ("salt-steps", "Salt steps", 0, west),
            ("drying-rail", "Net loft · Drying rail", 8, west),
            ("mirror-pan", "Mirror salt pan", 0, east)):
        c.atlas.add_place(key, Place("sky", name, elevation=height))
        c.surface.pin(key, Bearing(0, longitude), reason="The salt workers' coastal survey")
        ordinary_air(c, key)
    c.atlas.add_route("loft-stair", Route("salt-steps", "drying-rail", duration=2))
    c.atlas.add_route("loft-return", Route("drying-rail", "salt-steps", duration=1))
    for key, name in (("watcher", "Watcher"), ("lan", "Lan")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="salt-steps")
    c.intervals.schedule("drums", Turning("sky", 19 * 60, "The hired hour ends",
                                         "Will the musicians stay for supper?"))
    c.establish("shutter", "A torn shutter over the luminous brine lets the pan shine "
                "twice at 18:57. The judges are still deliberating.")
    c.tell("watcher", "bay", "From the salt steps", "Only black water between the fishing poles.")
    c.scenes.say("request", "lan", "contest",
                 "My sister said two flashes if she made the spear final. Can you see? "
                 "I’ve only paid the drummers till seven.",
                 source="Lan", to=("watcher",))
    c.scenes.pause("watcher", "Lan has tied a red paper carp to every drum. One has come "
                   "loose and caught on the stair to the net loft. The bay is dark.",
                   location="Salt steps", company=(("lan", "Lan"),), last="contest")
    return c


def climb(c, *, clarity_km=300, noticed=True):
    """Take the stair if chosen. The keeper judges detection within physical limits."""
    return _watch(c, "drying-rail", clarity_km, noticed)


def stay(c, *, clarity_km=300, noticed=True):
    """Spend the same two minutes watching from the steps with Lan."""
    return _watch(c, "salt-steps", clarity_km, noticed)


def _watch(c, site, clarity_km, noticed):
    c.scenes.resume("watcher")
    if type(noticed) is not bool:
        raise TypeError("give the keeper's ruling on noticing the light")
    if c.reading("sky") != 18 * 60 + 55 or c.atlas.position("watcher") != "salt-steps":
        raise ValueError("recover the view from the steps at 18:55")
    c.scenes._listener("watcher", "sight")
    duration = c.reference_duration("sky", 2)
    if c.intervals.intersections(duration)[0] < duration:
        raise ValueError("resolve the intervening event first")
    sight = c.surface.sight(site, "mirror-pan", eye_m=2, target_m=0, clarity_km=clarity_km)
    if site == "drying-rail":
        trip = c.atlas.plan("salt-steps", site, actor="watcher", allowed_routes=("loft-stair",))
        if not trip or trip.arrival != 18 * 60 + 57:
            raise ValueError("resolve the changed arrival and signal together")
        c.atlas.travel("watcher", trip.legs[0])
        sound = "Below, a drumstick taps the rim in a little roll."
    else:
        c.advance(duration)
        sound = "A drummer gives the carp a push with the tip of his stick."
    report = ("A white point on the water. It vanishes, flares once more and goes out."
              if sight.possible and noticed else "You pick out no light across the water.")
    location = c.atlas.place(site).name
    c.tell("watcher", "bay", location, report)
    company = (("lan", "Lan"),) if c.atlas.position("lan") == site else ()
    return c.scenes.pause("watcher", sound, location=location, company=company, last="bay")
