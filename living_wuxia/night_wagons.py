"""XIV.11. The cook's question has a different denominator from the captain's."""

from .chronicle import Chronicle
from .forces import Command, Objective, Standing
from .geography import Place
from .harvest import Crop
from .identity import Body, Person


def night_wagons() -> Chronicle:
    c = Chronicle()
    c.add_world("valley")
    c.atlas.add_place("steps", Place("valley", "The ninety-nine black steps"))
    c.people.add_person("cook", Person("Pang the Younger"),
                        Body("Human", senses=("sight", "hearing")), place="steps")
    f = c.forces
    f.commission("pines", Command(
        "The steward's eldest daughter", "Bring the register through the gate.",
        "A public count under shelter.", "Turn back if the old bridge moves.",
        "Experienced wagoners. Six have been sick since the ferry crossing.",
        "Roofers who want the register to prove their right to stay.",
        "Find the man who forged his seal before the steward comes home."), promised=100)
    marks = tuple(f"pine{i}" for i in range(1, 81))
    f.muster("pines", marks, "steps", reason="The estate sends every retainer it can spare.")
    f.account("pines", marks[:12], Standing("present", "steps", unavailable="Mind the wagons."),
              evidence="Twelve lamps issued.")
    f.account("pines", marks[12:18], Standing("present", "steps", unavailable="Seasick"),
              evidence="Pang has given each of the six a little vinegar.")
    c.harvest.reap("cakes", Crop(
        "Hearth millet", "daily portion", "steps", "cook", 9, 80,
        "The abbey", "Estate threshers", "The roofers' common store",
        "Pang must bring back the sacks.", "Rigged beneath the register cart."))
    f.ask("bowls", Objective("steps", "Who eats at the public count?", ("pines",),
                             "The winter garden is still eight days away."))
    c.tell("cook", "wagons", "The lamp boy",
           "She wants twelve lanterns kept back for the wagons. We have eleven and a melon.")
    c.tell("cook", "line", "The steward's daughter",
           "Eighty here. Sixty-two going up. Can the other eighteen eat after we leave?")
    c.tell("cook", "bowls", "A woman with a copper basin",
           "Ten of us came down before the roof went. How many onions would buy us a meal?")
    return c


def share_supper(c: Chronicle):
    """A possible choice after hearing the woman with the basin."""
    if c.forces.history("bowls"):
        raise ValueError("account for the first meal only once")
    c.forces.issue("pines", "cakes", 1, others=10, reason="An onion and a cake apiece.")
    c.forces.assess("bowls", "Ninety eat.", reason="Pang answers to the roofers.",
                    consequence="Seven days remain for ninety. The garden must be open on arrival.")
    c.tell("cook", "lamp", "The lamp boy", "I ate the melon. You can still have the rind.")
