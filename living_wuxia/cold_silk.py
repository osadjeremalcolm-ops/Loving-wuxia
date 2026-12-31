"""XV.8. A bargain on the switchback and three possible orchard histories."""

from dataclasses import replace

from .second_frost import DAY, at_shed, walk
from .traces import SignOfPassage


TERMS = ("Hold the east shutter one finger wide while I carry the little ones across. "
         "Leave the west shut until they shed their skins.")


def cold_silk():
    """Follow the two warnings up to Old Dust. Leave Yan's decision open."""
    c = at_shed()
    read_shed(c)
    walk(c, "switch")
    return meet_elder(c)


def read_shed(c):
    """Cao can point out the damp without committing the visitor to the climb."""
    _unworked(c)
    c.harvest._present("cao", "shed")
    c.traces.search("walker", "release", method="Turn the pegs and read the folded paper.",
                    senses=("sight",), examined=("shelves", "note"), spent=3)
    c.tell("walker", "vents", "Grandmother Cao",
           "We scraped the lower mouths. Two above are out of reach. "
           "The moths come down to feed before we light the lamps now. "
           "My neighbours want to cut steps up the face.")


def meet_elder(c):
    """Old Dust can negotiate with someone who came straight to the stones."""
    _unworked(c)
    _unused(c.social.proposal, "finger")
    c.harvest._present("elder", "stones")
    c.harvest._present("walker", "stones")
    c.traces.search("walker", "release", method="Sight along the old stain to the silk cradles.",
                    senses=("sight",), examined=("line",), spent=4)
    c.tell("walker", "offer", "Old Dust's folded wings",
           "The strokes of a letter meet when the moth shuts its wings. " + TERMS)
    c.social.propose("finger", "elder", ("elder", "walker"), TERMS)
    c.social.answer("finger", "elder", "accept")
    return c


def _unworked(c):
    if c.wilds.active("vent") != ("silk",) or c.wilds.pressure("damp").local_end is not None:
        raise ValueError("the orchard has already changed")
    if "cold field" not in c.interiors.habitat_history("shed")[-1].habitat.conditions:
        raise ValueError("the shed has already lost its cold")


def _unused(lookup, key):
    try:
        lookup(key)
    except KeyError:
        return
    raise ValueError(f"the history already contains {key}")


def _work(c, duration, *changes):
    _unworked(c)
    for key in changes:
        _unused(c.wilds.pressure, key)
    c.harvest._present("walker", "stones")
    if c.reading("fold") + duration >= c.wilds.pressure("damp").local_start:
        raise ValueError("the mould must now be reckoned with")
    c.advance(c.reference_duration("fold", duration))


def _record(c, marks, risk, reason):
    old = c.surveys.history("orchard")[-1].state
    c.surveys.describe("orchard", replace(old, traces=old.traces + " " + marks, risk=risk),
                       reason=reason)


def one_finger(c):
    """Work with the nursery keeper before mould takes hold."""
    offer = c.social.proposal("finger")
    if (offer.participants != ("elder", "walker") or offer.terms != TERMS
            or not c.social.agreed("finger")):
        raise ValueError("both must still agree to move the nursery")
    c.harvest._present("elder", "stones")
    _work(c, 45, "upper")
    c.wilds.resolve("silk", "Old Dust moved the east cradles under the west lip.")
    c.wilds.resolve("damp", "The east draught reaches the pegs before mould sets in.")
    c.wilds.disturb("upper", "vent", "The west mouth still carries a nursery.",
                    "The shed regains half an hour of afternoon warmth.")
    marks = "A row of white cradles trembles under the west lip. The east shutter stands ajar."
    _record(c, marks, "The west brood still needs cold until the moult.",
            "Yan held the shutter while Old Dust ferried the brood.")
    c.tell("walker", "release", "The east shutter", marks)


def lift_both(c):
    """A unilateral release. The preservation field fails, leaving the crop at risk."""
    _work(c, 5, "rush", "wet")
    c.wilds.resolve("silk", "Both shutters tore free of their silk.")
    c.wilds.resolve("damp", "The sudden thaw dried the upper pegs.")
    c.wilds.disturb("rush", "vent", "Both shutters opened together.",
                    "The lower pool runs warm.")
    c.wilds.disturb("wet", "moths", "Water reached the nursery.",
                    "White cradles turn in the eddy.", via="rush", blocks=True)
    site = c.interiors.habitat_history("shed")[-1].habitat
    c.interiors.habitat("shed", replace(site, conditions=tuple(
        name for name in site.conditions if name != "cold field")),
        reason="The release drew the field out through the pool.")
    marks = "White cradles spin on the water. A fresh brown line crosses the old stain."
    _record(c, marks, "Cao must find another way to keep the winter pears.",
            "Yan lifted both shutters together.")
    c.tell("walker", "release", "The flooded sill", marks)


def summer(c):
    """Play the households' response to one unattended season, even after Yan leaves."""
    _unworked(c)
    _unused(c.traces.get, "peg holes")
    onset = c.wilds.pressure("damp").local_start
    if c.reading("fold") > onset:
        raise ValueError("start before the first summer losses")
    lot = c.harvest._check("pale", 4, discard=True)
    bench = c.services.quote("wrap").service
    if lot.place != "shed" or lot.holder != "cao" or bench.capacity != 6:
        raise ValueError("the growers need a new count and a new plan")
    if c.reading("fold") < onset:
        c.advance(c.reference_duration("fold", onset - c.reading("fold")))
    c.harvest.use("pale", 4, discard=True, reason="Four pale pears mould under the high pegs.")
    c.tell("cao", "loss", "The sorting bowl", "Four soft pears. Four cuts in the tally.")
    c.advance(c.reference_duration("fold", 180 * DAY - c.reading("fold")))
    c.wilds.resolve("damp", "The seven households moved the upper racks beside the bench.")
    c.services.set("wrap", replace(bench, capacity=4),
                   reason="Two places at the practice bench now hold racks.")
    marks = "Empty peg holes above. Two places at the wrapping bench filled with racks."
    c.traces.leave("peg holes", "shed", SignOfPassage(
        "A dusty ladder", marks, "sight", "The seven moved the racks to escape mould."))
    _record(c, marks, "The warmth still fails an hour early. Four winter pears are owed.",
            "The growers saved the sound pears and kept the old shutters closed.")
