"""XIII.9–10. A paid flight needs a partner with room to leave."""

from .chronicle import Chronicle
from .companions import CarePlan
from .geography import Place
from .identity import Body, Person
from .institutions import Institution
from .rosters import Facility, Shift


def storm_perch() -> Chronicle:
    c = Chronicle()
    c.add_world("cliff")
    c.atlas.add_place("ledge", Place("cliff", "The air quay"))
    for who, name, form in (("host", "Mo", "Wind cultivator"), ("swift", "Pin", "Storm swift"),
                            ("guest", "Ash", "Storm swift")):
        c.people.add_person(who, Person(name), Body(form, senses=("touch",)), place="ledge")
    c.institutions.found("post", Institution(
        "Air post", "A family courier stand", "ledge", "Carry letters over the ridge.",
        "Tolls on urgent letters", "Cliff dwellers", "Keep a bowl of rain by every post."),
        founder="host", powers=("allocate",), reason="The riders share one wind lane.")
    c.rosters.provide("pocket", "post", Facility(
        "ledge", "Mo's shadow", ("air", "wind", "open exit")), by="host",
        reason="Mo can hold one pocket before the flight.")
    c.social.propose("perch", "swift", ("host", "swift"),
                     "A rest in the shadow in exchange for taking the overflow if we fly.")
    c.social.answer("perch", "swift", "accept")
    c.companions.contact("wait", "swift", "host", "rest here", allows=True,
                         signal="A claw taps the edge of your sleeve.",
                         motive="Pin needs her breath back.", way_out="A ledge", sense="touch")
    c.establish("egg", "Pin has found a blue egg in the old nest. She may stay to brood.")
    c.tell("host", "queue", "The post runner",
           "A second bird has come down. How much air is left under your feet?")
    return c


def request(c, who):
    return Shift("rest " + who, "ledge", c.reading("cliff"), 30,
                 needs=("air", "wind", "open exit"), recipient=who)


def rest(c):
    if not c.social.agreed("perch"):
        raise ValueError("Mo and Pin must agree before entry")
    option = c.rosters.preview("post", (request(c, "swift"),))
    if not option.allocations:
        raise ValueError("the pocket is full")
    c.rosters.book("post", option.allocations[0], by="host", reason="Pin accepts a rest.")
    return c.companions.arrange("air", "swift", ("host",), CarePlan(
        "Adult", "Rain in the bowl", "Air beneath Mo's heel", "Stretch beside the stand",
        "Mo and the runner", "Step into daylight"), agreement="perch", booking="rest swift")
