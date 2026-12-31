"""XVII.13. A new appraisal cannot mend yesterday's chip or transfer title."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .markets import Ware


def rice_basin():
    c = Chronicle()
    c.add_world("hills", reading=359)
    c.atlas.add_place("well", Place("hills", "The covered well"))
    for key, name in (("cook", "Ah Man"), ("potter", "Sister Zhu"), ("gran", "Old Yu")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="well")
    c.markets.register("basin", Ware("Black rice basin", "Two old chips under the rim",
                                     "well", "gran", "gran"), "A wedding present from the valley.")
    c.keeping.entrust("basin", "gran", "cook", terms="Wash the rice for the whole street.")
    c.establish("basin", "It returns the reflection of the last place its clay touched running water.")
    c.tell("cook", "basin", "From years of washing rice",
           "A little red wheel turns in the bottom. It stops when the water clears.")
    c.advance(7)
    c.tell("potter", "wheel", "Over the cook's shoulder", "The drowned mill's wheel has seven spokes.")
    c.tell("potter", "clay", "Her kiln mark book", "Flood clay was dug below that mill.")
    c.scenes.infer("potter", "basin", "Perhaps this is a river mirror, older than our valley.",
                   evidence=(("wheel", 0), ("clay", 0)))
    c.scenes.say("request", "potter", "basin",
                 "When you've finished, may I pour in a spoonful of my own water?",
                 source="Sister Zhu", to=("cook",))
    c.scenes.pause("cook", "Three bowls of rice left to wash. A red wheel turns under your hand.",
                   location="The covered well", last="basin", company=(("potter", "Sister Zhu"),))
    return c
