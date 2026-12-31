"""XV.2. The gong sounds eight minutes after the last dry departure."""

from .chronicle import Chronicle
from .expeditions import Manifest, Traveller, Trek
from .geography import Place, Route
from .identity import Body, Person
from .routines import Routine


def crane_tide() -> Chronicle:
    c = Chronicle()
    c.add_world("marsh", reading=1050)
    c.atlas.add_place("temple", Place("marsh", "The gong of the returning wings"))
    c.atlas.add_place("village", Place("marsh", "Salt shed village"))
    c.atlas.add_route("flats", Route("temple", "village", duration=26,
                                     departures=(370, 1050, 1072), period=1440))
    c.atlas.add_route("ridge", Route("temple", "village", duration=79, requires=("ridge key",)))
    for who, name, senses in (("visitor", "Jian", ("hearing", "touch")),
                              ("novice", "A-Shan", ("sight", "touch"))):
        c.people.add_person(who, Person(name), Body("Human", senses=senses), place="temple")
    c.expeditions.organise("gong", Trek("Hear the migrating cranes.", "At the village oven.",
                                       "Leave a line on the salt board."))
    c.expeditions.join("gong", "visitor", Traveller("Hear a crane imitate the gong.",
                                                    "Return without waking Grandfather."))
    c.calendar.add("sound", Routine("marsh", "Sound the evening gong", 1080, 4, place="temple"))
    c.establish("reply", "The novice is deaf. He knows the first crane by a tremor in the rail.")
    c.tell("visitor", "beds", "A child", "We brought sleeping mats. Do you want half of mine?")
    c.tell("visitor", "time", "The salt guide", "Last walk at five fifty-two. Gong at six.")
    c.tell("visitor", "ridge", "A child reading the novice’s slate", "We can ask for the ridge key.")
    return c


def listen(c):
    c.harvest._present("visitor", "temple")
    if ("hearing" not in c.people.body("visitor").senses
            or not c.people.mind("visitor").can_sense("visitor")):
        raise ValueError("resolve another way to perceive the call")
    if c.reading("marsh") > 1080 or c.known("visitor", "call"):
        raise ValueError("the first call has passed")
    c.advance(c.reference_duration("marsh", 1081 - c.reading("marsh")))
    c.people.perceive("visitor", "hearing", "call", "Above the gong",
                      "The first crane comes in flat. A dozen others answer on the same note.")
    c.expeditions.outcome("gong", "visitor", "Heard the cranes.")
    return c.expeditions.preview("gong", Manifest("flats", ("visitor",)))
