"""XVI.5. A price condition, a counteroffer and a reason to stop before noon."""

from .chronicle import Chronicle
from .directions import Clause
from .geography import Place
from .identity import Body, Person
from .intervals import Turning
from .markets import Ware


def crooked_hinge():
    c = Chronicle()
    c.add_world("town", reading=615)
    c.atlas.add_place("gate", Place("town", "The pawnshop gate"))
    for who, name in (("worker", "Ai"), ("owner", "Auntie Gou")):
        c.people.add_person(who, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="gate")
    c.markets.fund("owner", 13, "Morning till")
    c.markets.register("door", Ware("Door", "Loose pin", "gate", "owner", "owner"),
                       "The pawnbroker's outer door.")
    c.social.propose("six", "worker", ("worker", "owner"),
                     "Six copper for the work through noon. No materials included.")
    c.social.answer("six", "worker", "accept")
    c.directions.plan("job", "worker", (
        Clause("quote", "Six till noon, Auntie. Will that do?", "owner"),
        Clause("act", "Fit the hinge until noon.", agreement="six")),
        limits="Stop before any new expense.", intention="Save the wages for a birthday.")
    c.directions.speak("job", "price", "hinge", source="Ai", about=("wages",))
    c.establish("reason", "Gou is saving seven copper for a roof tile.")
    c.tell("worker", "gate", "The frame", "The loose pin slides all the way out.")
    return c


def bargain(c, *, agree):
    """The keeper resolves Gou's answer. Five leaves the worker free to decide."""
    if type(agree) is not bool or len(c.social.answers("six")) != 1:
        raise ValueError("settle this offer once")
    c.scenes.say("terms", "owner", "hinge", "Six, then." if agree else "Five, and I make tea.",
                 source="Auntie Gou", to=("worker",), about=("wages",))
    c.social.answer("six", "owner", "accept" if agree else "decline")


def fit(c, *, cracked):
    """After acceptance, resolve one uninterrupted stretch of an ordinary fitting."""
    c.directions.ready("job")
    door = c.markets._held("door", "owner")
    if (door.place != "gate" or door.condition != "Loose pin"
            or type(cracked) is not bool or c.reading("town") != 615 or c.intervals.current()
            or c.atlas.position("worker") != "gate" or c.markets.spendable("owner") < 6
            or c.intervals.due() or c.markets.bids("door")):
        raise ValueError("resolve the changed work and terms first")
    i = c.intervals
    if "paint" in i._turnings:
        raise ValueError("a prior inspection already exists")
    i.begin("fitting", "worker", 720, activity="Clean the hinge and seat a new pin",
            limits=c.directions.order("job").limits, interrupt_for="A purchase or a hazard")
    i.schedule("paint", Turning("town", 660, "The last paint comes off", "Is the frame sound?"))
    for point in i.walk():
        if "paint" in point.due:
            if cracked:
                c.markets.mend("door", "owner", "Bare frame, split at the hinge", "Paint removed")
                i.resolve("paint", "Split timber", interrupt="Cost of timber")
                c.tell("worker", "hinge", "Gou", "Two copper for a new piece. Whose two?")
                return c.scenes.pause("worker", "The bare wood opens in a long thin split.",
                                      location="The pawnshop gate", last="hinge")
            i.resolve("paint", "Sound wood.")
        if i.due():
            return point  # An additional cause in a continuing game needs a ruling.
    i.end("Noon.")
    c.markets.mend("door", "owner", "Swings freely", "Ai seated the pin.")
    c.markets.pay("owner", "worker", 6, "The morning fitting.")
    c.directions.settle("job", outcome="Fitted and paid.")
    return c.scenes.pause("worker", "The door swings silently. Six copper lie in your palm.",
                          location="The pawnshop gate")
