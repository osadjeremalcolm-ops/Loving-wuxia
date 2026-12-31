"""XVI.6 and 9. A reminder and a match can have different witnesses."""

from .bouts import Terms
from .chronicle import Chronicle
from .geography import Place, Route
from .identity import Body, Person
from .intervals import Turning
from .routines import Routine
from .services import Service
from .workshops import Workshop


def drum_yard():
    """The appointed morning, before the worker decides how much to do."""
    c = Chronicle()
    c.add_world("canal", reading=540)
    c.atlas.add_place("forge", Place("canal", "The brass shop"))
    c.atlas.add_place("yard", Place("canal", "The drum yard"))
    c.atlas.add_route("bridge", Route("forge", "yard", duration=10))
    c.atlas.add_route("quay", Route("yard", "forge", duration=13))
    for key, name, goal in (
        ("worker", "Wen", "Learn to hang a folding bridge."),
        ("red", "Sister Fu", "Hear my own drum."),
        ("blue", "Chalk", "Win back my good red jacket."),
        ("judge", "Long Shi", "Leave time for the children to play on the skins."),
    ):
        c.people.add_person(key, Person(name, development=goal),
                            Body("Human", senses=("sight", "hearing")),
                            place="forge" if key == "worker" else "yard")
    c.workshops.open("brass", Workshop("forge", "shop", "Screen hinge", "pair", 15,
                     (("turn", 1), ("file", 2)), 8, "Two files, one spindle", "Wen has the key"),
                     reason="A summer order for screens.")
    c.workshops.supply("brass", 8, source="Old stock from the dry shelf.")
    c.calendar.add("drums", Routine("canal", "First hand on the drum", 630, 20, place="yard",
                                   participants=("red", "blue", "judge")))
    c.services.set("floor", Service("yard", "Private yard", provider="judge", hours=("drums",)),
                   reason="The boys have put down the mats.")
    c.bouts.challenge("skin", "red", "blue", Terms(
        "yard", "Reverse last week's defeat.", "Sound the far drum.",
        "Open palm", "Kicking", "Sore shins", "A jacket", "judge"))
    for person in ("red", "blue"):
        c.bouts.answer("skin", person, "accept")
    c.intervals.schedule("match", Turning(
        "canal", 630, "A rematch", "Who came and can they use the yard?"))
    c.establish("edge", "Inside the knot, the blue sash hides a portrait of the drum maker.")
    c.tell("worker", "work", "Old Su", "When you finish the fifth pair, oil the spindle.")
    c.tell("worker", "match", "Sister Fu", "Half past ten. Bring your own ears this time.")
    return c


def morning(c):
    """After an order for two hours of work with the agreed reminder."""
    c.harvest._present("worker", "forge")
    route = c.atlas.plan("forge", "yard", actor="worker")
    date = c.calendar.next("drums")
    if (c.reading("canal") != 540 or date is None or date.start != 630 or not route
            or route.arrival != 550 or c.workshops.blanks("brass") != 8
            or c.intervals.current() is not None or c.intervals.next_at("match") != 630
            or c.intervals.due()):
        raise ValueError("review the changed morning")
    i = c.intervals
    i.begin("hinges", "worker", 660, activity="Fit eight pairs",
            limits="Only the prepared stock", interrupt_for="Time to put tools away")
    leave = date.start - (route.arrival - route.start) - 5
    i.schedule("remind", Turning("canal", leave, "Five minutes to clear up",
                                 "Go now or keep working?"))
    c.workshops.start("first", "brass", 5, reason="Work up to the reminder.")
    return work(c)


def contest(c, *, winner=None):
    """Use at the appointment and again for one possible seven-minute bout."""
    i, b = c.intervals, c.bouts
    if "match" in i.due():
        if winner is not None or c.reading("canal") != 630:
            raise ValueError("establish attendance at the start")
        if (not c.services.quote("floor").possible or not c.social.agreed("bout/skin")
                or any(c.people.experience(who).state != "active"
                       or not any(c.atlas.position(body) == "yard"
                                  for body in c.people.mind(who).focus)
                       for who in ("red", "blue"))):
            return i.resolve("match", "The rematch was called off.")
        b.start("skin", position="Heel to heel between the drums.")
        i.schedule("beat", Turning("canal", 637, "The last rush", "Who reached the drum?"))
        return i.resolve("match", "The opponents took their marks.")
    if "beat" not in i.due() or c.reading("canal") != 637 or winner not in ("red", "blue"):
        raise ValueError("settle the last rush once")
    name = c.people.person(winner).name
    sound = name + " struck the far drum."
    witnesses = ()
    if (c.atlas.position("worker") == "yard" and c.people.experience("worker").state == "active"
            and c.people.mind("worker").can_sense("worker")
            and "sight" in c.people.body("worker").senses):
        witnesses = ("worker",)
    b.exchange("skin", "win", sound, actor=winner, witnesses=witnesses)
    for who in ("judge", "red", "blue", *witnesses):
        c.tell(who, "result", "The far drum", sound)
    return i.resolve("beat", sound)


def work(c):
    """One history in which Fu gets her hand to the far drum first."""
    i = c.intervals
    c.harvest._present("worker", "forge")
    if i.current() != i.span("hinges"):
        raise ValueError("open the morning's order first")
    for point in i.walk():
        if set(point.due) - {"remind", "match", "beat"}:
            return i.current()
        for key in point.due:
            if key == "remind":
                c.workshops.finish("first", finding="Five pairs swing freely.")
                c.tell("worker", "time", "The shop clock", "Quarter past ten. Five pairs done.")
                i.resolve(key, "The file is on its hook.", interrupt="Leave for the drum yard?")
            elif key in ("match", "beat"):
                contest(c, winner="red" if key == "beat" else None)
    if not i.current().paused and c.reading("canal") == 660:
        c.workshops.finish("last", finding="Three more pairs after oiling the spindle.")
        return i.end("The shelf is full.")
    return i.current()


def stay(c):
    """After the player elects to stay at the shop."""
    c.harvest._present("worker", "forge")
    i = c.intervals
    if (i.current() != i.span("hinges") or not i.current().paused or c.reading("canal") != 615
            or c.workshops.blanks("brass") != 3 or i.due()):
        raise ValueError("answer the reminder at the bench")
    c.workshops.start("last", "brass", 3, reason="Stay at the bench.")
    i.resume("Finish all eight pairs.")
    return work(c)


def bring_news(c):
    """Fu can bring the result after work if she chooses to call."""
    if (not c.bouts.get("skin").winner or c.intervals.current() or c.intervals.due()
            or not c.known("red", "result")):
        raise ValueError("settle the competition and the shift first")
    c.harvest._present("red", "yard")
    c.harvest._present("worker", "forge")
    trip = c.atlas.plan("yard", "forge", actor="red")
    if not trip:
        raise ValueError("find a way to the shop")
    c.atlas.travel("red", trip.legs[0])
    c.tell("worker", "result", "Sister Fu", c.known("red", "result")[-1].statement)
