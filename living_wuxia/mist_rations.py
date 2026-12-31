"""XV.4. Six people provision the ice crossing. Two more wait at a broken weir."""

from fractions import Fraction

from .chronicle import Chronicle
from .expeditions import Manifest, Traveller, Trek
from .geography import Place, Route
from .harvest import Crop
from .identity import Body, Person


CREW = ("porter", "scribe", "innkeeper", "rope", "cook", "pilot")
GUESTS = ("left", "right")


def mist_rations() -> Chronicle:
    c = Chronicle()
    c.add_world("ice")
    c.atlas.add_place("post", Place("ice", "The last stone oven"))
    c.atlas.add_place("weir", Place("ice", "The broken ice weir"))
    for route, origin, end in (("east", "post", "weir"), ("west", "weir", "post")):
        c.atlas.add_route(route, Route(origin, end, duration=2880, capacity=10))
    e = c.expeditions
    e.organise("ice", Trek("Survey the flooded road.", "Wait at the stone oven.",
                           "The oven keeper will hold letters for a month."))
    for who, name, aim in zip(CREW, ("Shi", "Lin", "Wu", "Fen", "Da", "Jun"),
                              ("Get paid both ways.", "Take the first rubbing.",
                               "Find my old stove.", "Inspect the posts.", "Buy salt.", "See the sea.")):
        c.people.add_person(who, Person(name), Body("Human", senses=("sight",)), place="post")
        e.join("ice", who, Traveller(aim, "Keep my own kit."))
    for who, name in zip(GUESTS, ("Rain", "Shower")):
        c.people.add_person(who, Person(name),
                            Body("Mist folk", needs=("food or dense mist",)), place="weir")
    c.harvest.reap("cakes", Crop("Packed millet cakes", "daily portion", "post", "porter",
                                  6, 4, "The abbey", "The millers", "Shi", "Two sacks back",
                                  "A cord tied with a granny knot", weight=Fraction(1, 12)))
    c.establish("fruit", "After the late frost the ridge is bare. The keeper has salt to spare.")
    c.tell("porter", "food", "The miller", "Six of you, twenty-four cakes. Bring the sacks back.")
    c.tell("porter", "weather", "Da", "A long cloud over the weir. Does a cloud count as an inn?")
    c.tell("porter", "fruit", "The last letter", "There used to be plums along the ridge.")
    return c


def arrive(c):
    e = c.expeditions
    m = Manifest("east", CREW, packs=("cakes",))
    if e.passages("ice") or not e.preview("ice", m):
        raise ValueError("check the way out before issuing rations")
    e.issue("ice", "cakes", CREW, 2, reason="Issue two days to each walker.")
    e.cross("ice", m, reason="Two days by the old ice road.")
    c.tell("porter", "food", "Da", "Twelve left. Eight of us would need sixteen to go back.")
    c.tell("porter", "guests", "Rain", "Is there enough for us? Shower ate the last of the fog.")


def invite(c, *, mist=False):
    """The keeper establishes whether usable fog continues along the return journey."""
    if type(mist) is not bool:
        raise TypeError("establish whether the fog lasts")
    if set(c.expeditions.at("ice", "weir")) != set(CREW):
        raise ValueError("meet both guests at the weir first")
    for who in GUESTS:
        c.harvest._present(who, "weir")
    for who in GUESTS:
        c.expeditions.join("ice", who, Traveller("Reach the stone oven.", "Stay together.",
                                                  share=0 if mist else 1))
