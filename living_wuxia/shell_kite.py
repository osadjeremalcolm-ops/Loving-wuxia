"""XIII.15. A favourite tune and a concert in another sky."""

from dataclasses import replace

from .beasts import Beast, Behaviour, Species
from .chronicle import Chronicle
from .companions import CarePlan
from .gates import Gate
from .geography import Place
from .identity import Body, Person
from .routes import Passage
from .seasons import DAY


def shell_kite() -> Chronicle:
    c = Chronicle()
    c.add_world("road")
    c.add_world("court", 12, parent="road")
    c.atlas.add_place("roof", Place("court", "The shrine of the hollow bowl"))
    c.atlas.add_place("school", Place("court", "The third flute school"))
    c.atlas.add_place("cell", Place("road", "The quiet cell"))
    for gate, a, b in (("leave", "roof", "cell"), ("return", "cell", "roof")):
        c.link(gate, Passage(c.atlas.place(a).world, c.atlas.place(b).world))
        c.gates.open(gate, Gate(a, b, ("body",)), reason="The shrine serves both skies.")
    c.people.add_person("flute", Person("Lin", occupations=("Flute player",)),
                        Body("Human", senses=("sight", "hearing")), place="roof")
    c.beasts.describe("shell", Species(
        "Shell kite", "Flecks of seed lifted in the evening wind", "Whistles and pressure",
        "Spiral up a rising column", "Coil the tail around a shared downdraft",
        "Two adults hold a bowl of wind around the eggs", "Copy turns in a chorus",
        "Tail plumes split one current into three", habitat="High tiled roofs"))
    for key, name, place, stage, aim in (
            ("kite", "Pip", "roof", "First soft tail", "Hear the flute again"),
            ("dam", "Loop", "school", "Adult", "Bring the chick to the wind court")):
        c.people.add_person(key, Person(name), Body("Shell kite", senses=("hearing", "pressure"),
                            needs=("a downdraft",)), place=place)
        c.beasts.identify(key, Beast("shell", stage, "Learns by echo", "Persistent",
                                     "First brood under the blue tiles", aim,
                                     "The wind failing above the eaves", territory=("roof",)))
    c.companions.contact("play", "kite", "flute", "play a tune", allows=True,
                         signal="A soft tail tightens on the shrine banner. A beak opens twice.",
                         motive="It likes the low refrain.", way_out="A low roof", sense="sight")
    c.establish("search", "The dam is looking for her chick at the third flute school.")
    c.tell("flute", "timing", "The shrine keeper",
           "Sixty days in your quiet cell. Two of our years. Who will mind the little one?")
    c.tell("flute", "inquiry", "A tile setter",
           "Stay here and play. I can try the music teachers before I try the hills.")
    return c


def find_family(c):
    """One continuation if the tile setter goes and the musician stays."""
    c.companions.together("play", "play a tune", sense="hearing",
                          result="The chick stays with the sound.")
    c.advance(c.reference_duration("court", 25))
    c.atlas.locate("dam", "roof", reason="The tile setter leads Loop back to the banner.")
    c.social.propose("nest", "dam", ("dam", "flute"),
                     "Leave Pip with Loop at the shrine until Lin comes back.")
    c.social.answer("nest", "dam", "accept")
    c.tell("flute", "nest", "Loop, through the tile setter",
           "I'll keep a place in the wind. Come and play again when you return.")


def two_summers(c):
    """One possible history. The musician must have agreed before leaving."""
    p = c.companions
    p.arrange("roofs", "kite", ("dam",), CarePlan(
        "A soft tail", "Seed on the evening wind", "The family downdraft",
        "Climb one roof at a time", "The summer chorus", "Leave by the lower tiles",
        responsibility="Loop, the chick's mother, takes charge of the nest."),
        agreement="nest")
    c.gates.cross("leave", "flute", anchor="The bowl", exit_plan="Return by the other lip",
                  reason="Sixty days of silence")
    c.training.begin("flight", "kite", "Take the highest part in the chorus.")
    c.advance(c.reference_duration("road", 60 * DAY))
    c.training.record("flight", "Climb as Loop falls away.", spent=720 * 15,
                      conditions="Morning practice across two local years", guidance="Loop",
                      retained=("Turn at the broken whistle",))
    c.beasts.learn("entry", "kite", Behaviour(
        "Take the high part", "A broken whistle", "hearing", "Loop drops away",
        "Only in rising air", conditions=("updraft",)), evidence="Pip holds the note alone.",
        reliable=True, teacher="dam", course="flight")
    c.beasts.revise("kite", replace(c.beasts.get("kite"), maturity="Independent flyer",
                    aim="Lead tonight's chorus"), reason="A season without missing a turn.")
    stay = p.conclude("roofs", outcome="Pip has a place of his own in the wind.",
                      commitments=("Lead the first turn tonight",), courses=("flight",))
    c.gates.cross("return", "flute", anchor="The lip", exit_plan="Return to the cell at will",
                  reason="Lin comes looking for the old tune.")
    c.social.record("kite", "flute", "affection", "Still loves the low refrain.",
                    reason="It was the tune beneath the banner.")
    p.contact("reunion", "kite", "flute", "leave tonight", allows=False,
              signal="Pip sings the whole refrain by your ear, then calls from the highest roof.",
              motive="The chorus cannot begin without him.", way_out="The rising wind",
              sense="hearing")
    return stay
