"""IX.10–11. A sabre turn reaches a night watch by several different routes."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Community, Person
from .martial import MASTERY, Art
from .paths import Dao, Transmission


_HAND = Body("Human", senses=("sight", "hearing", "touch"), traits=("grip",))
_YEAR = 365 * 1440


def _blanket(c):
    c.people.add_person("master", Person("An Hui", occupations=("Theatre armourer",)),
                        _HAND, place="yard")
    c.progression.establish("master", 2, basis="Hui can circulate a current down either arm.")
    c.paths.define("rest", Dao(
        "Resting Weight", "A falling weight can come to rest in motion.",
        "Pass a hanging cloth along a blade without waking the sleeper.",
        "The slack between a moving fold and its support.",
        "A taut fold sends the pull straight through.", body="An arm that can turn freely.",
    ))
    c.martial.teach("blanket", Art(
        "Borrowing the Sleeper's Blanket", "Lift the loose fold clear of a face",
        "Take the moving weight", "Turn beneath the fold", "Free the silk from its rail",
        "Leave a chosen fold still", "Tension transmits the pull through the cloth.",
        senses=("touch",), traits=("grip",), supports=("narrow sabre", "braced fan"),
    ), origin="The narrow sabre school above the theatre")
    # One armourer's actual history. The intervals are not prerequisites.
    moments = (
        (0, "Caught a corner on the third pass."),
        (1, "Lifted the blue silk from its accustomed rail."),
        (1, "Kept pace when the dancer exchanged silk for a wet cloak."),
        (3, "Let go on the instant the dancer drew back her sleeve."),
        (2, "Changed guards and released at will after the long rehearsal."),
        (4, "Freed the lower fold. The bell sewn into the top one never stirred."),
        (6, "Adapted the turn to a one-armed fan player and answered a feigned pull."),
        (3, "Caught the falling stage curtain on a braced iron fan. With both feet "
            "on the dry boards and a current in the wrist, carried the fold past the dancers."),
    )
    for level, (years, proof) in zip(MASTERY, moments, strict=True):
        c.advance(years * _YEAR)
        c.martial.demonstrate("master", "blanket", proof, level=level)


def night_watch() -> Chronicle:
    """Liu has one good chain and four people who could be sent to the water gate."""
    c = Chronicle()
    c.add_world("quay", reading=18 * 60)
    c.atlas.add_place("yard", Place("quay", "Theatre yard", landmarks=("The flood chain",)))
    _blanket(c)
    c.people.add_community("watch", Community(
        "The Water Gate Watch", places=("yard",),
        customs=("The keeper of the chain is charged for every bent link.",),
    ), reason="The watch has the use of the yard after the last performance.")
    for key, name, role in (
        ("pupil", "Jin Cai", "Armourer's pupil"), ("captain", "Liu Xun", "Watch captain"),
        ("witness", "Gao", "Lookout"), ("guard", "Bai", "Lamp guard"),
        ("clerk", "Yin", "Copyist"), ("runner", "Mo", "Dispatch runner"),
    ):
        c.people.add_person(key, Person(name, occupations=(role,),
                                       communities=() if key == "pupil" else ("watch",)),
                            _HAND, place="yard")
    c.martial.demonstrate("pupil", "blanket", "Let a sleeve slip free under a sudden pull.",
                          level="Expert")
    c.establish("steel", "Cai's sabre chipped twice when the last link snapped tight.")
    c.paths.define("links", Dao(
        "The Travelling Interval", "A load reaches each link in turn.",
        "Call the last free link before the pull arrives.", "A moving chain and a free wrist",
        "A snag can stop the wave or reverse it.", parents=("rest",),
    ))
    c.paths.examine("pupil", "links", "The last link jumped late against the edge.",
                    interpretation="I could catch the slack earlier.", conditions="One hanging chain",
                    art="blanket")
    c.martial.teach("hook", Art(
        "The Unpaid Link", "Catch the slack before a chain draws taut",
        "Move with the approaching pull", "Let a blunt hook roll out of the hand",
        "Trade the line with a partner who varies the pull", "Spare the edge of a blade",
        "A reversal can trap the wrist.", senses=("touch",), traits=("grip",),
        requires=("blunt hook",), supports=("rope", "chain"),
    ), parent="blanket", origin="Jin Cai exchanged a chipped blade for a curtain hook.")
    c.training.begin("release", "pupil", "Let go before a returning pull catches the wrist.")
    c.advance(60)
    c.training.record("release", "An Hui drew back a different length on each pass.",
                      conditions="A free wrist and iron links", spent=40,
                      retained=("Read the first pull through the hook",),
                      interruption="A reversal pinned Cai's cuff.")
    c.paths.examine("pupil", "links", "The opening moved as Hui shortened the line.",
                    interpretation="Feel it in the hook before looking for the last link.",
                    conditions="A partner varying tension", finding="partial",
                    scope="A straight pull with a changing length", art="hook", course="release")
    c.martial.demonstrate("pupil", "hook", "Released on three different straight pulls.",
                          level="Skilled", witnesses=("captain", "witness", "guard"))
    c.letters.write("page", "pupil", "lesson",
                    "Roll the handle out before a second pull. Leave the wrist loop open.",
                    source="Cai's diagram on the back of a theatre bill")
    c.letters.deliver("page", ("clerk",))
    c.letters.write("copy", "clerk", "lesson", "Roll the handle out before a second pull.",
                    source="Watch copy", carrier="runner", previous="page")
    c.letters.deliver("copy", ("guard",))
    c.training.begin("rope", "guard", "Lift a line with the hook.")
    c.advance(20)
    c.training.record("rope", "Caught a loose coil and passed it across.",
                      conditions="Braided rope with a gentle pull", spent=15,
                      guidance="Jin Cai", retained=("Release the yielding coil",))
    c.martial.demonstrate("guard", "hook", "Can repeat the release on loose rope.",
                          level="Familiar", witnesses=("captain",))
    c.tell("captain", "practice", "Bai",
           "Give me a rope and I can do it again. You said to leave the good chain alone.")
    c.tell("captain", "gate", "The water gate bell",
           "Two strokes. The sluice is dragging the chain back against the windlass.")
    c.tell("captain", "credit", "Jin Cai",
           "If you send my hook down there, Captain, whose name goes in the book?")
    return c


def watch_lesson(c: Chronicle, person: str) -> Transmission:
    """What actually reached this person before the bell?"""
    return c.paths.transmission(person, "hook", teachers=("pupil",),
                                editions=("page", "copy"), courses=("release", "rope"))
