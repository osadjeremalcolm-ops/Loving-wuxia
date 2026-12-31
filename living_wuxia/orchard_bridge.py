"""XIII.13. The orchard can absorb the frightened flock, at a price."""

from .chronicle import Chronicle
from .geography import Environment, Place, Route
from .harvest import Crop
from .identity import Body, Person
from .services import Service
from .wilds import Ecology


def orchard_bridge() -> Chronicle:
    c = Chronicle()
    c.add_world("plain")
    a = c.atlas
    a.add_place("ford", Place("plain", "Ice Ferry"))
    a.add_place("yard", Place("plain", "Winter orchard"))
    a.add_place("mill", Place("plain", "Bridge mill"))
    a.add_route("bridge", Route("ford", "mill", duration=8, capacity=12))
    a.add_route("gate", Route("ford", "yard", duration=10, capacity=40))
    a.set_environment("bar", Environment("yard", "wooden bar", "A double knot",
                      "Keep the flock away", routes=("gate",), closed=True),
                      reason="Winter fruit lies on drying mats.")
    c.people.add_person("ferrier", Person("Kang"), Body("Human"), place="ford")
    c.people.add_person("lead", Person("Saltfoot"), Body("Flightless crane"), place="ford")
    c.people.add_person("farmer", Person("Snow"), Body("Human"), place="yard")
    c.harvest.reap("winter", Crop("Dried plums", "tray", "yard", "farmer", 4, 3,
                                  "Snow", "Three households", "Snow", "Winter market", "Snow"))
    c.services.set("plums", Service("yard", "Dried plums", 8, provider="farmer"),
                   reason="Snow's winter offer")
    c.markets.bind_stock("plums", "winter", "Only the trays on the drying mats.")
    w = c.wilds
    w.add("flock", Ecology("ford", "Thirty-five cranes", "Flee a slide behind the spring",
                           "Beat paths through long grass"))
    w.add("traders", Ecology("yard", "Fruit sellers", "Dry plums on paths kept clear by cranes",
                             "Leave the trimmings for the flock", ("flock",)))
    w.disturb("flight", "flock", "Ice covers the spring.", "Cranes run ahead of the thaw.")
    c.establish("way", "An old salt track under the orchard mats leads to a spring.")
    c.tell("ferrier", "rise", "Your apprentice",
           "I count seventy feet on the bank. Twelve birds on the bridge at once. Maybe.")
    c.tell("ferrier", "fruit", "Snow calls over the wall",
           "I can swing this gate wide. Who pays for my plums if I do?")
    return c


def open_yard(c: Chronicle):
    """A resolved choice to take all thirty-five together. Splitting is another possibility."""
    if c.harvest._check("winter", 12, discard=True).place != "yard":
        raise ValueError("the trays have left the yard")
    a = c.atlas
    if a.position("lead") != "ford" or not a.conditions("gate").closed:
        raise ValueError("begin at the closed orchard gate")
    c.people._check_travel("lead")
    crossing = a.preview_without("bar", "ford", "yard", actor="lead",
                                 allowed_routes=("gate",), load=35)
    if crossing is None or "flight" not in c.wilds.active("flock"):
        raise ValueError("the fleeing flock cannot make this crossing")
    a.set_environment("bar", None, reason="Snow and Kang open the orchard.")
    a.travel("lead", crossing.legs[0], load=35)
    c.harvest.use("winter", 12, reason="The flock runs through the drying mats.", discard=True)
    c.wilds.disturb("short", "traders", "Every tray is trampled.", "Empty stalls after frost.",
                    via="flight")
    a.revise_route("gate", Route("ford", "yard", duration=6, capacity=40),
                   reason="Seventy feet uncover a paved path.")
