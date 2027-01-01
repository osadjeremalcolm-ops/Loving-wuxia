"""One possible road of return, for an opening chosen before the campaign begins."""

from .gates import Gate
from .geography import Place, label
from .identity import Body, Person
from .routes import Passage
from .souls import Safeguard, Support


_MEMORY = ("Rain ticking on the glass roof of a railway platform. "
           "I was waiting for the last train.")


def establish(c, p):
    """Give the new resident one personal memory. Keep the cause in the keeper's history."""
    memory = label(p.get("memory", _MEMORY))
    previous, destination = "before/player", c.atlas.position("player")
    if (p.get("arrival") != "transmigrated"
            or c.lives.current("player").get("arrival") != "transmigrated"):
        raise ValueError("choose transmigration before entering the world")
    c.add_world("before")
    c.atlas.add_place("before/shore", Place("before", "The traveller's last waking place"))
    c.people.add_person(previous, Person("The traveller", origin="Another world"),
                        Body("Human"), place="before/shore", reason="The life before crossing.")
    c.tell(previous, "before", "My own memory", memory)
    c.souls.trace("player", previous, basis="One awareness caught in a dream mirror.")
    c.link("dream-crossing", Passage("before", c.atlas.place(destination).world,
                                    first_opening=c.now, opening_duration=1,
                                    payload_limit="A single awareness travelling in a dream."))
    c.gates.open("dream-crossing", Gate("before/shore", destination, ("dream",), capacity=1),
                 reason="For one breath the two halves of the broken mirror reflect each other.")
    c.souls.provide("mirror", Support("The last sliver of a dream mirror",
                                      "It can receive one traveller.", place=destination))
    c.souls.prepare("last-reflection", "player", Safeguard(
        "rebirth", "mirror", "The reflections overlap.",
        "The mirror carries one impression with the traveller.", memories=(0,)))
    c.souls.die("player", cause="The traveller's last breath in the other world.",
                remains="The original body remains there.",
                continuation="The mirror holds the departing awareness.", window=1)
    c.souls.arrive("last-reflection", "player", passage="dream-crossing",
                   trigger="The reflections overlap.",
                   vacancy="The resident's own soul had already departed before the crossing.",
                   result="The traveller wakes in the resident's body as the sliver goes dark.")
    c.gates.close("dream-crossing", reason="The sliver has lost its reflection.")
    return {"Arrival": "You woke in another person's body. Your last memory is from another world.",
            "Carried memory": memory}
