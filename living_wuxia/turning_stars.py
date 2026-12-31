"""XIII.16. In another reach an older hunter carries a sky within its eye."""

from .bright_parasols import jaw, lower_dark
from .chronicle import Chronicle
from .discoveries import Discovery
from .geography import Place
from .identity import Body, Community, Person, Practice
from .interiors import Habitat, Interior


def turning_stars() -> Chronicle:
    c = lower_dark()
    jaw(c, "old", "The Shallow Star",
        "She followed the movement of a reflected star from one pool to the next.", boats=True)
    c.progression.establish("old", "World Core Formation",
        basis="Her seed kept a star's position after its light departed. A later interior "
              "held two distinct seas. Now the return of borrowed light regulates both "
              "seas under a change of load, even while she sleeps.",
        functions=("hold the position of a light", "balance the two tides"))
    c.add_world("undersky", 12, parent="dark")
    c.atlas.add_place("observatory", Place("undersky", "Copper Needle Harbour"))
    c.atlas.add_place("nets", Place("undersky", "The tide fields"))
    c.people.add_community("watch", Community(
        "The Long Watches", places=("observatory", "nets"),
        customs=("The first moving star starts the calendar.",),
        institutions=("A river captain can demand a second sighting before the nets open.",)),
        reason="Five harbours agreed on a common hour after the fixed years.")
    c.people.add_person("navigator", Person("Yin", communities=("watch",)),
                        Body("Silver swimmers", senses=("sight", "pressure")), place="observatory")
    c.people.set_practice("navigator", "read drift", Practice(True),
                          reason="Yin has steered the winter nets through two turns.")
    c.interiors.found("undersky", Interior(
        "observatory", "The distance between a star and where its light once fell.",
        "Stored positions govern the ebb of the tide fields.", governments=("watch",),
        reach="Reflected position alone survives the loss of the light.",
        contingency="The tide captains have a second chart in salt relief."),
        founder="old", reason="The old jaw can hold a sky while turning under the islands.")
    c.interiors.habitat("observatory", Habitat(conditions=("visible sky",),
                        laws=("a position persists",)), reason="The tower is above the mist.")
    c.discoveries.record("drift", Discovery(
        "The first gap", "observatory", "navigator",
        "When the Needle vanishes first the tide has twice turned inward.",
        "Measure the first gap against the copper rim before the stars begin to move.",
        conditions=("visible sky",), laws=("a position persists",), skill="read drift"))
    c.people.add_person("examiner", Person("Lan"), Body("Human", senses=("sight",)), place="ford")
    c.hunts.observe("old", "examiner", "sight", subject="eye", source="The examiner's prism",
                    sign="The returning light is regulated inside an enduring world.")
    c.establish("court", "The court has found two buyers for the eye. Neither knows of the harbours.")
    c.tell("navigator", "sky", "Your copper rim",
           "The Needle is the first light to vanish. The empty place still pulls at the tide.")
    c.tell("navigator", "nets", "The captain", "Open the nets inland, or wait for another reading?")
    return c


def inward_turn(c):
    """One outer turn confirms an inner forecast without making contact."""
    place = "observatory"
    if (c.interiors.get("undersky").host != "old" or c.atlas.position("old") != "ford"
            or c.discoveries.trials("drift") or not c.discoveries.assess(
                "drift", place, body="navigator").possible):
        raise ValueError("establish a fresh observation and the host's position first")
    c.harvest._present("old", "ford")
    c.advance(5)
    c.interiors.record("undersky", place, "The other lights move inland.",
                       cause="The Shallow Star turns toward the island.",
                       effects=("The first current carries the nets into the tide fields.",))
    result = c.discoveries.trial("drift", place, body="navigator", success=True,
                                 outcome="The tide turns inland.",
                                 evidence="The net floats touch the inner wall an hour later.")
    c.tell("navigator", "sky", "From the harbour wall", result.evidence)
    return result
