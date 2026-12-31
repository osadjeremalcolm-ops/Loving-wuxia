"""X.8. An unexpected draught during World Core Formation. Play from the hilltop."""

from .chronicle import Chronicle
from .geography import Place, Route
from .identity import Body, Person
from .interiors import Interior
from .ordeals import Hazard, Ordeal, OrdealStep
from .progression import Demonstration
from .reserves import Reserve

START = 18 * 60
NEW = START + 6
OLD = START + 12
_TILES = Hazard("new", "shutters", "The thin tiles will set cold first.",
                ("six tile kilns", "the roofers"), due=NEW)
_STOVES = Hazard("old", "summit", "The thick stove walls have twice as long.",
                 ("six stove kilns", "four clinics"), due=OLD)


def kiln_heights() -> Chronicle:
    c = Chronicle()
    c.add_world("district", reading=START)
    c.add_world("chambers", 3, parent="district")
    c.atlas.add_place("hill", Place("district", "Kiln Heights"))
    for key, name in (("summit", "The bare crown above the six old kilns"),
                      ("shed", "The tally shed"), ("shutters", "The new branch of the flue")):
        c.atlas.add_place(key, Place("district", name, parent="hill"))
    c.atlas.add_route("steps", Route("shed", "shutters", duration=4))
    c.atlas.add_place("rim", Place("chambers", "A shelf of red cliffs"))
    c.atlas.add_place("pool", Place("chambers", "The lower glaze pool"))
    c.people.add_person("potter", Person(
        "Wei Zhu", occupations=("Stove maker",),
        development="In her first winter at the pass she slept beside a cart of frozen medicine.",
        loyalties=("The four winter clinics",),
    ), Body("Human", senses=("heat", "hearing", "sight")), place="summit")
    c.people.add_person("foreman", Person(
        "Lin", occupations=("Foreman of the evening shift",),
        familiar_skills=("Fitted the clay shutters and can close them in pairs.",),
        development="His youngest daughter has her first set of roof tiles in the new bank.",
    ), Body("Human", senses=("hearing", "sight")), place="shed")
    c.interiors.found("chambers", Interior(
        "rim", "A wall of salt glaze",
        "The cliffs warm the lower pool, whose rising mist cools the cliffs.",
    ), founder="potter", reason="Both places have outlasted six changes of kiln.")
    c.progression.establish("potter", 7, basis="Heat and mist cycle between cliffs and pool.",
                            functions=("draw heat", "release heat"))
    c.reserves.set("potter", "heat", Reserve(12, 12, 12, "A coil under the breastbone"),
                   reason="One measure saved from each of twelve summer firings.")
    c.progression.offer("core", "potter", "The pool and the cliffs begin to share a regulator.",
                        kind="natural", risk="An unexpected intake through the district flue.")
    c.establish("fault", "A hairline crack joins the new common flue to the old bed of "
                "salt under the crown. The district drawing shows unbroken stone.")
    c.ordeals.begin("flue", Ordeal(
        "summit", "The forming core draws through the salt bed into a common flue.",
        "All twelve smoke flags sink together as the pool starts to boil.",
        "Both banks of six kilns during the last twelve minutes of firing.",
        "Once the glaze sets cold, more heat will split the load.",
        "Isolate the branch or return one measure for each kiln before its glaze sets.",
        needs=("coordinated returns",),
        aid="Lin can shut the newer branch. Two assistants have warmth pledged to the clinics.",
        origin="An unexpected connection to the district after a winter of building.",
        duration="Until the coil opens or the new centre stops drawing.",
    ), hazards=(_TILES, _STOVES))
    c.tell("potter", "smoke", "From the crown",
           "All twelve kilns are cooling. With each pulse of heat in your pool the smoke "
           "flags dip, even over the old bank. There was bare hillside here last winter.")
    c.tell("potter", "loads", "The firing slips",
           "Six minutes before the tiles set cold. Twelve for the six loads of emergency "
           "spirit stoves. The clinic carts leave tonight.")
    c.tell("potter", "heat", "At your breastbone",
           "Twelve measures. One can sustain a kiln through the last draw. "
           "To open that coil now would pull the new centre apart.")
    c.tell("potter", "shutters", "Lin's voice from the tally shed",
           "I can cut the new six free. Four minutes up the steps. Who can mind the old ones?")
    c.tell("foreman", "flags", "Over the tally board",
           "The red and white flags fall in time with steam rising through the salt on the crown.")
    return c


