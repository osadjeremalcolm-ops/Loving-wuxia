"""XVII.14. A day in Willowwake. These continuations are separate player choices."""

from .directions import Clause
from .examples import reed_sky
from .geography import Place, Route
from .identity import Body, Person
from .intervals import Turning
from .markets import Ware
from .martial import Art
from .reserves import Reserve
from .rulings import Factor
from .services import Service
from .standards import Repetition

DAY = 1440
PACK = ("staff", "parcel")
INVITATION = "Hold my other blade for the second turn? I promise to miss your eyebrows."
SOUTH = "Willowwake · South landing"
YARD = "The north flag yard"
NOON = DAY + 720


def _plan(c, route, ferry):
    road = c.atlas.route(route)
    expected = {"home": ("willowwake", 10), "lane": ("shop", 10),
                "up": ("yard", 5), "down": ("white-ox", 5),
                "ferry": ("white-ox", 15), "ferry-return": ("willowwake", 15)}
    site, length = expected[route]
    if road.destination != site or road.mode != ("ferry" if ferry else "walk"):
        raise ValueError("confirm the diversion with the player")
    trip = c.atlas.plan(road.origin, road.destination, actor="pupil", load=len(PACK),
                        modes=(road.mode,), allowed_routes=(route,))
    if not trip or len(trip.legs) != 1:
        raise ValueError("look for another way home")
    leg = trip.legs[0]
    if leg.arrival - leg.departure != length or (
            not ferry and leg.departure != c.reading("sky")):
        raise ValueError("the journey no longer fits the plan")
    if ferry and leg.arrival + 10 >= NOON:
        raise ValueError("the new time puts the errand at risk")
    if route == "ferry" and leg.departure != DAY + 510:
        raise ValueError("the intended boat has gone")
    if route == "ferry-return" and leg.arrival != DAY + 585:
        raise ValueError("ask about the changed return boat")
    return leg


def _leg(c, route, *, ferry=False):
    leg = _plan(c, route, ferry)
    c.keeping.travel("pupil", leg, PACK, reason=c.atlas.route(route).description or "Both articles",
                     fare=2 if ferry else 0, payee="crew" if ferry else None)


def _yesterday():
    c = reed_sky()
    c.advance(960)
    c.atlas.add_place("yard", Place("sky", "North flag yard", parent="white-ox"))
    c.atlas.add_place("shop", Place("sky", "Ink shop", parent="willowwake"))
    for key, a, b, time in (("home", "shop", "willowwake", 10),
                            ("lane", "willowwake", "shop", 10),
                            ("up", "white-ox", "yard", 5),
                            ("down", "yard", "white-ox", 5)):
        c.atlas.add_route(key, Route(a, b, duration=time))
    for body, name, place in (
            ("pupil", "Song Rui", "shop"), ("seller", "Mr Gan", "shop"),
            ("aunt", "Aunt Yuan", "shop"), ("cook", "Wen", "willowwake"),
            ("cousin", "Sweet Pea", "yard"), ("teacher", "Teacher Fang", "yard"),
            ("other", "Nine", "yard")):
        c.people.add_person(body, Person(name), Body("Human", senses=("sight", "hearing")),
                            place=place)
    c.markets.register("staff", Ware("Ash staff", "Two white knots", "shop", "aunt", "aunt"),
                       "Aunt Yuan has come for her brush.")
    c.markets.register("parcel", Ware("Wrapped block", "Black seal intact", "shop",
                                      "seller", "seller"), "The ink seller needs a second opinion.")
    c.keeping.entrust("staff", "aunt", "pupil", terms="Practice and travel until sundown.",
                      before=DAY + 1080)
    c.keeping.entrust("parcel", "seller", "pupil", terms="Bring the block back unopened.",
                      before=NOON)
    c.scenes.say("promise", "seller", "parcel", "Back in my hand before noon tomorrow, please.",
                 source="Mr Gan", to=("pupil",))
    c.establish("block", "The ink seller owes a printer six impressions before the paper dries.")
    c.tell("seller", "printer", "Her order", "Six impressions before the paper dries.")
    _leg(c, "home")
    c.advance(DAY + 480 - c.now)
    return c


