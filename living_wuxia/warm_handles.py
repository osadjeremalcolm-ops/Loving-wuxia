"""XV.3. An ordinary job can be taken by somebody who lives closer."""

from .chronicle import Chronicle
from .geography import Place, Route, label
from .identity import Body, Person
from .leads import Opportunity


def warm_handles():
    c = Chronicle()
    c.add_world("town", reading=420)
    for key, title in (("school", "Temple of Soft Clay"), ("lane", "Broken Cup Lane"),
                       ("kiln", "Pei's yard")):
        c.atlas.add_place(key, Place("town", title))
    for key, origin, duration in (("rise", "school", 30), ("alley", "lane", 5)):
        c.atlas.add_route(key, Route(origin, "kiln", duration=duration))
    for key, name, place in (("guest", "An", "school"), ("local", "Li", "lane"),
                             ("potter", "Pei", "kiln")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing")),
                            place=place)
    c.markets.fund("potter", 35, "The teahouse pays for thirty bowls.")
    c.leads.offer("handles", Opportunity(
        "kiln", "Pei", "Two hundred cups are drying.", "Pay one assistant to attach handles.",
        "The clay hardens before noon.", "cups"), closes=720, places=1)
    c.tell("guest", "cups", "Pei's notice", "A morning's work for twelve copper and a bowl.")
    c.tell("guest", "way", "The doorkeeper", "Half an hour if you take the garden steps.")
    c.tell("local", "cups", "Pei's sister", "He's asking at the temple now. Go on, ask again.")
    c.establish("offer", "Li wants a bowl for her blind father with a notch in the lip.")
    return c


def call_on_pei(c, who):
    trip = c.atlas.plan(c.atlas.position(who), "kiln", actor=who)
    if not trip or len(trip.legs) != 1:
        raise ValueError("start on one of the two approaches")
    c.atlas.travel(who, trip.legs[0])


def take_shift(c, who):
    """Use after Pei and the helper both agree to a paid start."""
    who = label(who)
    c.harvest._present("potter", "kiln")
    owner = c.people.owner(who)
    c.markets._check("potter", owner, 12)
    result = c.leads.encounter("handles", who, approach="Ask in the yard.",
                               outcome="Take the stool and the first board of handles.", accepted=True)
    c.markets.pay("potter", owner, 12, "Pei advances the morning's pay.")
    return result
