"""XVII.12. A head count at the paper heron fair."""

from .census import Census
from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .standards import school_capacity


def heron_register():
    c = Chronicle()
    c.add_world("polder", reading=720)
    c.atlas.add_place("court", Place("polder", "Six Dykes district office"))
    for key, name in (("clerk", "Little Gao"), ("cook", "Madam Fei")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="court")
    c.censuses.record("dykes", "court", Census(12000, 160, 60, 900),
                      boundary="Six Dykes and the reed islands.",
                      meaning="Usual residents including the crews away. Visitors separate.",
                      source="The spring salt register, with today's visitor slips.")
    c.standards.count("dykes", (1200, 300, 72, 18, 4, 1),
                      source="Highest current realm on each resident's spring return.")
    c.establish("honours", "Two visiting world bearers came to judge the paper herons.")
    c.establish("sleep", "A hundred pupils live in town. Two hundred row home after supper.")
    paper = school_capacity([(30, 0)] * 10, beds=60, meals=300)
    c.tell("clerk", "pupils", "School steward's petition",
           f"{paper.attending} pupils given supper every night. Sixty school beds.")
    c.tell("clerk", "dykes", "The resident roll",
           "One local bearer of an Inner World. Three more residents have reached Inner Seed.")
    c.scenes.say("supper", "cook", "pupils",
                 "You can count beds if you like. Would you rather see who takes a second bowl?",
                 source="Madam Fei", to=("clerk",))
    c.scenes.pause("clerk", "Three hundred pupils, sixty beds. Paper herons stalk the ledger,"
                   " pecking at fresh ink.",
                   location="Six Dykes district office", company=(("cook", "Madam Fei"),),
                   last="pupils")
    return c
