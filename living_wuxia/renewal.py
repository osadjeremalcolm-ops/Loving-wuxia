"""Optional scenes of earned longevity, a failing core and a shelter beyond ordinary time."""

from fractions import Fraction

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Community, Person
from .longevity import Renewal
from .martial import Art
from .reserves import Reserve
from .routes import Passage

RETURNS = ("heel", "reed", "wrist", "rain", "elbow", "stone", "bell", "breath")


def long_night() -> Chronicle:
    """VII.23–24. Six of eight tested returns, a real decision before sleep."""
    c = Chronicle()
    c.add_world("sky", reading=15 * 60)
    c.atlas.add_place("loft", Place(
        "sky", "Bell Foundry Loft", description="An old cot. A hanging rope reaches the pillow.",
    ))
    for key, name, work in (
        ("founder", "Fu Wan", "Bell founder"), ("doctor", "Lu Cai", "Foundry physician"),
    ):
        c.people.add_person(key, Person(name, occupations=(work,)),
                            Body("Human", senses=("touch", "hearing")), place="loft")
    c.progression.establish("founder", 3, basis="A gathered supply survives a change of work",
                            functions=("hold a store through a shift",))
    c.training.begin("bells", "founder", "Let the pattern steady itself during sleep",
                     target=4, measure="Returns stable under strain", steps=RETURNS)
    c.training.block("bells", "last pair",
                     cause="The bell and the breath still take their rhythm from a waking hand")
    c.advance(6 * 60)
    c.training.record("bells", "Tended a casting while six returns held together", spent=90,
                      conditions="Changing loads at the firing door", completed=RETURNS[:6],
                      retained=("The first six hold when the hammer falls early",),
                      guidance="Lu varied the signals without warning")
    c.longevity.register("founder", 152, reason="Family record checked at this evening's reading")
    c.longevity.revise("founder", Renewal(190, loss=20), reason="An old crack still draws warmth")
    c.reserves.set("founder", "qi", Reserve(6, 10, 4, "Lower field"),
                   reason="After the casting")
    c.progression.offer("rest", "founder", "Release the last two returns before sleep",
                        course="bells", risk="A mistimed return can widen the old crack")
    c.tell("founder", "returns", "Today's tally",
           "Six returns held under strain. Bell and breath are still untested together.")
    c.tell("founder", "age", "Lu Cai",
           "“You are a hundred and fifty-two. I'd reckon another eighteen if the crack holds.”")
    c.tell("founder", "rest", "Lu Cai",
           "“One more trial could widen it. Do you want me to stay or leave the rope in reach?”")
    return c


def three_islands() -> Chronicle:
    """VII.27. A new load will reveal whether the remaining two islands can coordinate."""
    c = Chronicle()
    c.add_world("coast", reading=6 * 60)
    c.add_world("basin", 3, parent="coast", reading=12 * 60)
    c.atlas.add_place("watch", Place("coast", "Harbour watch room"))
    c.atlas.add_place("basalt", Place(
        "basin", "Town of the Third Hearth",
        landmarks=("A kiln on a lava flow", "A row of date palms"),
    ))
    p = c.people
    p.add_community("kilns", Community(
        "Third Hearth households", places=("basalt",),
        beginnings="Refugees established a town on the cooled remains of a regulating island.",
        sustenance="Roof tiles fired with steam from the lower vents",
    ), reason="A generation of residents lives on the elder's old repair site")
    p.add_person("elder", Person("Shao Jin", occupations=("Harbour warden",)),
                 Body("Human", senses=("sight", "touch", "hearing")), place="watch")
    p.add_person("kin", Person("Shao Du", occupations=("Keeper of the old diagrams",)),
                 Body("Human", senses=("sight", "touch")), place="watch")
    p.add_person("potter", Person("Lan Yi", communities=("kilns",), occupations=("Potter",)),
                 Body("Human", senses=("touch", "sight")), place="basalt")
    c.progression.establish("elder", "World Core Formation",
                            basis="Three islands diverted whole tides through changing loads",
                            functions=("local exchanges", "regulate tides", "harbour ward"))
    c.progression.change("elder", "damage", basis="Two surviving islands last shared a tide",
                         reason="The southern island erupted a generation ago",
                         functions=("local exchanges", "regulate tides"))
    c.longevity.register("elder", 1620, reason="The old harbour watch books agree")
    c.longevity.revise("elder", Renewal(2200, depends_on="Two islands carrying the tides"),
                       reason="Last winter's circulation")
    c.martial.teach("drum", Art(
        "Drum of Three Tides", "Keep a harbour ward steady", "Alternate the deep returns",
        "Turn the wrist between beats", "Hold the tide during a change of watch",
        "The hand can rest", "The old diagram needs the southern vent",
    ), origin="Shao Jin's original ascent")
    c.martial.demonstrate("elder", "drum", "Kept the ward through a week of storms.",
                          level="Mastered")
    c.training.begin("repair", "elder", "Restore the old three-island arrangement")
    c.training.block("repair", "settlement", cause="Opening the southern vent would engulf the kiln")
    c.tell("elder", "tide", "Within the basin",
           "Water rises in both surviving channels. The far one has yet to answer the near.")
    c.tell("elder", "offer", "Shao Du",
           "“I brought your first diagram. What stands over the southern vent these days?”")
    c.tell("potter", "kiln", "A child at the kiln",
           "“The steam has gone quiet. Can I open the door now?”")
    return c


