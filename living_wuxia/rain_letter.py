"""IX.6. A courier can enter the singers' court as rain. A sealed score cannot."""

from .chronicle import Chronicle
from .forms import Shape
from .geography import Place, Route
from .identity import Body, Person
from .interiors import Habitat
from .martial import Art
from .reserves import Reserve
from .routines import Routine


RAIN = Shape(
    "Walking the Rain Chain",
    Body("A hundred beads of rain", senses=("pressure", "vibration"),
         travel_tags=("through brass mesh",), conditions=("drawn to the lowest bead",)),
    source="The courier keeps her weight in a hundred drops along a wet chain.",
    equipment="Her oilskin folds into the collar bead. Loose cargo stays with its custodian.",
    return_path="Let the lowest drop touch the surface of a still pool.",
    needs=("wet chain",), return_needs=("still pool",),
)


def rain_letter() -> Chronicle:
    """Half an hour of rehearsal. Now twenty minutes remain until the drum."""
    c = Chronicle()
    c.add_world("city", reading=17 * 60 + 10)
    c.atlas.add_place("eaves", Place("city", "The stage door",
                                    landmarks=("A wet rain chain", "A basin of black glaze")))
    c.atlas.add_place("court", Place("city", "Singers' Court",
                                    landmarks=("A carp pool", "A winch inside the gate")))
    c.atlas.add_route("street", Route("eaves", "court", duration=45,
                                     description="The long way past the public entrance."))
    c.atlas.add_route("drain", Route("eaves", "court", duration=6,
                                    requires=("through brass mesh",),
                                    description="A channel below the locked stage door."))
    for place in ("eaves", "court"):
        c.interiors.habitat(place, Habitat(("wet chain", "still pool")),
                            reason="The theatre fills the pools before each performance.")
    p = c.people
    p.add_person("courier", Person(
        "Luo Jin", occupations=("Theatre courier",),
        development="Jin used to live in the pocket of a travelling rain god.",
    ), Body("Rain spirit in walking form", senses=("sight", "touch", "hearing"),
            traits=("fingers",), conditions=("bruised elbow",)), place="eaves")
    for key, name, role, place in (
        ("writer", "Gan Fei", "Retired singer", "eaves"),
        ("sister", "Gan Pei", "Keeper of the last verse", "court"),
    ):
        p.add_person(key, Person(name, occupations=(role,)),
                     Body("Human", senses=("sight", "hearing")), place=place)
    c.martial.teach("wind", Art(
        "The winding hand", "Keep the gate rope from slipping", "Hold with the outer fingers",
        "Turn the pin under the thumb", "Lift a gate without a squeak", "A quiet entrance",
        "A wet rope can burn a bare palm", traits=("fingers",), senses=("touch",),
    ), origin="The stagehands race to lift a gate before a sleeping actor wakes.")
    c.martial.demonstrate("courier", "wind", "Held the latch under a full load.", level="Skilled")
    c.reserves.set("courier", "mist", Reserve(6, 6, 2, "collar bead"),
                   reason="Six measures gathered overnight.")
    c.forms.assume("courier", RAIN, duration=2, costs={"mist": 2}, reason="Test the chain")
    p.perceive("courier", "vibration", "mesh", "Under the eaves",
               "One drop passed the brass mesh. I felt its tap in the courtyard pool.")
    c.forms.restore("courier", duration=1, costs={"mist": 1}, reason="Gather in the black basin")
    c.advance(27)
    c.calendar.add("drum", Routine("city", "Strike the drum for the last verse", 18 * 60, 5,
                                  place="court", participants=("sister",)))
    c.letters.write("score", "writer", "verse", "Leave my stave empty. Tonight I shall sing it.",
                    source="Gan Fei's own hand")
    c.tell("courier", "score", "Gan Fei",
           "Twenty minutes to the drum. Can you get this sealed score to my sister?")
    c.tell("courier", "gate", "A carpenter's chalk mark",
           "Winch on the inside. Four turns. The gate lifts clear in half a minute.")
    return c


def fall(c: Chronicle):
    """A possible choice at the stage door. Resolve the rest of the journey separately."""
    if c.letters.carrier("score") == "courier":
        raise ValueError("leave the score in someone's custody before becoming rain")
    if c.atlas.position("courier") != "eaves" or c.people.body("courier").form != (
            "Rain spirit in walking form"):
        raise ValueError("begin in walking form at the stage door")
    return c.forms.assume("courier", RAIN, duration=2, costs={"mist": 2},
                          reason="Slip through the mesh and reach the winch")
