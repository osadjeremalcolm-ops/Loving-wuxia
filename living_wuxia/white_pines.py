"""A winter guest house in the White Pines. No meeting is required in a campaign."""

from .bouts import Terms
from .chronicle import Chronicle
from .culture import Custom
from .geography import Place, Route
from .identity import Body, Community, Person, Practice
from .martial import Art
from .services import Service

PRIZE = "blanket"
PAIRINGS = (("dal", "jisu"), ("jisu", "yun"), ("yun", "dal"))


def white_pines() -> Chronicle:
    """Open before lots. Named entrants have arrived, but a local can still enter."""
    c = Chronicle()
    c.add_world("north", reading=6 * 60)
    a, p, m = c.atlas, c.people, c.martial
    a.add_place("pines", Place("north", "Valley of White Pines"))
    a.add_place("inn", Place("north", "The Last Blanket", parent="pines",
                             landmarks=("Embroidered blanket", "A kettle of turnips")))
    a.add_place("mat", Place("north", "Wrestling court", parent="inn",
                             description="A thick mat with two low lines of wool."))
    a.add_place("pass", Place("north", "Pine Pass", parent="pines"))
    a.add_place("stable", Place("north", "East Stable", parent="pines"))
    for key, origin, destination, duration in (
        ("climb", "mat", "pass", 90), ("descent", "pass", "mat", 60),
        ("east", "pass", "stable", 45), ("west", "stable", "pass", 75),
    ):
        a.add_route(key, Route(origin, destination, duration=duration))
    p.add_community("winter", Community(
        "Murim of the White Pines", places=("inn", "stable"),
        beginnings="A mother went through seven valleys looking for her son.",
        recognition="Answer for a roof, take a watch or ask a host to vouch for you.",
        customs=("One night of food and shelter", "Something useful for a second night"),
        institutions=("Autumn letter", "Winter wrestling yards"),
    ), reason="The last carriers are preparing to leave")
    ordinary = Body("Human", senses=("sight", "hearing", "touch"))

    def resident(key, name, occupation, detail, *, body=ordinary, place="mat"):
        p.add_person(key, Person(name, occupations=(occupation,), familiar_skills=(detail,)),
                     body, place=place)

    resident("keeper", "Han Bora", "Innkeeper", "Turns an old quilt into a new guest book")
    resident("mari", "Seol Mari", "Wrestling teacher", "Remembers a partner's weight in motion")
    resident("im", "Master Im", "Gate warden", "Finds the note of an unfamiliar gate",
             body=Body("Human", senses=ordinary.senses, traits=("open shoulder route",)))
    resident("haejin", "Gwon Haejin", "Winter patrol", "Reads exposed grass above snow",
             place="stable")
    resident("dal", "Dal", "Shepherd", "Recovers footing after a poor start")
    resident("jisu", "Jisu", "Temple runner", "Carries grain up a frozen incline",
             body=Body("Tempered human", senses=ordinary.senses, traits=("refined strength",)))
    resident("yun", "Yun", "Visiting wrestler", "Turns a defensive step into a throw")
    resident("writer", "Cho", "Letter writer", "Sketches a bout in six strokes")
    resident("cook", "Baek", "Cook", "Recognises visitors by the way they ask for rice")
    resident("runner", "Do", "Winter carrier", "Crosses Pine Pass in poor light")
    resident("guest", "A local guest", "Stable hand", "Warms a frozen latch", place="stable")

    c.establish("yun-plan", "Yun wants a teaching post in spring. Her father is out of earshot.")
    c.establish("haejin-shot", "Haejin read the grass tips. Her wife saw how it was done.")
    c.establish("jisu-habit", "Jisu gives space to a smaller rival who looks frightened.")
    c.social.record("mari", "dal", "teaching", "He can rescue a poor start.",
                    reason="He kept working from the downhill side of the mat.")
    c.culture.introduce("runner", "im", "martial", "The Door That Sings",
                        source="Last year's letter")
    c.culture.record("roof", Custom(
        "winter", "hospitality", "One night by the fire. A useful lesson can earn another.",
    ), source="The household copy of the winter letter")
    c.culture.assign("winter", "inn host", "keeper", active=True, reason="Keeps the room keys")
    m.recognise("winter", "keeper", "shelter", accepted=True, source="Autumn signatories",
                reason="Offers a room behind the practice court")
    m.recognise("winter", "runner", "watch", accepted=True, sponsor="keeper",
                source="Inn register", reason="Covered a watch when the road froze")
    c.services.set("shelter", Service("inn", "First night and supper", provider="keeper",
                   capacity=2, terms="Ask the host which two spaces are still open."),
                   reason="Two spaces remain beside the kitchen")
    m.teach("balance", Art(
        "Listening at the elbow", "Feel a change in weight", "Yield through the waist",
        "Follow the loaded foot", "Recover against a partner on a sloping mat",
        "Close wrestling", "Needs contact", senses=("touch",), requires=("contact",),
    ), origin="Mari's winter yard")
    m.teach("gate", Art(
        "The answering gate", "Set the shaft humming", "A current through both shoulders",
        "Tap before extending", "Find the nearest answering note",
        "A familiar courtyard", "Unfamiliar roofs need testing",
        traits=("open shoulder route",), senses=("hearing",), requires=("shaft",),
        supports=("known gate", "tested resonance"),
    ), origin="Im's first winter on watch")
    m.demonstrate("im", "gate", "Shook snow from both roofs without thrusting.", level="Mastered")
    m.demonstrate("mari", "balance", "Called a change of weight with her eyes shut.",
                  level="Grandmaster")
    m.demonstrate("dal", "balance", "Recovered under a partner's weight on the incline.",
                  level="Skilled", witnesses=("mari",))
    p.set_practice("mari", "wrestling", Practice(True, teaching=True, available=True),
                   reason="Accepts pupils for a fee and wants her prices in the letter")
    c.meetings.create(PRIZE, "Winter rooms and the embroidered blanket until the thaw")
    for who in ("dal", "jisu", "yun"):
        c.meetings.enter(PRIZE, who)
    return c


