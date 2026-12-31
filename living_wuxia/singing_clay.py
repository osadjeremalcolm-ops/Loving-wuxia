"""Optional VI.6 and VI.10 opening. Two examinations, a register and a choice."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Community, Person
from .roots import Potential, RootTest, SpiritRoot
from .routines import Routine


def singing_clay() -> Chronicle:
    """Return at 16:00 on the autumn rehearsal day. Yi Lan has yet to answer Dai."""
    c = Chronicle()
    c.add_world("kilns", reading=9 * 60)
    c.atlas.add_place("workshop", Place(
        "kilns", "Pottery School", description="A line of bowls hangs above the turning wheel. "
        "Each has a clapper of unglazed clay tied up out of reach of the breeze.",
    ))
    p, r = c.people, c.roots
    p.add_community("school", Community(
        "Pottery School", places=("workshop",),
        learning="The school matches apprentices to workshops using the five-soil test.",
    ), reason="Autumn intake")
    body = Body("Human", senses=("hearing", "touch", "sight"))
    p.add_person("lan", Person(
        "Yi Lan", communities=("school",), occupations=("Pottery apprentice",),
        familiar_skills=("Recognising a cracked cup by the shortness of its ring",),
    ), body, place="workshop")
    p.add_person("wen", Person("Instructor Wen", communities=("school",)), body, place="workshop")
    p.add_person("dai", Person("Master Dai", communities=("school",)), body, place="workshop")
    p.add_person("aunt", Person("Aunt Yi", occupations=("Clay merchant",)), body, place="workshop")
    p.add_person("cousin", Person("Yi Ning", occupations=("Market singer",)), body, place="workshop")

    # A local choice for this example, established before the first bowl is touched.
    r.set_root("lan", SpiritRoot(
        ("Sound",), "Good", "Separates a sustained note from the rattle of a turning wheel.",
        "Warmth follows a clear tone through the clay to both palms.",
        concealed_by="The school wets the glaze and strikes the bowl in the same motion.",
    ), cause="An affinity present from birth")
    r.set_potential("lan", "profession", Potential(
        "Quick to recognise changes in pitch.", "Two seasons sorting bowls after firing.",
        "Can pick out a cracked bowl but struggles to keep a thin rim even.",
        "Bracing the elbow steadies the hand and prevents turning the wheel.",
        "A promising ear for testing ware. Independent throwing needs further work.",
    ), reason="The workshop's first year of practice")
    r.offer("bowls", "lan", "wen", RootTest(
        "Five bowls glazed with different local soils.", "Touch each wet rim as Wen strikes it.",
        "Find a repeatable response to a bowl.", "Moisture and pitch change together.",
    ))
    r.answer("bowls", "accept")
    r.examine("bowls", "Water rose to the lip of the third bowl. Both palms grew warm.",
              interpretation="Water affinity.", confidence="Wen is confident by school standards.")
    r.register("school", "bowls", "Yi Lan — Water.", reason="Wen signed the intake roll.")
    r.read_register("school", "lan", "lan", source="The pottery school roll")

    c.advance(30 * 1440 + 7 * 60)
    r.offer("dry", "lan", "dai", RootTest(
        "An unfired clay bell.", "Repeat the third bowl's note on dry clay.",
        "See whether the response occurs without water.", "Clay is present in both trials.",
    ))
    r.answer("dry", "accept")
    r.examine("dry", "The dry bell drew the same warmth. The right sleeve trembled.",
              interpretation="I suspect Sound.", confidence="Provisional until we vary the note.")
    r.disclose("dry", "aunt", source="Master Dai, in private",
               fields=("interpretation", "confidence", "limit"))
    c.tell("lan", "rehearsal", "At the wheel",
           "Warmth reaches both hands. On the high note your right sleeve trembles. "
           "You can steady it with your elbow on the bench, if you stop the wheel.")
    c.calendar.add("after-market", Routine(
        "kilns", "A rehearsal promised to Yi Ning", c.reading("kilns") + 120, 45,
        place="workshop", participants=("lan", "cousin"),
    ))
    r.offer("repeat", "lan", "dai", RootTest(
        "The third bowl with a strip of felt.", "Damp the note while keeping the glaze wet.",
        "Compare a ringing bowl with a muted one.", "One bowl cannot establish a grade.",
    ))
    c.tell("lan", "invitation", "Master Dai",
           "May I try the wet bowl with the note muffled? Your cousin expects you at six. "
           "You can take the bell and go if you prefer.")
    return c
