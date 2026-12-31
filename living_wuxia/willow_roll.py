"""XIV.18. The twelfth loaf and a letter from the reed beds."""

from .chronicle import Chronicle
from .forces import Command, Standing
from .geography import Place, Route
from .identity import Body, Person


def willow_roll() -> Chronicle:
    c = Chronicle()
    c.add_world("ford")
    c.atlas.add_place("ford", Place("ford", "Last Willow"))
    c.atlas.add_place("reeds", Place("ford", "The prison in the reeds"))
    c.atlas.add_route("bank", Route("reeds", "ford", duration=70))
    for key, name, site in (("baker", "Ying", "ford"), ("clerk", "Old Bai", "reeds"),
                            ("runner", "Zhi of the rushes", "reeds")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing")), place=site)
    f = c.forces
    f.commission("escort", Command(
        "Captain Liu", "Bring the estate families to Last Willow.",
        "A safe crossing with their tools.", "Leave the carts if the reeds catch.",
        "The strongest swimmers are tending the burned.", "Bakers supply a loaf a head."), promised=80)
    marks = tuple(f"willow{i}" for i in range(1, 81))
    f.muster("escort", marks, "reeds", reason="The captain checks each tally before crossing.")
    c.advance(360)
    for group, row, source in (
        (marks[:42], Standing("present", "ford"), "Roll outside the ovens."),
        (marks[42:50], Standing("present", "ford", "Burn", "At the surgeon"), "Eight dressings."),
        (marks[50:53], Standing("captive", "reeds", "Burn"), "Three under guard in the infirmary."),
        (marks[53:62], Standing("captive", "reeds"), "Nine under guard at the sluice."),
        (marks[62:68], Standing("dead", "reeds"), "The families identify six bodies."),
        (marks[68:], Standing("missing"), "Nobody saw these twelve after the smoke came down."),
    ):
        f.account("escort", group, row, evidence=source)
    c.establish("brother", "Ying's brother is the third captive in the infirmary, willow53.")
    c.letters.write("leaf", "clerk", "brother",
                    "The third man has your silver tooth and knows the price of flour in autumn."
                    " He is burned, but he can eat. Send the soft kind.",
                    source="Bai's note", carrier="runner")
    c.tell("baker", "bread", "A scorched tally beside the flour", "Fifty loaves for the village.")
    c.tell("baker", "brother", "The miller's daughter",
           "He has a silver tooth, doesn't he? My mother makes them. I can go and ask.")
    return c


def stragglers(c: Chronicle):
    marks = tuple(f"willow{i}" for i in range(69, 74))
    roll = c.forces.roll("escort")
    if any(roll[m].state != "missing" for m in marks):
        raise ValueError("these five are already accounted for")
    c.advance(12 * 60)
    c.forces.account("escort", marks[:4], Standing("present", "ford"),
                     evidence="Four sleep outside the ovens at dawn.")
    c.forces.account("escort", marks[4:], Standing("present", "ford", "Broken arm", "In a sling"),
                     evidence="The fifth came for clean linen.")


def bring_news(c: Chronicle):
    trip = c.letters.preview("leaf", "ford", allowed_routes=("bank",))
    if not trip or not trip.legs or c.atlas.position("baker") != "ford":
        raise ValueError("the runner needs an open bank and a recipient")
    c.atlas.travel("runner", trip.legs[0])
    return c.letters.deliver("leaf", ("baker",))
