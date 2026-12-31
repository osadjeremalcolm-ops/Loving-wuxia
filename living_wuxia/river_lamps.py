"""XII.3. Measured nights of light are worth different things ashore and afloat."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .markets import SpiritStone, Ware
from .services import Service


def river_lamps() -> Chronicle:
    c = Chronicle()
    c.add_world("reach")
    c.atlas.add_place("yard", Place("reach", "The lamp yard at Willowwake"))
    for who, name in (("boat", "Tiller Gu"), ("tester", "Lu of the Little Flames")):
        c.people.add_person(who, Person(name), Body("Human"), place="yard")
    c.markets.fund("tester", 720, "The yard's morning buying money")
    c.services.set("lamp", Service("yard", "Known full pale river stone", 300,
                                   provider="tester", terms="Test in one standard yard lamp"),
                   reason="Current asking price")
    stone = SpiritStone("Upper gravel beds", "Pale slow qi", "Clear", "Steady discharge",
                        "standard yard lamp night", 10, 10)
    for key in ("bow", "hold", "stern"):
        c.markets.register(key, Ware("Thumb-sized river stone", "Intact", "yard",
                                    "boat", "boat", stone), "Gu unfolds the cloth.")
    c.establish("order", "A lens order lets Lu pay twenty even for an intact empty shell.")
    c.tell("boat", "offer", "Lu", "240 each if they pass. Three hundred if you buy them back.")
    c.tell("boat", "night", "Your sister",
           "The shoal's moved again. If we stay out four nights, what do we light the pole with?")
    return c
