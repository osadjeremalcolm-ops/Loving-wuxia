"""Pre-entry histories. The keeper chooses the premise, even at birth.

Only the final demonstrated function enters Progression. A reconstructed
crossing is neither a training minute nor a retrospective breakthrough roll.
"""

from dataclasses import asdict, dataclass, replace
import json

from .geography import _labels, label
from .lifetime_scale import AttainmentAges, LIFE_SCALES, example_rank, life_scale
from .standards import _count
from .reserves import Reserve
from .energy_scale import energy_scale


# Each example is a single reproducible result, with a concrete way to test it.
# The keeper can replace either the evidence or the retained functions at entry.
_EXAMPLES = (
    ("", "No lasting cultivation has yet been established."),
    ("hold a tempered grip", "The grip held under a wet load after the guiding pulse stopped."),
    ("return a pulse", "The outgoing pulse returned through a second passage without a guide."),
    ("retain refined qi", "A stored current remained after a night away from the spring."),
    ("restore a broken rhythm", "After three missed beats the foundation resumed its own rhythm."),
    ("shelter an inner seed", "The seed held a pattern of rain through the body's dry season."),
    ("sustain an inner spring", "Water returned to the inner spring without a fresh intake."),
    ("send rain between inner valleys", "Two inner valleys exchanged rain through a full drought."),
    ("balance an inner watershed", "The world core held both stream and rain steady after a flood."),
    ("rouse a watchful spring", "The spring turned aside a new taint before being warned."),
    ("bind a law of return", "Each borrowed drop returned to its source even after the river moved."),
    ("hold a boundary of return", "Across a marked bank, stolen water flowed back to its source."),
    ("manifest an inner spring", "The inner spring ran across real stone beyond the body."),
    ("uphold a sky of returning rain", "A foreign wind crossed the domain without breaking its rain."),
    ("sustain a self-fed valley", "An external valley watered itself through a season of isolation."),
    ("balance two seasons", "A coastal storm fed an inland winter without draining the ocean."),
    ("govern a world's water cycle", "A world kept its rains after the polar sea broke open."),
    ("carry return across worlds", "Two worlds honoured the same return in different rivers."),
    ("join tide to memory", "A sea learned a new relation between its tides and remembered names."),
    ("preserve the living current", "The same living current endured the last renewal of its body."),
    ("release rain from sequence", "A rain reached its bank where ordinary sequence had failed."),
    ("link two springs", "A law of return held at two separated anchors after the thread went dark."),
    ("reroute a stellar thread", "A message found a second path when one star went silent."),
    ("turn a stellar current", "A starving cluster received a tide without emptying its neighbour."),
    ("synchronise two Star Seas", "Two Star Seas released their tides on the same agreed signal."),
    ("shelter a boundary exception", "The last ferry kept its time across a moving universe rim."),
    ("translate the law of return", "The same debt was paid in rain in one heaven and light in another."),
    ("carry a name across dissolution", "One name returned through a cosmic winter with its losses intact."),
    ("relay across two multiverses", "A ferry signal crossed two multiverses with its answer intact."),
    ("seed a first sequence", "Beyond formed space, a drop fell and a second followed in its wake."),
    ("found an independent line of heavens",
     "The first heaven raised a daughter sky after its founder withdrew. The daughter refused "
     "the old law of rain and still sustained its own rivers."),
)


@dataclass(frozen=True, slots=True)
class CultivationHistory:
    """A snapshot of entry. Crossing years use the named route's clock."""

    age: int
    rank: int
    pace: str
    route: str
    attained: int | None
    crossings: tuple[int, ...]
    cause: str
    price: str
    proof: str
    function: str

    def render(self):
        lines = [f"Before entry · {self.route} · body age {self.age:,}", self.cause, self.proof,
                 "Unfinished business · " + self.price]
        if self.rank:
            scale = life_scale(self.rank)
            lines.append(f"{scale.name} at body age {self.attained:,} · "
                         f"{self.pace} comparison {getattr(scale.attainment, self.pace):,}")
            if self.route == "seclusion":
                lines.append(f"Practice inside the retreat · {self.crossings[-1]:,} years")
        return "\n".join(lines)

    def record(self, c, who):
        c.establish("career/" + label(who), json.dumps(asdict(self), ensure_ascii=False,
                                                       sort_keys=True, separators=(",", ":")))


def recorded_history(c, who):
    try:
        raw = c.fact("career/" + label(who))
    except KeyError:
        return None
    data = json.loads(raw)
    data["crossings"] = tuple(data["crossings"])
    return CultivationHistory(**data)