def willow_day():
    """Standing directions cover the first demonstration. Stop at the invitation."""
    c = _yesterday()
    c.markets.fund("pupil", 32, "Eight evenings of cleaning brushes.")
    c.services.set("bowl", Service("willowwake", "Ordinary noodles", 3, provider="cook"),
                   reason="Today's price on the shutter.")
    c.markets.register("blade", Ware("Willow blade", "Blunt, ends wrapped", "yard",
                                     "cousin", "cousin"), "The spare for the second demonstration.")
    c.martial.teach("flag", Art("Shuttered Ferry", "Pass a closure down a line",
                    "Drop the heel", "Fold two hands", "Call across moving decks",
                    "Visible through spray", "Different on the opposite bank"),
                    origin="When the old crossing shut for a month.")
    c.martial.teach("heel", Art("The Flag Goes Under", "Clear a crowded deck",
                    "A short turn under load", "Pivot at the heel", "Enter under a single blade",
                    "Little room needed", "Requires a planted heel"),
                    parent="flag", origin="Fang's change of footing.")
    c.tell("cousin", "heel", "Father, the old ferryman", "Two folds meant no crossing today.")
    c.intervals.schedule("first", Turning("sky", DAY + 540, "Flag school", "Who came?"))
    c.intervals.schedule("print", Turning("sky", NOON, "Printer due", "Does Gan have his block?"))
    c.directions.plan("morning", "pupil", (
        Clause("act", "Buy noodles."), Clause("act", "Catch the half-past boat if possible."),
        Clause("act", "Watch the first demonstration."),
        Clause("act", "Come back in time for the errand.")),
        limits="Spectator only. Decide again if the crossing changes.")
    c.markets.buy("bowl", "pupil", "cook")
    c.advance(10)
    c.directions.settle("morning", outcome="One bowl, three coppers.")
    _leg(c, "ferry", ferry=True)
    c.directions.settle("morning", outcome="At White Ox with staff and parcel.")
    _leg(c, "up")
    c.intervals.begin("watch", "pupil", until=DAY + 560, activity="Watch from the sill.",
                      limits="Through the first demonstration.", interrupt_for="An invitation.")
    for point in c.intervals.walk():
        if "first" in point.due:
            c.intervals.resolve("first", "Rui arrived ten minutes early. Fang begins on time.")
            c.martial.demonstrate("teacher", "heel", "Carries Nine on one shoulder through the turn.",
                                  level="Expert", witnesses=("pupil", "cousin"))
            c.tell("pupil", "heel", "From the sill",
                   "Fang's heel turns under Nine's weight. The hands fold twice.")
    c.intervals.end(reason="The first demonstration has finished.")
    c.directions.settle("morning", outcome="Saw the heel turn from the sill.")
    c.reserves.set("pupil", "legs", Reserve(4, 4, 1),
                   reason="Four supported turns from rest in the ropewalk yard.")
    c.social.propose("second", "cousin", ("cousin", "pupil", "teacher"),
                     "One public pass with the spare wooden blade, then put it back.")
    c.social.answer("second", "cousin", "accept")
    c.scenes.say("offer", "cousin", "second", INVITATION, source="Sweet Pea", to=("pupil",))
    c.scenes.pause("pupil", "Nine has left a footprint on the teacher’s shoulder. Your cousin "
                   "holds out a wooden blade. The next ferry leaves at half past.",
                   location=YARD, company=(("cousin", "Sweet Pea"), ("teacher", "Teacher Fang")),
                   last="second")
    return c


def _choice(c):
    here = c.scenes.resume("pupil")
    if (not here.last or here.last.statement != INVITATION or here.local != DAY + 560
            or len(c.social.answers("second")) != 1 or not c.directions.pending("morning")):
        raise ValueError("recover the unanswered invitation")
    c.directions.ready("morning")
    for key in PACK:
        c.markets._held(key, "pupil")
    for who in ("cousin", "teacher", "pupil"):
        c.harvest._present(who, "yard")


