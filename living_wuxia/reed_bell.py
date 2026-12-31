"""XIII.9. A single note cannot say which bank the boat reached."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .karma import Binding


def reed_bell() -> Chronicle:
    c = Chronicle()
    c.add_world("river")
    for site in ("west", "east"):
        c.atlas.add_place(site, Place("river", site + " bank"))
    c.people.add_person("courier", Person("Yun"), Body("Human", senses=("pulse",)), place="west")
    c.people.add_person("otter", Person("Shell"), Body("Reed otter", senses=("pulse",)),
                        place="west")
    c.social.propose("note", "otter", ("otter", "courier"),
                     "Either of us can send one note while we both wake beneath the same sky.")
    for who in ("otter", "courier"):
        c.social.answer("note", who, "accept")
    c.martial.obligation("note", cause="Rescue work", limits="One note",
                         fulfilment="We can each silence the reed.")
    c.karma.bind("reed", Binding(
        "oath", "Two rescuers", "Matched reeds", "Tap the stem", "One familiar note",
        "Both awake", "Break either reed", "While both listen", "One river world"),
        proposal="note")
    c.companions.attune("reed", "otter", "courier", sense="pulse",
                        sensation="A low note thrums in your teeth.")
    c.atlas.locate("otter", "east", reason="Shell dives among the barges.")
    c.establish("boat", "Shell has found a broken rudder lodged under a chain.")
    c.tell("courier", "promise", "Yun’s memory of the bargain",
           "We agreed on one note for trouble. Nothing tells me which boat.")
    c.tell("courier", "river", "A barge hand", "Three boats are turning. One's turning twice.")
    return c
