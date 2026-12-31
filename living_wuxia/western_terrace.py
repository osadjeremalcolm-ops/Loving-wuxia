"""X.15. A shoemaker considers leaving her seal at the western terrace."""

from dataclasses import replace

from .chronicle import Chronicle
from .geography import Place, Route
from .gifts import Gift
from .heaven import Office
from .identity import Body, Person
from .routines import Routine


def western_terrace() -> Chronicle:
    c = Chronicle()
    c.add_world("hill", reading=18 * 60)
    c.atlas.add_place("west", Place("hill", "The western terrace"))
    c.atlas.add_place("steps", Place("hill", "The repaired steps", parent="west"))
    c.atlas.add_place("east", Place("hill", "The sandal dance"))
    c.atlas.add_route("walk", Route("steps", "east", duration=45))
    p = c.people
    p.add_person("cobbler", Person(
        "Old Ji", occupations=("Cobbler", "Keeper of the western paths"),
        spiritual_source="Nine generations have brought Ji their children's first shoes.",
        development="She has made wooden sandals all her life and never danced in them.",
    ), Body("Ancestor", senses=("hearing", "scent", "touch")), place="steps")
    p.add_person("deputy", Person(
        "Min Shu", occupations=("Terrace attendant",),
        development="He knows each ledge by the colour of the flowers above it.",
    ), Body("Human", senses=("hearing", "sight")), place="steps")
    p.add_person("grandson", Person("Ji Lian", occupations=("Porter",)),
                 Body("Human", senses=("sight", "hearing")), place="steps")
    c.gifts.grant("heel", "cobbler", Gift(
        "Lasting Step", "Personal gift", "A hundred years of fitting shoes", "Ear",
        "Distinguish worn heels by rhythm.", "Name a returning walker by their tread.",
        "Familiar wear only.", "Learn the sound of a new gait.",
        expressions=("name a walker",),
    ), reason="Ji recognised the postwoman on the far side of the hill.")
    c.gifts.grant("seal", "cobbler", Gift(
        "Seal of the western paths", "Object", "The masons' first compact", "Sash",
        "Warm beneath the thumb.", "Press the mark into repaired stone.",
        "Bound to western stone.", "Add a repaired path.", movable=True,
    ), reason="Ji accepted the seal at the first stone raising.")
    c.heaven.install("paths", Office(
        "Keeper of the western paths", ("steps",), ("first warning",),
        "Hear the first stirring of falling stone and warn the walkers.",
        "The masons stamp each repaired step.", "Only steps marked by the seal.", seal="seal",
    ), holder="cobbler", reason="The upper stair bears a single run of prints.")
    c.calendar.add("handover", Routine("hill", "First watch of the new keeper", 30 * 60, 30,
                                      place="steps", participants=("deputy", "cobbler")))
    c.social.propose("watch", "deputy", ("cobbler", "deputy"),
                     "At dawn, let me take the seal and stand the western watch.")
    c.gifts.bind("watch", "seal", "deputy")
    c.social.answer("watch", "deputy", "accept")
    c.heaven.offer("stones", "grandson", "Is the upper stair still safe for the milk cart?",
                   offering="A stone in the watch box.", office="paths")
    c.heaven.offer("shoes", "grandson", "Grandmother, will you fit a first pair for my girl?",
                   offering="Two reed soles wrapped in orange peel.", person="cobbler")
    c.establish("walker", "The postwoman's blue heel has a split that makes a double tap.")
    c.tell("cobbler", "dance", "A letter pinned to a dancing shoe",
           "Auntie, come east tomorrow. Even the fiddlers dance in wooden sandals here.")
    c.tell("cobbler", "watch", "Min Shu",
           "I can stand the dawn watch. Will you show me how to tell who's under the stones?")
    return c


def retire(c: Chronicle) -> None:
    """One voluntary handover. Have Ji answer the proposal before advancing to dawn."""
    if (not c.calendar.active("handover") or not c.social.agreed("watch")
            or c.heaven.holder("paths") != "cobbler"
            or any(c.atlas.position(who) != "steps" or not c.people._active(who).mind.can_direct(who)
                   for who in ("cobbler", "deputy"))):
        raise ValueError("the agreed dawn handover needs both keepers at the stair")
    c.gifts.move("seal", "deputy", agreement="watch", permission="Both keepers agreed",
                 cost="Ji gives up the warning.", reason="Min Shu ties the seal to his sash.")
    c.heaven.transfer("paths", "deputy", reason="The masons witness the first watch.",
                      support="Ji's family still brings her each child's first shoes.")
    title = c.heaven.office("paths").title
    old, new = c.people.person("cobbler"), c.people.person("deputy")
    c.people.revise_person("cobbler", replace(old, occupations=tuple(
        job for job in old.occupations if job != title)), reason="Ji retires.")
    c.people.revise_person("deputy", replace(new, occupations=(*new.occupations, title)),
                           reason="Min Shu takes the watch.")
    if "touch" in c.people.body("cobbler").senses and c.people.mind("cobbler").can_sense("cobbler"):
        c.people.perceive("cobbler", "touch", "sash", "Under your thumb",
                          "A thin square in the warm cloth. The hill still hums under your feet.")


def warning(c: Chronicle) -> None:
    """The first rumble reaches the seal. The keeper decides who can be warned in time."""
    h = c.heaven
    holder = h.holder("paths")
    body = c.gifts.holder("seal")
    if (holder is None or c.people.owner(body) != holder or "hearing" not in c.people.body(body).senses
            or not c.people.mind(holder).can_sense(body)):
        raise ValueError("no listening keeper")
    h.sign("fall", "steps", "The thumbprint in the seal jumps twice.",
           causes=("Water has worked under the top stair.", "The sealed tread reports a slip."),
           effects=("One slab comes loose.",), office="paths", power="first warning")
    c.people.perceive(body, "hearing", "fall", "The western seal",
                      "A grinding above the milk stair. Two quick taps under it.")
