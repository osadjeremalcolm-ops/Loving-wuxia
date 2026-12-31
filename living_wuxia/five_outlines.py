"""XIII.17. What the court bought and what the ferry families hoped for."""

from .bright_parasols import jaw, lower_dark
from .chronicle import Chronicle
from .geography import Place
from .hunts import Bounty
from .identity import Body, Person


def five_outlines() -> Chronicle:
    c = lower_dark()
    c.atlas.add_place("sound", Place("dark", "The wide water beyond the autumn channel"))
    for key, name in (("pilot", "Old Peng"), ("hunter", "Sister Luo")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight",)), place="ford")
    for key, name, reason, shape, visitor in (
        ("hook", "Fishhook", "The boat hunter follows the trellised awning.", "A little hook", False),
        ("ox", "Ox", "The only jaw to nest below the west rock.", "Two blunt horns", False),
        ("dice", "Dice", "Waits for the young to finish feeding.", "A square of spots", False),
        ("thread", "Thread", "Comes for the autumn moths.", "A line of beads", True),
        ("basket", "Basket", "Follows Thread only in the cool months.", "A wicker hoop", True),
    ):
        jaw(c, key, name, reason, boats=key == "hook", visitor=visitor)
        c.hunts.observe(key, "pilot", "sight", subject="outlines", source="Peng's autumn tally",
                        sign=shape + " under the ferry steps.")
    c.markets.fund("court", 400, "The levy on painted awnings.")
    c.hunts.post("levy", Bounty("court", "reach", "jaw", 80,
                              "One payment for each distinct jaw taken in the reach."))
    c.tell("hunter", "notice", "The court crier",
           "Any jaw from these waters earns eighty copper. Bring its lower plate.")
    c.tell("hunter", "tally", "Old Peng",
           "Five shapes this autumn. Only three under the ice. I can draw them if you like.")
    c.tell("hunter", "trail", "A boy on the steps",
           "A line of beads there, look. Follow them and you'll find the moths.")
    return c


def take_visitor(c):
    """A possible consequence of a completed hunt. Payment is a separate act."""
    c.harvest._present("hunter", "ford")
    c.harvest._present("thread", "ford")
    if c.souls.tracked("thread"):
        raise ValueError("resolve the soul's departure first")
    c.people.set_state("thread", "ended", reason="Thread dies at the edge of the reach.")
    return c.hunts.collect("thread", "hunter", evidence="One lower plate ringed in white beads.")
