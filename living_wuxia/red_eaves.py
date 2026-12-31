"""XI.3, XI.6–8. Closing the mountain and feeding the people left inside."""

from .chronicle import Chronicle
from .geography import Place, Route
from .harvest import Crop
from .identity import Body, Person
from .institutions import Institution
from .martial import Art
from .routines import Routine
from .seasons import DAY


def red_eaves() -> Chronicle:
    c = Chronicle()
    c.add_world("ridge", reading=350)
    c.atlas.add_place("court", Place("ridge", "The west steps, Red Eaves"))
    c.atlas.add_place("town", Place("ridge", "A silk market below the cloud"))
    for key, a, b in (("in", "town", "court"), ("out", "court", "town")):
        c.atlas.add_route(key, Route(a, b, duration=90))
    for key, name, job, interest in (
        ("ran", "Mistress Ran", "Palm instructor", "She likes a troublesome question at noon."),
        ("gate", "Wei", "Master of the Gate", "His sister is coming up the road with dye."),
        ("host", "Little Liao", "Mistress of Guest Rites", "Knows the visitors' thirty names."),
        ("cook", "Big Liao", "Head cook", "Tomorrow she would like to eat with her sister."),
        ("watch", "Chen", "Night porter", "His knees hurt when the rain comes."),
        ("pupil", "Qiu", "Dyer", "Wants to turn a sleeve without wetting the other one."),
    ):
        c.people.add_person(key, Person(name, occupations=(job,), development=interest),
                            Body("Human", senses=("sight", "hearing", "touch")), place="court")
    i = c.institutions
    i.found("eaves", Institution(
        "Red Eaves Sect", "Courtyard and mountain lineages", "court",
        "Train dyers to guard the road and feed visitors caught above the mist.",
        "A bolt of indigo from every workshop at midsummer.", "Dyers and protected guests",
        "Kick a feathered coin through all seven holes to name next week's soup.",
        teaching="Empty Sleeve Palm", constraints="One pass through the cloud.",
    ), founder="ran", powers=("appoint", "teach", "dismiss"), reason="The dyers lend a stair.")
    for who, role, power in (("gate", "Gate master", "close"), ("host", "Host", "release"),
                             ("cook", "Rice keeper", "serve"), ("watch", "Porter", "bar")):
        i.grant("eaves", who, role, by="ran", powers=(power,), reason="Chosen at midsummer.")
    i.grant("eaves", "pupil", "outer", by="ran", reason="Qiu sweeps after dyeing.")
    i.grant("eaves", "pupil", "direct pupil of Ran", by="ran",
            reason="A private lesson continues even if the dyers withdraw their fees.")
    for key, title, start, duration in (
        ("breakfast", "The watch eats first", 360, 40),
        ("class", "Wet sleeves on the west steps", 420, 60),
        ("bench", "Anyone may bring a slate", 720, 60),
        ("coins", "Seven holes in a wall", 1080, 30),
    ):
        c.calendar.add(key, Routine("ridge", title, start, duration, period=DAY, place="court"))
    c.harvest.reap("rice", Crop("First field rice", "bowl", "court", "cook", 3, 20,
                               "The watch", "The kitchen", "The dyers", "Protected guests",
                               "Big Liao keeps the key."))
    c.martial.teach("palm", Art(
        "Empty Sleeve Palm", "Reverse a sleeve without moving the coat.",
        "Spiral under the seam.", "Relax the wrist as the hem turns.",
        "Leave the drip line straight.", "Protect fragile cargo.", "Needs a loose edge.",
        senses=("touch",), requires=("loose edge",),
    ), origin="Ran learned to turn a sleeve while the other hand carried a pot of dye.")
    c.establish("weather", "A clear pocket opens above the lower bridge. The mist is rising.")
    c.tell("cook", "pass", "Wei at the kitchen window",
           "They've lost sight of the lower bridge. I'm thinking of closing the mountain.")
    c.tell("cook", "roll", "Your sister's tally",
           "Thirty visitors still under protection. Twenty bowls for the watch. Sixty in store.")
    c.tell("cook", "bell", "Chen", "Ten minutes to the ladle. Shall I wait for the dye cart?")
    return c


def close_gate(c: Chronicle):
    """Wei has spoken. The road remains open until the order is carried out."""
    return c.institutions.decide(
        "gate", "eaves", by="gate", power="close", question="Shut the pass?",
        procedure="The master decides on a watch report.", result="Lower both bars.",
        reason="The watch cannot see the bridge.", implementation="bar",
        private="Wei owes his sister for a cart that went over this edge last year.")


def lower_bars(c: Chronicle):
    """Use once the porter has received and recognised Wei's order."""
    c.people._check_travel("watch")
    if c.atlas.position("watch") != "court":
        raise ValueError("the porter must reach the gate")
    c.institutions.implement("gate", by="watch", outcome="Chen drops the inside and outside bars.")
    for road in ("in", "out"):
        c.atlas.set_route_conditions(road, closed=True, reason="Both bars are down.")


def breakfast(c: Chronicle):
    """One meal, with no change to guest protection or tomorrow's commitment."""
    if not c.calendar.active("breakfast", place="court"):
        raise ValueError("the morning service is not open")
    c.institutions.require("eaves", "cook", "serve")
    c.harvest.use("rice", 50, reason="Twenty watch bowls and thirty protected guests.")
    c.calendar.finish("breakfast", reason="The last guest carries a bowl to the dyers.")


def wet_sleeve(c: Chronicle, *, straight: bool):
    """Two observed attempts. The keeper establishes the drip line after play."""
    if type(straight) is not bool or not c.calendar.active("class", place="court"):
        raise ValueError("resolve this demonstration during the west stair lesson")
    c.institutions.require("eaves", "ran", "teach")
    for who in ("ran", "pupil"):
        c.people._check_travel(who)
        if c.atlas.position(who) != "court" or "sight" not in c.people.body(who).senses:
            raise ValueError("both must see the robe at the stair")
    if not c.martial.assess("pupil", "palm", conditions=("loose edge",)).possible:
        raise ValueError("the pupil cannot try this turn")
    result = ("The cuff turns while the drops fall in one line." if straight else
              "The coat swings out. Three drops hit the next stair.")
    advice = ("Now give your partner the wet end." if straight else
              "Your wrist locked here. Try it again as if the seam were still hot.")
    c.martial.demonstrate("pupil", "palm", result, witnesses=("ran",))
    c.people.perceive("pupil", "sight", "sleeve", "The wet robe", result)
    if "hearing" in c.people.body("pupil").senses:
        c.people.perceive("pupil", "hearing", "wrist", "Ran", advice)
