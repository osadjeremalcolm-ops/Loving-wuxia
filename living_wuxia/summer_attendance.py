"""XIII.11. Who gets shelter when the steward takes a shortcut?"""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .karma import Binding


def summer_attendance() -> Chronicle:
    c = Chronicle()
    c.add_world("slope")
    c.atlas.add_place("hall", Place("slope", "The Hall of Summer Attendance"))
    c.atlas.add_place("field", Place("slope", "The plum field"))
    for key, name in (("reader", "Feng"), ("aunt", "Jia"), ("child", "Pea")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight",)), place="hall")
    c.people.add_person("guardian", Person("Water Table"),
                        Body("Hill tortoise", senses=("vibration",)), place="hall")
    c.social.propose("summer", "guardian", ("reader", "guardian"),
                     "I will shelter each person named in this hall at the spring reading.")
    for who in ("reader", "guardian"):
        c.social.answer("summer", who, "accept")
    c.martial.obligation("summer", cause="Fire on the slope", limits="On my shell",
                         fulfilment="Keep the pool clear and read a comic travelogue nightly.")
    c.karma.bind("dome", Binding(
        "oath", "Water Table", "The shell", "Fire", "An air dome below the pool",
        "A clear pool and an evening chapter", "Retire by agreement", "Every spring",
        "The courtyard"), proposal="summer")
    c.companions.read_roll("dome", "guardian", "reader", ("reader", "aunt"),
                           duty="Pool cleared. Feng reads at dusk.", delay=3, sense="vibration")
    c.establish("voice", "Water Table loves the donkey's voice in the magistrate chapter.")
    c.tell("reader", "roll", "The steward", "I shortened the reading. One name per house.")
    c.tell("reader", "pool", "Under the tiles",
           "Where have the children gone? I could feel Pea's feet all through the reading.")
    return c


def read_again(c):
    return c.companions.read_roll("dome", "guardian", "reader", ("reader", "aunt", "child"),
                                  duty="Pea volunteers to read the donkey tonight.",
                                  delay=3, sense="vibration")
