"""XVI.8–9. A guard's pay and a letter beside a sealed door."""

from .chronicle import Chronicle
from .geography import Place
from .harvest import Crop
from .identity import Body, Person
from .intervals import Turning


DAY = 1440


def seven_lamps():
    c = Chronicle()
    c.add_world("snow")
    c.atlas.add_place("inner", Place("snow", "Reading room"))
    c.atlas.add_place("outer", Place("snow", "Doorstep"))
    for key, name, place, want in (
        ("reader", "Wu", "inner", "Read the seven disputed verses."),
        ("guard", "Sparrow", "outer", "Pay back a bowl of oil."),
        ("scribe", "Master Ta", "outer", "Revise the fourth verse."),
    ):
        c.people.add_person(key, Person(name, development=want),
                            Body("Human", senses=("sight", "hearing")), place=place)
    c.markets.fund("allowance", 14, "Wu sets aside two coppers per lamp.")
    c.harvest.reap("rice", Crop("Rice cakes", "packet", "inner", "reader", 1, 7, "Nephews",
                                "The kitchen", "Wu", "Board", "Wu"))
    c.training.begin("verses", "reader", "Try each verse against the sound of falling snow.")
    c.intervals.schedule("lamp", Turning("snow", DAY, "The wick needs dressing",
                         "Can Sparrow supply the next watch and collect the fee?", DAY, 7 * DAY))
    c.intervals.schedule("paper", Turning("snow", 3 * DAY, "Ta reaches the fourth verse",
                         "Does he still want to change the line?"))
    c.establish("oil", "On the first night the guard has borrowed oil from her sister.")
    c.tell("reader", "terms", "Sparrow", "Seven nights, two coppers each. Knock if you're cold.")
    c.tell("reader", "door", "A pin of light", "A wick flickers under the lintel.")
    return c


def shut(c):
    c.harvest._present("reader", "inner")
    if c.reading("snow") != 0:
        raise ValueError("check the new hour and the remaining supplies")
    return c.intervals.begin("week", "reader", 7 * DAY, activity="Study one verse each night",
                             limits="Six hours of work, food and sleep each day",
                             interrupt_for="A failed watch or a request to leave")


def read_until(c, day=7):
    """Settle only complete days. A knock interrupts before any unauthorised new fee."""
    i = c.intervals
    if i.current() != i.span("week") or type(day) is not int or not 1 <= day <= 7:
        raise ValueError("use a day of this reading week")
    c.harvest._present("reader", "inner")
    for point in i.walk(until=day * DAY):
        if set(point.due) - {"lamp", "paper"}:
            return i.current()
        if "paper" in point.due:
            if all(c.people.experience(who).state == "active"
                   and c.people.mind(who).can_direct(who) and c.atlas.position(who) == "outer"
                   for who in ("scribe", "guard")):
                c.letters.write("slip", "scribe", "verse", "Try singing the fourth line twice.",
                                source="Ta at the door")
                c.letters.hand_over("slip", "guard")
                i.resolve("paper", "Ta leaves a folded note with Sparrow.")
            else:
                i.resolve("paper", "The two miss each other.")
        if "lamp" in point.due:
            if (c.harvest.available("rice") < 1 or c.training.available("verses") < 360
                    or c.training.blockers("verses")):
                return i.current()
            c.harvest.use("rice", 1, reason="Wu eats the day's packet.")
            c.training.record("verses", "Try the syllables against the snow.", spent=360,
                              conditions="One lamp and an uninterrupted watch.")
            if (c.atlas.position("guard") == "outer" and c.people.mind("guard").can_direct("guard")
                    and c.people.experience("guard").state == "active"
                    and c.markets.spendable("allowance") >= 2):
                c.markets.pay("allowance", "guard", 2, "One watch.")
                i.resolve("lamp", "Sparrow tends the wick and takes two coppers.")
            else:
                i.resolve("lamp", "The watch cannot continue on the same terms.",
                          interrupt="Check the cold at the door.")
                c.tell("reader", "door", "The slit", "The light under the door goes out.")
    if c.reading("snow") == 7 * DAY and not i.current().paused:
        return i.end("Wu has tried each verse once.")
    return i.current()
