"""XVI.12. A beast record can hold three different accounts of the same walk."""

from .beasts import Beast, Species
from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person


def antler_record():
    c = Chronicle()
    c.add_world("vale", reading=742)
    c.atlas.add_place("stand", Place("vale", "A roof above the salt lick"))
    c.atlas.add_place("bridge", Place("vale", "The bridge with a reed ceiling"))
    c.people.add_person("keeper", Person("Min", occupations=("Bridge keeper",)),
                        Body("Human", senses=("sight", "hearing")), place="stand")
    c.people.add_person("elk", Person("Many Eaves", development="Find my old wintering path."),
                        Body("Rain elk", senses=("scent", "hearing")), place="bridge")
    c.beasts.describe("rain", Species(
        "Rain elk", "Lichen", "Rain echoes", "Tracks old water", "Under limestone",
        "Antlers moult", "Imitates a neighbour", "Stores rain on each tine"))
    c.beasts.identify("elk", Beast(
        "rain", "Adult", "Can follow a sung instruction", "Easily bored",
        "An old harness left a bell behind its jaw.", "Find the last crossing", "Harness"))
    for field, source, line, evidence in (
        ("Road", "The mason", "It stops under the bridge when the sun comes out.", "reported"),
        ("Sound", "The fish seller", "Its antlers ring when the sky clears.", "rumour"),
        ("Offer", "The boat child", "It brought me a stone and waited.", "reported"),
    ):
        c.tell("keeper", "visitor", source, line)
        c.lives.pin("keeper", field, "visitor", index=len(c.known("keeper", "visitor")) - 1,
                    evidence=evidence)
    return c
