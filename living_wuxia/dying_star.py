"""IX.12. Optional continuations at the red star. The keeper resolves the contest."""

from .arts import Ability
from .chronicle import Chronicle
from .forms import Shape
from .gates import Gate
from .geography import Place
from .identity import Body, Person
from .longevity import Renewal
from .reserves import Reserve
from .routes import Passage
from .routines import Routine
from .seasons import DAY

FALL = 2 * DAY + 60
SEASON = 90 * DAY
_BELLS = {"heel": "scar", "throat": "mouth", "mast": "deck"}


def dying_star() -> Chronicle:
    """Forty-nine hours before the last note. Open as the caller."""
    c = Chronicle()
    c.add_world("star")
    c.add_world("drift")
    c.atlas.add_place("rim", Place("star", "The rim of the red sun"))
    c.atlas.add_place("scar", Place("star", "The white scar",
                                    landmarks=("A split shaped like an open eye",)))
    c.atlas.add_place("mouth", Place("star", "The last mouth",
                                     landmarks=("One bright stitch in a field of black",)))
    c.atlas.add_place("deck", Place("drift", "The bow of the Kite"))
    c.people.add_person("caller", Person(
        "Mo Shen", occupations=("Pilot to the homeward fleet",),
        development="He taught each pilot a different beat so he could count the ships in fog.",
    ), Body("Immortal", senses=("hearing", "sight")), place="rim")
    c.people.add_person("listener", Person(
        "Sai", languages=("Three words of the old speech",),
        development="She knows the words for a spindle, a plum and tomorrow. She wants a verb.",
    ), Body("Immortal", senses=("hearing", "sight", "vibration")), place="rim")
    c.people.add_person("pilot", Person(
        "Wei Luo", occupations=("Navigator of the Kite",),
        loyalties=("Eleven ships behind her with no eyes of their own",),
    ), Body("Human", senses=("hearing", "sight")), place="deck")
    for who, years, gift, anchor in (
        ("caller", 81000, "lay a road along sound", "A surviving bell with Shen's inscription"),
        ("listener", 230000, "cast a likeness", "A piece of Sai's original mantle"),
    ):
        c.progression.establish(who, 19, basis=anchor, functions=(gift, "reconstitute"))
        c.longevity.register(who, years, reason="The surviving tide books count the crossings")
        c.longevity.revise(who, Renewal(depends_on=anchor), reason="Prior bodily returns")
        c.reserves.set(who, "breath", Reserve(6, 6, 3),
                       reason="A quiet approach along the outer wind")
    for bell in _BELLS:
        c.reserves.set("caller", bell, Reserve(1, 1, 1, bell),
                       reason="One whole inscription can bear a return.")
    c.reserves.set("listener", "mantle", Reserve(4, 4, 4, "Four joined panels"),
                   reason="The mantle drank the heat of the first flare. All four panels held.")
    c.arts.define("road", Ability(
        "Wind the Bell Rope", "Shen followed the echo of a pilot lost in fog.",
        "Pull a thread of ringing between the palms.", "A sustained sound within hearing",
        "A traveller can follow the sound over a place with no footing.",
        "One hand keeps time.", "Until the note breaks or the pilot loses attention.",
        "A second bell can give the road a false turn.", "Keep two beats distinct.",
        requires=("ringing",), functions=("lay a road along sound",), senses=("hearing",),
        focus=True, occupies=("bell hand",),
    ), costs={"breath": 2})
    c.arts.learn("caller", "road", evidence="Brought nine hulls over a gap in the wind.")
    c.arts.define("likeness", Ability(
        "Walk in Yesterday's Heat", "The old weavers caught a footprint in cooling stone.",
        "Shed the warm panels in a running stride.", "A surface carrying the last vibration",
        "The panels follow the departing stride as a visible double.",
        "The shed cloth can no longer take a blow.", "The stride lasts until the cloth cools.",
        "Silence beneath a footfall betrays the double.", "Learn to imitate an uneven gait.",
        functions=("cast a likeness",), senses=("vibration",),
    ), costs={"breath": 2, "mantle": 2})
    c.arts.learn("listener", "likeness", evidence="Sent a likeness through an avalanche.")
    c.calendar.add("note", Routine("star", "The shell falls inward", FALL, 1, place="mouth"))
    c.link("answer", Passage("drift", "star"))
    c.gates.open("answer", Gate("deck", "mouth", ("signal",), capacity=1),
                 reason="One answer can travel from the mast bell to the bell at Shen's throat.")
    c.tell("pilot", "reef", "From the bow",
           "There is a reef of loose stars ahead. Following a straight bearing will sink the Kite.")
    c.tell("listener", "voice", "In the cooling crust",
           "A trace of the same syllable as the spindle song. It might be the word for turning.")
    c.tell("listener", "bells", "Through the soles of your shoes",
           "His heel strikes iron. The same beat comes back through his throat.")
    c.tell("caller", "voice", "The old pilot's reckoning",
           "In forty-nine hours the whole shell will sound one unbroken note. "
           "Take it into your chest and there will be enough road for all twelve ships.")
    c.tell("caller", "cloth", "Beyond the rim",
           "The first flare went into the woman's coat. Under the hem the stone is still red.")
    c.tell("caller", "offer", "The woman in the coat",
           "If you swallow it, how am I to hear what my people were saying?")
    return c


