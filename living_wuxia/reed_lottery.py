"""XVI.2. Sample residents once. A test for a school seat remains a different question."""

from .census import Census
from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Community, Person
from .roots import RootTest, SpiritRoot


def candidates():
    c = Chronicle()
    c.add_world("sound", reading=480)
    c.atlas.add_place("bay", Place("sound", "The three moorings"))
    c.atlas.add_place("school", Place("sound", "House of Singing Reeds", parent="bay"))
    for key, name in (("roe", "Roe boats"), ("net", "Net menders"), ("salt", "Salt divers")):
        c.people.add_community(key, Community(name, places=("bay",)), reason="Hearth list")
    c.censuses.record("winter", "bay", Census(80), boundary="Three moorings",
                      meaning="All residents of the bay", source="Hearth list")
    l = c.lives
    l.begin("student", "Eighty winter residents", concept="A fisher who has never cultivated")
    l.choose("student", "name", "Bao", reason="A name requested before the draw")
    l.weigh("student", "family", (("roe", 44), ("net", 27), ("salt", 9)),
            basis="Every resident is on exactly one boat roll.", census="winter")
    return c


def reed_lottery():
    """Use recorded tickets so opening the example a second time gives the same life."""
    c = candidates()
    l = c.lives
    family = l.draw("student", "family", ticket=51).value
    l.weigh("student", "trade", (("Mend seine", 4), ("Fit floats", 1)),
            basis="Menders' last five apprenticeship contracts", depends=("family",))
    trade = l.draw("student", "trade", ticket=5).value
    l.weigh("student", "quality", (("Common", 19), ("Earth", 1)),
            basis="Worked local example of twenty previous appraisals")
    quality = l.draw("student", "quality", ticket=20).value
    human = Body("Human", senses=("hearing", "touch"))
    l.enter("student", Person("Bao", communities=(family,), homes=("bay",),
                              familiar_skills=(trade,)), human, place="school",
            reason="Every boat family may visit on the first day.")
    c.roots.set_root("student", SpiritRoot(("Wood",), quality, "Needs standing water.",
                     "The cut reed puts out a leaf.", latent="The leaf opens only in salt water.",
                     concealed_by="The school tests in a freshwater bowl."),
                     cause="First generation on the bay")
    c.people.add_person("tutor", Person("Uncle Bai"), human, place="school")
    c.roots.offer("reed", "student", "tutor", RootTest(
        "Reed cup", "Sing over water", "Surface response", "Only tests the rim"))
    c.tell("student", "bench", "The tally keeper", "Net menders by the side door, please.")
    c.tell("student", "bowl", "Uncle Bai",
           "Bao, your reed is singing before I've cut it. Would you like to try the cup?")
    return c


def try_cup(c):
    """After the player agrees. Bao receives an observation, never the private grade."""
    c.harvest._present("student", "school")
    c.harvest._present("tutor", "school")
    c.roots._pending("reed")
    c.roots.answer("reed", "accept")
    c.roots.examine("reed", "One low note.", interpretation="No leaf visible.",
                    confidence="Weak with this water")
    c.roots.disclose("reed", "student", source="Bai")
    return c.lives.pin("student", "Reed", "examination",
                       index=len(c.known("student", "examination")) - 1, evidence="tested")
