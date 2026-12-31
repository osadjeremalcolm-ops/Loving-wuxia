"""XII.17. A cup may hold its shape longer than its song."""

from .chronicle import Chronicle
from .dawn_basket import DAY, NOTE, dawn_basket, first_load, last_six
from .services import Service


def borrowed_note() -> Chronicle:
    c = dawn_basket(song=True)
    first_load(c)
    last_six(c)
    c.services.set("cold", Service(
        "oven", "Sing again into cooled porcelain", price=1, provider="singer",
        terms="A copper rim for each cup. Touch the whole row before the crane bends.",
    ), reason="Su discovers an echo in a cold cup by the well.")
    c.establish("voice", "Su lost her first note to a potter who sold it as a winter bell.")
    c.tell("potter", "shelf", "A kettle on the high shelf",
           "Nine cups left. Six answer the water. Three give only the sound of pouring.")
    c.tell("potter", "voice", "Su holds out a hand for the kettle",
           "I can sing over cold porcelain. A copper each, just before the crane bows. "
           "And I want my name on the box this time.")
    return c


def sing_at_dawn(c: Chronicle):
    """One possible agreement. The potter waits, signs and pays for two rows."""
    if c.now != DAY * 3 // 2:
        raise ValueError("begin when the last six have cooled")
    c.advance(c.reference_duration("coast", DAY // 2))
    c.establish("signature", "Shen Li paints Su's name beside her own on the lid.")
    for batch in ("first", "last"):
        c.workshops.treat(batch, "cold", effect=NOTE, life=DAY,
                          reason="Su taps a coin against each cup and sings.")
