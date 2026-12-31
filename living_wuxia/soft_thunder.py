"""XIII.2. Tomorrow's hunt and next season's grass can change at different times."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .veins import Vein
from .wilds import Ecology


DAY = 1440


def soft_thunder() -> Chronicle:
    c = Chronicle()
    c.add_world("ridge")
    c.atlas.add_place("cave", Place("ridge", "Grottoes of Soft Thunder"))
    c.atlas.add_vein("echo", "cave", Vein(80, 80, 2, 2))
    c.atlas.set_draw("echo", {"inner fans": 1, "outer fans": 1}, reason="Storm season")
    c.people.add_person("child", Person("Bean"), Body("Human", senses=("hearing",)), place="cave")
    c.people.add_person("dancer", Person("Aunt Mu", occupations=("Quarrier",)),
                        Body("Human", senses=("hearing",)), place="cave")
    w = c.wilds
    for key, role, activity, returns, depends in (
        ("storm", "Thunder vein", "Carries distant vibration", "Distant rain", ()),
        ("fans", "White fans", "Hold a tremor", "A fallen skin for the drum", ("storm",)),
        ("beetles", "Shell beetles", "Nibble the edges", "Tap a hollow shell", ("fans",)),
        ("cats", "Glass ears", "Hunt by the loudest taps", "Leave droppings", ("beetles",)),
        ("ferns", "Bitter ferns", "Feed at the steps", "Bind the thin soil", ("cats",)),
        ("goats", "Ridge goats", "Graze lean weeks", "Carry spores to new caves", ("ferns",)),
    ):
        w.add(key, Ecology("cave", role, activity, returns, depends))
    c.atlas.set_draw("echo", {"inner fans": 1}, reason="An air current curls the nearest fans.")
    w.disturb("dry", "fans", "A new quarry entrance", "White tips curl into threads.", blocks=True)
    w.disturb("quiet", "beetles", "The outer edges are dry.", "The drumming recedes.", via="dry")
    w.disturb("prints", "cats", "The beetles moved closer to the stairs.",
              "Little paired tracks lead to the steps.", delay=DAY, via="quiet")
    c.establish("stone", "A lost stone threshold lies behind the oldest bitter ferns.")
    c.tell("child", "dance", "Your hollow gourd",
           "Nothing taps back. The first dance starts at dusk.")
    c.tell("child", "wages", "Aunt Mu",
           "Hold your ribbon where we cut the second door. See it flutter? That door paid for it.")
    return c


def new_growth(c: Chronicle):
    """If the cats stay on this feeding ground, the change reaches the flocks later."""
    w = c.wilds
    w.disturb("green", "ferns", "The cats have made a midden at the turn.",
              "A green line climbs the steps.", via="prints")
    w.disturb("graze", "goats", "The new line feeds the autumn herd.",
              "Hooves score a buried step.", via="green", delay=90 * DAY)


def screen(c: Chronicle):
    """An agreed screen leaves the quarry open. The keeper judges the later return of prey."""
    c.wilds.resolve("dry", "Mu hangs a mat of twisted straw in the second opening.")
    c.atlas.set_draw("echo", {"inner fans": 1, "outer fans": 1},
                     reason="The outer fans open in the still air.")
