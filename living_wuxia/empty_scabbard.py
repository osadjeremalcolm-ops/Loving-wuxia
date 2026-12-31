"""XV.7. A net maker and two masters are both right about the turn."""

from .chronicle import Chronicle
from .discoveries import Discovery
from .geography import Place
from .identity import Body, Community, Person
from .legacies import Legacy
from .markets import Ware
from .martial import Art


def empty_scabbard() -> Chronicle:
    c = Chronicle()
    c.add_world("coast")
    c.atlas.add_place("yard", Place("coast", "The net yard",
                                    landmarks=("A roof laid at ankle height", "Two chalk heels")))
    c.people.add_community("guild", Community("League of Open Stages", places=("yard",)),
                           reason="They hire the yard for the winter rehearsals.")
    for key, name, wish in (
        ("pupil", "Liu", "Bring a partner over a gap in a gale."),
        ("net", "An", "Finish the floats while the tide is out."),
        ("brother", "Ai", "Make the visitors jump without wetting their cuffs."),
        ("player", "Ting", "Fill the third gallery with the sound of one tap."),
        ("guard", "Cao", "Teach a frightened person to land without looking down."),
    ):
        c.people.add_person(key, Person(name, development=wish),
                            Body("Human", senses=("hearing", "sight", "touch")), place="yard")
    c.markets.register("wood", Ware("Black scabbard", "Empty, one lip worn", "yard", "net", "net"),
                       "The grandmother gave her grandchildren the gauge.")
    c.legacies.preserve("curve", Legacy(
        "Crossing the Eaves", "Grandmother Song", "Taught the last rooftop class",
        "Give the boat children safe landings.", "Both grandchildren", "Work on the wet planks",
        "The gauge survives. The family never learned the name.", ("lip", "lining")),
        place="yard", ware="wood")
    c.martial.teach("step", Art(
        "Crossing the Eaves", "Guide a partner", "Lead from the back heel",
        "Leave the landing knee free", "Step on a moving plank", "Hear the gap",
        "Missed cues on wet lacquer", senses=("touch",)), origin="Grandmother's wet plank drill")
    for who, branch, cue, support in (
        ("player", "third", "A third turn carries the note to the gallery.", "hearing"),
        ("guard", "close", "Rest the scabbard against the belt.", "touch"),
    ):
        c.martial.teach(branch, Art(
            branch.title() + " turn", "Keep contact", "Transfer weight before the turn",
            cue, "Land at the chalk heels", "Cross blind", "One partner only", senses=(support,)),
            parent="step", origin="A surviving performance")
        c.martial.demonstrate(who, branch, cue, level="Mastered")
        c.legacies.preserve(branch, Legacy(
            "A living turn", c.people.person(who).name, cue, "Pass the turn on.",
            "Anyone who will try the plank", "One partner and a spotter",
            "The instructor remembers one version.", ("turn",)), place="yard", instructor=who)
    c.establish("blade", "Song rested a short blade on the left lip between signals.")
    c.tell("pupil", "floats", "An", "I need thirty floats by sundown. How long will you be?")
    c.tell("pupil", "signal", "Ting", "See the third turn? They hear that from the back row.")
    c.tell("pupil", "signal", "Cao", "In a crowd, try it with my belt.")
    c.tell("pupil", "paper", "A faded painting",
           "A student holds a scabbard with both hands. Where is the sword?")
    return c


def try_cord(c):
    """The pupil proposes a new solution after reading the lip and the close form."""
    if ("lip" not in c.legacies.understood("curve", "pupil")
            or "turn" not in c.legacies.understood("close", "pupil")):
        raise ValueError("this version draws on the lacquer and the belt")
    c.harvest._present("pupil", "yard")
    c.discoveries.record("cord", Discovery(
        "The spare loop", "yard", "pupil", "One pull can be felt through the belt.",
        "Hang a float from a slack loop. Let it strike the belt at the landing mark.",
        materials=("float", "cord")))
    return c.legacies.reconstruct(
        "cord", sources=(("curve", "lip"), ("close", "turn")),
        gap="No source gives the interval between taps.", solution="Let a swinging float mark it.",
        limit="The first gust can double the signal.", claim="Liu's own experiment.")