def assess_core(c: Chronicle, *, coordinated: bool):
    """Two possible keeper rulings after the event. Preserve the town in either case."""
    p = c.progression
    if type(coordinated) is not bool or p.get("elder").rank != 8:
        raise ValueError("establish whether the surviving core coordinated this tide")
    if coordinated:
        return p.change("elder", "damage", basis="Both remaining islands exchange the load",
                        reason="The surge passes, though the harbour ward cannot be sustained",
                        functions=("local exchanges", "regulate tides"))
    result = p.change("elder", "regression", surviving=7,
                      basis="The linked regions persist and exchange locally",
                      reason="Independent responses have replaced whole-world regulation",
                      functions=("local exchanges",))
    c.longevity.revise("elder", Renewal(1500, depends_on="The last heat in the western vent",
                       decline="The vent cools while the body still draws on it",
                       horizon=Fraction(1, 2)), reason="The heat may last until winter")
    return result


def last_shelter() -> Chronicle:
    """VII.21–22. An immortal can return. Her travelling companion needs a way out."""
    c = Chronicle()
    c.add_world("road", reading=17 * 60)
    c.add_world("shelter", Fraction(1, 60), parent="road", reading=17 * 60)
    c.atlas.add_place("inn", Place("road", "The Inn of Unfinished Evenings"))
    c.atlas.add_place("table", Place("shelter", "Window table"))
    c.link("inside", Passage("road", "shelter", first_opening=10, transit_duration=1))
    p = c.people
    p.add_person("host", Person("Auntie Fan", occupations=("Innkeeper",)),
                 Body("Self-renewing human", senses=("touch", "sight")), place="inn")
    p.add_person("guest", Person("Hu Ge", occupations=("Post runner",)),
                 Body("Human", senses=("touch", "sight")), place="inn")
    c.progression.establish("host", 19,
                            basis="The host can renew herself in any surviving reflection",
                            functions=("return through reflections",))
    c.longevity.register("host", 1100000, reason="Surviving autumn guest books")
    c.longevity.revise("host", Renewal(depends_on="At least one reflecting surface survives"),
                       reason="Confirmed after the sea dried")
    c.training.begin("stay", "host", "Keep a shelter beyond the ending of its last reflection",
                     target=20)
    c.training.begin("escort", "host", "Give a guest a return journey")
    c.training.block("escort", "exit", cause="The only known threshold leads in")
    c.tell("host", "sky", "In the last mirror",
           "The road has vanished. In the glass, a kettle is still coming to the boil.")
    c.tell("host", "request", "Hu Ge",
           "“I have ten minutes before the post goes. If I come in for tea, when do I get back?”")
    return c
