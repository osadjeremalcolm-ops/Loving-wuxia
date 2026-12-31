"""Beginners with jobs, prior skills and other uses for an evening."""

from .channels import Channel
from .chronicle import Chronicle
from .geography import Place, Route
from .identity import Body, Person
from .martial import Art
from .reserves import Reserve
from .routines import Routine


def south_wall() -> Chronicle:
    """VII.25. The paste has stopped spilling. The cause is still an open question."""
    c = Chronicle()
    c.add_world("city", reading=8 * 60)
    c.atlas.add_place("shop", Place(
        "city", "South Wall Paper Shop",
        landmarks=("A bowed board on the second landing", "Three flights up to a drying roof"),
    ))
    c.atlas.add_place("steps", Place("city", "Stone market steps"))
    c.atlas.add_route("market", Route("shop", "steps", duration=8))
    c.atlas.add_route("return", Route("steps", "shop", duration=10))
    for key, name, work, skill in (
        ("porter", "Yan Tao", "Paper porter", "Keep the outside sheets dry"),
        ("clerk", "Qin Li", "Accounts apprentice", "Hear an extra beat in a tally"),
        ("owner", "Madam Lu", "Shopkeeper", "Read a watermark in bad light"),
        ("dancer", "Red Kite", "Masked dancer", "Land on one foot in a moving crowd"),
    ):
        c.people.add_person(key, Person(name, occupations=(work,), familiar_skills=(skill,)),
                            Body("Human", senses=("touch", "hearing", "sight")), place="shop")
    c.martial.teach("frame", Art(
        "Gathering the Loose Step", "Place a wet frame quietly", "Receive the rising board",
        "Shorten the last step", "Carry an open bowl of paste", "Softens a sudden landing",
        "The roof dust can hide a mistake", requires=("frame",),
    ), origin="South Wall drying crews")
    for key, basis, practice in (
        ("porter", "Years of carrying sheets, still new to refinement", "Shorten the last step"),
        ("clerk", "Knows double entries and rhythm", "Listen for the creak before the rise"),
    ):
        c.progression.establish(key, 0, basis=basis)
        c.training.begin(key, key, practice, target="Body Tempering")
        c.reserves.set(key, "stamina", Reserve(6, 6, 4), reason="Breakfast and a night's rest")
    c.calendar.add("rehearsal", Routine(
        "city", "Try the market dance", 18 * 60, 45, place="steps", participants=("dancer",),
    ))
    c.advance(4 * 60)
    c.training.record("porter", "Three climbs with the paste", spent=45,
                      conditions="Dust from the drying paper drifted down the stairs",
                      retained=("A thumb under the rim stops the frame tipping",))
    c.reserves.spend("porter", {"stamina": 3}, reason="Carried wet paper all morning")
    c.training.record("clerk", "Matched two beats to the flexing board", spent=20,
                      conditions="Between accounts", interruption="A customer needed a receipt")
    c.reserves.spend("clerk", {"stamina": 1}, reason="One climb between customers")
    c.martial.demonstrate("porter", "frame", "Set down the bowl without spilling paste.",
                          witnesses=("dancer",))
    c.establish("dust", "The dust carries part of the returning disturbance on this stair.")
    c.tell("porter", "shift", "Madam Lu",
           "“Three coppers for the morning. We'll discuss yesterday's sheets after dinner.”")
    c.tell("porter", "balance", "Second landing",
           "This time the paste sits level. There is white dust behind your knees.")
    c.social.propose("dance", "dancer", ("porter",), "Try one dance on the market steps at six.")
    c.tell("porter", "dance", "Red Kite",
           "“Does that work on stone? My partner's gone home to get married.”")
    return c


def hundred_lamps() -> Chronicle:
    """VII.26. The procession is real. Where is the supply that keeps it lit?"""
    c = Chronicle()
    c.add_world("city", reading=19 * 60)
    c.atlas.add_place("road", Place("city", "Festival road",
                      landmarks=("A carrying yoke hung with a hundred little lamps",)))
    for key, name, job in (
        ("maker", "Wu Bei", "Lantern maker"), ("child", "Pip of North Street", "Bell runner"),
        ("judge", "Madam Fan", "Festival examiner"),
    ):
        c.people.add_person(key, Person(name, occupations=(job,)),
                            Body("Human", senses=("sight", "touch")), place="road")
    c.progression.establish("maker", "Meridian Opening",
                            basis="Can direct a spark and disperse it through a wick",
                            functions=("light a wick",))
    c.channels.set("maker", "thread", Channel(
        "palm", "wick", 1, "Carry a small light", "independent", requires=("wick",),
    ), reason="A useful route with a safe release")
    c.reserves.set("maker", "light", Reserve(0, 3, 1, "Turning field"),
                   reason="The field is empty when the procession sets out")
    c.training.begin("supply", "maker", "Keep a reserve through a change of work", target=3)
    c.training.block("supply", "source", cause="The yoke is still connected to every wick")
    c.advance(30)
    c.training.record("supply", "Carried a hundred lights across two bridges", spent=30,
                      conditions="All lamps on the yoke", retained=("Kept the line steady",))
    c.tell("maker", "lights", "The bell runner",
           "“The wind took my light. Can you spare one? I have to run on ahead.”")
    c.tell("maker", "exam", "Madam Fan",
           "“A hundred lit lamps. Now, where would you say the fire is keeping itself?”")
    return c
