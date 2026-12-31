"""XVII.11. The lake changes the cost of the next twelve anchors."""

from .chronicle import Chronicle
from .geography import Place
from .harvest import Crop
from .identity import Body, Person
from .standards import work_forecast


def estimate(c, *, rate, conditions):
    installed = c.standards.report("installed")
    return work_forecast(installed.standard.target, int(installed.progress), rate=rate,
                         supply=c.harvest.available("roots"), conditions=conditions)


def low_anchors():
    c = Chronicle()
    c.add_world("lake", reading=420)
    c.atlas.add_place("rim", Place("lake", "Shore of the listening lake"))
    for key, name in (("builder", "Dai"), ("diver", "Mirror Fang")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="rim")
    c.harvest.reap("roots", Crop("Iron lichen", "root", "rim", "builder", 6, 6,
                                 "The village", "Six divers", "Dai", "The ward", "Dai"))
    sites = tuple(f"Root {i}" for i in range(1, 37))
    checks = tuple(f"Test {i}" for i in range(1, 37))
    c.training.begin("ward", "builder", "Learn to anchor the lake's echo.",
                     steps=sites + checks, measure="Installation and testing")
    c.standards.named("installed", "ward", source="One root seated per site.", steps=sites)
    c.standards.named("tested", "ward", source="Each anchor returns its own echo.", steps=checks)
    for day in range(3):
        if day:
            c.advance(1440 - 360)
        c.advance(360)
        c.harvest.use("roots", 4, reason="The four sockets above the waterline.")
        c.training.record("ward", "Seat four roots.", spent=360, conditions="Dry bank.",
                          completed=sites[day * 4:day * 4 + 4])
    dry = estimate(c, rate=4, conditions="Remaining bank dry. No testing time included.")
    c.tell("builder", "work", "Dai's tally",
           f"Another {dry.working_days} working days to plant them all if the lake stays low.")
    c.advance(30)
    c.training.block("ward", "Flooded sockets", cause="The middle twelve lie under the lake.")
    c.scenes.say("rope", "diver", "work",
                 "There's a fish in number thirteen. Shall I go down and ask it to move?",
                 source="Mirror Fang", to=("builder",))
    c.scenes.pause("builder", "Twelve dry crowns hum. The lake closes over the next twelve sites.",
                   location="Shore of the listening lake", company=(("diver", "Mirror Fang"),),
                   last="work")
    return c
