"""XV.8. The two paths through the Orchard of Second Frost have different histories."""

from dataclasses import replace

from .census import Census
from .chronicle import Chronicle
from .discoveries import Discovery
from .gates import Gate
from .geography import Claim, Place, Route
from .harvest import Crop
from .identity import Body, Community, Person, Practice
from .interiors import Habitat
from .legacies import Legacy
from .routes import Passage
from .services import Service
from .surveys import Site
from .traces import SignOfPassage
from .wilds import Ecology


DAY = 1440


def second_frost():
    """Midnight at the first hard frost. The mill outflow is already running."""
    c = Chronicle()
    c.add_world("high")
    c.add_world("fold")
    a, p = c.atlas, c.people
    for key, name in (("road", "Winter road"), ("shelter", "The broken shelter"),
                      ("spring", "Pear blossom spring"), ("mill", "Paper mill ruins")):
        a.add_place(key, Place("high", name))
    a.add_place("orchard", Place("fold", "Orchard of Second Frost"))
    for key, name in (("foot", "Foot of the little grips"), ("terrace", "Seven windows"),
                      ("shed", "The drying shed"), ("stones", "The release stones"),
                      ("pool", "The lower pool"), ("culvert", "The roofed waterway")):
        a.add_place(key, Place("fold", name, parent="orchard"))
    for name, start, end, duration in (
        ("eaves", "road", "shelter", 11), ("notch", "shelter", "spring", 7),
        ("dog", "road", "mill", 53), ("wall", "foot", "terrace", 6),
        ("sunken", "foot", "shed", 9), ("steps", "terrace", "pool", 4),
        ("rack", "shed", "pool", 5), ("switch", "shed", "stones", 18),
    ):
        a.add_route(name, Route(start, end, duration=duration))
        a.add_route(name + "-back", Route(end, start, duration=duration))
    a.add_route("water", Route("pool", "culvert", "float", duration=8))
    c.link("outflow", Passage("fold", "high", transit_duration=7))
    c.gates.open("outflow", Gate("culvert", "mill", ("body", "cargo")),
                 reason="The covered runoff still turns the lower wheel.")
    p.add_community("seven", Community(
        "Seven winter hearths", places=("terrace", "shed"),
        customs=("Eat the first windfalls under the drying racks.",),
        sustenance="Fruit contracts pay for metal and medicine."), reason="The drying tally.")
    c.censuses.record("families", "orchard", Census(7), boundary="The enclosed valley",
                      meaning="Households", source="Grandmother Cao's count")
    for who, name, where, desire in (
        ("walker", "Yan", "spring", "Find out why the dogs smell of pears."),
        ("carpenter", "Uncle Peng", "spring", "Get my father's measuring rod back."),
        ("cao", "Grandmother Cao", "shed", "Trust my youngest with the winter count."),
        ("son", "Little Mountain", "terrace", "Spend one year at the boatyard."),
        ("miller", "Teacher Xi", "mill", "Know how much water to promise the vats."),
        ("elder", "Old Dust", "stones", "Keep the nursery cold until the first moult."),
    ):
        form = "A cold moth with writing on its folded wings" if who == "elder" else "Human"
        p.add_person(who, Person(name, development=desire), Body(
            form, senses=("sight", "hearing", "touch")), place=where)
    c.surveys.describe("orchard", Site(
        "Keep winter fruit cool in a field that folded round a buried channel.",
        "Spring water, daylight, iron and letters by the grips.",
        "Seven households and the cold moths.", "Handholds cut for children.",
        "A sudden release would lose the cold store."), reason="A rockfall buried the outlet.")
    c.surveys.describe("spring", Site(
        "Water the high road.", "Seepage", "Travellers at the broken shelter",
        "White blossom under the ice.", "Thin ice above the notch."), reason="First hard frost.")
    for key, where, source, detail, cause in (
        ("ice", "foot", "The railing", "Only the east face carries ice.", "Cold silk."),
        ("shelves", "shed", "The highest rack", "The top shelf is damp at noon.", "A short thaw."),
        ("note", "shed", "A repairer's note", "Open one finger at a time. Keep the lower pool cold.",
         "The last repair ruined a whole harvest."),
        ("line", "stones", "Marks in the stone", "The high stain reaches above the nursery.",
         "The last surge flooded the old sill."),
        ("rod", "mill", "A dog at the wheel", "Two red notches on its fetching stick.",
         "The rod passed through the culvert."),
    ):
        c.traces.leave(key, where, SignOfPassage(source, detail, "sight", cause))
    c.wilds.add("vent", Ecology("stones", "Release air", "Warm the shed", "The afternoon sun"))
    c.wilds.add("moths", Ecology("stones", "Cold silk", "Nest in the rock", "Winter", ("vent",)))
    c.wilds.add("racks", Ecology("shed", "Dry fruit", "Move the racks", "Spring", ("vent",)))
    c.wilds.disturb("silk", "vent", "The two high vents are furred shut.",
                    "One hour of afternoon warmth is gone.")
    c.wilds.disturb("damp", "racks", "Air no longer reaches the top rack.",
                    "Mould beneath the pegs.", via="silk", delay=90 * DAY)
    a.set_claim("contracts", Claim("shed", "Winter households", "First intact pale pears", "fruit"),
                reason="Seven thumbprints under the old prices.")
    for lot, name, quantity, owed in (("pale", "Pale pear", 28, "Winter contracts"),
                                      ("bruised", "Windfall", 6, "Visitors may eat these")):
        c.harvest.reap(lot, Crop(name, "pear", "shed", "cao", 1, quantity, "Seven hearths",
                                "The picking crews", "Seven hearths", owed, "Grandmother Cao"))
    c.services.set("wrap", Service("shed", "Wrap a pear", capacity=6, provider="cao"),
                   reason="Cao keeps the small practice bench free.")
    c.legacies.preserve("skin", Legacy(
        "The frost that stops at the skin", "First growers", "Seal one fruit at a time",
        "Protect the winter stores", "Whoever takes the count", "Feel an unbruised underside",
        "The warehouse instructions survive only in part", ("touch", "boundary")),
        place="shed", instructor="cao")
    c.interiors.habitat("shed", Habitat(("cold field",)), reason="The upper channels still hold.")
    p.set_practice("cao", "guide frost", Practice(True), reason="Forty winters at the sorting bench.")
    c.discoveries.record("bare", Discovery(
        "One pear", "shed", "cao", "The juice stays warm.", "Stop the field at the skin.",
        conditions=("cold field",), skill="guide frost"))
    c.discoveries.record("frame", Discovery(
        "A practice hoop", "shed", "cao", "A hoop can guide a single boundary.",
        "Lay the fruit inside an attuned hoop.", materials=("attuned hoop",),
        conditions=("cold field",)), parent="bare")
    c.establish("nest", "The eldest moth hatched during a shutdown and has never seen a thaw.")
    c.tell("walker", "water", "The spring", "White flowers under the ice. One petal is moving.")
    c.tell("walker", "stick", "Uncle Peng", "Two red notches. My father cut them when I could stand.")
    c.tell("walker", "road", "A note on the shelter", "The mill dogs smell of pears again.")
    return c


