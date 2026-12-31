"""XII.11. An injured porter knows more about the turn than the carpenter."""

from .chronicle import Chronicle
from .creation import Design, Finish, Material
from .geography import Place
from .harvest import Crop
from .identity import Body, Person
from .professions import CraftLesson


def hush_reed() -> Chronicle:
    c = Chronicle()
    c.add_world("shore")
    c.atlas.add_place("turn", Place("shore", "The third landing"))
    c.people.add_person("maker", Person("Pine"), Body("Human", senses=("touch",)), place="turn")
    c.people.add_person("porter", Person("Aunt Wu"), Body("Human", senses=("touch",),
                        conditions=("old shoulder injury",)), place="turn")
    c.harvest.reap("reed", Crop("Hush reed", "length", "turn", "maker", 1, 2,
                                "Cranes", "Cutters at Cold Marsh", "Pine",
                                "Leave all nesting stems", "One length per palm"))
    f = c.creation
    f.plan("yoke", "maker", Design(
        "Two handles with an exposed strip of wood under the first two fingers.",
        "Aunt Wu on the ninety steps", ("catch a knock", "quiet the swing"),
        "Leave a solid path for a single impact and soften repeated tremors at the palm.",
        "Ash, two lengths of reed, a basket of straw and Wu's usual load",
        "Only one set of intact stems. Crushed chambers stay flat.",
        ("easy to rebind in rain",), "Wu keeps the yoke. Pine may show the grip."))
    f.test("yoke", "Straw grips on the landing", failed=("quiet the swing",),
           evidence="The lower wrist catches at the turn.", witnesses=("porter", "maker"))
    c.markets.fund("porter", 36, "Wu sets aside the balance of a day's wage.")
    c.establish("cord", "A damp cord in the left grip stretches before the reed softens.")
    c.tell("maker", "trial", "Wu", "I change hands here. Move the lower grip out a thumb.")
    c.tell("maker", "materials", "Your basket",
           "Two stems. Enough for one attempt. The birds have started nesting.")
    c.tell("maker", "terms", "Wu", "Thirty if I can still feel a basket strike a stair.")
    return c


def fit(c):
    f = c.creation
    f.apply("yoke", "reed", 2, Material(
        "Softens repeated vibration", "Air whistles through a whole stem",
        "Crushing collapses the chambers", "Along the palm, clear of two fingers",
        "A pinch of dry pith for packing"), risked=True)
    c.advance(45)
    f.finish("yoke", Finish("A shifted grip with a narrow bare strip",
                            "The knocking finger still feels the edge of each stair.",
                            3, "Uncommon", "Last pair before nesting", ("seated for Wu",),
                            "A wren cut beside the thumb"))
    f.test("yoke", "Full baskets on dry steps", met=("quiet the swing", "catch a knock"),
           evidence="Wu stops at the clipped tread and steadies the swing.", witnesses=("porter",))
    c.professions.record("grip", "maker", CraftLesson(
        "reed grips", "independent", "Fit a yoke", "Dry ash under load",
        "Leaving bare wood preserves impact.", "A different hand span"),
        witnesses=("porter",), creation="yoke")
    c.tell("maker", "trial", "Wu", "There. One tap. It's the sixth step, isn't it?")
    return f.get("yoke")
