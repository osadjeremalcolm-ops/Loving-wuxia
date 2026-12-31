"""X.14. Three precautions, one travelling judge and a grieving family."""

from .chronicle import Chronicle
from .geography import Place, Route
from .identity import Body, Person
from .seasons import YEAR
from .souls import Safeguard, Support


def travelling_judge() -> Chronicle:
    c = Chronicle()
    c.add_world("river")
    c.atlas.add_place("ford", Place("river", "The rope ferry at Wren Ford"))
    c.atlas.add_place("home", Place("river", "House of the Crooked Plum"))
    c.atlas.add_route("road", Route("ford", "home", duration=180))
    p = c.people
    p.add_person("judge", Person(
        "Gao Lan", homes=("home",), occupations=("Travelling judge",),
        development="He still carries appeals in his sleeve on his way home for the holiday.",
    ), Body("Human", senses=("sight", "touch", "hearing")), place="ford")
    p.add_person("servant", Person(
        "Paper Aunt", spiritual_source="The first letter the child wrote to her father.",
        development="She promised to catch him. She also knows which letters he never sent.",
    ), Body("Letter spirit", senses=("touch", "sight", "departures"),
            needs=("Keep the ink of the address dry",)), place="ford")
    p.add_person("daughter", Person("Gao Yu", occupations=("Apprentice millwright",)),
                 Body("Human", senses=("hearing", "sight")), place="home")
    p.add_person("cousin", Person("Gao Bei", occupations=("Gardener",)),
                 Body("Human", senses=("touch", "sight")), place="home")
    c.tell("judge", "Yu", "Before leaving",
           "Yu had a white chip of chalk on her cheek and a waterwheel drawn on her palm.")
    s = c.souls
    s.trace("lan", "judge", basis="A single departure leaves one stroke on the family fan.")
    s.provide("clay", Support("Once-fired fish", "Takes one wound.", carrier="judge"))
    s.prepare("fish", "lan", Safeguard("protect", "clay", "mortal blow at skin",
                                      "The fish takes the cut and falls to pieces."))
    s.provide("paper", Support("Folded fan", "One empty fold.", carrier="servant"))
    s.prepare("fan", "lan", Safeguard("catch", "paper", "departure",
                                     "Close the fold around the departing stroke.",
                                     operator="servant"))
    s.provide("pip", Support("Planted seed", "Lan entrusted it with a single sight.",
                             place="home"))
    s.prepare("seed", "lan", Safeguard("echo", "pip", "a year unanswered",
                                      "The seed grows a person around its one memory.",
                                      memories=(0,), delay=YEAR, operator="cousin"))
    s.provide("pearl", Support("One river pearl", "Dissolves to shelter one breath.",
                               place="home"))
    for key, kind, trigger, method in (
        ("wake", "restore", "the old pulse", "Carry the stroke back into repaired flesh."),
        ("reed", "rebirth", "the reed opens", "Guide the stroke into an empty reed body."),
    ):
        s.prepare(key, "lan", Safeguard(kind, "pearl", trigger, method, operator="cousin"))
    c.tell("cousin", "seed", "The family",
           "If the judge dies away from home, our seed will give him back to us.")
    c.tell("judge", "appeal", "A ferrywoman", "The tally you want is inside the hollow oar.")
    c.tell("servant", "rope", "From the wet boards",
           "The ferry rope snaps. A hook hurtles towards Lan. His clay fish is still whole.")
    c.tell("servant", "deck", "Under your thumb",
           "The last dry fold of the fan. A deckhand is reaching for it as the ferry tips.")
    return c


def take_cut(c: Chronicle):
    """Use only if the hook reaches skin and the fish succeeds."""
    result = c.souls.intervene("fish", trigger="mortal blow at skin",
                               result="The hook splits the fish. Lan falls into the river.")
    if (c.atlas.position("servant") == result.place
            and c.people.experience("servant").state == "active"
            and c.people.mind("servant").can_sense("servant")
            and "sight" in c.people.body("servant").senses):
        c.people.perceive("servant", "sight", "fish", "Beside the rail",
                          "Two pieces of clay. Lan comes up coughing downstream.")
    return result


def drown(c: Chronicle):
    """One possible death, even if the hook missed entirely."""
    return c.souls.die("lan", cause="Lan drowns under the ferry.",
                       remains="Caught under the starboard bench.",
                       continuation="The last stroke hangs on the surface.", window=3)


def catch(c: Chronicle):
    return c.souls.intervene("fan", trigger="departure",
                             result="The fan closes. A single wet stroke lies inside.")


def germinate(c: Chronicle):
    """Use after the family has had a full year without an answer."""
    return c.souls.intervene("seed", trigger="a year unanswered",
                             result="An eye opens in the bark. Falling leaves draw a face.",
                             successor="sapling", person=Person(
                                 "Little Wheel", development="Wants to see moving water."),
                             body=Body("Plum sapling", senses=("sunlight", "vibration"),
                                       needs=("Water", "Loose soil")))
