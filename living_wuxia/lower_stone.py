"""XIII.12. At the Folded Stair the downhill road runs up a wall."""

from .chronicle import Chronicle
from .discoveries import Discovery
from .geography import Claim, Place
from .identity import Body, Person
from .interiors import Habitat
from .wilds import Ecology, TreasureSource


def lower_stone() -> Chronicle:
    c = Chronicle()
    c.add_world("snow")
    c.atlas.add_place("step", Place("snow", "The Folded Stair"))
    c.people.add_person("guide", Person("Lu"), Body("Human", senses=("touch",)), place="step")
    c.interiors.habitat("step", Habitat(("paired slopes",), ("one fall reaches both banks",)),
                        reason="The same avalanche has two resting places.")
    c.atlas.set_claim("school", Claim("step", "Bell School", "Leave both slopes intact"),
                      reason="The pupils pass this way in winter.")
    w = c.wilds
    w.add("fold", Ecology("step", "A folded snow bed", "Returns the avalanche",
                          "A hollow below the snow line where birds can nest"))
    w.register("fall", TreasureSource(
        "fold", "pebble", "Forty winters of a single travelling fall",
        "Two faces polished by one stone", "Pulls toward the lower connected surface",
        "Leave the paired slope in place", "The school claims the crossing",
        needs=("paired slopes",), laws=("one fall reaches both banks",)))
    w.season("fall", "Two-faced stone", 1, evidence="A single pebble in the upper stair.")
    c.discoveries.record("level", Discovery(
        "The lower face", "step", "guide", "A thread of silk rises when weighted.",
        "Hang the pebble between two gloved fingers.", materials=("Two-faced stone",),
        conditions=("paired slopes",), laws=("one fall reaches both banks",)))
    c.establish("level", "The thread leans up the wall toward the buried gate.")
    c.tell("guide", "offer", "The stone buyer",
           "A silver bar if you open both banks and let me sieve the scree.")
    c.tell("guide", "step", "A schoolgirl",
           "My brother says the downhill road starts at the third nail in the wall.")
    return c


def weigh(c):
    """A repeatable test of a real specimen. The bank is part of the working."""
    lot = c.harvest.lot("pebble")
    if (lot.crop != "pebble" or lot.holder != "guide" or lot.place != "step"
            or not c.harvest.available("pebble") or "touch" not in c.people.body("guide").senses):
        raise ValueError("Lu needs the stone here")
    materials = (c.harvest.crop(lot.crop).name,)
    possible = c.discoveries.assess("level", "step", materials=materials, body="guide").possible
    result = c.fact("level") if possible else "The pebble hangs like any other stone."
    trial = c.discoveries.trial("level", "step", success=possible, outcome=result,
                                evidence="The angle of the silk", body="guide", materials=materials)
    c.people.perceive("guide", "touch", "level", "The silk between your fingers", result)
    return trial
