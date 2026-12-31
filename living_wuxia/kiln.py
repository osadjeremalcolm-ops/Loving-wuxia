"""Optional Phase III.12–13 scene at the tile works, before any mishap."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Community, Person, Practice


def kiln_yard() -> Chronicle:
    """Qiao Lan turns to speak. Her clay hands still steady the tile.

    Lu An is a paid apprentice with a life of their own. Only a deliberate
    ruling about an observation can give either worker news from the other.
    """
    c = Chronicle()
    c.add_world("sky", reading=9 * 60)
    c.atlas.add_place("yard", Place(
        "sky", "The Swallows' Tile Yard",
        description="A pair of swallows has nested under the display roof again.",
        landmarks=("Sample roof", "Clay trough", "Baker's wall"),
    ))
    c.atlas.add_place("threshold", Place(
        "sky", "Kiln threshold", parent="yard",
        description="From the doorway a watcher can see both the rack and the copper line.",
    ))
    c.atlas.add_place("furnace", Place(
        "sky", "Cold loading chamber", parent="yard",
        description="The lowest shelf is beyond the reach of an arm from the doorway.",
        landmarks=("Tile rack", "Copper line"),
    ))
    p = c.people
    p.add_community("tile-makers", Community(
        "The Swallows' Yard households", places=("yard",),
        beginnings="A baker gave the first kiln figures a dry corner to wake in.",
        learning="Each family keeps a few crooked tiles to show how the clay twists.",
        languages=("Yard speech", "Slab tapping"),
        customs=("The first sound tile from a new apprentice goes on the sample roof.",),
    ), reason="Human and clay households share the yard")
    p.add_person("maker", Person(
        "Qiao Lan", homes=("yard",), communities=("tile-makers",),
        upbringing=("Learned to judge a firing by listening through the baker's wall.",),
        languages=("Yard speech", "Slab tapping"),
        occupations=("Master tile maker",),
        familiar_skills=("Moulding roof tiles", "Guiding a second body over copper"),
    ), Body(
        "Human", senses=("hearing", "sight", "touch"),
        familiarity="Can hear a rack strike the wall from the yard.",
    ), place="yard", passive=True)
    p.set_practice("maker", "tile-making", Practice(
        True, teaching=True, notes="Overseeing the roof order and teaching Lu An.",
    ), reason="Master of the yard")
    p.attach("maker", "hands", Body(
        "Small clay body", senses=("touch",),
        traits=("Holds a fixed grip when attention leaves.",),
        needs=("Continuous copper line for control",),
    ), place="furnace", reason="Reaching the back of the cold rack", passive=False)

    p.add_person("apprentice", Person(
        "Lu An", homes=("yard",), communities=("tile-makers",),
        origin="Awoke to a spoon tapping against one heel in the bakery.",
        spiritual_source="A firing song",
        languages=("Yard speech", "Slab tapping"),
        occupations=("Paid kiln apprentice",),
        familiar_skills=("Checking the copper line", "Sorting unfired tiles"),
    ), Body(
        "Kiln figure", senses=("sight", "hearing", "vibration", "touch"),
        needs=("Morning warmth", "Soft clay to patch chips"),
        familiarity="Can distinguish familiar steps on a shared slab.",
    ), place="threshold")
    p.set_practice("apprentice", "tile-making", Practice(
        False, notes="Watching the line and learning to keep the tile edges true.",
    ), reason="First season at the rack")

    p.attend("maker", ("hands",))
    p.direct("hands", "steadying a roof tile")
    p.attend("maker", ("maker",))
    return c
