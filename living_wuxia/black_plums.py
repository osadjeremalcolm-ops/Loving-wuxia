"""XV.13. A map can be perfectly copied and badly read."""

from .chronicle import Chronicle
from .geography import Conditions, Place, Route
from .identity import Body, Person
from .surveys import Strip


def black_plums():
    c = Chronicle()
    c.add_world("slope", reading=360)
    c.atlas.add_place("below", Place("slope", "The fruit market"))
    c.atlas.add_place("above", Place("slope", "Three Hats Monastery"))
    c.atlas.add_route("up", Route("below", "above", duration=95, description="Two white trunks"))
    c.atlas.add_route("down", Route("above", "below", duration=65, description="An edge-on tile"))
    for who, name in (("novice", "Ta"), ("merchant", "Yan"), ("pupil", "Pin")):
        c.people.add_person(who, Person(name), Body("Human", senses=("sight",)), place="below")
    for paper, road, text in (("out", "up", "Take the third opening between two white trunks."),
                              ("back", "down", "Ignore the five trunks. Look for a tile on edge.")):
        c.atlas.report("novice", road, "Ta's autumn walk")
        c.letters.write(paper, "novice", "plums", text, source="The novice's brush")
        c.surveys.draw(paper, road, Strip(
            "First autumn walk", "Lines count sheltered turns", "A break in the ink marks shelter.",
            "The village resets the roof tile each spring."), index=0)
    c.letters.deliver("out", ("merchant",))
    c.surveys.read("out", "merchant", "The ink stops. The path must be gone.",
                   interpreted=Conditions(closed=True))
    c.establish("tile", "The tile stands over a warm pipe installed by the plum growers.")
    c.tell("merchant", "price", "Ta",
           "One basket of plums for the other strip. Unless you've seen the ice on the west trail?")
    return c


def watch_brush(c):
    for who in ("novice", "merchant"):
        c.harvest._present(who, "below")
    return c.surveys.read("out", "merchant", "He leaves dry paper wherever we could shelter.")


def trace_copy(c):
    l = c.letters
    l._meeting("merchant", None, readers=("pupil",))
    l.write("tracing", "merchant", "plums", l.edition("out").statement,
            previous="out", source="Yan's oiled paper")
    c.surveys.copy("tracing")
    l.deliver("tracing", ("pupil",))
    return c.surveys.read("tracing", "pupil", "The third gap is dry enough for two.")
