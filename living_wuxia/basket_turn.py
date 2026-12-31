"""XVI.7. The failed turn that a classmate spent two years learning."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .intervals import Turning
from .reserves import Reserve
from .routines import Routine
from .services import Service


def basket_turn():
    c = Chronicle()
    c.add_world("pass", reading=420)
    c.atlas.add_place("court", Place("pass", "The escort's courtyard"))
    for key, name, aim in (("pupil", "Saffron", "Keep my passengers standing."),
                           ("guide", "Master Te", "Retire to the western ford."),
                           ("friend", "Eleven", "Win a place at the front of the caravan.")):
        c.people.add_person(key, Person(name, development=aim),
                            Body("Human", senses=("sight", "touch", "hearing")), place="court")
    c.reserves.set("pupil", "stamina", Reserve(12, 12, 12), reason="After breakfast.")
    c.calendar.add("escort", Routine("pass", "Teach the turn", 420, 10, place="court"))
    c.services.set("lesson", Service("court", "A heel turn", provider="guide", hours=("escort",)),
                   reason="Te must meet a caravan at the bell.")
    c.training.begin("heel", "pupil", "Turn without brushing a passenger",
                     steps=("Still basket", "Moving cart"))
    c.intervals.schedule("bell", Turning("pass", 430, "The caravan bell",
                                        "How did the first turn go?"))
    c.intervals.schedule("water", Turning("pass", 450, "Water break",
                                         "What held up across the repetitions?"))
    c.establish("buckle", "Te still keeps the broken brass buckle from his passenger's strap.")
    c.tell("pupil", "heel", "Master Te", "Set the basket of eggs behind your heel.")
    c.tell("pupil", "heel", "Eleven", "Mine took two years. How do you like your eggs?")
    return c


def first(c):
    """One authorised half hour. Stop after the first wobble."""
    i = c.intervals
    c.harvest._present("pupil", "court")
    if (not c.services.quote("lesson").possible or c.reading("pass") != 420
            or i.next_at("bell") != 430 or i.due() or c.training.blockers("heel")):
        raise ValueError("arrange another lesson")
    c.reserves.check("pupil", {"stamina": 3})
    i.begin("turn", "pupil", 450, activity="Try Te's turn", limits="Stay within safe effort",
            interrupt_for="The first important correction")
    point = i.step()
    if "bell" not in point.due:
        return point
    c.reserves.spend("pupil", {"stamina": 3}, reason="First turn and recovery of balance.")
    c.training.record("heel", "Recover the basket.", spent=6, conditions="Still load on stone.",
                      guidance="Master Te", interruption="The class bell.")
    c.tell("pupil", "heel", "The handle", "The wicker catches your cuff before the first step.")
    i.resolve("bell", "Te is due at the caravan.", interrupt="Change the next attempt?")
    return point


def repeat(c):
    """After Saffron asks and Eleven agrees to help. Four useful trials, then rest."""
    i = c.intervals
    for who in ("friend", "pupil"):
        c.harvest._present(who, "court")
    if (i.current() != i.span("turn") or not i.current().paused or c.reading("pass") != 430
            or c.training.blockers("heel") or "Still basket" not in c.training.get("heel").remaining
            or i.next_at("water") != 450):
        raise ValueError("review the next lesson first")
    c.reserves.check("pupil", {"stamina": 5})
    i.resume("Try Eleven's chalk mark, then take water.")
    point = i.step()
    if "water" not in point.due:
        return point
    c.reserves.spend("pupil", {"stamina": 5}, reason="Four turns with the still load.")
    c.training.record("heel", "Four turns over a chalk mark.", spent=14,
                      conditions="Same floor. Basket stays still.",
                      guidance="Eleven", completed=("Still basket",))
    c.reserves.recover("pupil", "stamina", 2, reason="Six minutes of water and shade.")
    c.tell("pupil", "heel", "Eleven", "All eggs accounted for. Now try that on a cart.")
    i.resolve("water", "All four clear. The cart is still untried.")
    if not i.due():
        i.end("The agreed half hour is up.")
    return point
