"""XV.9. A miniature tide carried in from the roof."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person


def starch_fleet() -> Chronicle:
    c = Chronicle()
    c.add_world("town", reading=18 * 60)
    c.atlas.add_place("tiles", Place("town", "The lane of roof tiles"))
    for key, name in (("reed", "Reed"), ("fox", "Fox"), ("plum", "Little Plum"),
                      ("tide", "Uncle Tide"), ("river", "Sister River")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight",)), place="tiles")
    c.establish("wish", "Fox put a wish for rain on every boat. The well behind his home is dry.")
    c.gatherings.launch("light", "tiles", "Two left turns and a low bridge of spoons.",
                        ("reed", "fox", "plum"))
    c.tell("reed", "paint", "Fox", "I used starch water. Nobody can see the words yet.")
    c.tell("reed", "fleet", "The old roof maker",
           "Yesterday leads! Try the outside bend. Last over the line names next year's first boat.")
    c.tell("reed", "fleet", "A girl perched on a sill",
           "They're lifting the spoon bridge for the older ones. Water tricks after this heat.")
    return c


def long_bend(c):
    """An authorised finish, including the slow sweep around the last spoon."""
    heat = c.gatherings.heat("light")
    if heat.arrivals or c.reading("town") != heat.begun:
        raise ValueError("start from the launch")
    for person, interval in (("plum", 2), ("fox", 1), ("reed", 2)):
        c.advance(c.reference_duration("town", interval))
        result = c.gatherings.finish("light", person)
    return result
