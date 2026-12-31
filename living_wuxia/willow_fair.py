"""Scale IV. The guest boats, the blue dragon and one wish for each person."""

from .census import Change
from .chronicle import Chronicle
from .examples import reed_sky
from .harvest import Crop
from .identity import Body, Person
from .intervals import Turning


def demand(c):
    """Plan one wish per person expected at noon, using accessible green stock."""
    return c.population.demand("willowwake", basis="midday", capacity=c.harvest.available("green"))


def willow_fair() -> Chronicle:
    """The baskets are ready. Nobody has taken a scale from the dragon yet."""
    c = reed_sky(cosmology=True)
    c.advance(11 * 60 + 50)
    fair = c.censuses.project("willowwake", Change(
        newly_absent=160, overnight_guests=900, day_visitors=1100),
        source="The boat crews, innkeepers and day ferries")
    for key, name in (("steward", "Wish steward"), ("su", "Boatmaster Su")):
        c.people.add_person(key, Person(name, homes=("willowwake",)),
                            Body("Human", senses=("sight", "hearing")), place="willowwake")
    c.people.attach("su", "figurehead", Body("Carved dragon head", senses=("sight",)),
                    place="willowwake", passive=True,
                    reason="Su sees through the painted eyes on the bow.")
    for key, name, holder, beds, yield_per_bed, purpose in (
        ("green", "Green reed", "steward", 60, 100, "Noon wishes"),
        ("blue", "Blue reed", "su", 1, 80, "Scales for the evening dragon"),
    ):
        c.harvest.reap(key, Crop(name, "leaf", "willowwake", holder, beds, yield_per_bed,
                                "Ferry families", "Young oars", "Ferry families",
                                purpose, "Boatmaster Su and the wish steward"))
    c.intervals.schedule("noon-bell", Turning("sky", 720, "The noon bell",
                                              "Whose wish goes in the water first?"))
    c.establish("tail", "Su's daughter is dancing the dragon's tail for the first time.")
    c.tell("su", "tail", "Yesterday's rehearsal", c.fact("tail"))
    tally = demand(c)
    counts = fair.totals
    c.tell("steward", "roll", "Ferry and inn tallies",
           f"{counts.residents.low:,} residents. Of those, {counts.absent.low:,} away. "
           f"With {counts.overnight_guests.low:,} guests, {counts.overnight.low:,} slept here. "
           f"The day boats bring another {counts.day_visitors.low:,}. Expect {tally.people.low:,} at noon.")
    c.scenes.say("scales", "su", "dragon",
                 "Take what you need from my eighty blue leaves and we'll dance a shorter "
                 "dragon. Or I have forty pairs of rowers willing to share. Shall I call them?",
                 source="Boatmaster Su", to=("steward",))
    c.scenes.pause("steward", "The first wish has already curled its leaf into a little "
                   f"boat. There are {c.harvest.available('green'):,} green leaves and "
                   f"{tally.people.low:,} people expected at the bell. Su lays a blue "
                   "bundle on the scales. She winks. The carved dragon on her bow winks too.",
                   location="Willowwake · The wish tables",
                   company=(("su", "Boatmaster Su"),), last="dragon")
    return c


def borrow_blue(c, *, expected=None):
    """Accept Su's offer of blue leaves for the shortfall only."""
    return _prepare(c, share=False, expected=expected)


def share_leaves(c, *, expected=None):
    """Call only as many consenting pairs as the shortfall requires."""
    return _prepare(c, share=True, expected=expected)


def _prepare(c, *, share, expected):
    c.scenes.resume("steward")
    if c.reading("sky") != 710 or any(c.atlas.position(body) != "willowwake"
                                     for body in ("steward", "su")):
        raise ValueError("recover the opening at the wish tables")
    c.scenes._listener("steward", "sight")
    c.harvest._present("su", "willowwake")
    tally = demand(c)
    if expected is not None and tally != expected:
        raise ValueError("the count or available stock changed")
    if tally.people.low != tally.people.high:
        raise ValueError("agree how many leaves to lay out for an uncertain count")
    people, gap = tally.people.low, tally.shortfall.low
    if share and (gap > 40 or 2 * gap > people):
        raise ValueError("there are too few willing pairs")
    if not share and gap > c.harvest.available("blue"):
        raise ValueError("the blue bundle will not cover the shortfall")
    duration = c.reference_duration("sky", 8 if share else 5)
    if c.intervals.intersections(duration)[0] < duration:
        raise ValueError("resolve the interruption before distributing any leaves")

    if people > gap:
        c.harvest.use("green", people - gap, reason="Lay out the noon wish leaves")
    if gap and not share:
        c.harvest.use("blue", gap, reason="Su offers scales from the dance dragon")
    c.advance(duration)
    if not gap:
        note = "The green leaves cover every name. The blue bundle stays tied."
    elif share:
        leaves = "One leaf carries" if gap == 1 else f"{gap:,} leaves carry"
        note = f"{leaves} two wishes apiece. Two rowers argue over whose end is the bow."
    else:
        note = f"Su counts out {gap:,} in blue, then starts measuring the dragon again."
    c.tell("steward", "tables", "Under the ferry awning", note)
    return c.scenes.pause("steward", "The bell keeper tests the weight of his padded hammer.",
                          location="Willowwake · The wish tables",
                          company=(("su", "Boatmaster Su"),), last="tables")
