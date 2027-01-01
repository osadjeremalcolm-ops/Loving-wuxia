"""Pine Pass. One instruction, two stretches of road and a question in between."""

from .background import Ambition, Invite, Rehearse
from .chronicle import Chronicle
from .directions import Clause
from .endurance import Pace
from .geography import Place, Route
from .harvest import Crop
from .identity import Body, Person
from .reserves import Reserve
from .rulings import Factor
from .services import Service
from .simulation import After
from .turn_checks import Exposure
from .turns import Attempt, Buy, Practice, Step, Travel


ASCENT = "ascent"
_INTENT = ("buy three medicinal pills, head up to the pass, practise my swordwork along "
           "the way and quietly assess a cultivator if I see one")
_STATION = ("The three waxed pills knock together in your sleeve as you turn. Under the "
            "eaves, plum wood ash lies a finger deep on the flagstones. Two heel prints "
            "meet at one point like the halves of a seal. Chen unrolls a sheet of paper.")


def before_ascent(*, face=16) -> Chronicle:
    """At the apothecary, before any part of Qiu's instruction has taken effect."""
    c, dawn = Chronicle(), 6 * 60
    c.add_world("sky", reading=dawn)
    c.atlas.add_place("shop", Place("sky", "Red Camellia Apothecary"))
    c.atlas.add_place("station", Place("sky", "Birch Station"))
    c.atlas.add_place("pass", Place("sky", "Pine Pass"))
    c.atlas.add_route("rise", Route("shop", "station", duration=8))
    c.atlas.add_route("ridge", Route("station", "pass", duration=10))
    for key, name, place in (
        ("qiu", "Luo Qiu", "shop"), ("lin", "Apothecary Lin", "shop"),
        ("chen", "Chen the seal carver", "station"), ("guest", "Master Xue", "pass"),
    ):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing", "touch")),
                            place=place)

    c.harvest.reap("batch", Crop(
        "Camellia pill", "pill", "shop", "lin", 1, 5, "Lin", "Lin", "Lin",
        "Garden rent paid", "Five medicinal pills rolled in beeswax", weight=1))
    c.services.set("counter", Service("shop", "Camellia pill", 3, provider="lin"),
                   reason="Lin sells the last of the spring batch by the pill.")
    c.markets.bind_stock("counter", "batch", "One open jar on the counter.")
    c.markets.fund("qiu", 15, "Wages from guarding the medicine garden.")

    c.progression.establish("qiu", 2, basis="Can guide a current through either heel and back.")
    c.progression.establish("guest", 3, basis="Retains gathered qi through a change of posture.",
                            functions=("veil the release",))
    c.atlas.set_budget("qiu", "walk", 18, reason="The length of the morning hill circuit.")
    c.reserves.set("qiu", "stamina", Reserve(14, 14, 2), reason="A full night's rest.")
    c.training.begin("plum", "qiu", "Turn inside a cut without crossing the feet.",
                     steps=("stride", "guard"))

    c.training.begin("prints", "chen", "Cut a pair of seals that meet at one point.",
                     steps=("impression",))
    c.background.plan("rubbing", Ambition("chen", "station", "Find a pattern for the seals.", (
        Invite("qiu", "plum", "May I take a rubbing of your heel marks for a pair of wedding "
               "seals? I'll leave your name off the paper.", "Chen the seal carver"),
    ), target=1), first=dawn + 10, reason="Chen opens the stall when the ash cart comes.")
    c.requests.frame("rubbing", _STATION)
    c.simulation.follow("copy", After("rubbing", result="accepted"),
        Ambition("chen", "station", "Lift the pattern before the wind takes it.", (
            Rehearse("prints", "Transfer the heel marks to paper.", 1, "impression"),
        ), target=1), delay=1, reason="Chen needs permission to copy another's footwork.")

    footwork = Practice("plum", "the opening stride of the Plum Sword", 4,
                        "Level stretches between the pines.", completed=("stride",))
    guard = Practice("plum", "turning into guard with the sword still sheathed", 4,
                     "Sheltered flagstones at Birch Station.", site="station", completed=("guard",))
    observe = Attempt(
        "Read the stranger's control of qi without asking for a demonstration.",
        "A stranger in a patched cloak shifts a teacup. Three pine needles hang a hair above "
        "the rim through a whole breath, then fall together when the fingers uncurl.",
        site="pass", opponent="guest", sense="sight", subject="breath", source="Your own eyes",
        terms=(Factor("skill", 2, "Qiu has watched for a release of force in sparring."),),
        defence=(Factor("skill", 2, "Xue conceals the timing of a release in ordinary gestures."),),
        screen="veil the release", scale="One hand, seen across the tea stall.",
        stake="A moment to read the stranger's technique before the cup is emptied.",
        partial="A pine needle trembles on the rim of a stranger's teacup. It might be the wind.",
        danger="A lingering glance might give the game away.",
        failure="A sleeve hides the cup. Across the tea stall the stranger meets your eyes.",
        exposure=Exposure("glance", "Your own eyes",
                          "The traveller from the ridge watches your fingers instead of the cup."))
    climb = (Pace("qiu", "stamina", 2, draw=1),)
    c.turns.plan(ASCENT, "qiu", _INTENT, (
        Step(Clause("act", "buy three medicinal pills"), Buy("counter", "lin", "batch", 3, 9)),
        Step(Clause("act", "practise my swordwork on the walk to Birch Station"),
             Travel("rise", practice=footwork, carry=(("turn/ascent/1", 3),),
                    basis="The first four minutes follow a broad path with room to change stride."),
             paces=climb, location="Birch Station"),
        Step(Clause("act", "practise my swordwork at Birch Station"), guard, paces=climb),
        Step(Clause("act", "head up to the pass"),
             Travel("ridge", carry=(("turn/ascent/2/cargo/1", 3),)),
             paces=climb, location="Pine Pass"),
        Step(Clause("act", "quietly assess a cultivator if I see one"), observe,
             duration=1, face=face),
    ), limits="Nine coppers for the three pills. Observe quietly. Leave any reply to me.")
    return c


def pine_pass(*, face=16) -> Chronicle:
    """Play to Chen's question, leaving Qiu's answer and the rest of the climb open."""
    c = before_ascent(face=face)
    stop = c.turns.run(ASCENT)
    if stop.reason != "question" or stop.due != ("review/rubbing/1",):
        raise RuntimeError("The climb did not stop at Chen's request.")
    moment = "\n".join([o.text for o in stop.outcomes] + [_STATION])
    c.scenes.pause("qiu", moment, location="Birch Station",
                   company=(("chen", "Chen the seal carver"),), last="plum",
                   awaiting="What do you say or do?")
    return c
