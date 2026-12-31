"""X.12. The bell needs the first wave. The roof need never take a strike."""

from .arts import Ability
from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .ordeals import Hazard, Ordeal, OrdealStep
from .reserves import Reserve
from .routines import Routine

THUNDER = 17 * 60
_STRIKE = Hazard("strike", "school", "Charge through the loft and stair",
                 ("student", "pupils on the stair"), due=THUNDER)
_SILENCE = Hazard("silence", "school", "Still air closes the mouth of the pipe.",
                  ("clay bell",), due=THUNDER)


def sleeping_drum() -> Chronicle:
    c = Chronicle()
    c.add_world("ridge", reading=THUNDER - 10)
    c.atlas.add_place("school", Place("ridge", "School of the Sleeping Drum",
                                      landmarks=("A clay bell drying on a felt cushion",)))
    c.people.add_person("student", Person(
        "Xu Dan", occupations=("Apprentice bell maker",),
        development="For two winters Dan fitted collars to the long pipe with frozen fingers.",
    ), Body("Human", senses=("hearing", "touch", "sight")), place="school")
    c.reserves.set("student", "breath", Reserve(2, 2, 1),
                   reason="Two measured breaths left after lifting the bell.")
    c.arts.define("conduct", Ability(
        "The Seam in the Sound", "A pipe fitter learned to find a loose joint by touch.",
        "Bridge the joint with two fingers.", "One vibrating length of bronze",
        "The same vibration passes through the fingers into a second surface.",
        "One breath of qi and a hand held still.", "As long as the first wave passes.",
        "A loose sleeve can damp the wave.", "Distinguish two overlapping sounds.",
        senses=("touch",), requires=("vibrating bronze",),
    ), costs={"breath": 1})
    c.arts.learn("student", "conduct", evidence="Carried a chisel tap into a bowl of water.")
    c.calendar.add("thunder", Routine("ridge", "First thunder", THUNDER, 1, place="school"))
    c.ordeals.begin("bell", Ordeal(
        "school", "The copper finial above the wet roof draws the approaching discharge.",
        "The warning gong stirs and the hairs on the bell maker's wrist stand up.",
        "The loft and the wet stairs below it until the cloud passes the ridge.",
        "The first flash can carry charge through rainwater to the pupils on the stair.",
        "Earth the roof through the bare rock or clear both floors.",
        needs=("first sound",), aid="A family has paid for a silk canopy woven with earth wire.",
        origin="A seasonal storm forecast by the ridge watch.",
        duration="The charged front passes in one minute.",
    ), hazards=(_STRIKE,))
    c.establish("echo", "The second gong is a fresh impact of a falling clapper. "
                "It cannot give another bell a share of the first wave.")
    c.tell("student", "pipe", "The warning gong",
           "One low scrape. About ten minutes until the first wave comes down the bronze pipe. "
           "Rain runs from the finial onto the stairs. Two small pupils are still below.")
    c.tell("student", "lesson", "Master Lu's demonstration",
           "The clay must keep the first sound. A flash alone leaves the clay cold. "
           "The pipe can carry the sound through the air inside it or along the bronze itself.")
    c.tell("student", "canopy", "The weaver",
           "One breath and two minutes to raise the canopy. Either fastening grounds the roof. "
           "Tuck the skirts in and even the air at the mouth of the pipe goes still.")
    c.tell("student", "conduct", "Your winter work",
           "With one breath and two bare fingers you carried a tap from metal into porcelain.")
    c.tell("student", "challenge", "An elder in the doorway",
           "If you put that thing up, whose courage am I to write about in the register?")
    return c


def _at_bell(c):
    c.people._check_travel("student")
    if (c.atlas.position("student") != "school" or
            "touch" not in c.people.body("student").senses or
            not c.people.mind("student").can_sense("student")):
        raise ValueError("the student needs to feel the clay here")
    history = c.ordeals.history("bell")
    current = history[-1]
    if (history[0].hazards != (_STRIKE,) or current.outcome != "open"
            or current.missing != ("first sound",)):
        raise ValueError("the trial or the sound has changed")
    return history


def raise_canopy(c: Chronicle, *, seals_air: bool = False) -> OrdealStep:
    """One possible preparation. Leave time to reconsider the fastening."""
    history = _at_bell(c)
    if type(seals_air) is not bool or len(history) != 1:
        raise ValueError("choose the fastening at the opening")
    if c.reading("ridge") + 2 >= THUNDER:
        raise ValueError("too late to finish before the wave")
    c.reserves.check("student", {"breath": 1})
    c.advance(c.reference_duration("ridge", 2))
    add = (_SILENCE,) if seals_air else ()
    result = c.ordeals.turn(
        "bell", "canopy", change="Earth the finial and seal the air." if seals_air
        else "Earth the finial and leave the skirts open.",
        basis="A continuous wire now runs from the finial into bare rock.",
        clear=("strike",), add=add, body="student", costs={"breath": 1},
        effects=("The stair is safe.",),
    )
    c.people.perceive("student", "touch", "canopy", "At the pipe mouth",
                      "The bronze trembles. The air is quite still." if seals_air
                      else "The bronze trembles. A draught brushes your fingers.")
    return result


def first_thunder(c: Chronicle, *, along_bronze: bool = False) -> OrdealStep:
    """Resolve the prepared bell at the first wave. Other defences need their own ruling."""
    history = _at_bell(c)
    current = history[-1]
    if (type(along_bronze) is not bool or len(history) != 2 or current.step != "canopy"
            or current.body != "student" or current.costs != (("breath", 1),)
            or current.hazards not in ((), (_SILENCE,)) or current.local >= THUNDER
            or not c.calendar.active("thunder", place="school")):
        raise ValueError("use this continuation under the canopy during first thunder")
    if along_bronze:
        c.arts.invoke("bridge", "conduct", "student", target="Clay rim",
                      result="The first wave crosses the fingers into the rim.",
                      conditions=("vibrating bronze",), duration=0)
    caught = along_bronze or not current.hazards
    reason = ("The bronze carried the wave through Dan's fingers." if along_bronze else
              "The wave came through the open pipe." if caught else
              "The sealed skirts stilled the air between pipe and bell.")
    sign = ("A slow beat persists in the clay after the pipe stops moving." if caught
            else "The pipe gives one hard kick. The clay stays cold and still.")
    result = c.ordeals.turn(
        "bell", "wave", change=sign, basis=reason,
        clear=tuple(h.name for h in current.hazards),
        fulfil=("first sound",) if caught else (), outcome="completed" if caught else "ended",
        effects=("The discharge runs safely into rock.", sign),
    )
    c.calendar.finish("thunder", reason="The first wave has passed the pipe.")
    c.people.perceive("student", "touch", "bell", "Under your fingers", sign)
    return result
