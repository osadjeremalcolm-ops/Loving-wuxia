"""XVI.18. A private handover from the fifth market evening of the third winter."""

from .chronicle import Chronicle
from .directions import Clause
from .expeditions import Manifest, Traveller, Trek
from .geography import Place, Route
from .identity import Body, Person
from .intervals import Turning
from .markets import Ware
from .routines import Routine


QUESTION = "I can leave it here under the box, or take it to the baker. Which would you rather?"
HAND = "Two fingers on the folded sketch."
ROOM = "Third winter · Fifth market evening · North room over the public oven"


def oven_snow():
    c = Chronicle()
    c.add_world("market", reading=1000)
    for key, name in (("room", "North room"), ("oven", "By the oven"), ("store", "Store"),
                      ("home", "The little house"), ("turn", "Beyond the rear steps")):
        c.atlas.add_place(key, Place("market", name))
    for key, start, end, duration in (("steps", "room", "oven", 2), ("up", "oven", "room", 2),
                                      ("rear", "room", "turn", 5), ("walk", "oven", "home", 20),
                                      ("errand", "home", "room", 12)):
        c.atlas.add_route(key, Route(start, end, duration=duration))
    c.atlas.set_route_conditions("walk", delay=9, reason="Drifting snow.")
    for who, name, place in (("guest", "Lin", "home"), ("little", "Ah Yu", "home"),
                             ("nan", "Nan", "room"), ("baker", "Brother Wu", "room"),
                             ("neighbour", "Aunt Nine", "room"), ("visitor", "Qiu", "room"),
                             ("porter", "Yao", "store"), ("runner", "Jin", "turn")):
        c.people.add_person(who, Person(name), Body("Human", senses=("sight", "hearing")),
                            place=place)
    c.directions.permit("guest", allows=("gist",),
                        limits="Familiar wording when I give the meaning. I choose what happens.")
    c.markets.fund("guest", 20, "Five days of copying labels.")
    c.markets.register("ink", Ware("Inkstone", "On loan to the upstairs table", "room",
                                    "baker", "baker"), "The oven house provides the stone.")
    c.scenes.say("promise", "guest", "cake", "I'll bring you a hot cake by six.",
                 source="Lin", to=("little",), about=("supper",))
    c.calendar.add("supper", Routine("market", "Bring Ah Yu a hot cake", 1080, 1,
                                      place="home", participants=("guest", "little")))
    c.intervals.schedule("supper", Turning("market", 1080, "A promise", "Who made it home?"))
    c.letters.write("charcoal", "visitor", "drawing",
                    "A sleeping whale bears the market on its back.", source="Inside the sketch",
                    carrier="nan")
    c.establish("sketch", "The folded paper belongs to the missing visitor.")
    e = c.expeditions
    e.organise("dusk", Trek("The last errands.", "The public oven.", "Call up the steps."))
    for body in ("visitor", "guest", "baker"):
        e.join("dusk", body, Traveller("Get inside before dark.", "On foot."))
    e.cross("dusk", Manifest("rear", ("visitor",)), Manifest("errand", ("guest",)),
            Manifest("steps", ("baker",)), reason="Three separate walks at 16:40.")
    c.markets.pay("guest", "baker", 3, "The north table until closing")
    c.tell("guest", "table", "The receipt", "Table paid until closing. The inkstone is on loan.")
    c.tell("guest", "walk", "Your usual route", "Twenty minutes home in fair weather.")
    c.advance(3)
    c.scenes.say("address", "nan", "visitor", "I'll ask the baker if Qiu left an address.",
                 source="Nan", to=("guest",), about=("baker",))
    c.advance(10)
    c.scenes.say("coat", "neighbour", "visitor",
                 "A red coat going down the back steps. Couldn't see a face.",
                 source="Aunt Nine", to=("guest",), about=("coat",))
    c.atlas.travel("neighbour", c.atlas.plan("room", "oven", actor="neighbour").legs[0])
    c.advance(3)
    c.scenes.say("quiet", "guest", "sketch", "Yao's still about. Keep the sketch out of sight.",
                 source="Lin", to=("nan",))
    c.scenes.catch("quiet", "porter", "voice", "Yao", source="A muffled voice",
                   path="One stressed syllable through the shut store door.")
    c.scenes.say("agree", "nan", "sketch", "Of course.", source="Nan", to=("guest",))
    c.establish("coat", "The visitor wore brown. The red coat belongs to a delivery runner.")
    c.tell("baker", "visitor", "Qiu", "Room four, Chestnut Court.")
    c.establish("batch", "Snow delayed the last batch of cakes until 17:36.")
    c.people.direct("nan", HAND)
    c.scenes.say("offer", "nan", "sketch", QUESTION, source="Nan", to=("guest",))
    c.scenes.pause("guest", "Snow falls hard beyond the tied curtain. The store door is shut. "
                   "Nan rests two fingers on the folded paper.",
                   location=ROOM, company=(("nan", "Nan"),), last=("sketch", 2))
    return c


