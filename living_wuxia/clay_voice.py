"""IX.6. A cut link, an order and a courier who might have a question of her own."""

from .chronicle import Chronicle
from .forms import Vessel
from .geography import Place, Route
from .identity import Body, Person
from .reserves import Reserve


def clay_voice() -> Chronicle:
    """At the quay after the clay envoy's crossing. She has one utterance left."""
    c = Chronicle()
    c.add_world("shore", reading=5 * 60 + 40)
    c.atlas.add_place("kiln", Place("shore", "Kiln above the ford"))
    c.atlas.add_place("quay", Place("shore", "The two ferries"))
    c.atlas.add_route("down", Route("kiln", "quay", duration=8))
    p = c.people
    p.add_person("potter", Person("Feng Wan", occupations=("Keeper of the public kiln",)),
                 Body("Human", senses=("sight", "hearing")), place="kiln")
    p.add_person("captain", Person(
        "Cao Shen", occupations=("Ferry captain",),
        development="Shen has just bought a second boat from his wife's brothers.",
    ), Body("Human", senses=("sight", "hearing")), place="quay")
    c.reserves.set("potter", "breath", Reserve(5, 5, 3), reason="The kiln's first firing")
    c.tell("potter", "warning", "The kiln tender",
           "I saw a white seam open across the western pier.")
    c.forms.embody("potter", "clay", Vessel(
        Body("Clay ferrygirl", senses=("hearing", "touch"), traits=("hollow throat",)),
        material="One empty rice bowl and the clay from its missing handle.",
        link="The potter hears through a length of red thread while attending.",
        authority="A falling bead can sound one message even after the thread breaks.",
        memory="The instruction is cut inside the bowl. No reply returns through the clay.",
        message="Keep the ferry tied up until I come down.",
    ), duration=10, costs={"breath": 3}, reason="The public kiln must stay hot.")
    p.attend("potter", ("clay",))
    c.atlas.travel("clay", c.atlas.plan("kiln", "quay", actor="clay").legs[0])
    p.link("clay", False, reason="A crab snips the thread beneath a mooring post.")
    p.attend("potter", ("potter",))
    c.tell("captain", "post", "Beneath the mooring post",
           "The red thread hangs loose. A bead ticks in the little courier's throat.")
    c.tell("captain", "boats", "The deckhand",
           "The western ferry is loaded. Shall I start on the new one?")
    return c


def awaken(c: Chronicle):
    """Only if the keeper establishes that a separate person has emerged."""
    c.people.separate("clay", Person(
        "Rice Grain", origin="The potter's bowl",
        development="She wants to know who left a thumbprint under her chin.",
    ), share_memories=False, reason="The ferrygirl chooses a name of her own.")
    c.people.perceive("clay", "touch", "instruction", "Inside the bowl",
                      "A line of raised letters begins just below my chin.")
