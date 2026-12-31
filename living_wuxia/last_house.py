"""XIV.2–4, 8. Blue wheels mark the household that closes the road."""

from .chronicle import Chronicle
from .courts import Polity
from .geography import Place, Route
from .identity import Body, Person
from .institutions import Institution


def last_house() -> Chronicle:
    c = Chronicle()
    c.add_world("plain")
    c.atlas.add_place("well", Place("plain", "The well at Three Hats"))
    c.atlas.add_place("ford", Place("plain", "The polished ford"))
    c.atlas.add_route("hoof", Route("ford", "well", duration=20))
    for who, name in (("rider", "Old Feather"), ("envoy", "Liu"), ("last", "Dawn"),
                      ("herder", "Twelve"), ("elder", "Briar")):
        c.people.add_person(who, Person(name), Body("Human", senses=("sight",)),
                            place="ford" if who == "last" else "well")
    i, p = c.institutions, c.courts
    i.found("camp", Institution(
        "The Bannerless Plain", "Occasional council", "well", "Share wells in dry years.",
        "One hide per watering household", "The moving camps",
        "A journey captain lays down command at the last wheel."), founder="elder",
        powers=("appoint", "dismiss", "procedure", "table", "north"),
        reason="The two winter pastures meet.")
    i.grant("camp", "rider", "captain", by="elder", powers=("road",),
            reason="The riders acclaim Old Feather for the spring crossing.")
    i.grant("camp", "herder", "southern voice", by="elder", powers=("south",),
            reason="A dozen households choose Twelve.")
    p.charter("camp", Polity(
        "Wells are older than the camps.", "Questions follow the herd.",
        "Visitors keep mistaking the captain for a prince.", "Acclaim a rider for each crossing."))
    p.procedure("camp", "water", ("north", "south"), by="elder", reason="Both pastures share.")
    p.move("cups", "camp", "water", "Allow embassy ponies three cups of winter water.",
           by="elder", fallback="Visitors must bargain with each host.")
    c.social.propose("tent", "rider", ("rider", "envoy"), "Stay in my tent for one moon.")
    c.social.answer("tent", "rider", "accept")
    c.establish("music", "Old Feather promised her daughter the first dance at the well.")
    c.tell("envoy", "tent", "Old Feather", "You can stay with me. I have a spare blanket.")
    c.tell("envoy", "water", "Twelve", "You want my water? Tell me how many horses drink it.")
    c.tell("envoy", "road", "A child on the well curb", "I can see the blue wheel!")
    return c


def arrive(c):
    """Here the final household consists of Dawn and the cart she pulls."""
    c.institutions.require("camp", "elder", "dismiss")
    c.institutions.require("camp", "rider", "road")
    trip = c.atlas.plan("ford", "well", actor="last", allowed_routes=("hoof",))
    if not trip or c.atlas.position("last") != "ford":
        raise ValueError("the blue wheel cannot make this crossing")
    c.atlas.travel("last", trip.legs[0])
    return c.institutions.leave("camp", "rider", "captain", by="elder",
                                reason="Dawn moors the blue cart. The road command ends.")
