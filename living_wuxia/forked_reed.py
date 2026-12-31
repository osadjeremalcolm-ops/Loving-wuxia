"""XVII.20. The new reed measures two very different things."""

from .channels import Channel
from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person


CIRCUITS = ("Tern", "Plover", "Reed", "Teal", "Oar", "Mist", "Kite", "Clam",
            "White Wake", "Deep Bend", "Moon Pool", "Winter Light")


def forked_reed():
    c = Chronicle()
    c.add_world("marsh", reading=420)
    c.atlas.add_place("raft", Place("marsh", "Reed-cutters' raft"))
    for key, name in (("apprentice", "Tang Bi"), ("aunt", "Aunt Yan")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="raft")
    c.progression.establish("apprentice", 2, basis="Can guide a return through either wrist.",
                            functions=("Turn the reed knife safely in thick mist.",))
    c.training.begin("tide", "apprentice", "Lead the harvest song while cutting.",
                     steps=CIRCUITS[:8], measure="Returns through the wrists")
    s = c.standards
    s.named("boats", "tide", source="The eight solo returns in the old boat song.")
    c.advance(48)
    for name in CIRCUITS[:6]:
        c.channels.set("apprentice", name,
                       Channel(name + " knot", "elbow", 1, "Guide a return from the wrist.",
                               opening="independent"), reason="The reeds turn without Yan's hand.")
    c.training.record("tide", "Six verses with no guide", spent=48,
                      conditions="Hands wet. A light boat.", completed=CIRCUITS[:6],
                      retained=("Match the lead stroke while turning back.",))
    s.scale("steadiness", "tide", "Steadiness of the wake", value=6, target=8,
            source="Aunt Yan marks the waterline on a reed divided into eighths.")
    c.advance(12)
    s.revise("boats", CIRCUITS, reason="The new skiffs also need the four deep returns.")
    s.revise("steadiness", 12, reason="Same waterline. The replacement reed has twelve marks.")
    c.tell("apprentice", "verses", "The deep skiff's bow",
           "Four unfamiliar birds are painted below the eight old figures.")
    c.scenes.say("count", "aunt", "reed",
                 "Nine marks on this reed. Six turns you can sing. Which one do you want to try?",
                 source="Aunt Yan", to=("apprentice",), about=("verses",))
    c.scenes.pause("apprentice", "The two reeds float side by side. The same ripple wets both.",
                   location="Reed-cutters' raft", company=(("aunt", "Aunt Yan"),), last="reed")
    return c
