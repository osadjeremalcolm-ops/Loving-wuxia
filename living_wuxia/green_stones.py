"""VIII.13. A millwright would like to hear all seven stones together."""

from dataclasses import replace

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .interiors import Habitat, Interior, WorldEntry
from .reserves import Reserve
from .routines import Routine


_DAY = 24 * 60
_EVENING = 180
_SEASON = 30 * _DAY
_LIPS = tuple(f"lip {n} turned into the ring" for n in range(1, 8))


def green_stones() -> Chronicle:
    """Dusk. At the opening rates there are five working evenings until the pass."""
    c = Chronicle()
    c.add_world("coast", reading=18 * 60)
    c.add_world("stones", 6, parent="coast")
    c.atlas.add_place("bench", Place(
        "coast", "Bench above the wheel pit",
        landmarks=("A bowl of water to show when the mill has stopped shaking",
                   "Seven washers on a length of blue silk"),
    ))
    c.atlas.add_place("rim", Place(
        "stones", "The inside of a green wheel",
        description="Seven stones circle an empty hub. Each has a scoop like the "
                    "print a thumb leaves in clay. A mote of silver runs round the rim.",
        landmarks=("The thin place where the silver shows through", "An empty hub"),
    ))
    c.people.add_person("owner", Person(
        "Shen Su", occupations=("Millwright",),
        familiar_skills=("Tuning the angle of a paddle by the shiver of the tread",),
        development="Su spent a flood season sleeping on a turning mill. Even in dreams "
                    "she could feel when a loose paddle began to drag.",
    ), Body("Human", senses=("sight", "hearing", "inward touch")), place="bench")
    c.progression.establish("owner", 6, functions=("turn a stone", "feel the rim"),
                            basis="The seven stones kept their separate turns through a winter "
                                  "of work on the flood gates.")
    c.reserves.set("owner", "qi", Reserve(5, 5, 1, "lower field"),
                   reason="Five measures saved for the still evenings")
    c.interiors.found("stones", Interior(
        "rim", "A hoop of silver thinnest beneath the returning mote",
        "A slow circuit around the lower field bears the weight of the hoop.",
        extent="Two cart lengths across, with no footing between the stones.",
        strain="The mote stalls when the hoop is carrying too much weight.",
        renewal="Six turns of the inner wheel to each turn of Su's breath.",
        will="The hoop corrects a wobble. Each stone keeps its own spin.",
        reach="Su can feel the scoops from the rim and turn one by sustained pressure.",
        dependencies=("The returning breath",),
        contingency="If the field fails the wheel will coast for one last turn.",
    ), founder="owner", reason="Seven chips of millstone jade kept turning after Su woke.")
    c.interiors.habitat("rim", Habitat(
        conditions=_LIPS[:2], laws=("an undisturbed stone keeps its spin",),
        cycle="The hoop catches a thin film of air and returns it to the hub.",
    ), reason="The first two scoops pass mouth to mouth.")
    c.establish("song", "The close pair squeeze a ribbon of air between their scoops. "
                "It sounds across every lip turned into the ring, then falls still.")
    c.calendar.add("quiet", Routine("coast", "The mill stands idle", 18 * 60, _EVENING,
                                    _DAY, place="bench"))
    c.calendar.add("pass", Routine("stones", "The close pair pass", _SEASON, 60,
                                   _SEASON, place="rim"))
    c.tell("owner", "stones", "Last close pass",
           "Once a season, when the first two nearly touch, I feel two notes in my teeth. "
           "Their scoops face in. The other five face out.")
    c.tell("owner", "stones", "The seven washers",
           "One still evening and one measure of qi will reverse one spin. "
           "What would it sound like if they all sang together?")
    return c


def _check(c):
    if (c.interiors.get("stones").host != "owner"
            or c.atlas.position("owner") != "bench"
            or not c.people._active("owner").mind.can_direct("owner")
            or "inward touch" not in c.people.body("owner").senses
            or "feel the rim" not in c.progression.available("owner")):
        raise ValueError("Su must be at the bench with attention on the wheel")
    return c.interiors.habitat_history("rim")[-1].habitat


def spin(c: Chronicle, stone: int) -> WorldEntry:
    """Reverse one spin over a GM-confirmed uninterrupted evening at fixed rates."""
    if type(stone) is not int or not 1 <= stone <= 7:
        raise ValueError("choose a stone from one to seven")
    site = _check(c)
    now, quiet = c.reading("coast"), c.calendar.next("quiet", place="bench")
    if (quiet is None or not quiet.start <= now <= quiet.end - _EVENING
            or "turn a stone" not in c.progression.available("owner")):
        raise ValueError("turning one stone requires the art and a full quiet evening")
    lip = _LIPS[stone - 1]
    inward = lip not in site.conditions
    conditions = site.conditions + (lip,) if inward else tuple(
        item for item in site.conditions if item != lip)
    changed = replace(site, conditions=conditions)
    reason = f"Su reversed stone {stone} over a quiet evening."
    duration = c.reference_duration("coast", _EVENING)
    c.reserves.spend("owner", {"qi": 1}, reason=reason)
    c.advance(duration)
    c.interiors.habitat("rim", changed, reason=reason)
    sign = "gathers on the lip" if inward else "slips off the back"
    observation = f"Stone {stone} turns the other way. A fine tremor {sign}."
    c.people.perceive("owner", "inward touch", "stones", "Feeling along the rim", observation)
    return c.interiors.record("stones", "rim", observation, cause=reason)


def listen(c: Chronicle) -> tuple[int, ...]:
    """Resolve one close pass while Su attends. A changed spin can silence the pair."""
    site = _check(c)
    window = c.calendar.next("pass", place="rim")
    if window is None or window.start > c.reading("stones"):
        raise ValueError("the two stones are apart")
    inward = tuple(i for i, lip in enumerate(_LIPS, 1) if lip in site.conditions)
    sounding = inward if inward[:2] == (1, 2) else ()
    cause = c.fact("song")
    if len(sounding) == 7:
        sign = "Seven notes together. The last one stays in my teeth until I smile."
    elif sounding:
        sign = f"I feel {len(sounding)} notes, then the hush of the turning wheel."
    else:
        sign = "The gap closes and opens again in silence."
    c.establish(f"pass/{window.start}", sign)
    c.interiors.record("stones", "rim", sign, cause=cause,
                       effects=("The same alignment will sound again next season.",)
                       if sounding else ())
    c.people.perceive("owner", "inward touch", "stones", "At the close pass", sign)
    return sounding
