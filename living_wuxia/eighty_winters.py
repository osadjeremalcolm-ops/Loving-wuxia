"""XVII.19. Three questions asked under the same roof."""

from .arts import Ability
from .chronicle import Chronicle
from .districts import Works
from .geography import Place
from .identity import Body, Person
from .reserves import Reserve


def eighty_winters():
    c = Chronicle()
    c.add_world("granaries", reading=749)
    c.atlas.add_place("loft", Place("granaries", "West granary"))
    for key, name in (("joiner", "Ma Long"), ("visitor", "Stone Aunt"),
                      ("porter", "Peach"), ("clerk", "Elder Bao")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="loft")
    c.reserves.set("visitor", "bearing", Reserve(3, 3, 2), reason="The Three Sisters bridge lift.")
    c.arts.define("tilt", Ability(
        "Sideways Mountain", "The stone porters of Spring Isle", "Turn a palm on edge.",
        "One joined load within sight.", "Pass its weight along a shadow.",
        "Two measures of bearing", "Three minutes on this pitch",
        "A moving light can sever the path.", "Join shadows at the cost of a second hand.",
        requires=("continuous shadow",), senses=("sight",)), costs={"bearing": 2})
    c.arts.learn("visitor", "tilt", evidence="Set the Three Sisters bridge across the cataract.")
    c.rulings.direct("leak", "joiner", "Stop the rain over the west bin",
                     basis="Ma laid this pitch. Three hooks remain clear of the loose tiles.")
    c.advance(3)
    c.rulings.settle("leak", "Peach brings the cover. Ma hooks it over the bin.")
    c.tell("joiner", "roof", "Your knuckles", "The next post feels hollow.")
    c.establish("wall", "Water has been rising under the sill for eleven years.")
    c.tell("visitor", "shadow", "Under the lintel", "One unbroken shadow to the rock shelf.")
    c.rulings.direct("collapse", "visitor", "Take the falling roof off the crowd",
                     basis="One joined load, smaller than a bridge. The shelf is within reach.")
    c.arts.invoke("save", "tilt", "visitor", target="The joining beam",
                  result="The roof bears on the rock shelf while the bin room empties.",
                  duration=3, conditions=("continuous shadow",))
    c.advance(2)
    c.rulings.settle("collapse", "Everyone is out before the shadow breaks.")
    c.tell("joiner", "roof", "From the doorway", "The roof stays level. The rock shelf groans.")
    c.advance(1)
    c.establish("ruin", "The west end fell into the empty bin room after the last worker left.")
    c.districts.assign("loft", "annual inspection", "joiner", evidence="The district roll.")
    c.districts.propose("timber", Works("loft", "The joint a child can cut",
                        "Public rafters", "The sawyers and three farming wards",
                        "Two local apprentices and a cart of larch each winter."))
    c.districts.propose("stone", Works("loft", "The walking shelf",
                        "Needs agreement from the quarry", "The island's visiting porters",
                        "A trained hand has to renew the load path before every flood."))
    c.scenes.say("winter", "clerk", "works", "My grandfather built for eighty winters. "
                 "Who taught you to check his joints?", source="Elder Bao", to=("joiner",))
    c.scenes.pause("joiner", "Still dry under your cover, three grains of rice have sprouted. "
                   "Peach carries the empty tool chest into the yard.",
                   location="West granary · The threshold", last="works")
    return c
