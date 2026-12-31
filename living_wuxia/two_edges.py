"""XVI.17. A familiar speaker can be wrong about the right blade."""

from .chronicle import Chronicle
from .geography import Place, Route
from .identity import Body, Person
from .intervals import Turning
from .markets import Ware
from .routines import Routine


def two_edges():
    c = Chronicle()
    c.add_world("ford", reading=845)
    c.atlas.add_place("forge", Place("ford", "The earthen furnace"))
    c.atlas.add_place("school", Place("ford", "Sparrow school"))
    c.atlas.add_route("path", Route("forge", "school", duration=16))
    for who, name, where in (("guest", "Little West", "forge"), ("smith", "Aunt Long", "forge"),
                             ("old", "Old He", "forge"), ("son", "Young He", "forge"),
                             ("child", "Leaf", "school")):
        c.people.add_person(who, Person(name), Body("Human", senses=("hearing", "sight")),
                            place=where)
    c.markets.register("reed", Ware("Reed Cutter", "Hairline gap at the heel", "forge",
                                    "guest", "guest"), "Little West unwraps the blade.")
    c.markets.register("pond", Ware("Pond Light", "Dull tip", "forge", "son", "son"),
                       "Young He has brought a hunting knife too.")
    s = c.scenes
    s.say("wheel", "old", "reed", "The wheel ran hot. See the grey by the heel?",
          source="Old He", to=("guest",), witnesses=("smith", "son"), about=("edge",))
    s.say("pond", "son", "pond", "Mine needs the point back. That's all.",
          source="Young He", to=("smith",), witnesses=("guest",), about=("edge",))
    s.say("price", "smith", "reed", "Two to sharpen it. Four if I have to take the heel down.",
          source="Aunt Long", to=("guest",), about=("fee",))
    s.say("collect", "guest", "school", "I'll fetch Leaf at the third bell.",
          source="Little West", to=("smith",), about=("leaf", "promise"))
    c.calendar.add("collect", Routine("ford", "Third bell", 900, 5, place="school",
                                      participants=("guest", "child")))
    c.intervals.schedule("leaf", Turning("ford", 884, "Sixteen minutes to school",
                                        "Leave now to keep the promise?"))
    s.say("lesson", "son", "lesson", "Want to try my roof drill sometime?",
          source="Young He", to=("guest",))
    c.social.propose("roof", "son", ("guest", "son"), "Try a roof drill together.")
    c.social.answer("roof", "son", "accept")
    s.say("file", "son", "reed", "It's old silver in the light. Father blames every wheel.",
          source="Young He", to=("guest",), witnesses=("smith",), about=("edge",))
    c.establish("silver", "A repair plug from a broken bell shows through at the heel.")
    c.advance(12)
    c.atlas.travel("old", c.atlas.plan("forge", "school", actor="old").legs[0])
    s.say("right", "guest", "question", "Was he right about that edge?",
          source="Little West", to=("smith",), about=("edge",))
    s.say("which", "smith", "question", "Wait a moment, which He do you mean?",
          source="Aunt Long", to=("guest",), about=("edge",))
    return c


def examine(c):
    """The keeper settles a fresh inspection of the customer's own blade."""
    c.markets._held("reed", "guest")
    c.harvest._present("smith", "forge")
    c.harvest._present("guest", "forge")
    c.people.perceive("guest", "sight", "reed", "Oil under the lamp",
                      "The grey has a straight seam around it. A gap catches the oil at the heel.")
    return c.scenes.ground("guest", "reed", listener="smith")