def decline(c):
    """The player declines. Nine is free to accept in their place."""
    _choice(c)
    c.harvest._present("other", "yard")
    for body in ("pupil", "teacher", "cousin"):
        c.scenes._listener(body, "hearing")
    c.scenes.unused("no", "nine")
    c.keeping.preview("pupil", _plan(c, "down", False), PACK)
    c.social.answer("second", "pupil", "decline")
    c.scenes.say("no", "pupil", "second", "My eyebrows have another engagement.",
                 source="Rui", to=("cousin",))
    c.scenes.say("nine", "other", "second", "I'll do it if you carry me back as well.",
                 source="Nine", to=("cousin", "teacher"), witnesses=("pupil",))
    return _walk_down(c)


def after_refusal(c):
    """Rui can still return as planned if Fang declines the request."""
    stop = c.scenes.resume("pupil")
    if (not stop.last or stop.last.statement != c.scenes.speech("answer").words
            or c.social.agreed("second") or stop.local != DAY + 560):
        raise ValueError("recover Fang's refusal")
    c.directions.ready("morning")
    return _walk_down(c)


def _walk_down(c):
    _leg(c, "down")
    return c.scenes.pause("pupil", "A gull tugs at the mooring rope.",
                          location="White Ox Landing", awaiting="The board says half past.")


def cross_back(c):
    """Use the standing direction only while the ordinary crossing is still available."""
    here = c.scenes.resume("pupil")
    if c.atlas.position("pupil") != "white-ox" or here.local != DAY + 565:
        raise ValueError("recover the original walk down to the landing")
    c.directions.ready("morning")
    _leg(c, "ferry-return", ferry=True)
    c.directions.settle("morning", outcome="Back at the south landing with time to spare.")
    return c.scenes.pause("pupil", "At the top of the gangplank you still have Aunt Yuan’s staff "
                          "and the wrapped block. The ink shop is ten minutes up the lane.",
                          location=SOUTH, awaiting="Mr Gan wants the block back before noon.")


def deliver(c):
    """After an explicit instruction to go to the ink shop and hand the block back."""
    c.scenes.resume("pupil")
    if c.atlas.position("pupil") != "willowwake" or c.atlas.position("seller") != "shop":
        raise ValueError("find the recipient and a route first")
    c.harvest._present("seller", "shop")
    c.scenes._listener("pupil", "hearing")
    parcel = c.keeping.current("parcel")
    if not parcel or parcel.owner != c.people.owner("seller"):
        raise ValueError("the intended recipient has changed")
    c.scenes.unused("thanks")
    _leg(c, "lane")
    received = c.keeping.restore("parcel", "pupil", "seller", evidence="Gan signs the wrapper.")
    c.scenes.say("thanks", "seller", "parcel", "Good. Would you hold the paper for me?",
                 source="Mr Gan", to=("pupil",))
    c.scenes.pause("pupil", "Mr Gan sets the block on a square of felt without breaking the seal.",
                   location="The ink shop", company=(("seller", "Mr Gan"),), last="parcel")
    return received


def stay(c, *, teacher_agrees):
    """A request to take part gives Fang a decision of her own."""
    if type(teacher_agrees) is not bool:
        raise TypeError("resolve the teacher's answer")
    _choice(c)
    c.scenes.unused("request", "answer")
    for body in ("pupil", "teacher", "cousin"):
        c.scenes._listener(body, "hearing")
    if teacher_agrees:
        blade = c.markets._held("blade", "cousin")
        if (c.keeping.current("blade") or c.markets.listing("blade")
                or blade.owner != c.people.owner("cousin")):
            raise ValueError("the blade is unavailable")
    c.social.answer("second", "pupil", "accept")
    c.social.answer("second", "teacher", "accept" if teacher_agrees else "decline")
    c.scenes.say("request", "pupil", "second", "Just one pass. Is that all right, Teacher?",
                 source="Rui", to=("cousin", "teacher"))
    if c.social.agreed("second"):
        c.directions.cancel("morning", reason="Rui has chosen a later boat.")
        c.keeping.entrust("blade", "cousin", "pupil", terms=c.social.proposal("second").terms)
        line = "Show me how you intend to take the weight off that heel."
    else:
        line = "Not today. Nine has already paid for this turn with two hours at the wash tub."
    c.scenes.say("answer", "teacher", "second", line, source="Teacher Fang", to=("pupil", "cousin"))
    return c.scenes.pause("pupil", "Beyond the yard the boatman shakes out the sail.",
                          location=YARD, company=(("teacher", "Teacher Fang"),), last="second")


