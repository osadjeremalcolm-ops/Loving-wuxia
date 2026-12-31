"""XIV.17. One keeper, two invitations and a time printed on the wrong side of a fan."""

from .chronicle import Chronicle
from .geography import Place, Route
from .identity import Body, Person


def folded_pavilion() -> Chronicle:
    c = Chronicle()
    c.add_world("mountain")
    for key, name in (("east", "The eastern hearths"), ("west", "The western ash pits")):
        c.atlas.add_place(key, Place("mountain", name))
    c.atlas.add_route("lift", Route("east", "west", mode="basket", duration=60,
                                    departures=(0,), period=60, capacity=1))
    c.atlas.add_route("ridge", Route("east", "west", duration=60, requires=("snow shoes",)))
    for key, name, where in (("keeper", "Xin", "east"), ("porter", "Little Gao", "west")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing")), place=where)
    c.forces.engage("keeper", "Spread the Folded Pavilion over the hearths.",
                    authority="East watch", until=180, willing=True)
    c.establish("bell", "An altar boy has taken the bell rope to mend a swing."
                " The lift works. Nobody at the top can ring back.")
    c.tell("porter", "storm", "Master of the west pit",
           "The ash will be here at the fourth hour. Put the sick under the pavilion first.")
    c.tell("porter", "shelter", "The shrine keeper",
           "I have room for six in my cellar. The altar can move if you help.")
    c.tell("porter", "time", "The reverse of a fan",
           "A basket on the hour. Half an hour to fold the roof. Half again to spread it.")
    return c


def western_cover(c: Chronicle, *, shoes=False, request=0, through=None):
    """Preview either journey. Shoes require an actual loan in the fiction."""
    return c.forces.forecast("keeper", "ridge" if shoes else "lift", request=request,
                             pack=30, deploy=30, needed=240, through=through,
                             tags=("snow shoes",) if shoes else ())


def cross(c: Chronicle, *, willing, request=0):
    """One uninterrupted choice by Xin. Stop before using this if play intervenes."""
    plan = western_cover(c, request=request, through=480)
    if willing is not True or plan is None or plan.ready >= 420:
        raise ValueError("no agreed cover before the storm ends")
    c.advance(plan.packed - c.now)
    journey = c.atlas.plan("east", "west", actor="keeper", modes=("basket",),
                           allowed_routes=("lift",))
    c.atlas.travel("keeper", journey.legs[0])
    c.advance(plan.ready - c.now)
    return c.forces.engage("keeper", "Spread the roof over the west pit.", authority="West watch",
                           until=420, willing=willing, recovery=60)
