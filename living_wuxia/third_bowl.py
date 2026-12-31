"""XIV.10, 13. The council obtains a truce. The convoy still has a claim."""

from .diplomacy import Compact, Mandate, WarAim
from .hanging_lake import DAY, hanging_lake
from .identity import Body, Person
from .institutions import Institution


def third_bowl():
    c = hanging_lake()
    d = c.diplomacy
    for key, who, name, public, aim, price, fear, friends, aid, leave in (
        ("upper", "reed", "Reed Council", "Defend the upstream right.",
         "Keep the baths in business.", "An impartial reading.", "Loss of the bath quarter.",
         ("dyers", "bath keepers"), "A reed escort", "The bath guild accepts a ration."),
        ("lower", "tile", "Kingdom of Tiles", "Keep our roofs above water.",
         "Expose the last reader.", "Daily inspection.", "An order to drain the lake.",
         ("potters",), "A palace escort", "The town closes the disputed sluice."),
        ("road", "mule", "The Third Valley", "The pass belongs to everyone.",
         "Win back the seized mules.", "Animals of the same age and strength.", "An empty spring.",
         ("mountain carriers",), "Grain for both camps, no riders", "The carts can go home."),
    ):
        c.people.add_person(who, Person(name + " speaker"), Body("Human", senses=("hearing",)),
                            place="terrace")
        c.institutions.found(key, Institution(
            name, "Valley delegation", "terrace", public, aid, friends[0], leave),
            founder=who, powers=("water",), reason="Each brings a single vessel for the reading.")
        d.commit("lake", key, WarAim(public, aim, price, fear, friends, aid, leave),
                 cause="The proposed diversion puts escorts on the grain road.")
    d.draft("pause", Compact(
        "For seven days leave both sluices at the winter marks and admit two readers.",
        ("chamber",), ("reader",), "Each valley takes a rubbing.",
        "The monastery hears a challenge before the next draw.", requires=("appointed",)),
        (Mandate("upper", "water", "Keep measuring", "Save the baths", "One week"),
         Mandate("lower", "water", "Keep measuring", "Keep the original rubbing", "Two readers")),
        closes=c.now + 7 * DAY)
    d.sign("pause", "upper", by="reed", basis="A thumbprint made in bathhouse soap.")
    c.establish("halter", "The seized mules know the scent of the replacement reader.")
    c.tell("mule", "road", "The youngest driver",
           "They sent back eleven halters and asked us to sign for eleven mules.")
    c.tell("mule", "peace", "Reed's speaker",
           "Help me get the second thumbprint. Then eat with us, please.")
    return c


def close_sluice(c):
    """An accepted seven-day truce leaves the convoy free to press its own case."""
    d = c.diplomacy
    d.sign("pause", "lower", by="tile", basis="The king offers the clay from his roof.")
    for key in ("upper", "lower"):
        d.withdraw("lake", key, cause="Both escorts accept the standstill.", agreement="pause")
    c.forces.assess("access", "Watch in common.", reason="Both captains accept equal hours.",
                    consequence="The monastery still controls entry to the chamber.")
