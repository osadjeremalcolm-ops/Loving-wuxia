"""XI.8. A night of quiet promised to three pupils at a hall with two free keys."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .institutions import Institution
from .rosters import Allocation, Facility, Shift
from .routines import Routine

DUSK = 18 * 60
NIGHT = 12 * 60


def quiet_chambers() -> Chronicle:
    c = Chronicle()
    c.add_world("slope", reading=DUSK - 60)
    c.atlas.add_place("hall", Place("slope", "House of the Lime Tree",
                                    landmarks=("A key board above the kettle",)))
    for key, name, occupation in (
        ("bursar", "Shan", "Keeper of the room keys"),
        ("reed", "Old Reed", "Retired drill master"),
        ("yu", "Madam Yu", "Retired gardener"),
        ("guest", "Six Leaves", "Visiting scholar"),
        ("sen", "Sen", "Apprentice physician"),
        ("lu", "Lu", "Apprentice tailor"),
        ("pei", "Pei", "Copyist"),
        ("aunt", "Aunt Kou", "Print maker"),
    ):
        c.people.add_person(key, Person(name, occupations=(occupation,)),
                            Body("Human", senses=("hearing", "sight")), place="hall")
    c.institutions.found("house", Institution(
        "House of the Lime Tree", "A recovery hall", "hall",
        "Offer a quiet night to practitioners who work by day.",
        "Fees for pressing leaves and copying prescriptions.",
        "The clinic, the tailoring lane and the old drill yard.",
        "Each guest leaves a line of verse for the next one.",
    ), founder="bursar", reason="The clinic lends Shan its old rooms.", powers=("allocate",))
    r = c.rosters
    for key, source, features in (
        ("reed-bed", "The clinic's low bed beside the bell", ("warm",)),
        ("garden", "A shuttered room by the water stair", ("dark",)),
        ("ashes", "The old drying room", ("warm", "private")),
        ("study", "A study lined with dark blue felt", ("dark", "private")),
        ("well", "The well room has two doors and no window", ("dark", "private")),
        ("stove", "The stove room shares the bakery flue", ("warm", "private")),
    ):
        r.provide(key, "house", Facility("hall", source, features), by="bursar",
                  reason="Shan tests the latch and the draft.")
    for name, key, person, reason in (
        ("knee", "reed-bed", "reed", "Old Reed is learning to bend the knee again."),
        ("eyes", "garden", "yu", "Yu needs the dressing kept out of the light."),
        ("repair", "ashes", "", "The joiner has lifted the floorboards."),
        ("visit", "study", "guest", "Six Leaves has a written promise for tonight."),
    ):
        need = Shift(name, "hall", DUSK, NIGHT, facilities=(key,), recipient=person)
        r.book("house", Allocation(need, facility=key), by="bursar", reason=reason)
    c.calendar.add("empty", Routine("slope", "Kou is between print runs", DUSK, NIGHT,
                                    place="hall"))
    c.social.propose("loan", "aunt", ("aunt", "bursar"),
                     "Use my print shop tonight if the hall packs the morning orders.")
    c.establish("screen", "Pei is trying the snow-moth step. His family forbids a public lesson.")
    c.tell("bursar", "keys", "The joiner",
           "I count six chambers. Two elders, one scholar and a floor in pieces. Two keys left.")
    c.tell("bursar", "requests", "The slate by the kettle",
           "Sen needs darkness until dawn. Lu needs warmth. Pei asks for a room with a bolt.")
    c.tell("bursar", "offer", "Aunt Kou",
           "I'll let one of you have my shop if you can get the morning orders packed.")
    return c


def requests():
    return tuple(Shift(name, "hall", DUSK, NIGHT, needs=(need,), recipient=who)
                 for who, name, need in (("sen", "shade", "dark"), ("lu", "fire", "warm"),
                                         ("pei", "bolt", "private")))


def borrow_shop(c: Chronicle):
    """Aunt Kou makes her workshop available in exchange for the morning packing."""
    if not c.social.agreed("loan") or c.reading("slope") > DUSK:
        raise ValueError("the two keepers must agree before the night begins")
    for who in ("aunt", "bursar"):
        c.people._check_travel(who)
        if c.atlas.position(who) != "hall":
            raise ValueError("both keepers must be here to pass the key")
    c.rosters.provide("shop", "house", Facility(
        "hall", "The print shop bolts from the inside.", ("private",), hours="empty",
    ), by="bursar", reason="Kou lends the workshop in exchange for packing at dawn.")
