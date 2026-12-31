"""IX.2. A mistaken explanation, one useful skill and an offer from an acrobat."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .martial import Art
from .paths import Dao


def soft_ladder() -> Chronicle:
    c = Chronicle()
    c.add_world("river", reading=15 * 60)
    c.atlas.add_place("stage", Place(
        "river", "The stage above the dyer's vats",
        landmarks=("A plank suspended over the mud", "A pair of blue shoes on a peg"),
    ))
    for key, name, job in (("student", "Xia Bei", "Roof tiler's apprentice"),
                           ("teacher", "Old Gao", "Master tiler"),
                           ("acrobat", "Bai Zhi", "Theatre acrobat")):
        c.people.add_person(key, Person(name, occupations=(job,)),
                            Body("Human", senses=("sight", "hearing", "touch"),
                                 traits=("feet",)), place="stage")
    c.paths.define("rise", Dao(
        "The Rising Step", "Take the last of one ascent into the beginning of another.",
        "Enter a moving plank from either end.", "The timber's return under the sole.",
        "A board can go dead before it rises.", purpose="Leave a failing roof safely.",
    ))
    c.martial.teach("ladder", Art(
        "Soft Ladder", "Climb moving footholds", "Rise with a returning surface",
        "Let the second knee lead", "Cross a suspended board", "Leave before the fall",
        "Mistime the rise and the next foothold drops away.", traits=("feet",),
        senses=("touch",), supports=("returning plank", "rising tile"),
    ), origin="Old Gao's roof crews")
    c.martial.demonstrate("teacher", "ladder", "Reached the ridge on falling tiles.",
                          level="Mastered", witnesses=("student",))
    c.establish("tiles", "Gao caught the lifting lip of the third tile as its far end fell.")
    c.letters.write("sheet", "teacher", "footwork", "Put no sound between yourself and the roof.",
                    source="Gao's drawing of a row of eaves")
    c.letters.deliver("sheet", ("student",))
    c.paths.examine("student", "rise", "No tile rang even once.",
                    interpretation="What matters is how softly I land.",
                    conditions="Watching from the scaffolding", art="ladder", edition="sheet")
    c.training.begin("board", "student", "Cross the stage without sinking a corner.")
    c.advance(45)
    c.training.record("board", "Tried touching down a toe at a time.", spent=40,
                      conditions="Loose bells at each end of a wet plank",
                      retained=("Spread a footfall quietly across wet wood",))
    c.martial.demonstrate("student", "ladder", "The far end hit the mud on every attempt.")
    c.paths.examine("student", "rise", "The bells stayed silent. The plank still sank.",
                    interpretation="I must learn to tread even more softly.",
                    conditions="Bells and a mark on the far end", finding="mistaken",
                    course="board", art="ladder")
    c.martial.teach("hush", Art(
        "Cat at the Matinee", "Keep a quiet foot on wet boards", "Spread a footfall",
        "Roll the sole down from the toes", "Leave the theatre bells still",
        "Quiet even in shoes", "A loose board still tips.", traits=("feet",),
    ), origin="Bei on the theatre plank", parent="ladder")
    c.martial.demonstrate("student", "hush", "The bells stayed quiet for five crossings.",
                          level="Familiar", witnesses=("acrobat",))
    c.tell("student", "plank", "The far end", "Five silent tries. Five new stripes of mud.")
    c.tell("student", "plank", "Bai Zhi",
           "How do you make those shoes so quiet? I'll trade you. I start my next step "
           "while the board is still coming up.")
    return c


def follow_rise(c: Chronicle) -> None:
    """One optional future. Bei accepts the trade and tries a different support."""
    if c.now != 45 or len(c.paths.history("student", "rise")) != 2:
        raise ValueError("start from Bai Zhi's offer")
    if (any(c.atlas.position(who) != "stage" or not c.people._active(who).mind.can_direct(who)
            for who in ("student", "acrobat"))
            or not c.martial.assess("student", "ladder", conditions=("returning plank",)).possible):
        raise ValueError("this lesson needs both partners and a workable board")
    c.advance(15)
    c.training.record("board", "Followed Zhi onto the returning plank.", spent=10,
                      guidance="Bai Zhi", conditions="The same board and loose bells",
                      retained=("Ride one rise on the stage plank",))
    c.martial.demonstrate("student", "ladder", "Kept the far end dry once.", level="Novice",
                          witnesses=("acrobat",))
    c.paths.examine("student", "rise", "My second foot left as the first rose.",
                    interpretation="I can borrow the upward turn.", conditions="Zhi kept time.",
                    finding="partial", scope="One step on this plank", art="ladder", course="board")
    c.advance(10)
    c.training.record("board", "Swapped places and tested an empty vat lid.", spent=10,
                      conditions="The long edge rose as Zhi pressed the opposite rim.",
                      retained=("Recognise an upward turn under a different surface",))
    c.paths.examine("student", "rise", "I called the turn before she pressed again.",
                    interpretation="The next step begins in the last part of this rise.",
                    conditions="A lid turning around its centre", finding="understood",
                    scope="Read the change of direction on a tilting support.",
                    transfer="Predicted when to leave the vat lid without Zhi counting.",
                    course="board", art="ladder")
    c.martial.demonstrate("acrobat", "hush", "Crossed quietly once in Bei's shoes.",
                          level="Novice", witnesses=("student",))
    c.tell("student", "plank", "Bai Zhi", "Right on the turn! Now can I keep your shoes?")
