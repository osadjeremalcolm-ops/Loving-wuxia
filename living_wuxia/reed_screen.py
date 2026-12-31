"""XVII.9. An open supply, one interruption and the false safety of a familiar rhythm."""

from .chronicle import Chronicle
from .endurance import Pace
from .geography import Place
from .identity import Body, Person
from .intervals import Turning
from .reserves import Reserve


FED = Pace("keeper", "screen", 15, draw=3, restore=2, uses=("hold curtain",))
ALONE = Pace("keeper", "screen", 15, draw=3, uses=("hold curtain",))


def reed_watch():
    """At the beginning of the assault, before the fate of the line is known."""
    c = Chronicle()
    c.add_world("lake", reading=300)
    c.atlas.add_place("mill", Place("lake", "Mill steps"))
    c.atlas.add_place("boats", Place("lake", "The low fleet"))
    for who, name, place in (("keeper", "Spring", "mill"), ("potter", "Da", "mill"),
                             ("archer", "Gull", "boats")):
        c.people.add_person(who, Person(name), Body("Human", senses=("sight", "hearing")),
                            place=place)
    c.reserves.set("keeper", "screen", Reserve(12, 12, 3, centre="Reed cuff"),
                   reason="Twelve rings in the cuff. Three can open together.")
    c.establish("line", "The millwheel feeds two charges per quarter hour into the cuff "
                "while the rope sings. The fleet's rain of darts takes three at that pace.")
    c.people.direct("keeper", "Hold the reed curtain above the ferry queue.")
    c.intervals.begin("watch", "keeper", 420, activity="Shield the ferry until relief.",
                      limits="Hold to the steps. Leave the boats alone.",
                      interrupt_for="Loss of supply, a change of pressure or a call for help.")
    return c


def reed_screen():
    c = reed_watch()
    c.intervals.schedule("cut", Turning("lake", 360, "An axe on the wheel",
                                       "What can the two banks tell?"))
    c.endurance.step("wheel", FED, reason="Wheel feeding the curtain under steady fire.")
    c.intervals.resolve("cut", "The ferryman cut the rope to free a trapped boat.",
                        interrupt="The cuff is drawing from its own store.")
    c.people.perceive("archer", "sight", "screen", "Through the spray",
                      "The curtain still spans the steps.")
    c.people.perceive("keeper", "hearing", "line", "A wordless hush",
                      "The rope has stopped singing.")
    c.tell("keeper", "screen", "The rings", "Eight left. Forty minutes at this rate.")
    c.scenes.say("ask", "potter", "queue",
                 "There are carts all the way up to the kiln. Shall I tell them to leave the clay?",
                 source="Da", to=("keeper",))
    c.scenes.pause("keeper", "A dart shivers against the reeds. The mill rope has gone quiet. "
                   "Eight rings glow under your sleeve. At this rate they'll go dark in "
                   "forty minutes.", location="Mill steps · Beneath the wheel",
                   company=(("potter", "Da the potter"),), last="queue")
    return c
