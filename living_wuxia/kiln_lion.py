"""XIII.7. Three witnesses, one hot wall and a season's worth of rumours."""

from .beasts import Beast, Species
from .chronicle import Chronicle
from .geography import Place, Route
from .identity import Body, Person
from .traces import SignOfPassage


def kiln_lion() -> Chronicle:
    c = Chronicle()
    c.add_world("hills")
    for key, name in (("yard", "The ash kiln"), ("bend", "Lower bend"), ("bank", "Dry bank")):
        c.atlas.add_place(key, Place("hills", name))
    c.atlas.add_route("down", Route("yard", "bend", duration=12))
    c.atlas.add_route("up", Route("bend", "yard", duration=18))
    c.people.add_person("walker", Person("Ning"), Body("Human", senses=("sight", "touch")),
                        place="yard")
    c.beasts.describe("ember", Species(
        "White-maned ember lion", "Night hares, mineral ash and milk for the young",
        "Heat through the whiskers", "Short rushes from cover", "Beside cooling clay",
        "Foster dens take turns warming the young", "Cubs stalk embers in the adults' tracks",
        "The winter mane sheds heat after a run", instincts=("circle a cold den",)))
    for key, name, place, age, aim in (
            ("cub", "Little Cinder", "yard", "Milk teeth", "Catch the last glow"),
            ("foster", "Reed Smoke", "bend", "Old hunter", "Bring Cinder to the new bank")):
        c.people.add_person(key, Person(name), Body(
            "Ember lion", senses=("heat", "hearing"), traits=("warm whiskers",)), place=place)
        c.beasts.identify(key, Beast("ember", age, "Reads tracks", "Patient until hungry",
            "The bank slipped in the night.", aim, "Wet coals", territory=("bank", "yard", "bend")))
    t = c.traces
    t.leave("front", "yard", SignOfPassage(
        "Below the fire door", "A thumb-sized pad with a split at the toe.", "sight",
        "Cinder lost a sliver of pad on a sharp tile.", hidden_by=("thick smoke",)),
        maker="cub", life=25)
    t.leave("back", "yard", SignOfPassage(
        "The other side of the wall", "Another small track. The same toe is split.", "sight",
        "One cub circling its own tracks.", requires=("look behind the jars",)),
        maker="cub", life=40)
    t.leave("ash", "yard", SignOfPassage(
        "Mortar seam", "The warmth comes in pulses from inside the wall.", "touch",
        "The kiln draws through a crack. The ash line has nothing to do with a lion."))
    t.leave("tail", "bend", SignOfPassage(
        "Mud under the willow", "A broad scorched sweep ends in four very large pads.", "sight",
        "Reed Smoke checks the crossing."), maker="foster", life=30)
    c.atlas.locate("cub", "bank", reason="The foster parent calls from behind the willow.")
    c.tell("walker", "search", "Potter", "Something red with a sooty nose slept by the fire door.")
    c.tell("walker", "search", "Carter", "A white tail as long as my axle went round the bend.")
    c.tell("walker", "search", "Herder",
           "No missing lambs. Just a line of ash that comes back every morning.")
    return c


def look(c, *, behind=False):
    return c.traces.search("walker", "search", method="Compare tracks with the heat in the wall.",
                           senses=("sight", "touch"), examined=("front", "back", "ash"),
                           context=("look behind the jars",) if behind else (),
                           spent=9 if behind else 3)


def follow(c):
    a = c.atlas
    trip = a.plan("yard", "bend", actor="walker")
    if not trip:
        raise ValueError("find another route")
    a.travel("walker", trip.legs[0])
    return c.traces.search("walker", "search", method="Look under the willow.",
                           senses=("sight",), examined=("tail",), spent=3)
