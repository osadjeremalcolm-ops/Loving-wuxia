"""XVI.2, 3 and 7. A teacher can remember the shape of a pupil's old mistake."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person, Practice


def last_lantern():
    c = Chronicle()
    c.add_world("pass", reading=785)
    c.atlas.add_place("steps", Place("pass", "Sun Steps above the old pass"))
    c.atlas.add_place("gate", Place("pass", "The closed gatehouse"))
    c.lives.begin("master", "Surviving teachers of the lower pass",
                  concept="A retired sword teacher who keeps lanterns")
    c.lives.choose("master", "age", "Seventy-three", reason="Grew up during the first siege.")
    c.lives.enter("master", Person(
        "Master Xiao", homes=("steps",), occupations=("Retired instructor",),
        upbringing=("Learnt footwork ducking through laundry in a besieged inn.",),
        development="Gave up public bouts after the winter fall. Taught five pupils after that."),
        Body("Human", senses=("sight", "touch"), conditions=("Left heel stiff at dawn",)),
        place="steps", reason="Opening the inn shutters after lunch")
    c.people.set_practice("master", "folding step", Practice(
        True, teaching=True, notes="Can demonstrate the first turn on a tabletop."),
        reason="Thirty winters of public lessons")
    c.people.add_person("pupil", Person("Yao", occupations=("Gate captain",)),
                        Body("Human", senses=("sight",)), place="gate")
    c.establish("lock", "Yao sealed the west gate against orders to keep the flood out.")
    c.tell("master", "lamp", "Your palm", "The lantern is hot in broad daylight.")
    c.tell("master", "lamp", "An old game with your old pupil",
           "Three warm panes meant a request for a lesson. Yao always heated all four.")
    c.tell("master", "lamp", "The last pane", "Hot enough to sting.")
    c.lives.pin("master", "Signal", "lamp", index=1, evidence="known")
    return c
