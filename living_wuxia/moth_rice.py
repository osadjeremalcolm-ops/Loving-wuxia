"""Moth Rice at the North Ferry. The third boat needs the miller's seed."""

from .background import Ambition, Invite
from .background_careers import Rehearse
from .background_trade import Purchase
from .chronicle import Chronicle
from .geography import Place
from .harvest import Crop
from .identity import Body, Person
from .institutions import Institution
from .services import Service


def moth_rice() -> Chronicle:
    """Stop at the miller's first decision. The red knot is still tied."""
    c = Chronicle()
    dawn = 6 * 60
    c.add_world("river", reading=dawn)
    c.add_world("rift", 2, parent="river")
    c.atlas.add_place("quay", Place("river", "North Ferry"))
    c.atlas.add_place("ridge", Place("rift", "Swallow's Ledge"))
    for key, name, place in (
        ("miller", "Yun", "quay"), ("dou", "Auntie Dou", "quay"),
        ("luo", "Cook Luo", "quay"), ("nie", "Master Nie", "ridge"),
        ("lan", "Lan", "ridge"),
    ):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing")),
                            place=place)

    c.harvest.reap("basket", Crop(
        "Moth rice", "measure", "quay", "dou", 1, 2, "Dou", "Dou", "Dou",
        "Rent already paid", "Two measures left to sell at the ferry"))
    c.harvest.reap("seed", Crop(
        "Moth rice", "measure", "quay", "miller", 1, 1, "Yun", "Yun", "Yun",
        "Reserved for the lower field", "A red knot marks the miller's seed sack"))
    c.markets.fund("luo", 12, "Breakfast money for the returning crews.")
    c.services.set("stall", Service("quay", "Moth rice", 3, provider="dou"),
                   reason="Dou sells by the measure as each boat arrives.")
    c.markets.bind_stock("stall", "basket", "Only the open basket is for sale.")
    c.background.plan("ferry", Ambition("luo", "quay", "Feed each returning boat.", (
        Purchase("stall", "dou", "basket", 1, ceiling=3),
        Invite("miller", "seed",
               "That third boat towed the other two home. Will you sell me your seed rice "
               "for six coppers so I can feed them too?", "Cook Luo"),
    )), first=dawn + 10, period=10, through=dawn + 30,
        reason="Three boats are due, ten minutes apart.")

    c.institutions.found("swallows", Institution(
        "White Swallow Sect", "Mountain school", "ridge", "Reach stranded climbers",
        "Guide fees", "Families above the snow line", "Practise over a safety net."),
        founder="nie", powers=("appoint",), reason="The rope bridge washed out.")
    c.institutions.grant("swallows", "lan", "pupil", by="nie",
                         reason="Lan brought the last guide down in a sling.")
    c.training.begin("flight", "lan", "Carry a second person across the broken span.")
    c.background.plan("bridge", Ambition("lan", "ridge", "Earn a guide's sash.", (
        Rehearse("flight", "rope crossings with a sandbag on each shoulder", 15),
    )), first=20, period=20, reason="Five minutes between crossings to reset the ropes.")

    c.intervals.begin("watch", "miller", dawn + 60, activity="Mind the seed sack.",
                      limits="Keep the red knot tied.", interrupt_for="Someone asks for seed.")
    if c.background.run().reason != "question":
        raise RuntimeError("The ferry watch ended before Luo could make his offer.")
    c.scenes.pause(
        "miller", "Auntie Dou turns her empty basket upside down. In the stove light, "
        "each grain in Luo's pan casts the shadow of a moth. A third boat scrapes the steps. "
        "The sack under your hand holds just enough to sow the lower field.",
        location="North Ferry · Moth Rice", company=(("dou", "Auntie Dou"), ("luo", "Cook Luo")),
        last="seed", awaiting="What do you say or do?")
    return c
