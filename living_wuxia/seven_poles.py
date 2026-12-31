"""Optional Phase V opening. The Seven Poles have reached Willowwake."""

from .bouts import Terms
from .chronicle import Chronicle
from .culture import Custom
from .examples import reed_sky
from .geography import Place, Route
from .identity import Body, Community, Person, Practice
from .martial import Art
from .routines import Routine
from .services import Service


def seven_poles() -> Chronicle:
    """First morning, 09:00. One introduction and an unanswered invitation to practise."""
    c = reed_sky()
    c.advance(9 * 60)
    a = c.atlas
    a.add_place("yard", Place(
        "sky", "Low Practice Yard", parent="willowwake",
        description="Seven poles stand in stone sockets. The seventh has a line of shirt "
                    "buttons hammered into the wood. A rectangle of chalk marks a ferry deck.",
        landmarks=("Baskets hung from the eaves", "A tray and two cloth poles"),
    ))
    a.add_place("pharmacy", Place(
        "sky", "Snow Thread Pharmacy", parent="willowwake",
        description="A brass bell hangs over the first door. The second opens in silence.",
    ))
    for site, walk in (("yard", 5), ("pharmacy", 3)):
        a.add_route(f"to-{site}", Route("willowwake", site, duration=walk))
        a.add_route(f"from-{site}", Route(site, "willowwake", duration=walk))
    _society(c)
    _festival(c)
    _staff(c)
    _invitation(c)
    return c


def _society(c):
    p = c.people
    p.add_community("poles", Community(
        "Association of Seven Poles", places=("yard",),
        beginnings="Seven crews once guarded passengers when the ferries closed.",
        sustenance="Crews share the cost of the circuit. Officers hear contract disputes.",
        recognition="The laundry workers carry a pole and have a voice alongside the spear houses.",
    ), reason="The poles are here for three days of teaching, recruitment and bouts")
    p.add_community("lantern", Community(
        "Far Lantern Escorts", places=("mulberry", "quay"),
        sustenance="Passenger and freight contracts between the two lantern yards.",
        customs=("When an escort dies in service, the crew brings home the far lantern.",),
    ), reason="Director Luo has come to buy road news and meet possible guides")
    p.add_community("snow", Community(
        "Snow Thread Pharmacy", places=("pharmacy",),
        sustenance="Loose tea, plasters and the rent from a travelling specialist upstairs.",
        institutions=("A neutral recovery room behind the second door",),
    ), reason="The pharmacy treats injured pupils from either bank")
    p.add_community("straw", Community(
        "Brothers of Loose Straw", places=("white-ox",),
        beginnings="Carters and other travellers shared a stable floor at White Ox Landing.",
        sustenance="Members write petitions, play for coins and take work by the journey.",
        customs=("Pass on warnings about employers.", "Arrange burial for strangers."),
    ), reason="Petition writers have crossed the river to hear claims for unpaid wages")
    p.add_community("pursuit", Community(
        "Office of River Pursuit", places=("middle-reach",),
        sustenance="Salaried constables hire martial artists to follow fugitives across districts.",
    ), reason="Captain Pei is checking the names on a sealed order")

    body = Body("Human", senses=("sight", "hearing", "touch"), traits=("grip",))
    p.add_person("guest", Person("A newcomer"), body, place="yard")
    p.add_person("shen", Person(
        "Shen Qiao", communities=("poles",), homes=("willowwake",),
        occupations=("Laundry worker", "Practice judge"),
        development="She can settle a dispute over wages. She dreads the seventh keeper's post "
                    "because the correspondence would follow her home.",
    ), body, place="yard")
    p.add_person("lin", Person(
        "Lin", communities=("poles",), homes=("white-ox",), occupations=("Ferry pupil",),
        development="Lin wants to learn the other bank's rescue grip before the spring floods.",
    ), body, place="yard")
    p.add_person("tao", Person(
        "Tao", communities=("straw",), homes=("white-ox",), occupations=("Petition writer",),
        familiar_skills=("Reading a contract aloud without losing the listeners at the back",),
    ), body, place="yard")
    p.add_person("suyin", Person(
        "Luo Suyin", communities=("lantern",), occupations=("Escort director",),
        development="She wants a public reading of names to replace the lantern journey. "
                    "Her brother remembers the crew fetching their mother's from a salt lake.",
    ), body, place="yard")
    p.add_person("jin", Person(
        "Healer Jin", communities=("snow",), occupations=("Healer", "Tea merchant"),
        development="Her pupil wants a second recovery room so rivals can rest unseen.",
    ), body, place="pharmacy")
    p.add_person("pei", Person(
        "Captain Pei Fen", communities=("pursuit",), occupations=("Constable",),
        development="Her old teacher is the uncle of the woman she has been sent to arrest.",
    ), body, place="willowwake")
    c.tell("pei", "order", "Pei's comparison of the sealed order with her own recollection",
           "The inn is right. I have never heard her use the name on this order.")
    c.culture.assign("poles", "practice judge", "shen", active=True, reason="First morning rota")
    c.culture.record("second-door", Custom(
        "snow", "truce", "Settle no feud inside the second door. The agreement rests on "
        "the patients and the houses willing to defend it.",
    ), source="The plank signed after the last door was replaced")


