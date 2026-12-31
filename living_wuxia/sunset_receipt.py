"""XII.10. A repair at the wrong hour could erase a generation of tax relief."""

from .chronicle import Chronicle
from .creation import Design, Finish, Function
from .geography import Place
from .identity import Body, Person
from .routines import Routine


def sunset_receipt() -> Chronicle:
    c = Chronicle()
    c.add_world("pass", reading=1075)
    c.atlas.add_place("porch", Place("pass", "The treasury porch"))
    for key, name in (("mender", "Ru"), ("widow", "Grandmother Pei"), ("collector", "Lei")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight",)), place="porch")
    c.calendar.add("dusk", Routine("pass", "The shadow crosses the counter", 1080, 8, 1440,
                                   place="porch"))
    c.creation.plan("receipt", "mender", Design(
        "Rejoin a torn tax receipt without changing the colour of any dot.",
        "Grandmother Pei", ("hold the seam", "keep the old skyline"),
        "The older gate cast a different shadow on each dot of sunset lacquer.",
        "Rice paste, a sleeve board and a square of oiled paper",
        "Direct evening light writes over an exposed dot.",
        rights="Pei owns the paper and has asked for a repair."))
    c.creation.finish("receipt", Finish("Torn but legible", "Dots on both sides of the tear.", 1,
                                        "Uncommon", "One surviving receipt"))
    c.creation.bind("old light", Function(
        "The last colour held by each dot", "View behind oiled paper at dusk",
        "Reveal the earlier shadow", "A viewer at the counter", "Arm's length",
        "Until the light leaves the valley", "Cover the slip", "Store in the dark",
        "Direct sunset replaces the pattern"), ("receipt",))
    c.establish("tower", "An unbroken gold band runs where the middle watchtower stands today.")
    c.tell("mender", "terms", "Lei",
           "Show me a payment from before the third tower and I can spare her the second levy.")
    c.tell("mender", "warning", "Your teacher's old caution",
           "Read it through oil paper. One breath of direct evening sun will repaint the dots.")
    c.tell("mender", "time", "The stair clock",
           "Five minutes until the light reaches the porch. Pei offers her sleeve as a shade.")
    return c


def read_shadow(c):
    """One indirect reading. A witness still has to convince the collector."""
    if not c.calendar.active("dusk", place="porch") or c.atlas.position("mender") != "porch":
        raise ValueError("wait for the porch light")
    if ("sight" not in c.people.body("mender").senses
            or not c.people.mind(c.people.owner("mender")).can_sense("mender")):
        raise ValueError("the colours require sight")
    result = c.fact("tower")
    c.creation.activate("old light", "mender", ("receipt",), target="mender", result=result)
    c.people.perceive("mender", "sight", "skyline", "Through oiled paper", result)
    c.creation.test("receipt", "Indirect evening light", met=("keep the old skyline",),
                    evidence=result, witnesses=("mender",))


def mend_in_place(c, *, shaded: bool):
    """The exposed part of the repair happens at this instant on the porch."""
    if type(shaded) is not bool or c.atlas.position("mender") != "porch":
        raise ValueError("choose whether to shield the work on the porch")
    f = c.creation
    if len(f.get("receipt").finishes) != 1:
        raise ValueError("the torn edges have already been joined")
    exposed = not shaded and c.calendar.active("dusk", place="porch")
    f.refit("receipt", "mender", Finish(
        "An invisible seam", "The dots on both edges align under the finest lens.", 5,
        "Uncommon", limits=("The old light is gone.",) if exposed else ()),
        preserve=() if exposed else ("old light",), sever=("old light",) if exposed else (),
        reason="The paper takes today's shadow." if exposed else "The lacquer stays out of sun.")
    return f.test("receipt", "Light across the join", met=("hold the seam",),
                  failed=("keep the old skyline",) if exposed else (),
                  evidence="The seam holds. The old colours need separate evidence.")
