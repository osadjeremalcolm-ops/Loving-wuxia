"""XI.16. A market-season continuation of the Lantern Court, this time from Sui's side."""

from dataclasses import replace

from .chronicle import Chronicle
from .geography import Place
from .gifts import Gift
from .identity import Body, Person
from .lantern_court import lantern_court
from .routines import Routine
from .seasons import DAY


_OPEN = 18 * 60
_NIGHT = _OPEN + 60
_SEASON = 90 * DAY
_SIGHT = "distinguish two roads in lamplight"


def night_market() -> Chronicle:
    """In this history Yue accepted a post. Xiong still owes the third part of his test."""
    c = lantern_court()
    p = c.people
    c.advance(7 * 60)
    offer = c.admissions.invite("watch", "pay", "yue", by="keeper")
    c.social.answer(offer.proposal, "yue", "accept")
    c.admissions.decide("watch", "appoint", by="keeper", reason="Yue can take the late watch.")
    c.advance(6 * 60)
    c.atlas.add_place("stall", Place("wood", "The bun stall under the lamps", parent="yard",
                                      landmarks=("A walking rail over the flour sacks",)))
    for who in ("sui", "yue", "xiong"):
        c.atlas.locate(who, "stall", reason="The brothers have opened their awning.")
    for who, name, work in (("jian", "Jian", "Evening courier"), ("ping", "Ping", "Baker"),
                            ("grinder", "Aunt Fen", "Glass grinder")):
        p.add_person(who, Person(name, occupations=(work,)),
                     Body("Human", senses=("sight", "touch", "hearing")), place="stall")
    c.gifts.grant("night", "jian", Gift(
        "The brothers' night glasses", "Road treasure", "One pair shared between three brothers",
        "Bridge of the nose", "The second road has a double edge.", "Pick a safe foothold.",
        "Needs lamplight.", "Read a fork at full speed.", expressions=(_SIGHT,), movable=True,
    ), reason="Jian carries letters for the village after dark.")
    c.gifts.grant("spare", "xiong", replace(
        c.gifts.get("night"), name="The spare frame", origin="Aunt Fen's basket of rejects",
        dormant="One cracked lens.",
    ), reason="Fen trades a frame for the use of a table.")
    c.calendar.add("market", Routine("wood", "Hot buns under the lamps", _NIGHT, 60,
                                      period=5 * DAY, place="stall", participants=("xiong",)))
    c.calendar.add("watch", Routine("wood", "Cold watch", _NIGHT + 120, 240, period=5 * DAY,
                                     place="yard", participants=("yue",)))
    c.training.begin("lenses", "xiong", "Repair a night lens.", steps=("inspect", "fit"))
    c.training.begin("landing", "xiong", "Follow a false turn from a pupil's height.",
                     steps=("footwork on the rail", "teach the turn to Reed"))
    c.training.block("landing", "lens", cause="Jian needs the only working pair.")
    c.training.block("landing", "stall", cause="Xiong minds the stall while Ping bakes.")
    c.training.begin("ink", "sui", "Write the road for a human nose.",
                     steps=("write a key", "a stranger reads it"))
    c.training.begin("knocks", "yue", "Pass on the sound of a fork without a tree in the room.",
                     steps=("reproduce it on wood", "test a listener"))
    c.social.propose("flour", "yue", ("yue", "sui"),
                     "Try our directions at the stall on market nights until the season ends.")
    c.social.answer("flour", "yue", "accept")
    c.tell("ping", "reserve", "Xiong",
           "I put the repair money inside the pepper jar. Don't tell Fen what we can afford.")
    c.tell("sui", "glass", "By the awning",
           "Jian has the night glasses. Fen holds a cracked lens above Xiong's head. "
           "Ping is kneading dough with both elbows. Someone still has to take the money.")
    c.tell("sui", "flour", "Widow Yue",
           "See that man's finger in the flour? He traced your tail. Shall we give him a road "
           "to trace instead? I'll tap out the fork. We could try a new customer every market.")
    c.tell("sui", "share", "Widow Yue, sliding a bun onto the counter",
           "I take the cold watch at nine. The crisp end's yours, as usual.")
    return c


