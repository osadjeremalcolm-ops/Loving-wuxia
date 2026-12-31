"""A lacquer life. One optional interpretation of VI.4 and VI.9."""

from .channels import Channel, Current, Restriction
from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .reserves import Reserve
from .routines import Routine

ROLL_CALL = Current(("names", "mouth"), 2, "two speakers")
ONE_VOICE = Current(("mouth",), 1, "one speaker")


def opera_mask() -> Chronicle:
    """A wake for two ferry sisters. No choice of voice has been made."""
    c = Chronicle()
    c.add_world("estuary", reading=18 * 60 + 45)
    c.atlas.add_place("hall", Place(
        "estuary", "Hall of the Two Ferries",
        description="A roof full of old tickets. There are two empty benches at the front.",
    ))
    c.people.add_person("mask", Person(
        "Third Seat", occupations=("Speaker for the dead",),
        origin="Awoke when an actor forgot a line and the audience supplied it.",
        development="Has spoken at wakes on both shores for three hundred years.",
    ), Body("Funerary mask", senses=("vibration", "recognition"),
            needs=("breath", "pigment", "a remembering audience"),
            traits=("lacquer mouth",), conditions=("Two names washed from the lining",)),
        place="hall")
    c.people.add_person("player", Person(
        "Old Ning", occupations=("Retired actor",),
        familiar_skills=("Remembers the sisters' arguments over the first fare",),
    ), Body("Human", senses=("sight", "hearing")), place="hall")
    c.calendar.add("wake", Routine("estuary", "The two sisters' last fare", 19 * 60, 60,
                                  place="hall", participants=("mask", "player")))
    c.reserves.set("mask", "breath", Reserve(3, 3, 2, "Hollow behind the mouth"),
                   reason="The company has given the mask breath for the first scene")
    c.channels.set("mask", "names", Channel(
        "lacquer", "hollow", 2, "Keep two parts distinct", "independent",
        restriction=Restriction("injury", 0, "The crowd's old refrain survives",
                                "Fresh water under the paint", "Recover the names in pigment",
                                "The first sister interrupts before the second can finish"),
    ), reason="Rain entered the prop chest")
    c.channels.set("mask", "mouth", Channel(
        "hollow", "audience", 2, "Return a voice to those who remember", "independent",
        traits=("lacquer mouth",), requires=("remembering audience",),
    ), reason="The mouth was dry when the chest opened")
    c.establish("tickets", "An old ticket in the rafters carries both sisters' signatures.")
    c.tell("mask", "wake", "Inside the lacquer",
           "The first sister asks for her fare. When you try to answer, her own voice asks again.")
    c.tell("mask", "wake", "Old Ning",
           "“I was there when they bought the second boat. Want me to take one of the parts?”")
    return c
