"""The square seal. One minute of testimony across a closed Court road."""

from fractions import Fraction

from .chronicle import Chronicle
from .cosmology import WorldProfile
from .era_scale import ANCHORS, YEAR
from .gates import Gate
from .geography import Place
from .history import LivedSpan
from .identity import Body, Person
from .intervals import Turning
from .routes import Passage

LOCATION = "Willowwake · The old luggage window"
COMPANY = (("pan", "Aunt Pan"), ("ma", "Instructor Ma"))
ROAD = "Last public Court connection"
YEARS = ANCHORS[ROAD]
RATE = Fraction(30, YEARS)


def _person(c, key, name, place, age, rank=0):
    c.people.add_person(key, Person(name, homes=(place,)),
                        Body("Human", senses=("sight", "hearing")), place=place)
    c.longevity.register(key, age, reason="Birth register and witness")
    c.progression.establish(key, rank, basis="Present condition on arrival")


def _past(c):
    c.add_world("sky")
    c.cosmos.reed_sky("sky")
    c.history.reed_sky("sky", opening=YEARS * YEAR)
    c.add_world("west", RATE, parent="sky")
    c.cosmos.chart("west", WorldProfile("The western wing", "A Court luggage office",
                   "Farms and a spring beyond the service rooms"), parent="sky",
                   reason="The lintel kept the seal but lost the public road.")
    c.atlas.add_place("willowwake", Place("sky", "Willowwake"))
    c.atlas.add_place("desk", Place("west", "The far desk"))
    _person(c, "clerk", "Clerk Su", "desk", 21)
    c.establish("road", "The last public cart on this reach turned back.")
    c.history.record("road", "sky", place="willowwake", anchor=ROAD, source="Last toll return")
    c.establish("seal", "Su sealed a register of intended guests. No attendance was taken.")
    c.history.record("seal", "west", place="desk", source="Counterfoil on the far desk")
    c.history.witness("seal", "clerk", "I pressed the square seal across the cords myself.",
                      evidence="The desk and the stamp were in Su's charge.")
    c.history.begin_years("service", "clerk", 30, activity="Serve in the sheltered valley",
                          limits="The families supply food and take turns at the desk.",
                          interrupt_for="The public road reopening")
    c.history.review(proceed=True)
    c.intervals.end("The luggage bell sounds for the first time in thirty winters.")


def _witnesses(c):
    _person(c, "yan", "Yan", "willowwake", 18)
    _person(c, "pan", "Aunt Pan", "willowwake", 62)
    _person(c, "ma", "Instructor Ma", "willowwake", 250, 4)
    for key, anchor, fact in (
        ("well", "First dependable restored district well", "The restored district well held."),
        ("ash", "Ash Rains", "Ash settled in the ferry house gutters."),
        ("treaty", "Treaty of Open Ferries", "The ferry treaty was ratified."),
    ):
        c.establish(key, fact)
        c.history.record(key, "sky", anchor=anchor, source="The reach annals")
    c.history.witness("well", "ma", "We passed a full dipper from hand to hand.",
                      spans=(LivedSpan(234, 234, "A life on the Long Loom"),),
                      evidence="Ma worked in the well crew at sixteen.")
    c.history.witness("treaty", "pan", "I climbed the fence to see the ferries.",
                      spans=(LivedSpan(50, 50, "The family ferry register"),),
                      evidence="Pan watched the boats at twelve.")
    c.tell("pan", "ash", "Pan’s father", "I brushed ash off the tile above the pantry.")
    c.tell("yan", "refund", "The inn receipt", "Room six. Lodging returned in full.")


def _speak(c, subject, words):
    c.gates.send("reply", "clerk", "yan", words, subject=subject,
                 source="Clerk Su", sense="hearing", mode="voice")


def square_seal():
    """No choice has yet been made about which record to consult."""
    c = Chronicle()
    _past(c)
    _witnesses(c)
    c.advance(9 * 60)
    for key, start, end in (("ask", "willowwake", "desk"), ("reply", "desk", "willowwake")):
        a, b = (c.atlas.place(p).world for p in (start, end))
        c.link(key, Passage(a, b, first_opening=c.now, opening_duration=73))
        c.gates.open(key, Gate(start, end, ("voice",), 1 if key == "ask" else 2),
                     reason="The old voice tube carries one question and one answer after the call.")
    c.intervals.schedule("bell", Turning("west", c.reading("west") + 1,
                         "The speaking reed goes dry.", "What reached the other side?"))
    _speak(c, "window", "I can read you one thing. The guest list or the luggage marks?")
    c.scenes.pause("yan", "A voice rises from the brass tube. The clerk who sealed your "
                   "ancestor’s guest list is still at his desk. Your family has kept a receipt "
                   "for a full refund on room six. The water in the speaking reed is falling.",
                   location=LOCATION, company=COMPANY, last="window",
                   awaiting="What do you ask him?")
    return c


def ask_clerk(c, record):
    """Two possible questions at the opening. The clerk has time to check one book."""
    texts = {
        "list": ("Who is listed for room six?",
                 "Shen of the Two Oars, room six. I sealed the list before the ferry left."),
        "marks": ("Where did the baggage go?",
                  "One oilskin roll, two oars burned into the handle. Sent back to the boat."),
    }
    if record not in texts or c.scenes.resume("yan").last is None:
        raise ValueError("choose a record at the speaking reed")
    question, reply = texts[record]
    if (c.intervals.current() or c.gates.history("ask") or c.ratio("sky", "west") != RATE
            or c.intervals.intersections(c.reference_duration("sky", 73))[1] != ("bell",)
            or c.intervals.next_at("bell") != c.reading("west") + 1):
        raise ValueError("return to the unanswered opening")
    for key in ("ask", "reply"):
        trip = c.gates.preview(key, "voice")
        if trip is None or trip.entry != c.now:
            raise ValueError("the speaking reed has gone dry")
    c.gates.send("ask", "yan", "clerk", question, subject="request", source="Yan",
                 sense="hearing", mode="voice")
    c.intervals.begin("listen", "yan", c.reading("sky") + 90,
                      activity="Listen through the speaking reed", limits="Stay at the window",
                      interrupt_for="The bell or a loss of contact")
    # Su takes half a local minute to consult the book. The far clock owns the bell.
    c.intervals.step(until=c.reading("sky") + Fraction(1, 2) / RATE)
    _speak(c, record, reply)
    c.history.review(proceed=True)
    c.intervals.resolve("bell", "The clerk's reply came through before the reed ran dry.")
    c.intervals.end("The window has fallen silent.")
    return c.scenes.pause("yan", "Pan turns the receipt over. On the back, in a different "
                          "hand, someone has drawn a second boat.", location=LOCATION,
                          company=COMPANY, last=record,
                          awaiting="Ma asks, ‘What can we say for certain?’")