def offer_wrestling(c: Chronicle, key: str):
    """Invite the next pair. Each participant must answer independently."""
    meeting = c.meetings.get(PRIZE)
    if not meeting.next_pair:
        raise ValueError("draw the next pair first")
    return c.bouts.challenge(key, *meeting.next_pair, Terms(
        "mat", "Winter wrestling", "Ground the other back strip while keeping yours clear",
        "Wrestling, including permanent bodily refinement",
        "Blows, weapons, deliberate qi discharge and borrowed enhancements",
        "A fall or injury may end the meeting", meeting.prize, "keeper",
        limit=None if meeting.round else 3,
    ), meeting=PRIZE)


def wool(c: Chronicle, key: str, *, touching=(), outside=False, witnesses=()):
    """Apply observed strip contact. The keeper resolves the exchange beforehand."""
    match = c.bouts.get(key)
    if (match.meeting != PRIZE or type(outside) is not bool
            or not isinstance(touching, (list, tuple))):
        raise ValueError("supply the wrestling bout and observed contacts")
    a, b = match.parties[:2]
    if len(set(touching)) != len(touching) or not set(touching).issubset((a, b)):
        raise ValueError("only the two entrants have strips")
    if outside or len(touching) == 2:
        detail = "Left the mat." if outside else "Both strips touched together."
        return c.bouts.exchange(key, "reset", detail, position="Standing", witnesses=witnesses)
    if not touching:
        raise ValueError("record an unresolved movement with bouts.exchange")
    grounded, = touching
    return c.bouts.exchange(key, "win", f"Only {grounded}'s strip touched the mat.",
                            actor=b if grounded == a else a, witnesses=witnesses)


def last_bout() -> Chronicle:
    """Illustrate the first two results from V.14. Leave the afternoon undecided."""
    c = white_pines()
    c.meetings.lock(PRIZE, PAIRINGS)

    def begin(key):
        match = offer_wrestling(c, key)
        for who in match.parties:
            c.bouts.answer(key, who, "accept")
        c.bouts.start(key, position="Standing")

    c.advance(60)
    begin("sunrise")
    wool(c, "sunrise", touching=("dal", "jisu"), witnesses=("cook",))
    for note in ("Dal gives ground.", "Jisu frees a sleeve.", "Neither strip is down."):
        c.advance(3)
        c.bouts.exchange("sunrise", "interval", note, witnesses=("cook",))
    c.bouts.file("sunrise")
    c.advance(11 * 60 - c.reading("north"))
    begin("noon")
    c.advance(2)
    wool(c, "noon", touching=("jisu",), witnesses=("writer", "cook"))
    c.bouts.file("noon")
    c.letters.write("first", "writer", "winter-report",
                    "Yun turned Jisu over before the first glass ran out.",
                    source="Cho's morning sheet")
    c.letters.deliver("first", ("cook",))
    leg = c.atlas.plan("mat", "pass", actor="writer").legs[0]
    c.atlas.travel("writer", leg)
    c.advance(15 * 60 - c.reading("north"))
    begin("afternoon")
    return c
