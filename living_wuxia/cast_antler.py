"""XII.6. Knowing the ring of steel buys the apprentice a stool by a different anvil."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person, Practice
from .professions import CraftLesson


def cast_antler() -> Chronicle:
    c = Chronicle()
    c.add_world("moor")
    c.atlas.add_place("smithy", Place("moor", "The Heron's Foot"))
    for key, name, job in (("apprentice", "Song", "Buckle smith"),
                           ("herder", "Tian", "Herd keeper"),
                           ("smith", "Sixth Uncle", "Harness maker")):
        c.people.add_person(key, Person(name, occupations=(job,)),
                            Body("Human", senses=("sight", "hearing", "touch")), place="smithy")
    p = c.people
    p.set_practice("apprentice", "iron buckles", Practice(True, available=True),
                   reason="Song has supplied three caravans.")
    p.set_practice("herder", "read cast antler", Practice(True, teaching=True, available=True),
                   reason="Tian has kept the white stags through twelve spring sheds.")
    c.training.begin("harness", "apprentice", "Make a clasp that lets the herd hear its caller.")
    c.advance(10)
    c.training.record("harness", "Watched Tian tap the fork.", spent=10,
                      conditions="A wet tine, no hammer", guidance="Follow the returning note.")
    c.professions.record("fork", "apprentice", CraftLesson(
        "read cast antler", "observed", "Locate the answering tine.",
        "One freshly cast fork", "Tian hears her name in the thinner branch.",
        "Song has yet to hear a call unaided.",
    ), mentor="herder", course="harness")
    c.establish("fork", "The hollow core carries the call to the tip. Heat would seal it.")
    c.tell("apprentice", "work", "Sixth Uncle",
           "I can fit the strap if you find where to drill the stag’s antler. One tine to spare.")
    c.tell("apprentice", "fork", "Tian",
           "See the black seam? Lay your finger on it and say my name. Gently.")
    return c


def make_contact(c: Chronicle):
    """One possible supervised test. The unused tine stays intact."""
    p = c.people
    if ("contact" in c.professions.portfolio("apprentice")
            or "herder" not in p.specialists("read cast antler", teaching=True, available=True)
            or "touch" not in p.body("apprentice").senses):
        raise ValueError("this first test needs Tian's help and a sensitive hand")
    for body in ("herder", "apprentice"):
        p._check_travel(body)
        if c.atlas.position(body) != "smithy":
            raise ValueError("return to the smithy with Tian")
    c.advance(5)
    c.training.record("harness", "Trace the return through the branched tine.", spent=5,
                      conditions="Light fingertip pressure", guidance="Tian steadies the root.",
                      retained=("The black seam divides the two paths.",))
    c.professions.record("contact", "apprentice", CraftLesson(
        "read cast antler", "assisted", "Locate a channel by touch.",
        "This stag's wet tine", "The note returns on only one side.",
        "Other sheds, heat and a safe depth for drilling",
        correction="Move off the seam before calling again.",
    ), mentor="herder", course="harness")
    p.perceive("apprentice", "touch", "fork", "The smaller tine",
               "Tian’s name comes back in two soft taps, just left of your thumb.")
    return c.professions.assess("apprentice", "read cast antler", "assisted",
                                evidence=("fork", "contact"), mastery="Novice",
                                reliable="Find the thin branch with a steadying hand.",
                                limits="The drill depth is still a guess.")