def generate_history(age, rank, *, pace="practitioner", route=None, attained=None,
                     years=None, cause=None, price=None, proof=None):
    """Prepare an editable premise without touching campaign clocks or statistics.

    Practice crossings use body ages. Seclusion uses years of interior practice,
    with the final crossing also dated in the body's life. Inheritance delivers
    the complete structure together, without implying the giver's memories.
    """
    age = _count(age)
    stage = life_scale(_count(rank))
    if pace not in AttainmentAges._fields:
        raise ValueError("choose practitioner, genius or prodigy for the comparison")
    function, evidence = _EXAMPLES[rank]
    proof = evidence if proof is None else label(proof)
    if not rank:
        if attained is not None or years is not None or route not in (None, "practice"):
            raise ValueError("before Body Tempering there is no crossing to date")
        return CultivationHistory(age, rank, pace, "practice", None, (),
                                  label(cause) if cause is not None else "No lasting refinement.",
                                  label(price) if price is not None else "Find a first reliable exercise.",
                                  proof, function)

    benchmark = getattr(stage.attainment, pace)
    attained = min(age, benchmark) if attained is None else _count(attained)
    if attained > age:
        raise ValueError("a prior crossing cannot lie in the body's future")
    if route is None:
        if years is not None:
            route = "seclusion"
        elif attained < stage.attainment.prodigy:
            route = "inheritance"
        else:
            route = "practice"
    if years is not None and route != "seclusion":
        raise ValueError("use years for a separate practice clock in seclusion")
    span = attained
    if route == "inheritance":
        origin = ("A failing sanctuary gathered its cultivation into a single living seed. "
                  "It chose the first heartbeat that answered its call, so the sanctuary's "
                  "work could outlive its last keeper. The structure took root in that body.")
        debt = ("The keeper's memories did not pass with the seed. Someone else knows "
                "which promise the sanctuary was built to keep.")
    elif route == "seclusion":
        span = benchmark if years is None else _count(years)
        origin = ("An unfinished lesson inside a cracked hour bell repeated until its pupil "
                  "could complete it unaided. Each success opened a deeper chamber.")
        debt = ("The bell went silent on release. A second pupil's last question still "
                "needs an answer in the waking world.")
    elif route == "practice":
        origin = ("An old river school taught by removing one support at a time. Each trial "
                  "had to work again when the banks, the season or the teacher changed.")
        debt = ("The school lost its register in a flood. A rival branch claims the final "
                "trial was performed with a hidden support.")
    else:
        raise ValueError("choose practice, inheritance or seclusion")
    if isinstance(stage.lifespan, tuple) and age > stage.lifespan[1]:
        origin += (" A borrowed cycle of renewal once kept this body alive beyond its usual "
                   "span. Whether it can be repeated remains unknown.")
    crossings = tuple(attained if route == "inheritance" else
                      getattr(row.attainment, pace) * span // benchmark
                      for row in LIFE_SCALES[1:rank + 1])
    return CultivationHistory(age, rank, pace, route, attained, crossings,
                              origin if cause is None else label(cause),
                              debt if price is None else label(price), proof, function)


def opening_rank(profile, age, fallback):
    """Only an explicit comparison requests a successful career instead of a local draw."""
    career = profile.get("career", {})
    if not isinstance(career, dict):
        raise ValueError("give named career fields")
    if "rank" in profile:
        return profile["rank"]
    if "pace" in career:
        return example_rank(age, career["pace"])
    return fallback


def opening_history(profile, age, rank):
    """Keep supplied histories intact and leave routine local draws alone."""
    if "career" not in profile and rank <= 3:
        if not rank or (not profile.get("functions") and age >= life_scale(rank).attainment.prodigy):
            return None
    options = profile.get("career")
    allowed = {"pace", "route", "attained", "years", "cause", "price", "proof"}
    if "career" in profile and (not isinstance(options, dict) or set(options) - allowed):
        raise ValueError("check career fields against " + ", ".join(sorted(allowed)))
    story = generate_history(age, rank, **(options or {}))
    if not profile.get("functions"):
        return story
    function = _labels(profile["functions"])[0]
    proof = story.proof if "proof" in (options or {}) else (
        f"Independent demonstration at {life_scale(rank).name} · {function}.")
    return replace(story, function=function, proof=proof)


def player_history(profile, age, rank):
    """A player's history describes cultivation. A contact's describes their acquaintance."""
    if "career" not in profile and profile.get("history") and profile.get("functions"):
        return None
    story = opening_history(profile, age, rank)
    if story and "history" in profile:
        return replace(story, proof=profile["history"])
    return story


def opening_stamina(rank, ordinary):
    """Reference stores for a fresh body. Continuous efforts still follow the local clock."""
    if rank <= 3:
        return Reserve(ordinary, ordinary, 2)
    capacity = 18 + 102 * (rank - 3) // 8
    return Reserve(capacity, capacity, max(2, capacity // 10))


def opening_qi(rank, centre, constitution=None):
    """Gross refined-equivalent units held at the present attainment."""
    s = energy_scale(rank)
    capacity, outlet = s.capacity, s.outlet
    if constitution:
        capacity *= constitution.dantian * constitution.density
        outlet *= constitution.output
    return Reserve(capacity, capacity, min(capacity, outlet), centre=centre)


def establish_npc(c, who, profile, age, rank, basis, functions=()):
    """Use an NPC's actual attained rank. Their relationship with a PC is separate evidence."""
    functions = _labels(functions)
    story = opening_history(profile, age, rank)
    if story:
        story.record(c, who)
        basis = story.proof
        if story.function and story.function not in functions:
            functions = (*functions, story.function)
    c.progression.establish(who, rank, basis=basis, functions=functions)
    return story