def _opportunities(c, relief, paired):
    """Count uncancelled markets. A changed undertaking needs its own continuation."""
    if type(relief) is not bool or not c.institutions.has("court", "yue", "guide"):
        raise ValueError("this season assumes Yue still has the watch")
    if (c.reading("wood") != _OPEN or c.gifts.holder("spare") != "xiong"
            or c.gifts.holder("night") != "jian" or not c.gifts.get("spare").dormant
            or c.training.blockers("landing") != ("lens", "stall")
            or any(c.training.history(key) for key in ("lenses", "landing", "knocks", "ink"))):
        raise ValueError("start with Fen's arrival")
    for who in ("sui", "yue", "xiong", "grinder", "jian", "ping"):
        if (c.atlas.position(who) != "stall" or not c.people._active(who).mind.can_direct(who)
                or not {"sight", "hearing"}.issubset(c.people.body(who).senses)):
            raise ValueError("resolve the changed company at the stall")
    rule = c.calendar.routine("market")
    if (rule.start != _NIGHT or rule.period != 5 * DAY or rule.duration != 60
            or rule.place != "stall" or rule.participants != ("xiong",)):
        raise ValueError("the family's rota has changed")
    guests = (("sui", "yue") if paired else ()) + (("ping",) if relief else ())
    visits = []
    for start in range(_NIGHT, _NIGHT + _SEASON, 5 * DAY):
        if c.calendar.active("market", start):
            if any(c.calendar.busy(who, "wood", start, start + 60) for who in guests):
                raise ValueError("resolve the clashing plans before compressing the season")
            visits.append(start)
    return visits


def market_season(c: Chronicle, *, glass: bool, relief: bool) -> None:
    """One quiet season once Sui has answered. The keeper establishes supply and cover."""
    answers = {a.person: a.decision for a in c.social.answers("flour")}
    if type(glass) is not bool or answers.get("sui") not in ("accept", "decline", "withdraw"):
        raise ValueError("settle the supply of glass and leave the offer to Sui")
    paired = c.social.agreed("flour")
    dates = _opportunities(c, relief, paired)
    visits = len(dates)
    t = c.training
    c.advance(c.reference_duration("wood", 60))
    t.record("lenses", "Find a crack by turning a flame in the lens.", spent=45,
             guidance="Fen turns a lamp and lets the brothers try it.",
             conditions="A sound blank on the table." if glass else "Only broken glass to hand.",
             completed=("inspect", "fit") if glass else ("inspect",))
    if glass:
        c.gifts.change("spare", replace(c.gifts.get("spare"), dormant=""),
                       reason="Xiong fits the sound blank and tries it beside the lamp.")
        t.resolve("landing", "lens", reason="The second pair works.")
    if relief:
        c.calendar.revise("market", replace(c.calendar.routine("market"), participants=("ping",)),
                          reason="Ping bakes early and takes the money himself.")
        t.resolve("landing", "stall", reason="Ping takes the evening counter.")
    free = sum(not c.calendar.busy("xiong", "wood", start, start + 40) for start in dates)
    c.advance(c.reference_duration("wood", _SEASON))
    if free and not t.blockers("landing") and _SIGHT in c.gifts.expressions("xiong"):
        t.record("landing", "Walked the rail under the twin lamps.", spent=free * 40,
                 conditions="Ping at the counter and Fen's second frame on Xiong's nose.",
                 completed=("footwork on the rail",))
    else:
        t.record("landing", "Evening rail practice", spent=0, conditions="The market season",
                 interruption="No open rail session with both the glasses and a free guide.")
    together = paired and visits > 0
    t.record("ink", "Drew a mark for each place the lamp should go dark.",
             spent=360 + 20 * visits if together else 360,
             conditions="Morning writing and visitors at the bun stall." if together
             else "Morning writing alone.",
             completed=("write a key", "a stranger reads it") if together else ("write a key",))
    t.record("knocks", "Tried paired knocks against the pastry board.",
             spent=180 + 20 * visits if together else 180, conditions="Before the cold watch.",
             completed=("reproduce it on wood", "test a listener") if together
             else ("reproduce it on wood",))
    if together:
        c.social.record("yue", "sui", "teaching", "Trusts Sui to set the next written question.",
                        reason="A customer traced the right turn before hearing a single knock.")
        c.people.perceive("sui", "sight", "reader", "At the end of the season",
                          "A new customer draws a line through the flour and covers the right lamp.")
    c.people.perceive("sui", "hearing", "pottery", "Widow Yue at the season's end",
                      "My daughter sent her first cup. It leaks. Shall we put a candle in it?")
