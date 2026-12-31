"""XI.18. Both parties must leave while the short moon is above the forest."""

from math import ceil

from .chronicle import Chronicle
from .geography import Place, Route
from .identity import Body, Person, Practice
from .institutions import Institution
from .rosters import Shift
from .routines import Routine
from .routes import minutes
from .seasons import DAY

MOON = 19 * 60
CIRCUIT = 180
GUIDES = ("bo", "ding", "ping", "min", "he", "qin")
SKILL = "night guidance"


def winter_roads() -> Chronicle:
    c = Chronicle()
    c.add_world("wood", reading=MOON - 30)
    a, p, school = c.atlas, c.people, c.institutions
    a.add_place("gate", Place("wood", "Nine Tails lantern gate"))
    a.add_place("market", Place("wood", "The last row of night stalls"))
    a.add_place("coast", Place("wood", "A household's winter quarters by the sea"))
    a.add_route("stairs", Route("market", "gate", duration=12))
    body = Body("Human", senses=("hearing", "sight"), traits=("night sight",))
    p.add_person("steward", Person("Luo", occupations=("Steward of the watch",)),
                 body, place="gate")
    school.found("court", Institution(
        "Lantern Court", "A road school", "gate",
        "Bring both villages home past the false lights.",
        "The villages buy winter passes.", "Two villages and the charcoal burners",
        "A child's first lamp is lit from the last guide's wick.",
        teaching="Lead a party home and show a second guide the false turn.",
    ), founder="steward", reason="The two villages send their first payment together.",
                 powers=("appoint", "assign"))
    for i, key in enumerate((*GUIDES, "lan")):
        applicant = key == "lan"
        place = "market" if applicant else "coast" if key in ("min", "he") else "gate"
        p.add_person(key, Person(key.title(), occupations=("Glazier" if applicant else "Guide",)),
                     body, place=place)
        p.set_practice(key, SKILL, Practice(
            True, travelling=True, available=key != "qin", required_traits=("night sight",),
        ), reason="Qin is ill." if key == "qin" else "Led, counted and explained the return.")
        if not applicant:
            school.grant("court", key, "paid guide", by="steward", powers=("guide",),
                         reason="A winter post at the lantern gate.")
        # Each regular pair rests every third night beginning after this emergency.
        first = 3 if applicant else 1 + i % 3
        c.calendar.add("rest/" + key, Routine(
            "wood", "A night at home", MOON + first * DAY, 8 * 60,
            period=3 * DAY, participants=(key,),
        ))
    school.assess("court", "Major Sect", evaluator="The two village councils",
                  field="Maintaining the forest roads",
                  evidence=("Both roads served through three winters.",
                            "Two guides could teach at the coast while four led the parties."))
    c.establish("absence", "The sea gate has a chipped tooth. The escort cannot yet come home.")
    c.social.propose("relief", "lan", ("lan", "steward"),
                     "If my cousin takes the stall, I'll serve on the winter rota for lamp oil.")
    c.tell("steward", "watch", "The cook",
           "Only three lamps by the door. Min and He are at the coast. Qin can't stand up.")
    c.tell("steward", "roads", "The winter passes",
           "Two roads. Two guides apiece. Half an hour to the short moon. "
           "Two hours out and one hour back, even on the dry path.")
    c.tell("steward", "offer", "Lan's note",
           "I passed the crossing last year. My cousin might mind the stall. "
           "If you want me, it takes twelve minutes to reach the gate.")
    return c


def crossings(c: Chronicle, *, nights=1, stagger=0):
    """Preview under today's conditions. Stagger only if a later party is possible."""
    if type(nights) is not int or nights < 1:
        raise ValueError("count whole nights")
    stagger = minutes(stagger)
    first = max(0, ceil((c.reading("wood") - MOON) / DAY))
    return tuple(Shift(
        f"{road}/{i + 1}", "gate", MOON + i * DAY + delay, CIRCUIT,
        skill=SKILL, power="guide", hands=2, willing=GUIDES, offers=("relief",),
    ) for i in range(first, first + nights) for road, delay in (("east", 0), ("west", stagger)))


def bring_lan(c: Chronicle):
    """Resolve a willing applicant's journey and appointment when the stall has cover."""
    a, p, school = c.atlas, c.people, c.institutions
    school.require("court", "steward", "appoint")
    p._check_travel("lan")
    if (not c.social.agreed("relief") or a.position("lan") != "market"
            or c.admissions.managed("court", "relief guide")
            or a.position("steward") != "gate" or school.has("court", "lan", "guide")
            or "lan" not in p.specialists(SKILL, available=True, travelling=True)):
        raise ValueError("the agreement, applicant and steward must all be ready")
    route = a.plan("market", "gate", actor="lan", allowed_routes=("stairs",))
    if route is None or route.arrival > MOON:
        raise ValueError("the stairs no longer offer a timely journey")
    role = dict(by="steward", powers=("guide",), duties=("Walk the winter rota.",),
                agreement="relief", reason="Lan shows last year's lamp at the gate.")
    school._grant("court", "lan", "relief guide", commit=False, **role)
    a.travel("lan", route.legs[0])
    return school.grant("court", "lan", "relief guide", **role)
