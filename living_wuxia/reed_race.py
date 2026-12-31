"""Scale VI. A quick step at the red reed still leaves a knot to tie."""

from .bouts import Terms
from .chronicle import Chronicle
from .examples import reed_sky
from .identity import Body, Person
from .reserves import Reserve


YARD = "Willowwake · Low practice yard"
COMPANY = (("wen", "Wen"), ("qiu", "Judge Qiu"))
START = 6 * 60


def reed_race() -> Chronicle:
    """Open an agreed spar at dawn, before Fei chooses how to answer Wen."""
    c = reed_sky(cosmology=True)
    c.advance(START)
    for key, name in (("fei", "Fei"), *COMPANY):
        c.people.add_person(key, Person(name, homes=("willowwake",)),
                            Body("Human", senses=("sight", "hearing", "touch")), place="willowwake")
    c.progression.establish("wen", 3, basis="One charge survives the whole morning's drill.",
                            functions=("stored current",))
    c.progression.establish("fei", 2, basis="A current returns through both ankles.",
                            functions=("ankle return",))
    for key in ("wen", "fei"):
        c.practitioners.track("willowwake", key, martial=True, source="Low yard register")
    c.reserves.set("wen", "qi", Reserve(6, 6, 2), reason="Dawn gathering")
    c.reserves.set("fei", "stamina", Reserve(4, 4, 3), reason="After the warm-up")

    c.power.calibrate("stride", "wen", "burst", burst_m=5, function="stored current",
                      costs={"qi": 2}, uses=("push off",),
                      basis="Wen crossed the five chalked metres on a single release.")
    c.power.calibrate("planks", "fei", "burst", burst_m=2, costs={"stamina": 1},
                      uses=("push off",), basis="Two dry metres around the end of the trough.")
    c.power.calibrate("float", "fei", "burst", burst_m=1, function="ankle return",
                      costs={"stamina": 3}, uses=("push off", "balance"),
                      basis="Fei crossed a metre by pinning the loose bamboo under one foot.")
    c.power.calibrate("read", "fei", "reaction", uses=("watch",),
                      basis="The yard mirror measured Fei's first response to a falling thread.")
    c.people.perceive("fei", "sight", "thread", "The yard mirror at half speed",
                      "In each practice start the yellow thread on Wen's heel lifted "
                      "just before his foot left the ground.")
    c.bouts.challenge("reed", "wen", "fei", Terms(
        "willowwake", "Dawn footwork spar", "Tie the first clean knot on the red reed",
        "Wen leads. Fei may anticipate. Either approach and reinforced footwork are allowed.",
        "Contact with the other entrant or disturbing their ribbon",
        "A fall in the trough or a false commitment to a feint",
        "The winner chooses the next drill", "qiu"))
    for key in ("wen", "fei"):
        c.bouts.answer("reed", key, "accept")
    c.bouts.start("reed", position="Wen's five-metre lane faces Fei's side of the trough.")
    c.scenes.say("tease", "wen", "thread", "You keep looking at my heel. Shall I twitch it?",
                 source="Wen", to=("fei",), witnesses=("qiu",))
    c.scenes.pause("fei", "You each hold a ribbon. First clean knot on the red reed wins. "
                   "Wen has five metres of open ground. You have two metres of dry planks "
                   "around the trough or one "
                   "straight across a loose bamboo float. Pinning it will take most of your "
                   "remaining strength. In practice the yellow thread on Wen's heel always "
                   "rose a breath before he sprang.",
                   location=YARD, company=COMPANY, last="thread")
    return c


def straight_race(c):
    """Preview the dry run if Fei waits for the launch itself."""
    return c.power.preview_race("stride", "planks", "read", first_m=5, response_m=2)


def read_the_heel(c):
    """Commit to the first flick. In this continuation Wen follows through."""
    return _rush(c, "planks", 2, 30_000,
                 "The mirror shows the thread lifted thirty milliseconds before this launch. "
                 "Fei committed to the planks on that cue.",
                 "The yellow thread jumps. This time Wen comes with it. "
                 "You plant both feet on dry boards.")


def take_the_float(c):
    """Wait for a real launch, then spend the strength to pin the rolling float."""
    return _rush(c, "float", 1, 0,
                 "Fei waited for Wen to leave the ground, then crossed on the pinned float.",
                 "Wen springs. Your heel drives the bamboo under. The float is already rolling back up.")


def _rush(c, route, distance, warning, evidence, moment):
    if c.scenes.resume("fei").local != START:
        raise ValueError("recover the opening of the spar")
    for key in ("fei", "wen", "qiu"):
        c.harvest._present(key, "willowwake")
    c.scenes._listener("fei", "sight")
    rush = c.power.race("rush", "stride", route, "read", first_m=5, response_m=distance,
                        warning_us=warning, evidence=evidence, bout="reed")
    if rush.margin_us > 0:
        moment += " You reach the reed first. Wen's ribbon curls over yours."
    elif rush.margin_us < 0:
        moment += " Wen reaches the reed first. His ribbon brushes your knuckles."
    else:
        moment += " Both ribbons reach the reed together."
    c.people.perceive("fei", "sight", "reed", "The first rush", moment)
    return c.scenes.pause("fei", moment, location=YARD, company=COMPANY,
                          awaiting="Neither knot is tied. What do you do with the free end?")