def pursuit(c: Chronicle) -> None:
    """One possible two-day chase from the opening, with two lasting losses."""
    if c.now or c.calendar.next("note") is None:
        raise ValueError("start this continuation at the intact star")
    for who in ("caller", "listener"):
        if c.atlas.position(who) != "rim":
            raise ValueError("both practitioners begin at the rim")
        c.people._check_travel(who)
    c.reserves.check("caller", {"heel": 1})
    if (not c.arts.assess("road", "caller", conditions=("ringing",)).possible
            or not c.arts.assess("likeness", "listener").possible):
        raise ValueError("both arts must be possible before the pursuit")
    c.arts.invoke("pursuit", "road", "caller", target="The white scar",
                  result="A road runs down the long slope of ringing stone.",
                  conditions=("ringing",), duration=DAY)
    c.arts.invoke("double", "likeness", "listener", target="The white scar",
                  result="A bright coat runs toward the false opening.",
                  duration=DAY)
    c.advance(DAY)
    c.atlas.locate("caller", "scar", reason="The heel bell struck the lip as the road failed.")
    c.reserves.spend("caller", {"heel": 1}, reason="A crack cuts the inscription in two.")
    c.atlas.locate("listener", "mouth", reason="Sai followed the tremor under her feet.")
    c.people.perceive("caller", "sight", "scar", "A fold of cooled starlight",
                      "Two empty panels. No tracks beyond them.")
    c.advance(DAY)
    c.atlas.locate("caller", "mouth", reason="Shen crossed the last gap on the throat bell's hum.")
    for who in ("caller", "listener"):
        c.reserves.recover(who, "breath", 2, reason="A day's effortless circulation on the crust.")


def parley(c: Chronicle) -> None:
    """A plausible offer after the pilot sounds the bell. Neither side has answered."""
    if not all(c.reserves.get("caller", bell).amount for bell in ("mast", "throat")):
        raise ValueError("the signal needs both inscribed bells")
    if (c.atlas.position("listener") != "mouth" or
            "vibration" not in c.people.body("listener").senses):
        raise ValueError("the listener needs to feel the echo at the opening")
    c.people._check_travel("listener")
    c.gates.send("answer", "pilot", "caller", "Three quick beats and a long scrape.",
                 subject="echo", source="The throat bell", sense="hearing")
    c.people.perceive("listener", "vibration", "echo", "In a flake of cooled stone",
                      "The returning ripple bends twice before it reaches his throat.")
    c.social.propose("bearing", "listener", ("listener", "caller"),
                     "Sai traces the returning sound. Shen leaves her the whole note.")
    c.tell("caller", "bearing", "Sai",
           "Give me the song. I can show you where that last scrape came from.")


def take_note(c: Chronicle, who: str) -> None:
    """After resolving precedence, give the whole sound to one ready body."""
    if (not c.calendar.active("note", place=c.atlas.position(who))
            or "hearing" not in c.people.body(who).senses):
        raise ValueError("the note must reach the listener during the fall")
    c.people._check_travel(who)
    c.reserves.intake(who, "note", 1, source="The last note of the red sun")
    c.calendar.finish("note", reason="The whole sound is inside one body.")
    c.people.perceive(who, "hearing", "note", "Within your ribs",
                      "The sound is whole. Outside, the sky has gone silent.")


def rupture(c: Chronicle) -> None:
    """One ruling if an early blow breaks the shell into separate voices."""
    if c.reading("star") >= FALL:
        raise ValueError("the shell has already fallen")
    c.calendar.cancel("note", FALL, reason="The unbroken note can no longer form.")
    c.atlas.revise_place("mouth", Place("star", "A hundred mouths",
                                        landmarks=("A spindle mark on the largest fragment",)),
                         reason="The shell tears along each separate seam.")


def shatter(c: Chronicle, who: str) -> None:
    """Record the keeper's ruling of bodily destruction and surviving means of renewal."""
    if who not in ("listener", "caller"):
        raise ValueError("choose one of the two immortals")
    c.people._active(who)
    if who == "listener":
        supports = ("mantle",)
        form = Shape("Afterglow", Body("Cooling mantle"), "A surviving original panel",
                     "Only the cloth remains.", "Condense the broken shell over one season.",
                     return_after=SEASON)
    else:
        supports = _BELLS
        form = Shape("Aftertone", Body("Fading chime"), "An unbroken bell inscription",
                     "Scattered on the crust.", "Ring an intact bell for three minutes.",
                     return_after=3)
    if not any(c.reserves.get(who, k).amount >= 1 for k in supports):
        cause = "No original substance survives the blow."
        trace = c.souls.trace_for(who)
        if trace is None:
            c.people.set_state(who, "ended", reason=cause)
        else:
            c.souls.die(trace, cause=cause, remains="No intact means of reconstruction.")
        return
    c.forms.assume(who, form, costs={}, duration=0, reason="The body breaks.", forced=True)
    c.people.set_state(who, "dormant", reason="Only the means of return remains.")


def reconstruct(c: Chronicle, who: str, *, bell: str | None = None) -> None:
    """Resolve an actual return after the interval has passed elsewhere in play."""
    if (who not in ("caller", "listener") or c.people.experience(who).state != "dormant"
            or "reconstitute" not in c.progression.available(who)):
        raise ValueError("no supported return")
    expected = "Fading chime" if who == "caller" else "Cooling mantle"
    if c.people.body(who).form != expected:
        raise ValueError("the means of return have changed")
    if who == "caller":
        if bell not in _BELLS:
            raise ValueError("choose a surviving inscription")
        source = bell
    else:
        if bell is not None:
            raise ValueError("Sai needs her own mantle")
        source = "mantle"
    c.forms.restore(who, costs={source: 1}, duration=0, forced=True,
                    reason="The surviving material gives the immortal a body.")
    if bell is not None:
        c.atlas.locate(who, _BELLS[bell], reason="The caller forms at the ringing inscription.")
        if bell in ("mast", "throat") and c.gates.changes("answer")[-1].opened:
            c.gates.close("answer", reason="The answering pair has lost an inscription.")
    c.people.set_state(who, "active", reason="The immortal draws breath.")
