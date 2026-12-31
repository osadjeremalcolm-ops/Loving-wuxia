"""XIII.14. The ferry brake is sound. Something is pulling sideways."""

from dataclasses import replace

from .beasts import Beast, Species
from .chronicle import Chronicle
from .geography import Environment, Place
from .hunts import Lure, Pursuit
from .identity import Body, Person
from .interiors import Habitat
from .reserves import Reserve


PARASOLS = (Lure("red parasol", "weaver", ("moving reflection",)),
            Lure("yellow parasol", "bride", ("moving reflection",)))


def lower_dark():
    c = Chronicle()
    c.add_world("dark")
    c.atlas.add_place("reach", Place("dark", "Lower Dark, beneath the floating islands"))
    c.atlas.add_place("ford", Place("dark", "The long ferry crossing", parent="reach"))
    c.interiors.habitat("ford", Habitat(conditions=("mirror surface", "overhead light")),
                        reason="Still water at the edge of an island's shadow.")
    c.beasts.describe("jaw", Species(
        "Lantern jaw", "Fallen birds, moths and the occasional unlucky goat",
        "Paired eyes can follow moving patches of reflected colour.",
        "A rise from deep water", "A drift between the roots of floating islands",
        "The oldest guide the fry to the warm upper shoal.",
        "Juveniles follow the double image of a parent's fins.",
        "A contraction behind the eyes can bring two reflections together for one breath.",
        habitat="Deep water under an open sky"))
    return c


def jaw(c, key, name, history, *, boats=False, visitor=False):
    c.people.add_person(key, Person(name), Body("Lantern jaw", senses=("reflections", "touch"),
                        traits=("paired eyes",)), place="ford")
    c.beasts.identify(key, Beast(
        "jaw", "adult", "Associates movement with food", "Cautious under a broken sky",
        history, "Catch the next bright thing to fall", "Hail on open water",
        territory=("reach",)))
    c.hunts.track(key, "reach", "visitor" if visitor else "resident",
                  habits=("boats", "birds") if boats else ("birds",),
                  seeking=boats, reason=history)
    c.reserves.set(key, "pull", Reserve(3, 6, 3, "Eye muscles"),
                   reason="Strength for one pull after the night's fishing.")
    c.hunts.method(key, "draw", Pursuit(
        "reflections", "moving reflection", 2, "pull", 3,
        "Draw the moving pair together sideways for one breath.",
        "Wait below if the water breaks, rise when something falls.",
        needs=("mirror surface", "overhead light"), blocked_by=("chop",), traits=("paired eyes",)))


def bright_parasols() -> Chronicle:
    c = lower_dark()
    jaw(c, "hook", "Fishhook", "A bright parasol once brought down a tethered goose.", boats=True)
    for key, name in (("pilot", "Old Peng"), ("weaver", "Ming"), ("bride", "Zhu")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "touch")), place="ford")
    c.establish("below", "Fishhook holds one breath under the keel. The left eye follows the red.")
    c.hunts.observe("hook", "pilot", "sight", subject="ripples", source="Low over the rail",
                    sign="Two bright marks slide across the water. Nobody on deck has moved.")
    c.tell("pilot", "deck", "The weaver",
           "She's promised her mother the wedding silk will stay in the shade.")
    c.tell("pilot", "wind", "The boy with the hand fan",
           "Shall I get them all to beat the water? The boat's already leaning.")
    return c


def roughen(c):
    """The old swing disappears. The new danger to the balance of the boat remains."""
    c.atlas.set_environment("oars", Environment(
        "ford", "chop", "White lines cut every reflected patch.",
        "The boat party slapped the water on the same side."),
        reason="The oars miss their count.")


def pull(c):
    """One possible outcome after the keeper resolves both grips."""
    c.harvest._present("bride", "ford")
    body = c.people.body("bride")
    strike = c.hunts.strike("hook", "draw", PARASOLS, outcomes=(
        "The red parasol skips over the rail.",
        "Zhu braces against the rail. She keeps her balance but bruises her arm.",
    ))
    c.people.change_form("bride", replace(body, conditions=(*body.conditions, "bruised arm")),
                         reason=strike.outcomes[1])
    c.tell("bride", "impact", "The wooden rail",
           "A hard tug across your wrist. The rail bites into your upper arm.")
    return strike