def south_bank():
    c = willow_day()
    decline(c)
    cross_back(c)
    return c


def ink_shop():
    c = south_bank()
    deliver(c)
    return c


def closed_ferry():
    c = willow_day()
    decline(c)
    for route in ("ferry", "ferry-return"):
        c.atlas.set_route_conditions(route, closed=True, reason="The flood has lifted the north pin.")
    c.tell("pupil", "flood", "The crew", "Stand well back. Both boats have stopped.")
    c.directions.cancel("morning", reason="The crossing has shut.")
    c.scenes.pause("pupil", "The plank flies up. On the far bank people are still queuing.",
                   location="White Ox Landing", last="flood")
    return c


def second_flag():
    c = willow_day()
    stay(c, teacher_agrees=True)
    return c

def one_pass(c, *, face=None):
    """Only if Rui decides to try the planted turn against the agreed light weight."""
    here = c.scenes.resume("pupil")
    if (not c.social.agreed("second") or here.local != DAY + 560
            or c.atlas.position("pupil") != "yard" or not c.keeping.current("blade")):
        raise ValueError("recover the agreed pass before the demonstration")
    for body in ("pupil", "teacher", "cousin"):
        c.harvest._present(body, "yard")
    c.markets._held("blade", "pupil")
    if c.keeping.current("blade").owner != c.people.owner("cousin"):
        raise ValueError("the lender has changed")
    c.scenes._listener("pupil", "hearing")
    c.scenes.unused("lesson")
    c.endurance.require("pupil", "pivot")
    c.reserves.check("pupil", {"legs": 1})
    if c.intervals.intersections(10)[0] < 10:
        raise ValueError("consider the interruption first")
    if face is not None and (type(face) is not int or not 1 <= face <= 20):
        raise ValueError("supply a legal face")
    measure = "Turn and recover on the painted line"
    c.training.begin("weight", "pupil", "Find the instant the heel can lift.")
    c.standards.test("line", "weight", measure, target=3, rhythms=("slow", "quick"),
                     source="Rui's own test from the ropewalk.")
    c.rulings.frame("turn", "pupil", measure, scale="One supported pass at walking speed.",
                    stake="Keep the painted line under the returning foot.",
                    difficulty=13, obstacle="A shifting load at the end of a long blade.",
                    terms=(Factor("skill", 1, "Basic returns at the ropewalk"),),
                    partial="The turn works but the returning foot lands wide.",
                    danger="The blade can drop onto the practice mat.")
    c.reserves.spend("pupil", {"legs": 1}, reason="Take the offered weight.")
    result = c.rulings.draw("turn", face=face)
    detail = {
        "Critical Failure": "The blade drops on the mat. Your cousin catches your elbow.",
        "Failure": "You step out before your heel comes round.",
        "Partial Success": "The heel comes round. Your foot lands outside the paint.",
        "Success": "Your heel lands on the paint.",
        "Strong Success": "You return on the line without disturbing the blade.",
        "Exceptional Success": "You turn, land on the line and pass the weight back in one motion.",
    }[result.outcome]
    c.advance(10)
    c.rulings.settle("turn", detail)
    c.training.record("weight", "One public pass and Fang's correction.", spent=10,
                      conditions="A walking pace with light pressure.", guidance="Teacher Fang")
    c.standards.observe("weight", measure, (Repetition("slow", result.success),),
                        source="The mark on the mat.")
    c.martial.demonstrate("pupil", "heel", detail, witnesses=("cousin", "teacher"))
    c.keeping.restore("blade", "pupil", "cousin", evidence="Sweet Pea puts it away.")
    c.tell("pupil", "heel", "At the painted line", detail)
    c.scenes.say("lesson", "teacher", "heel", "Which part of that did you feel first?",
                 source="Teacher Fang", to=("pupil",))
    c.scenes.pause("pupil", detail + " The half-past bell rings below the yard.",
                   location=YARD, last="heel", awaiting="The timetable lists a ten o’clock crossing.")
    return result
