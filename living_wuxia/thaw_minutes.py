"""XIV.2–4. The founder has shed nine tears, each of which freezes in one minute."""

from .chronicle import Chronicle
from .courts import Polity
from .geography import Place
from .identity import Body, Person
from .institutions import Institution


def thaw_minutes() -> Chronicle:
    c = Chronicle()
    c.add_world("snow")
    c.atlas.add_place("seat", Place("snow", "The chair of summer glass"))
    for key, name in (("queen", "Lady of the High Lakes"), ("reader", "Huan"),
                      ("heir", "Bai"), ("warden", "Che"), ("minister", "Aunt Qi")):
        c.people.add_person(key, Person(name), Body("Human", senses=("hearing",)), place="seat")
    i = c.institutions
    i.found("sleep", Institution(
        "The Principality of Long Sleep", "A council between wakings", "seat",
        "Keep the lakes above the plain.", "Salt from the dry shore", "Glacial towns",
        "Every waking the council must render its account."), founder="minister",
        powers=("appoint", "recognise"), reason="The council convenes.")
    i.grant("sleep", "queen", "founder", by="minister", powers=("crown", "teach"),
            reason="The plain petitions her for one more century.")
    i.grant("sleep", "reader", "extractor", by="minister", powers=("read",),
            reason="A competition to read aloud in a blizzard.")
    c.courts.charter("sleep", Polity(
        "The old queen keeps the lakes from falling.", "Readers summarise the public petitions.",
        "An account of the century can take years to hear.", "The council serves during sleep."))
    c.courts.recognise("sleep", "queen", by="minister", reason="The salt passes into her hand.")
    c.letters.write("lesson", "minister", "lesson", "Teach a second keeper before the next sleep.",
                    source="The salt council", carrier="reader")
    c.letters.write("water", "warden", "water",
                    "I lifted the cold law at the high spring. The ice still held. Try the lower?",
                    source="Che's winter log", carrier="reader")
    c.letters.write("release", "heir", "release", "I want my river boat back. I want to go home.",
                    source="Bai's own petition", carrier="reader")
    c.establish("ice", "The upper glacier now rests on a shelf of its own making.")
    c.tell("reader", "audience", "The last extractor",
           "You have nine minutes. Six for the winter log. Four for the council. Three for Bai.")
    c.tell("reader", "choice", "Bai", "I have the shortest petition. Does that count for anything?")
    c.tell("reader", "choice", "The queen", "Before you begin, tell me who chose the order.")
    return c


def read_aloud(c, paper):
    """An uninterrupted full reading, with the last words audible at the boundary."""
    duration = {"water": 6, "lesson": 4, "release": 3}[paper]
    c.institutions.require("sleep", "reader", "read")
    if (c.reading("snow") + duration > 9 or c.letters.carrier(paper) != "reader"
            or c.letters.recipients(paper)):
        raise ValueError("choose a remaining extract that fits")
    c.letters._meeting("reader", "seat", readers=("queen",))
    c.advance(c.reference_duration("snow", duration))
    delivery = c.letters.deliver(paper, ("queen",), place="seat")
    if c.reading("snow") == 9:
        c.people.set_state("queen", "dormant", reason="The last tear turns to ice.")
    return delivery
