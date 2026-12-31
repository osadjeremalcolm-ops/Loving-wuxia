"""XIV.7. A road strong enough for ten thousand carts and taller than an ox."""

from .chronicle import Chronicle
from .districts import Stage, Works
from .geography import Environment, Place, Route
from .identity import Body, Person
from .reserves import Reserve
from .services import Service


def stepping_hill() -> Chronicle:
    c = Chronicle()
    c.add_world("reed")
    for key, name in (("ridge", "Copper Ridge"), ("bank", "Cart Yard"), ("isle", "East Mill")):
        c.atlas.add_place(key, Place("reed", name))
    c.atlas.add_route("skiff", Route("bank", "isle", "boat", duration=18))
    c.people.add_person("mao", Person("Mao"), Body("Human", senses=("touch",)), place="bank")
    c.reserves.set("mao", "earth", Reserve(9, 10, 8), reason="A morning among buried rocks.")
    c.services.set("hand", Service("bank", "Lift a shelf of rock", provider="mao"),
                   reason="Mao will hold the stone until the first priest can walk across.")
    c.services.set("porters", Service("bank", "Lay a zigzag ramp"),
                   reason="Mill porters come on the morning boat.")
    c.districts.propose("road", Works("bank", "The hill's long step", "Mill charter",
                                     "Skiff pilots and the women who dredge the beds",
                                     "Watch for settling after the first frost"))
    c.tell("driver", "road", "Mao", "In a single afternoon I can put that hill under your feet.")
    c.tell("driver", "road", "A porter", "Ask how high we will have to step.")
    c.establish("rock", "The buried egg under the cart yard can hear the stone being called.")
    return c


def lift(c: Chronicle):
    c.reserves.check("mao", {"earth": 7})
    c.districts.begin("road", Stage("Raise the shelf", "hand", "Extend the ridge at low water", 180))
    c.reserves.spend("mao", {"earth": 7}, reason="Pull the ancient seam up through the silt.")
    c.advance(180)
    c.districts.finish("road", "The first step rises higher than an ox.", uses=("foot passage",))
    c.atlas.add_route("steps", Route("bank", "isle", duration=30))
    c.atlas.set_environment("shoal", Environment("bank", "Cross current", "A tilted wake",
                                                 "The new shelf", ("skiff",), delay=15),
                            reason="The pilot has to turn twice.")


def ramp(c: Chronicle):
    records = c.districts.history("road")
    if not records or "foot passage" not in records[-1].uses or "carts" in records[-1].uses:
        raise ValueError("the porters need a landing that still lacks an approach")
    c.districts.begin("road", Stage("Make a cart approach", "porters", "Pack the spoil in turns", 240))
    c.advance(240)
    c.districts.finish("road", "A loaded mill cart reaches the island.",
                       uses=("foot passage", "carts"), review=c.reading("reed") + 30 * 1440)
    c.atlas.add_route("ramp", Route("bank", "isle", "cart", duration=45))
