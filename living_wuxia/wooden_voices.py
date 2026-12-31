"""XII.19. What the mountain agreed to hear."""

from .chronicle import Chronicle
from .creation import Design, Finish, Function
from .geography import Place
from .identity import Body, Person


def wooden_voices() -> Chronicle:
    c = Chronicle()
    c.add_world("range")
    c.atlas.add_place("valley", Place("range", "Valley of the Former River"))
    c.atlas.add_place("stage", Place("range", "Blue Sail Theatre"))
    for key, name in (("carver", "Little Jin"), ("buyer", "Mistress Mei")):
        c.people.add_person(key, Person(name), Body("Human"), place="valley")
    c.people.add_person("listener", Person("Under the Plum"),
                        Body("A fault in a mountain", senses=("resonance",)), place="valley")
    f = c.creation
    for key, state in (("left", "Splitting handle"), ("right", "Blackened tip")):
        f.plan(key, "carver", Design(
            "Restore the " + key + " clapper", "The valley households", ("clear tone",),
            "Match the opposing grain.", "The surviving boards and grandmother's notes",
            rights="The ridge households entrust the pair to Jin for one winter."))
        f.finish(key, Finish(state, "The old board still rings.", 2, "One half of an oath",
                             "Last surviving board on this side"))
    c.social.propose("hear", "listener", ("listener",),
                     "Hear the two named boards in my valley when struck together.")
    c.social.answer("hear", "listener", "accept")
    f.bind("oath", Function(
        "One promise to the households", "Strike both inscribed boards together",
        "Carry a plea to the mountain", "Under the Plum", "Home valley",
        "One hearing", "Lower either hand", "Keep the words whole",
        "Ordinary percussion away from home", agreement="hear"),
        ("left", "right"), place="valley")
    c.establish("scar", "The dark stroke is a root hair growing through both halves.")
    c.tell("carver", "grain", "The split handle",
           "Something black curls out of the last stroke. The wood beneath is pale.")
    c.tell("carver", "order", "Mistress Mei",
           "Ten pairs. The tone alone will fill the theatre. What would the river cost?")
    return c


def cut_copy(c, key):
    f = c.creation
    f.plan(key, "carver", Design(
        "A pair for the theatre, right down to the black stroke", "Mistress Mei",
        ("clear tone",), "Match the cut and opposing grain.", "Seasoned plum and lampblack"))
    c.advance(80)
    f.finish(key, Finish("Facsimile in plum wood", "An actor across the river keeps perfect time.",
                         5, "Common", "One set from this year's windfall", signature="Jin"))
    return f.test(key, "Across open water", met=("clear tone",),
                  evidence="The closing beat lands together.", witnesses=("buyer",))
