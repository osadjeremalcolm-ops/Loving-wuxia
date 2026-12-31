"""XVI.4, 7 and 17. What a teacher can see at the end of a paper spear."""

from .chronicle import Chronicle
from .directions import Clause
from .geography import Place, Route
from .identity import Body, Community, Person
from .martial import Art


def paper_wake():
    c = Chronicle()
    c.add_world("lake", reading=412)
    c.atlas.add_place("jetty", Place("lake", "The Swaying Jetty"))
    c.atlas.add_place("kitchen", Place("lake", "The breakfast boat"))
    c.atlas.add_route("plank", Route("kitchen", "jetty", duration=2))
    c.people.add_community("boat", Community("Paper oar school", places=("jetty",)),
                           reason="The practice fleet.")
    for who, name, place in (("pupil", "Ping", "jetty"), ("master", "Third Uncle", "jetty"),
                             ("sister", "Ten Breaths", "kitchen")):
        c.people.add_person(who, Person(name), Body("Human", senses=("sight", "hearing")),
                            place=place)
    c.martial.teach("wake", Art(
        "A Lake Beneath the Tongue", "Separate inner pulses from the rocking of a boat.",
        "Small changes of pressure.", "Lead with a relaxed jaw.", "Turn against a wave.",
        "Balance as the footing moves.", "A blow to the ear breaks the count.",
        requires=("moving deck",)), origin="Ping's silent experiment")
    c.directions.plan("attempt", "pupil", (Clause("act", "Let the spear pass my cheek."),),
                      limits="One exchange with a rolled paper spear.",
                      intention="Keep a second pulse under the tongue. Let him think I guessed.")
    c.people.direct("pupil", "Front foot on the wet plank.")
    c.advance(1)
    c.martial.demonstrate("pupil", "wake", "The paper tip missed by a thumb.",
                          witnesses=("master",))
    c.directions.settle("attempt", outcome="One clean evasion. Untried in deep water.")
    c.people.perceive("pupil", "sight", "spear", "The roll", "The ink runs past your cheek.")
    c.people.perceive("master", "sight", "spear", "The wet plank",
                      "Ping moved a heel before the paper tip turned.")
    c.scenes.infer("master", "spear", "Perhaps Ping is reading the pole through the boards.",
                   evidence=(("spear", 0),))
    c.scenes.say("question", "master", "spear",
                 "Try that again with your eyes shut. Unless you're taking orders from your heel?",
                 source="Third Uncle", to=("pupil",))
    c.scenes.pause("pupil", "Wet ink hangs from the rolled paper. The jetty tips once.",
                   location="The Swaying Jetty", company=(("master", "Third Uncle"),),
                   last=("spear", 1))
    return c


def name_it(c, name):
    """The pupil decides which name to give, if any. A name can be a joke."""
    c.scenes.say("name", "pupil", "spear", name, source="Ping", to=("master",),
                 about=("name",))


def ask_again(c):
    """A classmate can arrive late and ask without knowing anything said earlier."""
    trip = c.atlas.plan("kitchen", "jetty", actor="sister")
    if not trip or c.atlas.position("sister") != "kitchen":
        raise ValueError("the breakfast boat has moved")
    c.harvest._present("pupil", "jetty")
    c.scenes._listener("pupil", "hearing")
    c.atlas.travel("sister", trip.legs[0])
    c.scenes.say("arrival", "sister", "breakfast",
                 "You two still at it? My porridge has grown a skin.", source="Ten Breaths",
                 to=("pupil",))
