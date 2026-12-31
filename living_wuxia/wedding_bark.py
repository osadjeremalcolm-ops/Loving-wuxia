"""XV.4 and XV.11. The invitation is personal. The right to make copies is disputed."""

from .chronicle import Chronicle
from .expeditions import Manifest, Traveller, Trek
from .geography import Place, Route
from .identity import Body, Person


def wedding_bark() -> Chronicle:
    c = Chronicle()
    c.add_world("hills")
    for key, place in (("fork", "Third fork"), ("court", "The yellow courtyard"),
                       ("pass", "Needle Pass")):
        c.atlas.add_place(key, Place("hills", place))
    c.atlas.add_route("orchard", Route("fork", "court", duration=30))
    c.atlas.add_route("ascent", Route("fork", "pass", duration=75))
    c.atlas.add_route("descent", Route("pass", "court", duration=50))
    for who, name, place in (("scholar", "Tao", "fork"), ("leader", "Mai", "fork"),
                              ("host", "Ninth Uncle", "court")):
        c.people.add_person(who, Person(name), Body("Human", senses=("sight",)), place=place)
    c.social.propose("help", "leader", ("scholar", "leader"),
                     "Mai carries the packet unopened until the household receives it.")
    for who in ("scholar", "leader"):
        c.social.answer("help", who, "accept")
    e = c.expeditions
    e.organise("tree", Trek("Find the last bark impression.", "At the yellow courtyard.",
                            "Take a letter down in person."))
    e.join("tree", "scholar", Traveller("Attend the wedding.", "No copies without leave."))
    e.join("tree", "leader", Traveller("Find the seller.", "Leave before snow.", agreement="help"))
    c.letters.write("packet", "scholar", "bark", "May I take an impression of the wedding tree?",
                    source="Tao's own brush", carrier="leader")
    c.establish("vow", "The family knows the tree is alive. It chooses a new name at every wedding.")
    c.tell("scholar", "invite", "A yellow invitation", "Bring the first two rubbings. Come alone.")
    c.tell("scholar", "plan", "Mai", "I can call at the pass first and bring your letter down.")
    return c


def part(c):
    return c.expeditions.cross("tree", Manifest("orchard", ("scholar",)),
                               Manifest("ascent", ("leader",)), reason="Two errands before the wine.")


def deliver(c):
    c.harvest._present("host", "court")
    if c.letters.carrier("packet") != "leader":
        raise ValueError("Mai must still have the packet")
    c.expeditions.cross("tree", Manifest("descent", ("leader",)), reason="Mai comes to the gate.")
    return c.letters.deliver("packet", ("host",))
