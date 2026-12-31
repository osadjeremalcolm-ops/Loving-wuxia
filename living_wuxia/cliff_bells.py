"""XIII.3–5. A city asks a cliff ray to tell it where the city used to be."""

from .beasts import Beast, Behaviour, ChangePath, Species
from .chronicle import Chronicle
from .forms import Shape
from .geography import Place
from .identity import Body, Person
from .reserves import Reserve

WINTER = 360 * 1440


def cliff_bells() -> Chronicle:
    c = Chronicle()
    c.add_world("coast")
    c.atlas.add_place("port", Place("coast", "City of Nine Bell Towers"))
    c.people.add_person("ray", Person("Soft Iron"), Body(
        "Cliff ray", senses=("pressure", "hearing"), traits=("wide fins",)), place="port")
    c.beasts.describe("ray", Species(
        "Cliff ray", "Cloud shrimp", "Reads echoes on the underside of its wings",
        "Coasts along the cliff at high tide", "Ninety winters in a hollow above the fog",
        "The young hatch on a rising tide", "Elders turn in time to the bells",
        "The hollow shelters a rhythm in the fin while the animal sleeps"))
    b = c.beasts
    b.identify("ray", Beast(
        "ray", "Second winter sleep", "Compares intervals but knows four human words",
        "Counts every unanswered call twice", "The old town rang the drowned tower at dawn.",
        "Call the missing tower", "A return from two places at once",
        core="A hollow of air. Nothing to cut out."))
    b.learn("veer", "ray", Behaviour(
        "Turn offshore", "A bronze double note", "hearing", "Following the old flight",
        "The note used to come from the headland.", conditions=("open water",),
        traits=("wide fins",)), evidence="Three safe dawns before the sleep.", reliable=True)
    c.people.set_state("ray", "dormant", reason="The shrimp wind falls away.")
    c.advance(90 * WINTER)
    c.people.set_state("ray", "active", reason="The fog fills the hollow.")
    c.people.add_person("founder", Person("Tai", occupations=("Bell founder",)),
                        Body("Human", senses=("hearing", "sight")), place="port")
    c.reserves.set("ray", "tide", Reserve(3, 3, 2), reason="A cloud of shrimp at the cliff.")
    b.open("echo", "ray", ChangePath(
        "Map the return of a missing bell", "The headland has gone under.",
        "A fold of fin turned into an ear", "A star of ripples at the wing tip",
        "Cannot steer while the fin listens", traits=("wide fins",)))
    c.establish("chime", "The old bronze hangs on a moving salvage barge.")
    c.tell("founder", "flight", "The last keeper's rubbing",
           "Two strokes at dawn. The rays turn away from the houses.")
    c.tell("founder", "flight", "Above the new roofs",
           "Two strokes. The oldest ray banks straight for your bell tower.")
    return c


def listen(c):
    """An optional response from Soft Iron, if Tai gives the ray room to turn."""
    old = c.people.body("ray")
    if c.beasts.evolution("echo").resolved is not None or old.form != "Cliff ray":
        raise ValueError("this first change is over")
    c.forms.assume("ray", Shape(
        "Hollow fin", Body("Listening ray", senses=("hearing", "pressure", "echo depth")),
        "The inherited fold", "Free the outer fin", "Unfold in the shallows", return_after=3),
        duration=1, costs={"tide": 2}, reason="The last stroke comes from below.")
    return c.beasts.resolve(
        "echo", "temporary", evidence="The fin points to a bell moving above the old harbour floor.",
        cost="Two measures of tide spent on the fold.", limits="No steering until the fin opens.",
        legacy="A younger ray might learn the fold by following the ripples.")
