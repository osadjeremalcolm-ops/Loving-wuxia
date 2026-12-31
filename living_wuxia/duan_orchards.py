"""XI.13. Ten minutes before the cliffs draw together."""

from .chronicle import Chronicle
from .geography import Claim, Place, Route
from .harvest import Crop, _count
from .identity import Body, Community, Person, Practice
from .seasons import DAY


def duan_orchards() -> Chronicle:
    c = Chronicle()
    c.add_world("gorge", reading=350)
    a, p, h = c.atlas, c.people, c.households
    a.add_place("porch", Place("gorge", "Duan bridge porch"))
    a.add_place("terrace", Place("gorge", "The peach terraces"))
    a.add_place("city", Place("gorge", "Five Canal City"))
    a.add_route("span", Route("porch", "terrace", duration=4, departures=(360,), period=DAY,
                              requires=("quiet cliffs",), capacity=1))
    p.add_community("duan", Community(
        "The Duan households", places=("porch", "terrace", "city"),
        recognition="The name book includes foster children. Land passes by a separate deed.",
        customs=("Give the smallest peach to the first person who makes the bridge laugh.",),
    ), reason="Three branch seals on the same survey.")
    for key, name, work, place, wish in (
        ("mother", "Duan Han", "Orchard founder", "porch", "Buy back the sinking stair."),
        ("heir", "Duan Rei", "Surveyor", "porch", "Bury Mother before the leaves begin to fall."),
        ("sister", "Duan Qiao", "Song keeper", "porch", "Hear the workers paid in full."),
        ("aunt", "Duan Fen", "Owner of three bridges", "city", "Pay the carpenters."),
        ("cousin", "Duan Si", "Nurseryman", "porch", "Send seedlings across the western sea."),
        ("keeper", "Tan Li", "Resident steward", "terrace", "Keep the terraces in one piece."),
        ("worker", "Bai", "Elected receiver for the picking crews", "porch",
         "Take home more than a promise."),
        ("builder", "Shi", "Bridge carpenter", "city", "Buy winter lumber before the freeze."),
    ):
        p.add_person(key, Person(name, occupations=(work,), development=wish,
                                 communities=("duan",) if name.startswith("Duan") else ()),
                     Body("Human", senses=("sight", "hearing", "touch")), place=place)
    h.recognise("duan", "heir", "mother", "eldest son", evidence="The red name book.")
    h.recognise("duan", "sister", "mother", "foster daughter",
                evidence="A second entry in the same hand on the same page.")
    p.set_practice("sister", "cliff song", Practice(
        True, available=True, notes="Hold the last breath until the echo comes back twice."),
                   reason="A crossing in hail with both bridges shaking.")
    h.divide("duan", {"land": "mother", "treasury": "mother", "bridges": "aunt",
                      "picking": "keeper", "rites": "mother"},
             evidence="The terrace survey and the bridge partnership's accounts.")
    h.owe("winter", "duan", "worker", 12, unit="basket", crop="first",
          terms="The crews advanced their winter savings after the fire. First picking to Bai.",
          evidence="A deed carried in Si's boot. A thumbprint beside every loan.")
    p.set_state("mother", "ended", reason="Han dies before the buds open.")
    c.advance(90 * DAY)
    h.divide("duan", {"land": "heir", "treasury": "cousin", "rites": None},
             evidence="The magistrate reads the will. The mourning seat is left open.")
    a.set_claim("lenders", Claim("terrace", "Picking crews", "First picking", layer="fruit"),
                reason="Si lodges a copy of the deed.")
    h.owe("repairs", "duan", "builder", 9, unit="string of cash",
          terms="Fen pledged the household's bridge rents against the timber bill.",
          evidence="The bridge ledger bears both stamps.")
    c.harvest.reap("first", Crop(
        "Frost peaches", "basket", "terrace", "keeper", 3, 4, "Duan Han", "Resident gardeners",
        "Duan Rei", "First picking to Bai", "Tan Li weighs each basket.", shelf_life=120,
    ))
    c.social.propose("cross", "aunt", ("aunt", "sister", "worker", "heir"),
                     "Qiao sings for Bai alone to cross this dawn and collect the first picking.")
    c.social.answer("cross", "aunt", "accept")
    c.establish("river", "Si has a second buyer for the seedlings upriver.")
    c.tell("heir", "inheritance", "The magistrate",
           "You inherit the terraces. Si keeps the purse. Your aunt owns the bridges.")
    c.tell("heir", "cross", "Aunt Fen's letter",
           "At dawn I can bear one crossing. Let your sister sing for Bai. Will you agree?")
    c.tell("heir", "loan", "Your cousin, unlacing a muddy boot",
           "Twelve baskets for the crews. Here's Mother's mark. I could still sell the seedlings.")
    c.tell("heir", "song", "Qiao at the rail",
           "Ten minutes. The cliffs still know my voice. Have you asked Bai if he'll go?")
    return c


def cross_at_dawn(c: Chronicle):
    """One negotiated crossing after the keeper establishes that the spirits listen."""
    p, a, h = c.people, c.atlas, c.households
    tags = ("quiet cliffs",)
    if (not c.social.agreed("cross") or not h.can_act("duan", "bridges", "aunt")
            or not h.can_act("duan", "land", "heir", place="porch")
            or not p.specialists("cliff song", present="porch", available=True, among=("sister",))
            or any(a.position(who) != "porch" or not p._active(who).mind.can_direct(who)
                   for who in ("sister", "worker"))
            or "hearing" not in p.body("sister").senses):
        raise ValueError("check the signatories, the singer and the crossing party")
    trip = a.plan("porch", "terrace", actor="worker", tags=tags, allowed_routes=("span",))
    if trip is None or trip.legs[0].departure != 90 * DAY + 360:
        raise ValueError("this dawn's crossing is unavailable")
    a.travel("worker", trip.legs[0], tags=tags)
    if "sight" in p.body("worker").senses and p.mind("worker").can_sense("worker"):
        p.perceive("worker", "sight", "terrace", "Above the last plank",
                   "Three long rows of baskets under white cloth.")


def repay(c: Chronicle, quantity: int, *, receipt: str):
    """Tan Li hands over actual baskets. The bridge account is still outstanding."""
    h = c.households
    pledge = h.claim("winter")
    if (_count(quantity) > pledge.remaining
            or not h.can_act("duan", "picking", "keeper", place="terrace")):
        raise ValueError("check the steward and the outstanding claim")
    evidence = "Bai cuts a notch in the split receipt for each basket handed over."
    c.harvest.allocate("first", receipt, quantity, holder="worker", reason=evidence)
    return h.settle("winter", quantity, receipt=receipt, evidence=evidence)
