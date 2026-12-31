"""Scale I. A puppet, two names for a world and a distant rehearsal."""

from dataclasses import replace
from fractions import Fraction

from .chronicle import Chronicle
from .cosmology import LOCAL_CLUSTER, WorldProfile
from .examples import reed_sky
from .gates import Gate
from .geography import Place, Route
from .identity import Body, Person
from .routes import Passage


def fox_stage() -> Chronicle:
    """Open at noon. The visitor has yet to touch the fox or choose a journey."""
    c = reed_sky(cosmology=True)
    c.advance(720)
    c.add_world("hollow", 3, reading=480)
    c.add_world("gallery", parent="hollow", reading=480)
    c.add_world("far", reading=900)
    c.cosmos.chart("hollow", WorldProfile(
        "Hollow Drum", "Released Inner World", "The spring rains",
        classification="Ordinary", aliases=("Apricot Heaven",)),
        cluster=LOCAL_CLUSTER, reason="The rains continued after the founder died.")
    c.cosmos.chart("gallery", WorldProfile(
        "Gallery", "Subsidiary realm", "Tree shade",
        laws=("A cast shadow can carry its object's weight. A transmitted outline cannot.",)),
        parent="hollow", reason="The benches vanish with the shadow.")
    c.cosmos.chart("far", WorldProfile("Pear Coast", "Natural", "A turning tide",
                   classification="Spirit"), cluster=replace(LOCAL_CLUSTER, cluster="foreign"),
                   reason="The bronze leaves were paired in a distant theatre.")
    for key, world, name in (
            ("yard", "sky", "The puppet courtyard"),
            ("upper", "hollow", "Apricot Heaven · Upper branches"),
            ("lower", "hollow", "Hollow Drum · Bark market"),
            ("screen", "gallery", "Gallery screen"),
            ("stage", "far", "The practice stage")):
        c.atlas.add_place(key, Place(world, name))
    c.atlas.add_route("stair", Route("upper", "lower", duration=30))
    c.link("blossom", Passage("sky", "hollow", first_opening=720, transit_duration=4))
    c.gates.open("blossom", Gate("yard", "upper", ("body",)), reason="The flowers part.")
    # 08:45 to 08:51 daily on a clock running three times as fast.
    c.link("bark", Passage("hollow", "sky", first_opening=735, period=480,
                           opening_duration=2, transit_duration=2))
    c.gates.open("bark", Gate("lower", "yard", ("body",)), reason="The sellers return.")
    # Three Gallery seconds each way through paired bronze leaves.
    for key, start, end in (("leaf", "screen", "stage"), ("echo", "stage", "screen")):
        c.link(key, Passage(c.atlas.place(start).world, c.atlas.place(end).world,
                            transit_duration=Fraction(1, 60), payload_limit="Silhouettes"))
        c.gates.open(key, Gate(start, end, ("signal",)), reason="The screens face the light.")

    for key, name, place in (
            ("visitor", "Visitor", "yard"), ("jian", "Jian", "yard"),
            ("lu", "Auntie Lu", "yard"), ("usher", "Usher", "screen"),
            ("boy", "The stagehand’s nephew", "stage")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing", "touch")),
                            place=place)
    c.establish("bow", "The stagehand’s nephew makes the second bow.")
    c.establish("seam", "The leather grain runs opposite ways. The shadow takes the strain.")
    c.tell("visitor", "performance", "A bark seller",
           "They play Lu’s wedding in the Hollow Drum without the musicians.")
    c.scenes.say("offer", "jian", "fox", "It worked in Apricot Heaven. Feel the shoulder?",
                 source="Jian", to=("visitor",), witnesses=("lu",))
    c.scenes.pause("visitor", "The leather fox bows to its bride. Its tail points straight at "
                   "the magistrate. The front bench wants to see that again.",
                   location="Long Loom · Puppet courtyard", last="fox",
                   company=(("jian", "Jian"), ("lu", "Auntie Lu")))
    return c


def _ready(c, duration):
    c.scenes.resume("visitor")
    if c.intervals.intersections(duration)[0] < duration:
        raise ValueError("resolve the intervening event first")


def inspect_fox(c):
    """Spend one minute examining the offered joint in the courtyard."""
    _ready(c, 1)
    if c.now != 720 or c.atlas.position("visitor") != "yard" or c.atlas.position("jian") != "yard":
        raise ValueError("recover the offer at noon")
    c.advance(1)
    c.tell("visitor", "seam", "Under your thumb", "A hard ridge turns under the new stitching.")
    return c.scenes.pause("visitor", "Auntie Lu puts down her scissors.",
                          location="Long Loom · Puppet courtyard", last="seam")


def enter(c):
    """Use the upper door after the visitor chooses to cross."""
    _ready(c, c.passage("blossom").transit_duration)
    c.gates.cross("blossom", "visitor", anchor="Apricot blossom", exit_plan="The bark market",
                  reason="Visit the rehearsal tree.")
    return c.scenes.pause("visitor", "A lightning scar winds down the trunk beside the stair.",
                          location=c.atlas.place("upper").name)


def descend(c):
    """Take the covered stair in one uninterrupted walk."""
    _ready(c, c.reference_duration("hollow", 30))
    trip = c.atlas.plan("upper", "lower", actor="visitor", allowed_routes=("stair",))
    if not trip or trip.arrival - trip.start != 30:
        raise ValueError("confirm the changed stair before setting off")
    c.atlas.travel("visitor", trip.legs[0])
    c.tell("visitor", "tree", "Along the stair",
           "The scar runs unbroken from the blossoms to the stalls marked Hollow Drum.")
    return c.scenes.pause("visitor", "The return sign reads 08:45 until just before 08:51.",
                          location=c.atlas.place("lower").name, last="tree")


def depart(c):
    """Take this morning's return, including up to three local minutes at the stall."""
    trip = c.gates.preview("bark", "body")
    if not trip or trip.entry >= 737 or trip.entry - c.now > 1:
        raise ValueError("ask before waiting for a different opening")
    _ready(c, trip.arrival - c.now)
    c.gates._sender(c.gates.get("bark"), "visitor")
    c.advance(trip.entry - c.now)
    c.gates.cross("bark", "visitor", anchor="Bark stall", exit_plan="The courtyard",
                  reason="Return with the sellers.")
    return c.scenes.pause("visitor", "A drummer is stretching a fresh skin across the frame.",
                          location="Long Loom · Puppet courtyard")
