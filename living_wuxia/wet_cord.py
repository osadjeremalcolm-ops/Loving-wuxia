"""XVII.7 and 18. A single attack decides the point. The loser judges the next match."""

from .bouts import Terms
from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .rulings import Factor


def wet_cord():
    """The players have already chosen this pass. The keeper can now take one draw."""
    c = Chronicle()
    c.add_world("river", reading=430)
    c.atlas.add_place("yard", Place("river", "The dyers' yard"))
    for who, name in (("little", "Copper"), ("blue", "Old Blue"), ("aunt", "Auntie Xi")):
        c.people.add_person(who, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="yard")
    c.bouts.challenge("cord", "little", "blue", Terms(
        "yard", "One challenge each washing day.", "Touch the red cord once before the clap.",
        "One pass with the blunt cloth hook.", "No striking the body, no second pass.",
        "If the hook misses, the defender keeps the point.",
        "The loser judges the next match.", "aunt"))
    for who in ("little", "blue"):
        c.bouts.answer("cord", who, "accept")
    c.bouts.start("cord", position="Between two vats, both feet within the dyers' ring.")
    c.tell("blue", "habit", "From three earlier bouts", "Copper always starts on the cloth side.")
    c.scenes.say("ready", "aunt", "cord", "One go. Get the cord, or tomorrow you get my job.",
                 source="Auntie Xi", to=("little", "blue"))
    c.rulings.frame("touch", "little", "Touch the cord", opponent="blue",
                    scale="The tail hangs at hook height within reach of one pass.",
                    stake="Only contact scores. A miss gives the defender the point.",
                    partial="Catch the loose belt without touching the red cord.",
                    danger="The grip may slip and leave the pole in the vat.",
                    terms=(Factor("attribute", 1, "Quick hands"),
                           Factor("skill", 2, "Independent staff practice"),
                           Factor("technique", 1, "A hook that curves round this guard"),
                           Factor("equipment", -1, "Wet wrapping")),
                    defence=(Factor("skill", 3, "Expert at guarding a belt"),
                             Factor("experience", 2, "Knows the opening from three bouts")))
    c.scenes.pause("little", "A blue drop runs down your thumb. Old Blue has the red cord "
                   "tied over her good trousers.", location="The dyers’ yard", last="cord")
    return c


def pass_once(c, *, face=None):
    c.scenes.resume("little")
    bout = c.bouts.get("cord")
    if bout.status != "live" or not c.social.agreed(bout.proposal):
        raise ValueError("confirm both partners are still playing")
    for who in ("little", "blue", "aunt"):
        c.harvest._present(who, "yard")
    c.scenes.unused("point")
    result = c.rulings.draw("touch", face=face)
    line = {
        "Critical Failure": "The pole goes end first into the vat. Blue takes the point.",
        "Failure": "The hook comes up empty. Blue takes the point.",
        "Partial Success": "Belt, yes. Cord, no. Point to Blue.",
        "Success": "There! Copper touched the cord.",
        "Strong Success": "Copper touched the cord and came straight back to guard.",
        "Exceptional Success": "Point to Copper. Only the red thread moved.",
    }[result.outcome]
    winner = "little" if result.success else "blue"
    c.advance(1)
    c.bouts.exchange("cord", "win", line, actor=winner, witnesses=("aunt",))
    c.rulings.settle("touch", line)
    c.scenes.say("point", "aunt", "cord", line, source="Auntie Xi", to=("little", "blue"))
    c.scenes.pause("little", "From beyond the vats comes a very small, very late clap.",
                   location="The dyers’ yard", last="cord")
    return result


def belt_only():
    c = wet_cord()
    pass_once(c, face=12)
    return c