def _firing(c):
    history = c.ordeals.history("flue")
    current = history[-1]
    if (history[0].hazards != (_TILES, _STOVES) or current.outcome != "open"
            or current.missing != ("coordinated returns",)):
        raise ValueError("the firing or the crossing has changed")
    if len(history) == 1:
        return current
    if (len(history) != 2 or current.step != "shut" or current.body != "foreman"
            or current.hazards != (_STOVES,) or current.local >= NEW):
        raise ValueError("resolve the changed firing separately")
    return current


def _observe(c, who, places, sense, subject, source, statement):
    if (c.people.experience(who).state == "active" and c.atlas.position(who) in places
            and sense in c.people.body(who).senses and c.people.mind(who).can_sense(who)):
        c.people.perceive(who, sense, subject, source, statement)


def close_shutters(c: Chronicle) -> OrdealStep:
    """When Lin elects to run, check the actual route and deadline before moving him."""
    trip = c.atlas.plan("shed", "shutters", actor="foreman", allowed_routes=("steps",))
    if (_firing(c).step != "onset" or trip is None or trip.arrival >= NEW or
            c.atlas.position("foreman") != "shed"):
        raise ValueError("Lin cannot reach the shutters in time from the shed")
    c.atlas.travel("foreman", trip.legs[0])
    result = c.ordeals.turn(
        "flue", "shut", body="foreman", clear=("new",),
        change="Lin closes the clay shutters in pairs.",
        basis="The new bank now draws from its own fireboxes.",
        effects=("The six tile kilns hold their heat.",),
    )
    _observe(c, "potter", ("summit",), "hearing", "shutters", "Three knocks on the signal rail",
             "The new bank is clear. The old flags are still down.")
    return result


def finish_firing(c: Chronicle, *, return_heat: bool) -> OrdealStep:
    """Two possible rulings with no further intervention. Stop here for other offers."""
    current = _firing(c)
    now = c.reading("district")
    if (type(return_heat) is not bool or now >= OLD or c.atlas.position("potter") != "summit"
            or "core" not in c.progression.pending("potter")
            or not c.interiors.active("chambers")):
        raise ValueError("this continuation needs the emerging core and a live firing")
    c.people._check_travel("potter")
    saved_tiles = current.step == "shut" or (return_heat and now < NEW)
    if return_heat:
        paid = 12 if current.step == "onset" and now < NEW else 6
        change = "The coil opens into the flue. The two regions recover their old rhythm."
        c.progression.resolve("core", "interrupted", Demonstration(
            "Heat runs downhill and the first shared pulse breaks.",
            "Zhu's stored summer warmth", "uncertain",
        ), changes=change, costs={"heat": paid})
        c.ordeals.turn("flue", "release", change=change, body="potter",
                       basis=f"{paid} measures reach the kilns whose glaze can still take heat.",
                       clear=tuple(h.name for h in current.hazards if h.due > now))
    if not saved_tiles:
        if now < NEW:
            c.advance(c.reference_duration("district", NEW - now))
        c.ordeals.turn("flue", "tiles", clear=("new",),
                       change="The six tile loads set cold.",
                       basis="The new branch was still drawing when the glaze hardened.",
                       effects=("Lin's daughter must make a second set of roof tiles.",))
    c.advance(c.reference_duration("district", OLD - c.reading("district")))
    if not return_heat:
        change = "The intake closes. The pool still receives heat when the cliffs cool."
        c.progression.resolve("core", "success", Demonstration(
            "After the flue falls silent, stored mist answers a second demand at the cliffs.",
            "The centre at the foot of the cliffs", "independent",
            retained="The centre balances both returns with the outside source gone.",
        ), changes=change, functions=("balance the chambers",))
    c.interiors.record("chambers", "rim", change, cause="The last draw of the evening firing.")
    tiles = ("Six loads of tiles finish normally." if saved_tiles else
             "Six loads of tiles set cold.")
    stoves = ("Six loads of spirit stoves leave for the clinics." if return_heat else
              "Six loads of spirit stoves crack. The clinic carts leave empty.")
    response = ("The association suspends the next firing for a flue inspection." if return_heat
                else "The association calls for loan stoves and bars the crown pending inspection.")
    result = c.ordeals.turn(
        "flue", "settle", change="The common flue stops drawing from the kilns.",
        basis=change, clear=() if return_heat else ("old",),
        fulfil=() if return_heat else ("coordinated returns",),
        effects=(tiles, stoves, response, "A fresh intake through the salt bed remains possible."),
        outcome="ended" if return_heat else "completed",
    )
    _observe(c, "foreman", ("shed", "shutters"), "sight", "loads",
             "The two banks of tally flags", f"{tiles} {stoves}")
    _observe(c, "potter", ("summit",), "hearing", "loads", "The association runner",
             f"{tiles} {stoves} {response}")
    return result