def reply(c, *, under_box):
    """Run only on the matching explicit answer. Neither option opens the sketch."""
    if type(under_box) is not bool:
        raise TypeError("which request did the player actually make?")
    here = c.scenes.resume("guest")
    if (not here.last or here.last.statement != QUESTION or c.letters.carrier("charcoal") != "nan"
            or c.letters.deliveries("charcoal") or c.atlas.position("guest") != "room"
            or c.people.mind("nan").attachment("nan").hold != HAND):
        raise ValueError("recover the current choice and the paper first")
    c.harvest._present("guest", "room")
    c.harvest._present("nan", "room")
    c.letters._meeting("nan", None, readers=("guest",))
    for body in ("guest", "nan"):
        c.scenes._listener(body, "hearing")
    travel = None if under_box else c.letters.preview("charcoal", "oven")
    if under_box:
        c.scenes.unused("reply", "cake-time")
        c.letters._meeting("nan", None, successor="guest")
        if "box" in c._facts:
            raise ValueError("the box is already accounted for")
    else:
        c.scenes.unused("reply", "ask", "tell")
        if (not travel or len(travel.legs) != 1 or c.atlas.position("baker") != "oven"
                or not c.letters._ready("baker") or c.expeditions.vehicle(travel.legs[0].route)):
            raise ValueError("reconsider the route to the baker")
        c.scenes._listener("baker", "hearing")
    line = ("Under the box, thanks. Is there still time for a cake?" if under_box
            else "Take it to the baker. Keep it folded.")
    c.directions.plan("answer", "guest", (Clause("quote", line, "nan"),),
                      limits="Only a request. No sale and no permission to read.")
    c.directions.speak("answer", "reply", "sketch", source="Lin",
                       about=("cake",) if under_box else ("baker",))
    if under_box:
        c.letters.hand_over("charcoal", "guest")
        c.people.direct("nan", None)
        c.establish("box", "Nan tucked the folded paper under Lin's box.")
        c.scenes.say("cake-time", "nan", "cake",
                     "Usually. Have you heard the baker's paddle yet?", source="Nan", to=("guest",))
        return c.scenes.pause("guest", "The box settles over the folded paper.", location=ROOM,
                              company=(("nan", "Nan"),), last="cake")
    c.people.direct("nan", "Holding the paper closed inside a sleeve.")
    c.atlas.travel("nan", travel.legs[0])
    c.letters.hand_over("charcoal", "baker")
    c.scenes.say("ask", "nan", "visitor", "Did Qiu leave an address?",
                 source="Nan", to=("baker",))
    c.scenes.say("tell", "baker", "visitor", "Room four, Chestnut Court.",
                 source="Brother Wu", to=("nan",))
    c.people.direct("nan", None)
    return c.scenes.pause("guest", "Nan has gone downstairs. Snow gathers on the sill.",
                          location=ROOM, awaiting="No answer has come back yet.")