def _festival(c):
    cal = c.calendar
    cal.add("festival", Routine("sky", "Seven Poles in Willowwake", 8 * 60, 58 * 60,
                                place="yard"))
    cal.add("lesson", Routine("sky", "Crossing a crowded deck", 9 * 60, 180,
                              place="yard", participants=("shen",)))
    cal.add("claims", Routine("sky", "Unpaid wages heard at the seventh pole", 13 * 60, 120,
                              place="yard", participants=("tao", "shen")))
    c.services.set("lesson", Service("yard", "Morning practice", provider="shen",
                                     hours=("lesson",), terms="Borrow a cloth pole here."),
                   reason="The circuit pays for the first lesson")
    c.services.set("petition", Service("yard", "Write and read back one claim", price=4,
                                       provider="tao", hours=("claims",)),
                   reason="Tao charges for the page and waives the fee by arrangement")
    c.services.set("tea", Service("pharmacy", "Hot tea in the front room", price=2,
                                  provider="jin"), reason="Price on the tea chest")
    c.people.set_practice("jin", "care", Practice(
        True, travelling=False, available=True, notes="Receiving patients at the pharmacy.",
    ), reason="Jin is on duty behind the second door")
    c.people.set_practice("shen", "staff", Practice(
        True, teaching=True, notes="Committed to the practice yard this morning.",
    ), reason="The ferry crews asked her to teach the rescue grip")


def _staff(c):
    m = c.martial
    poles = ("cloth pole", "wooden pole")
    m.teach("staff", Art(
        "Reed Gate Staff", "Keep a lane open among passengers.",
        "Take pressure through the feet.", "Slide the nearer hand and turn at the waist.",
        "Pass between hanging baskets without ringing the bells tied to them.",
        "Small corrections leave room for a passenger.", "A door frame can trap the far end.",
        traits=("grip",), senses=("touch",), supports=poles,
    ), origin="Crews guarding crowded ferries")
    m.teach("lift", Art(
        "Take the Sun Out of the Water · South Bank", "Reach a falling passenger.",
        "Lift under the shaft.", "Roll the palm up and let the far end travel out.",
        "Offer the tip through a closing gap between two baskets.",
        "Extends a handhold across the gap.", "Exposes the tip to a waiting opponent.",
        traits=("grip",), senses=("touch",), requires=("clear reach",), supports=poles,
    ), parent="staff", origin="The southern reading of a flag signal across closed water")
    m.teach("turn", Art(
        "Take the Sun Out of the Water · North Bank", "Deny a grip on the pole.",
        "Draw against the ribs.", "Turn the hand over before pulling the near end in.",
        "Recover the shaft before a partner ties a ribbon around the far end.",
        "Keeps both hands under cover.", "A passenger can miss the retreating tip.",
        traits=("grip",), senses=("touch",), requires=("room at the ribs",), supports=poles,
    ), parent="staff", origin="The northern reading of the same flag signal")
    m.demonstrate("shen", "lift", "Held a passenger steady between two boats in a swell.",
                  level="Expert")
    m.demonstrate("lin", "turn", "Recovered the pole through a line of wet laundry.",
                  level="Skilled", witnesses=("tao",))
    m.demonstrate("lin", "lift", "Turned the hand too soon. The passenger caught only air.",
                  witnesses=("shen",))


def _invitation(c):
    c.letters.write("introduction", "tao", "lesson",
                    "Judge Shen, will you lend the newcomer a pole for this morning's lesson?",
                    source="Tao's note on the back of a ferry ticket")
    c.letters.deliver("introduction", ("shen",))
    c.martial.recognise("poles", "guest", "morning lesson", accepted=True, sponsor="tao",
                        source="Shen Qiao", reason="One loan and practice until noon today")
    c.tell("guest", "lesson", "Shen Qiao",
           "Tao spoke for you. Borrow a pole until noon if you like. Watching is free too.")
    c.bouts.challenge("deck", "lin", "guest", Terms(
        place="yard", purpose="Practise escorting a passenger across a crowded deck.",
        objective="The newcomer must get Tao and the tray across before the drum. Lin must "
                  "delay them until it sounds. A foot over a side line counts as a fall.",
        permitted="Cloth poles, pressure on the tray and Tao's own choice of path.",
        forbidden="No strikes.", risks="Bruises and a dropped tray. Shen can halt the exercise.",
        stakes="One chalk mark on the practice slate until sunset.", judge="shen",
    ), companions=("tao",))
    c.bouts.answer("deck", "lin", "accept")
    c.bouts.answer("deck", "tao", "undecided")
    c.tell("guest", "rules", "Shen Qiao",
           "Cloth poles. You may press the tray. No strikes. Step over the side and you're "
           "in the river. I can stop you at any time. Winner gets a chalk mark until sunset.")
    c.tell("guest", "deck", "Lin",
           "I'll bar the way. Can you get Tao and that tray across before the drum?")
    c.tell("guest", "deck", "Tao",
           "One thing before I say yes. If I see a gap, do I take it or wait for your word?")