def freeze(c, key="descent"):
    """The keeper establishes another freezing night. Each opening gets its own date."""
    now = c.reading("high")
    previous = c.surveys.history("spring")[-1]
    if now // DAY <= previous.local // DAY or now % DAY >= 240:
        raise ValueError("use a later freezing night before four in the morning")
    left = c.reference_duration("high", 240 - now % DAY)
    c.link(key, Passage("high", "fold", first_opening=c.now, opening_duration=left,
                        transit_duration=12))
    c.gates.open(key, Gate("spring", "foot", ("body", "cargo", "voice")),
                 reason="The second freeze reveals a descending path.")
    c.surveys.describe("spring", replace(previous.state, traces="A line of little wooden grips."),
                      reason="The notch opens until four.")


def descend(c, key="descent"):
    return c.gates.cross(key, "walker", anchor="Rope at the spring",
                         exit_plan="Follow the lower water to the mill.",
                         reason="Follow the grips through the fold.")


def walk(c, route, *, actor="walker"):
    road = c.atlas.route(route)
    plan = c.atlas.plan(road.origin, road.destination, modes=(road.mode,), actor=actor,
                        allowed_routes=(route,))
    if not plan:
        raise ValueError("the passage is unavailable")
    c.atlas.travel(actor, plan.legs[0])


def at_shed():
    """One optional starting history, already on the second night."""
    c = second_frost()
    c.advance(DAY)
    freeze(c)
    descend(c)
    walk(c, "sunken")
    return c
