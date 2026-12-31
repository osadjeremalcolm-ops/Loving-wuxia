"""Time bought with an existing reserve, and two examples from VIII.7."""

from fractions import Fraction

from .chronicle import Chronicle
from .gates import Gate
from .geography import Number, Place, label
from .identity import Body, Person
from .interiors import Interior
from .reserves import Reserve
from .routes import Passage, minutes
from .routines import Routine

DAY = 24 * 60
YEAR = 365 * DAY


def sustain_rate(c: Chronicle, world: str, duration: Number, *, body: str,
                 reserve: str, per_minute: Number, fallback: Number, reason: str,
                 consequence: str | None = None) -> Fraction:
    """Commit one charge at the existing rate. Return supported reference minutes.

    Resolve only through the next outside intervention. The outlet must accommodate
    the committed charge. A smaller wheel can be wound in shorter intervals.
    """
    world, reason = label(world), label(reason)
    duration = minutes(duration, positive=True)
    cost = minutes(per_minute, "cost", positive=True)
    fallback = minutes(fallback, "fallback rate", positive=True)
    if not c.interiors.active(world):
        raise ValueError("this interior no longer exists")
    place = c.interiors.get(world).profile.arrival
    available = c.reserves.get(body, reserve).amount
    payment = min(available, duration * cost)
    funded = payment / cost
    if funded == duration:
        c.intervals.require_clear(duration)
    else:
        # Parents precede children. Split the wheel's parent minutes at exhaustion
        # and propagate its actual total to every descendant before paying.
        elapsed = {}
        for name, clock in c._clocks.items():
            parent = duration if clock.parent is None else elapsed[clock.parent]
            if name == world:
                powered = parent * funded / duration
                elapsed[name] = powered * clock.rate + (parent - powered) * fallback
            else:
                elapsed[name] = parent * clock.rate
        c.intervals._require_clear_elapsed(elapsed)
    c.reserves.spend(body, {reserve: payment}, reason=reason, consequence=consequence)
    c.advance(funded)
    if payment == available:
        c.change_rate(world, fallback, reason)
        c.interiors.record(world, place, f"The last charge is spent. The rate falls back to "
                           f"{fallback} local minutes per parent minute.", cause=reason)
        c.advance(duration - funded)
    return funded


def wheel_of_seasons(charge: Number = 20) -> Chronicle:
    """One measure runs the wheel for one standard exterior year."""
    c = Chronicle()
    c.add_world("coast")
    c.add_world("fields", 100, parent="coast")
    c.atlas.add_place("shelf", Place("coast", "Granary above the tide"))
    c.atlas.add_place("mill", Place("fields", "The granary with a hundred shadows"))
    c.people.add_person("sleeper", Person("Yan Xiu", occupations=("Keeper of the calendar",)),
                        Body("Cultivator", senses=("sight", "hearing")), place="shelf")
    c.interiors.found("fields", Interior(
        "mill", "A hundred spokes of stored summer", "Rain and wind turn the lower mill.",
        renewal="The upper wheel takes one measure each coastal year to turn a hundred times.",
        reach="The millers can disengage the upper wheel by lifting its wooden pin.",
        contingency="The lower wheel can keep both banks watered at the coastal pace.",
    ), founder="sleeper", reason="Each shadow once marked the planting day of a different field.")
    c.reserves.set("sleeper", "summer", Reserve(charge, charge, charge, "upper wheel"),
                   reason="Summer caught in the gilt faces of the spokes")
    c.longevity.register("sleeper", 91, reason="Birth record on a granary beam")
    c.people.set_state("sleeper", "dormant", reason="The fifty-year retreat begins.")
    return c


def white_moth() -> Chronicle:
    """The trader reaches the quay. The visitor is still two local days early."""
    c = Chronicle()
    c.add_world("coast")
    c.add_world("moth", 6, parent="coast")
    c.atlas.add_place("quay", Place("coast", "Cloth Market", landmarks=("The brass cocoon",)))
    c.atlas.add_place("hall", Place("moth", "The Halls of the White Moth",
                                   landmarks=("A stair of rolled silk", "Six paper wings")))
    human = Body("Human", senses=("sight", "hearing", "touch"))
    for key, name, occupation, place in (
        ("weaver", "Fan Yin", "Weaver of hours", "quay"),
        ("visitor", "Bei Lu", "Picker of seed silk", "quay"),
        ("trader", "Wu Shun", "Dealer in cocoons", "quay"),
        ("dyer", "Mother Shen", "Keeper of the pattern books", "hall"),
    ):
        c.people.add_person(key, Person(name, occupations=(occupation,)), human, place=place)
    c.interiors.found("moth", Interior(
        "hall", "An unbroken hem of white silk", "A moth turns a wheel on each wing.",
        strain="Damp clogs a wing. The others take up as much of the pull as they can.",
        renewal="The pattern keepers air the wings at the end of each moon.",
        will="Keep the silk under tension, even if the wheels slow.",
    ), founder="weaver", reason="A weaver turned six long winters of waiting into a single one.")
    for key, origin, destination, here, there in (
        ("door", "coast", "moth", "quay", "hall"),
        ("return", "moth", "coast", "hall", "quay"),
    ):
        c.link(key, Passage(origin, destination))
        c.gates.open(key, Gate(here, there, ("body",)), reason="One slit in each face of the case")
    c.calendar.add("pattern", Routine("moth", "Open the pattern book", 20 * DAY, 60,
                                      place="hall", participants=("visitor", "dyer")))
    c.calendar.add("sale", Routine("coast", "Collect the samples", 5 * DAY, 120,
                                   place="quay", participants=("visitor", "trader")))
    c.longevity.register("visitor", 28, reason="Trade pass")
    c.gates.cross("door", "visitor", anchor="The brass case stays bolted to the quay.",
                  exit_plan="Step out through the inner slit.", reason="Select the seed silk")
    c.tell("visitor", "book", "Mother Shen",
           "The book opens on the twentieth day. Leave before then and you take plain silk.")
    c.tell("visitor", "sale", "Wu Shun's tally",
           "At five days I shall meet you at the case. I have two hours before the tide.")
    c.advance(2 * DAY)
    c.change_rate("moth", 2, "A damp wing tears. Only two wheels still take the strain.")
    c.interiors.record("moth", "hall", "The damp wing pulls three others off their axles.",
                       cause="Rain collects in the folds above the stair.")
    c.advance(3 * DAY)
    c.establish("quay", "Wu Shun has arrived with enough silver to buy both samples.")
    c.tell("visitor", "wing", "Twin dials on the inner door",
           "The little dial has turned eighteen days. The large one has turned five. "
           "Two wings are still drawing thread.")
    return c
