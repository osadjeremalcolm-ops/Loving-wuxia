"""XIII.12. Who should hear the last morning in the old sanctuary?"""

from .chronicle import Chronicle
from .creation import Design, Finish, Function, Material
from .geography import Place
from .identity import Body, Person
from .training import _distinct
from .wilds import Ecology, TreasureSource


def dawn_plum() -> Chronicle:
    c = Chronicle()
    c.add_world("garden", reading=290)
    c.atlas.add_place("grove", Place("garden", "Dream Sanctuary, last orchard"))
    for who, name in (("musician", "Pin"), ("daughter", "Ning"), ("keeper", "Blind Pei")):
        c.people.add_person(who, Person(name), Body("Human", senses=("hearing",)), place="grove")
    w = c.wilds
    w.add("tree", Ecology("grove", "Dream plum", "Opens before the valley wakes",
                          "A season of fallen petals for the sleeping moths"))
    w.register("last", TreasureSource(
        "tree", "fruit", "A whole season of quiet before the sanctuary bell fell.",
        "A silver seam climbs the stone.", "Opening the flesh releases one dawn.",
        "Keep cool and whole.", "Pei promises the last fruit to the two families together.",
    ))
    w.season("last", "Moon plum", 1, evidence="The old tree no longer flowers.")
    w.gather("last", "Moon plum", "plum", 1, collector="keeper", owner="The two families",
             method="Catch in a sleeve", remains="One empty stalk", shelf_life=90)
    c.establish("dawn", "A wren beneath a bucket trills. Someone laughs. No words follow.")
    c.tell("musician", "tree", "Pei",
           "It sings only once. I can lend you a wax throat if you can spare the time.")
    c.tell("musician", "request", "Ning",
           "My father drew water here before daylight. He could whistle like the last red wren.")
    return c


def open_plum(c, listeners, *, record=False):
    """The keeper opens the fruit. A previously readied vessel can take a single echo."""
    listeners = _distinct(listeners)
    if type(record) is not bool:
        raise TypeError("choose whether to use a prepared wax throat")
    for body in listeners:
        p = c.people
        if (c.atlas.position(body) != "grove" or p.experience(p.owner(body)).state != "active"
                or not p.mind(p.owner(body)).can_sense(body) or "hearing" not in p.body(body).senses):
            raise ValueError("listeners must be able to hear the fruit here")
    fruit = c.harvest.lot("plum")
    if fruit.holder != "keeper" or fruit.place != "grove" or not c.harvest.available("plum"):
        raise ValueError("Pei needs the unopened plum")
    sound = c.fact("dawn")
    if record:
        f = c.creation
        if c.atlas.position("musician") != "grove":
            raise ValueError("Pin must attend to catch the song")
        f.plan("wax", "musician", Design(
            "Catch the loudest note in Pei's wax throat.", "The two families",
            ("catch a trill",), "Wax takes a single moving groove.", "Pei's warm cylinder"),
            collaborators=("keeper",))
        f.apply("wax", "plum", 1, Material(
            "Releases one remembered dawn", "Silver seam", "Broken skin",
            "At the mouth of the cylinder", "The flesh goes to the moths"))
        f.finish("wax", Finish("A rising trill", "One continuous groove. Laughter lost.", 2,
                               "Uncommon"))
        f.bind("trill", Function("A groove in wax", "Draw a needle through the groove",
               "Repeat the trill", "Near listeners", "One room", "One breath", "Lift the needle",
               "Keep cool", "Needle smooths the wax as it passes"), ("wax",), charges=1)
    else:
        c.harvest.use("plum", 1, reason="Pei parts the fruit.")
    for body in listeners:
        c.people.perceive(body, "hearing", "morning", "An opening plum", sound)
