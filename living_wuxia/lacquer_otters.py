"""XIII.4. A retired librarian wants an otter's help. The otter wants his box."""

from .beasts import Beast, Behaviour, Species
from .chronicle import Chronicle
from .creation import Design, Finish
from .geography import Place
from .identity import Body, Person
from .reserves import Reserve


def lacquer_otters() -> Chronicle:
    c = Chronicle()
    c.add_world("west")
    c.atlas.add_place("roots", Place("west", "The drowned library"))
    c.people.add_person("scribe", Person("Wei"), Body("Human", senses=("sight",)), place="roots")
    b = c.beasts
    b.describe("lacquer", Species(
        "Lacquer-backed otter", "Reed crabs", "Pressure along the ribs", "A roll at the turn",
        "Knotted roots", "Pups share a floating cradle", "Reed ball games in changing currents",
        "Cultivated passages can hold a companion's air against a current."))
    for key, name, age, goal in (("elder", "Nine Turns", "Elder", "Save the square chest"),
                                 ("pup", "Dot", "New swimmer", "Finish a turn with dry ribs")):
        c.people.add_person(key, Person(name), Body(
            "Marsh otter", senses=("pressure", "sight"), traits=("lacquer coat",)), place="roots")
        b.identify(key, Beast("lacquer", age, "Plans a route through opaque water", "Inquisitive",
                              "The flood changed the root course.", goal, "Brass fishing wire"))
        c.reserves.set(key, "air", Reserve(3, 3, 2), reason="One full dive")
    c.training.begin("turn", "pup", "Carry a bubble through the flooded root.")
    c.advance(8)
    c.training.record("turn", "Chase the reed ball.", spent=8, conditions="Slack water",
                      retained=("The bubble leaks at the outer elbow.",))
    b.learn("roll", "pup", Behaviour(
        "Roll into the turn", "Branch pressing the ribs", "pressure",
        "Nine Turns blocks the wide exit.", "Straight roots so far.",
        conditions=("steady flow",), traits=("lacquer coat",)),
        teacher="elder", course="turn", reliable=False, evidence="Two dry whiskers, one wet.")
    c.creation.plan("hood", "scribe", Design(
        "A flexible cover that rounds the corners of a book chest", "Nine Turns",
        ("hold a bubble at a corner", "keep the seal legible"), "Carry air over a curved edge",
        "A strip of writing silk and the packing reed"))
    c.establish("books", "Nine Turns is looking for a map scratched under the bottom board.")
    c.tell("scribe", "turn", "Over the flooded roots",
           "The elder makes the little one turn again. A bubble escapes by its elbow.")
    c.tell("scribe", "box", "Nine Turns draws in the silt",
           "Four square corners. Four broken circles. Then she pushes your sleeve at the chest.")
    return c


def trial(c):
    """One cover and one test. The elder decides to risk her own air."""
    c.creation.finish("hood", Finish("A silk hood stiffened with reed", "Even edges", 3, "Common"))
    c.reserves.spend("elder", {"air": 2}, reason="Guide a bubble around the first corner.")
    return c.creation.test("hood", "A slow turn in slack water", met=("hold a bubble at a corner",),
                           failed=("keep the seal legible",), witnesses=("elder", "scribe"),
                           evidence="A dry corner, but the wet silk clings to the red seal.")
