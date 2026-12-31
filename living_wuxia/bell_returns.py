"""XVII.11. Thread bells are dreadful company for a pupil who likes to bluff."""

from .chronicle import Chronicle
from .geography import Place
from .harvest import Crop
from .identity import Body, Person
from .routines import Routine
from .standards import Repetition, practice_season


DAY = 1440
RHYTHMS = ("single", "double", "late")
MEASURE = "Land without ringing the ankle bell"


def season(c):
    """Count opportunities over the sixty mornings following today's trial."""
    lessons, duty = [], []
    for day in range(1, 61):
        at = day * DAY + 420
        if c.calendar.active("lessons", at, place="yard"):
            lessons.append(day)
        if c.calendar.busy("pupil", "sound", at, at + 60):
            duty.append(day)
    return practice_season(60, teacher=lessons, unavailable=duty,
                           materials=c.harvest.available("pods"))


def bell_returns():
    c = Chronicle()
    c.add_world("sound", reading=420)
    c.atlas.add_place("yard", Place("sound", "The chime maker's yard"))
    for key, name in (("pupil", "Su Qi"), ("teacher", "Old Nie")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="yard")
    c.training.begin("bell", "pupil", "Descend from the drying lines without waking the baby.")
    s = c.standards
    s.test("home", "bell", MEASURE, target=10, rhythms=RHYTHMS,
           source="Qi wants ten quiet landings across all three drum calls.")
    s.test("yard", "bell", MEASURE, target=10, rhythms=RHYTHMS, consecutive=True,
           source="Nie wants ten quiet landings in a row across all three calls.")
    c.advance(24)
    c.training.record("bell", "Twelve drops from the low line", spent=24,
                      conditions="Uncharged. A fresh bronze ankle bell.",
                      retained=("Bend the knee earlier on the late beat.",))
    reps = [Repetition(RHYTHMS[i % 3], held) for i, held in enumerate(
        (True, True, False, True, True, True, True, False, False, True, True, True))]
    s.observe("bell", MEASURE, reps, source="The chalk board beside the drum.")
    c.harvest.reap("pods", Crop("Humming lotus", "pod", "yard", "pupil", 4, 5,
                                "Su Qi", "Aunt Wei", "Su Qi", "None", "Su Qi"))
    c.calendar.add("lessons", Routine("sound", "Old Nie's morning visit",
                                      6 * DAY + 420, 60, 6 * DAY, "yard", ("teacher",)))
    for day in range(1, 13):
        c.calendar.add(f"stall-{day}", Routine("sound", "Open the family stall",
                                               day * DAY + 390, 120, participants=("pupil",)))
    c.tell("pupil", "season", "Aunt Wei",
           "Twelve mornings on the stall. Twenty pods for the high line. Don't waste them.")
    c.scenes.say("challenge", "teacher", "bell",
                 "Nine quiet ones, little thief. Your best run was four. Which count are we chasing?",
                 source="Old Nie", to=("pupil",))
    c.scenes.pause("pupil", "Nie taps out the late beat. The baby snores through it.",
                   location="The chime maker's yard", company=(("teacher", "Old Nie"),), last="bell")
    return c
