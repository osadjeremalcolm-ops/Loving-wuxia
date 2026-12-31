"""X.4–5. An image seen twice and a protection whose wording still matters."""

from dataclasses import replace

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .karma import Binding
from .readings import Reading
from .reserves import Reserve
from .routines import Routine


def red_ferry(*, fixed=False) -> Chronicle:
    c = Chronicle()
    c.add_world("river", reading=6 * 60)
    c.atlas.add_place("quay", Place("river", "Willowwake", landmarks=("The red ferry",)))
    for key, name, work in (("guide", "Xin Du", "Boat guide"),
                            ("parent", "Fan Lou", "Drum maker"),
                            ("child", "Fan Ai", "Drum apprentice"),
                            ("reed", "Shan Wu", "Reader of reed slips"),
                            ("shell", "Zhen", "Listener at the shell"),
                            ("pilot", "Aunt Ping", "Pilot of the red ferry")):
        c.people.add_person(key, Person(name, occupations=(work,)),
                            Body("Human", senses=("sight", "hearing")), place="quay")
    c.calendar.add("sailing", Routine("river", "Cross before first snow", 8 * 60, 30,
                                      place="quay", participants=("pilot", "guide")))
    c.establish("rudder", "Ping ordered a replacement rudder. She may lend her second boat.")
    for body in ("reed", "shell"):
        c.reserves.set(body, "breath", Reserve(2, 2, 1), reason="Dawn practice")
    slip = Reading(
        "Where is the red ferry at first snow?", "Read a reed slip.",
        "The red ferry is empty under the first snow.", "Everyone has been lost.",
        ("winter roll",), ("morning sailing",), "Nothing before or beyond the image.",
        "The keeper of the roll", "One breath through a frozen reed", fixed=fixed,
    )
    shell = replace(slip, method="Hold an old shell to the ear.",
                    interpretation="Everyone disembarked before the snow.",
                    price="One breath against the spiral")
    for body, reading in (("reed", slip), ("shell", shell)):
        c.readings.cast(body, body, reading, horizon=240, costs={"breath": 1})
        c.tell("guide", "ferry", c.people.person(body).name,
               reading.observation + " " + reading.interpretation)
    c.social.propose("passage", "guide", ("guide", "parent"),
                     "Until we reach the far landing, your child shall travel under my protection.")
    c.martial.obligation("passage", cause="The drummer needs both hands on the cargo.",
                         witnesses=("pilot",), limits="Until the far landing.",
                         fulfilment="The witness will judge whether the guide protected Ai.")
    c.martial.interpret("passage", "guide", "Use every reasonable means.",
                        reason="I can promise my effort.")
    c.martial.interpret("passage", "parent", "Guarantee Ai arrives safely.",
                        reason="My brother once heard the same promise.")
    c.tell("guide", "oath", "Fan Lou",
           "Will you swear to that even if Ping takes us to another landing?")
    return c


def _at_quay(c, key, *, hear=False, act=False):
    """Check the particular body involved before changing any part of the scene."""
    mind = c.people._active(key).mind
    if c.atlas.position(key) != "quay" or (act and not mind.can_direct(key)):
        raise ValueError("the participant must be available on the quay")
    if hear and ("hearing" not in c.people.body(key).senses or not mind.can_sense(key)):
        raise ValueError("the listener must be able to hear the words")


def swear(c: Chronicle):
    """If both parties assent, the pilot becomes a living witness to these terms."""
    _at_quay(c, "guide", act=True)
    _at_quay(c, "parent", act=True, hear=True)
    _at_quay(c, "pilot", act=True, hear=True)
    return c.karma.bind("protection", Binding(
        "oath", "Aunt Ping hears the undertaking", "the pilot's knot", "failure to protect",
        "The pilot names the broken promise before the ferrymen.",
        "Ping's testimony", "Ping unties the knot on release by the parent or at fulfilment.",
        "Until the far landing", "The child's passage", exceptions="Ping judges unavoidable peril.",
    ), proposal="passage")


def cancel_sailing(c: Chronicle):
    """Play out Ping calling off this crossing within the guide's hearing."""
    _at_quay(c, "pilot", act=True)
    _at_quay(c, "guide", hear=True)
    for key in ("reed", "shell"):
        cast = c.readings.get(key)
        if (c.reading("river") >= cast.until or "morning sailing" not in cast.reading.conditions
                or cast.interventions):
            raise ValueError("begin with both readings intact")
    c.calendar.cancel("sailing", 8 * 60, reason="Ping decides to inspect her steering gear.")
    for key in ("reed", "shell"):
        c.readings.intervene(key, "morning sailing", change="Ping moors the red ferry.")
    c.people.perceive("guide", "hearing", "sailing", "Ping",
                      "No first crossing. Somebody fetch my spare oar.")
