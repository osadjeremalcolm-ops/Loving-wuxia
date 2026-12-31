"""XIII.6. Blue Lip has a good reason to let the salt flowers open early."""

from dataclasses import replace

from .beasts import Beast, Behaviour, ChangePath, Species
from .chronicle import Chronicle
from .geography import Environment, Place, Route
from .harvest import Crop
from .identity import Body, Person
from .reserves import Reserve


def pale_hoof() -> Chronicle:
    c = Chronicle()
    c.add_world("flats")
    a = c.atlas
    a.add_place("lake", Place("flats", "Horsehair Lake"))
    a.add_place("bank", Place("flats", "Salt Flower Bank"))
    a.add_route("prints", Route("lake", "bank", duration=4, capacity=2))
    a.set_environment("gap", Environment("lake", "gap", "A print is missing.",
                      "The cow limps.", routes=("prints",), closed=True),
                      reason="A gap in the old cow's prints.")
    a.add_route("edge", Route("lake", "bank", duration=95, capacity=8))
    c.people.add_person("merchant", Person("Qin"), Body("Human", senses=("sight",)), place="lake")
    c.people.add_person("blue", Person("Blue Lip"), Body(
        "Pale salt horn", senses=("pressure", "sight"), traits=("weight memory",)), place="lake")
    b = c.beasts
    b.describe("horn", Species(
        "Salt horn", "Salt flowers and grey lichen", "Pressure in a recent track",
        "One leg tests the powder before the herd follows", "Belly down in the salt",
        "Calves follow two adults", "The last calf tests its elder's prints",
        "The hoof briefly persuades salt it has already borne a traveller."))
    b.identify("blue", Beast(
        "horn", "First solitary crossing", "Recognises the shape of a familiar gait",
        "Hates to leave any voice behind", "Followed a lame elder through broken prints",
        "Feed a calf on the near shore", "Dust that hides a gap",
        core="A mineral ring at the heel stores pressure", territory=("lake", "bank")))
    c.progression.establish("blue", 0, basis="An inherited faculty at the heel.")
    c.reserves.set("blue", "weight", Reserve(5, 5, 3), reason="A morning at the brine pool")
    c.harvest.reap("salt", Crop("Living salt", "flake", "lake", "blue", 1, 1, "Spring",
                                "The herd", "Blue Lip", "Leave the last bed", "Between the toes"))
    b.learn("step", "blue", Behaviour(
        "Choose a foothold beside a fading print", "A broken rhythm", "pressure",
        "An injured cow taught the crossing by walking it.", "Only on open flats",
        conditions=("bare salt",), traits=("weight memory",)),
        reliable=True, evidence="Three seasons without a fall.")
    b.open("turn", "blue", ChangePath(
        "The moment a print gives way", "A hungry calf and a failing road",
        "One living flake and the weight stored at the heel", "A bud in the first print",
        "The salt may remember the calf instead of the road.", traits=("weight memory",)),
        lessons=("step",))
    c.establish("milk", "The calf has refused every mouthful except the new flowers.")
    c.tell("merchant", "prints", "On the near shore",
           "The same hoof presses down three times. A blue bud rises between the toes.")
    c.tell("merchant", "offer", "The drover",
           "I offered winter grazing. She keeps looking back at the calf.")
    return c


def discover(c, faculty):
    """Three possible observed outcomes for this particular individual."""
    evidence, limit = {
        "keeper": ("Two broken tracks meet under pressure.", "Must stand still."),
        "runner": ("The calf cannot find Blue Lip's last print.", "No trail for followers."),
        "gardener": ("Three salt flowers burst through at once.", "The road breaks early."),
    }[faculty]
    old = c.people.body("blue")
    change = c.beasts.resolve(
        "turn", "stable", after=replace(old, traits=(*old.traits, faculty)),
        evidence=evidence, limits=limit, cost="The living flake dissolves in the hoof.",
        lot="salt", quantity=1, costs={"weight": 1}, legacy="The rhythm might be taught.")
    if faculty == "gardener":
        c.harvest.reap("flowers", Crop("Early salt flowers", "bud", "lake", "blue", 1, 3,
                                        "Blue Lip", "Blue Lip", "The herd", "Calf first",
                                        "Short pasture at the lake"))
    return change


def hold(c, traveller="merchant"):
    """If Blue Lip chooses, pay for one uninterrupted crossing. The gap then returns."""
    a = c.atlas
    leg = a.route("prints")
    if ("keeper" not in c.people.body("blue").traits or not a.conditions("prints").closed
            or a.position("blue") != leg.origin or a.position(traveller) != leg.origin
            or c.people.owner(traveller) == "blue" or leg.duration != 4):
        raise ValueError("the keeper must be at this gap and stay behind")
    c.harvest._present(traveller, leg.origin)
    c.harvest._present("blue", leg.origin)
    gap = a.environments(leg.origin)["gap"]
    trip = a.preview_without("gap", leg.origin, leg.destination, actor=traveller,
                             allowed_routes=("prints",))
    if not trip or trip.arrival - trip.start != 4:
        raise ValueError("the party cannot clear the gap during this hold")
    c.reserves.spend("blue", {"weight": 3}, reason="Stay planted until the last foot lifts.")
    a.set_environment("gap", None, reason="The chain of prints holds.")
    a.travel(traveller, trip.legs[0])
    a.set_environment("gap", gap, reason="Blue Lip lifts her heel.")
