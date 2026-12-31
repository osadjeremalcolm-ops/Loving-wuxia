"""XIII.8–9. Breaking an old seal leaves a new bargain to decide."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .karma import Binding


def winter_hound() -> Chronicle:
    c = Chronicle()
    c.add_world("ridge")
    c.atlas.add_place("gate", Place("ridge", "The low arch"))
    c.people.add_person("guide", Person("Spring"), Body("Human", senses=("hearing",)),
                        place="gate")
    c.people.add_person("hound", Person("Six Tracks"), Body("Snow hound", senses=("hearing",)),
                        place="gate")
    c.karma.bind("boundary", Binding(
        "curse", "A former toll keeper", "Iron under the arch", "Cross the arch",
        "Holds the hindmost paws", "A tax on each sledge", "Lift the keeper's nail",
        "While iron touches stone", "This arch alone", "Voice and thought remain free."))
    c.karma.invoke("boundary", "hound", anchor="Iron under the arch", trigger="Cross the arch",
                   result="The hind pair stop dead. The middle pair scrabble in the snow.")
    c.companions.contact("load", "hound", "guide", "carry the packs", allows=False,
                         signal="I can carry Mother or your packs. Choose, if you think I haven't.",
                         motive="His dam needs her blankets.", way_out="Turn back uphill",
                         sense="hearing")
    c.social.propose("ridge", "hound", ("hound", "guide"),
                     "One crossing together. You carry the blankets and we stop when Mother rests.")
    c.social.answer("ridge", "hound", "accept")
    c.establish("shortcut", "A narrower gate uphill stands on unmarked stone.")
    c.tell("guide", "ridge", "Six Tracks",
           "You take the blankets. We rest when she rests. One crossing, if I can get through.")
    return c
