"""XV.9. A line of washing, two former rivals and a very small circle."""

from .chronicle import Chronicle
from .gatherings import Cast
from .geography import Place
from .identity import Body, Person


def flying_sleeves() -> Chronicle:
    c = Chronicle()
    c.add_world("wash")
    c.atlas.add_place("court", Place("wash", "The Wash Court", landmarks=(
        "Two copper buttons a pace apart", "A circle painted round the old well")))
    for key, name in (("guest", "Bo"), ("rival", "Ninth Aunt"), ("drummer", "Little Pang"),
                      ("cousin", "Qin"), ("tailor", "Liu")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="court")
    c.gatherings.start("wash", "court", ("guest",), ("rival",), qi=False)
    c.establish("weight", "The seam of lead is in the drummer's cuff. It steadies his tremor.")
    c.tell("guest", "rules", "Little Pang",
           "Three rounds, three beats each. One ring apiece on every beat. No qi today.")
    c.tell("guest", "rules", "Ninth Aunt",
           "A point for each ring still round a button at the end. Foot out, throw lost.")
    c.tell("guest", "rings", "Your palms",
           "Three yellow rings. Aunt's are blue. She eyes the button by the drum.")
    c.tell("guest", "terms", "Ninth Aunt", "Loser takes down the wet sheets. What do you say?")
    return c


def skimming_throw(c):
    """One possible first round after the guest tries a low skimming throw."""
    g = c.gatherings
    if g.sleeves("wash").rings or g.sleeves("wash").rounds:
        raise ValueError("play the remaining beats from the current score")
    g.beat("wash", Cast("guest"), Cast("rival", 1))
    g.beat("wash", Cast("guest", 1, slide=1), Cast("rival", 2))
    return g.beat("wash", Cast("guest", 2), Cast("rival", 1, outside=True))
