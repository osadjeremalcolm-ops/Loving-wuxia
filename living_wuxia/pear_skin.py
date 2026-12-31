"""XV.8. A borrowed principle, a small hoop and three chances at a single pear."""

from dataclasses import replace

from .geography import label
from .markets import Ware
from .second_frost import DAY, at_shed


ATTUNED = "Attuned to one fruit"


def pear_skin():
    """Start with Cao's offer already made. The visitor has yet to take a lesson."""
    return offer_lesson(at_shed())


def offer_lesson(c):
    """Cao may offer the same lesson on a visit already in progress."""
    c.harvest._present("cao", "shed")
    c.harvest._present("walker", "shed")
    lot = c.harvest._check("bruised", 3)
    if (lot.place != "shed" or lot.holder != "cao" or c.legacies.place("skin") != "shed"
            or not c.services.quote("wrap").possible
            or c.interiors.assess("shed", needs=("cold field",)).missing_conditions
            or c.legacies.decisions("skin", "walker", "touch")
            or c.legacies.decisions("skin", "walker", "boundary")):
        raise ValueError("settle the changed terms of the lesson first")
    try:
        c.markets.ware("hoop")
    except KeyError:
        pass
    else:
        raise ValueError("the practice hoop is already accounted for")
    c.harvest.allocate("bruised", "practice", 3, holder="walker",
                       reason="Cao leaves three windfalls on Yan's end of the bench.")
    c.markets.register("hoop", Ware("Willow hoop", ATTUNED, "shed", "walker", "walker"),
                       "Cao gives Yan the little hoop her son has outgrown.")
    c.legacies.access("skin", "walker", "touch", granted=True, by="cao",
                      reason="Any packer can learn where the chill stops.")
    c.legacies.access("skin", "walker", "boundary", granted=False, by="cao",
                      reason="The seven households decide who may handle the warehouse cord.")
    c.tell("walker", "bench", "Grandmother Cao",
           "Those three windfalls are yours. Sit a pear in the little hoop, stem up. "
           "Shall I show you where to put your thumb?")
    c.tell("walker", "bench", "Grandmother Cao",
           "Tie a different thread to each stem. Tomorrow at six we can cut them open.")
    return c


def _at_bench(c, sense):
    c.harvest._present("walker", "shed")
    if (c.people.owner("walker") != "walker" or not c.people.mind("walker").can_sense("walker")
            or sense not in c.people.body("walker").senses):
        raise ValueError("Yan needs to perceive the fruit at the bench")


def feel(c):
    """Play the accepted lesson. Cao demonstrates on her own packing sample."""
    _at_bench(c, "touch")
    if (not c.services.quote("wrap").possible or not c.harvest.available("bruised")
            or c.interiors.assess("shed", needs=("cold field",)).missing_conditions):
        raise ValueError("Cao needs a fruit and the cold field at the bench")
    return c.legacies.study(
        "skin", "walker", "touch", sense="touch",
        observation="Over one slow breath the peel chills my thumb. Juice at the split stays warm.",
        meaning="Test the sound cheek against the split. A bruise holds yesterday's cold.")


def seal(c, key, *, success, hoop=True):
    """The keeper settles the attempt privately. The thread identifies this one fruit."""
    key = c.harvest._new(key)
    if type(success) is not bool or type(hoop) is not bool:
        raise TypeError("decide the means and the outcome of this attempt")
    _at_bench(c, "touch")
    if "touch" not in c.legacies.understood("skin", "walker"):
        raise ValueError("this experiment depends on the distinction Cao demonstrated")
    fruit = c.harvest._check("practice", 1)
    if (fruit.crop, fruit.holder, fruit.place) != ("bruised", "walker", "shed"):
        raise ValueError("use one of the windfalls set aside for Yan")
    parent, materials = "bare", ()
    if hoop:
        tool = c.markets._held("hoop", "walker")
        if tool.condition != ATTUNED or c.markets.listing("hoop") is not None:
            raise ValueError("the practice hoop must be attuned and free for use")
        parent, materials = "frame", ("attuned hoop",)
    means = c.discoveries.assess(parent, "shed", body="walker", materials=materials)
    if not means.possible:
        raise ValueError("use a working field and a means of guiding it")
    proposal = replace(c.discoveries.get(parent).discovery, originator="walker",
                       name=f"Pear tied with {key}", observation="A split weeps before the cheek.",
                       method="Keep the split up. Test the cheek after each breath.")
    c.discoveries.record(key, proposal, parent=parent)
    c.legacies.reconstruct(
        key, sources=(("skin", "touch"),), gap="When to stop cooling a bruised pear",
        solution=proposal.method, limit="A single windfall on the drying bench",
        claim="Yan's own attempt after a packing lesson")
    c.harvest.allocate("practice", key, 1, holder="walker", reason="Tie a thread to the stem.")
    c.harvest.use(key, 1, reason="Set the test fruit aside, out of the food supply.")
    trial = c.discoveries.trial(
        key, "shed", body="walker", materials=materials, success=success,
        outcome="Cold stops at the peel." if success else "Cold reaches the core.",
        evidence="The split beads over. Internal damage will show after a night on the rack.")
    c.advance(c.reference_duration("fold", 10))
    c.tell("walker", "bench", "The drying rack",
           f"The pear marked {key} glistens on one cheek. The split has closed.")
    return trial


def cut(c, key):
    """Reveal the result once, from six on the following orchard day."""
    key = label(key)
    _at_bench(c, "sight")
    trials = c.legacies.tests(key)
    if (not trials or trials[0].body != "walker" or trials[0].place != "shed"
            or c.harvest.history(key)[0].related != "practice"):
        raise ValueError("identify a pear from Yan's practice tray")
    trial = trials[0]
    if c.reading("fold") < (trial.local // DAY + 1) * DAY + 360:
        raise ValueError("wait until the next morning's inspection")
    subject = f"Cut fruit {key}"
    result = ("The bruise ends just beneath the peel. Clear juice runs down the knife."
              if trial.success else
              "A brown star runs from the seeds to the unbruised cheek.")
    c.establish(subject, result)
    c.tell("walker", subject, "The cut pear", result)
    return result
