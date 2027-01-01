"""One life beside the nine Lan keepers. Outcomes are authored for this comparison."""

from .cosmology import WorldProfile
from .geography import Place
from .identity import Body, Person
from .interiors import Interior
from .lifetime_scale import assess_lifetime
from .progression import Demonstration
from .reserves import Reserve


# Years mark scenes in Fen's biography. An available teacher or a date alone
# supplies no breakthrough. The final two trials need equipment from a boat.
_TRIALS = {
    4: (8, 23, 26, "Return the current during sleep",
        "Fen wakes to find the current still turning without a guide.",
        "The low circuit restarts on its own.", 260),
    5: (40, 55, 68, "Hold a seed inside a cold kiln",
        "The clay splits. A warm grain of soil still grows inside Fen.",
        "The grain feeds itself between firings.", 410),
    6: (108, 147, 163, "Open the warm grain into a lasting shore",
        "The boatmen break the sounding jar. A tiny shore keeps its own tide.",
        "A shore remains through a second ebb with the jar gone.", 690),
}


def apprentices(c):
    for name, key, rank, age, basis in (
        ("Du Jian", "du", 5, 122, "A bright seed survives in the ashes of the reed."),
        ("Potter Fen", "fen", 3, 35, "A gathered current holds through a night firing."),
    ):
        c.people.add_person(key, Person(name, homes=("ford",)),
                            Body("Human", senses=("sight", "hearing", "touch")), place="ford")
        c.progression.establish(key, rank, basis=basis)
        c.practitioners.track("middle-reach", key, martial=False, source="The west bank roll")
        c.longevity.register(key, age, reason="Kiln and ferry records")
    assess_lifetime(c, "du", 430, reason="The reed still roots after every winter.")
    assess_lifetime(c, "fen", 155, reason="The first reading in the kiln yard.")
    c.reserves.set("fen", "qi", Reserve(5, 5, 3), reason="Evening circulation")
    _begin(c, 4)


def _begin(c, rank):
    c.training.begin(f"clay-{rank}", "fen", _TRIALS[rank][3], target=rank)


def firing(c, season):
    p = c.progression
    rank = p.get("fen").rank + 1
    if rank not in _TRIALS:
        return
    first, trial, retry, method, sign, retained, estimate = _TRIALS[rank]
    year = season.year
    if year not in (first, trial, retry):
        return
    course, key = f"clay-{rank}", f"firing-{year}"
    closed = season.war and season.war.closed
    missing = 5 - c.reserves.get("fen", "qi").amount
    if missing:
        c.reserves.recover("fen", "qi", missing, reason="Rest between kiln trials")
    c.training.record(course, "Balance the glaze at the instant the fire dies.",
                      spent=600 if closed else 3600, conditions="The salt kiln",
                      interruption="No sounding jar arrived." if closed else None)
    p.offer(key, "fen", method, course=course, risk="The clay can split before the current turns.")
    p.answer(key, "fen", "accept")
    if year == first:
        outcome, change = "partial", "Fen learns to feel the cooling lip without touching it."
        evidence = Demonstration("The pulse fades when the jar is removed.", "A borrowed kiln",
                                 "borrowed", change)
    elif closed:
        outcome, change = "interrupted", "The outer watch recalls the grain boats."
        evidence = Demonstration("The boats carried the last sounding jars.", "River watch",
                                 "uncertain")
    else:
        outcome, change = "success", retained
        evidence = Demonstration(sign, "A second firing without the guiding array",
                                 "independent", retained)
    p.resolve(key, outcome, evidence, changes=change, costs={"qi": 2})
    if outcome == "success":
        assess_lifetime(c, "fen", estimate, reason=sign)
        if rank < 6:
            _begin(c, rank + 1)
        else:
            c.add_world("clay", parent="sky")
            c.atlas.add_place("strand", Place("clay", "The warm shore"))
            c.interiors.found("clay", Interior("strand", "The glazed rim", "A returning tide"),
                              founder="fen", reason=sign)
            c.cosmos.chart("clay", WorldProfile("Kiln Shore", "Fen's first world", "Tide"),
                           parent="sky", reason=retained)
            c.inner_worlds.survey("clay", 1, evidence="One square kilometre at low water")
