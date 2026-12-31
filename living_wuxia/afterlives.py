"""X.9–11. A lantern at the wrong house and a guest who has come to collect."""

from .chronicle import Chronicle
from .geography import Place, Route
from .identity import Body, Person
from .seasons import YEAR
from .souls import Safeguard, Support

_LAMPS = {
    "wood": ("The lamp follows the vow cut into a sliver of their door.",
             "A carpenter let a strip of old wood into the shutter. Half a vow survives."),
    "hearth": ("The lamp follows a memory caught in the chestnut brazier.",
               "The iron pan is cold. The lamp turns as Grandmother carries it away."),
    "rebirth": ("The lamp follows the single breath that returned through the chestnut tree.",
                "With both shutters and pan in the yard, the flame bows towards the loft."),
}


def wrong_house(*, cause="wood") -> Chronicle:
    """Select the cause as keeper before opening the scene to the widow."""
    explanation, _ = _LAMPS[cause]
    c = Chronicle()
    c.add_world("ward")
    a = c.atlas
    a.add_place("house", Place("ward", "House with a pomegranate gate"))
    a.add_place("shop", Place("ward", "Chestnut yard"))
    a.add_route("lane", Route("house", "shop", duration=4))
    a.add_route("back", Route("shop", "house", duration=4))
    human = Body("Human", senses=("sight", "scent", "hearing", "touch"))
    p, s = c.people, c.souls
    p.add_person("widow", Person("Yan Su", homes=("house",), occupations=("Kite maker",),
                                 development="She would like to have an answer in private."),
                 human, place="shop")
    p.add_person("husband", Person("Wu Ting", homes=("house",), occupations=("Door carver",)),
                 human, place="shop")
    p.add_person("grandmother", Person("Mistress Tu", homes=("shop",),
                                       occupations=("Noodle seller",)), human, place="shop")
    c.tell("husband", "chestnuts", "An autumn evening",
           "A chestnut hisses before it cracks. I can smell it from my bed.")
    c.tell("husband", "carving", "His father", "The gate shuts true with one hinge reversed.")
    s.trace("ting", "husband", basis="A physician can see his last breath in a chestnut burr.")
    child = Person("Tu An", homes=("shop",), households=("The Tu family",),
                   development="He is saving the best paper for a cricket kite of his own.")
    if cause == "rebirth":
        s.provide("burr", Support("Last fruit", "One breath waits through winter.", place="shop"))
        s.prepare("autumn", "ting", Safeguard("rebirth", "burr", "first ripe nut",
                                              "A single impression crosses with the breath.",
                                              memories=(0,), delay=YEAR))
    s.die("ting", cause="A long fever at the chestnut yard.", remains="Buried on the ridge.",
          continuation="His breath waits inside the burr." if cause == "rebirth" else None)
    c.advance(YEAR)
    if cause == "rebirth":
        s.intervene("autumn", trigger="first ripe nut", result="An opens his eyes.",
                    successor="boy", person=child, body=human)
    else:
        p.add_person("boy", child, human, place="shop")
    c.advance(8 * YEAR)
    a.revise_place("shop", Place("ward", "Tu's shuttered noodle shop", aliases=("Chestnut yard",)),
                   reason="The Tu family built a shop around the tree.")
    c.establish("lamp", explanation)
    c.tell("boy", "kite", "Grandmother", "Pick a cricket with long legs. It will fly better.")
    c.social.propose("supper", "grandmother", ("grandmother", "widow"),
                     "One bowl together. Please leave the boy out of any tests.")
    c.social.answer("supper", "grandmother", "accept")
    c.tell("widow", "lantern", "At the shutters",
           "For the eighth year your paper lantern drifts against the wind to this door.")
    c.tell("widow", "boy", "A boy inside", "Grandma, why does the paper smell of roasted chestnuts?")
    c.tell("widow", "supper", "The noodle seller",
           "You can come in and eat with us. But nobody is testing my grandson.")
    return c


def examine_lamp(c: Chronicle):
    """One test after supper, with permission to move the shutter and pan."""
    if not c.social.agreed("supper") or any(c.atlas.position(who) != "shop"
                                            for who in ("widow", "grandmother")):
        raise ValueError("arrange the visit first")
    clue = next(clue for truth, clue in _LAMPS.values() if truth == c.fact("lamp"))
    c.people.perceive("widow", "sight", "test", "By the light of the lantern", clue)


def song_guest() -> Chronicle:
    c = Chronicle()
    c.add_world("delta")
    c.atlas.add_place("raft", Place("delta", "The wedding raft"))
    human = Body("Human", senses=("sight", "touch", "hearing"))
    c.people.add_person("host", Person("Sun Qiao", occupations=("Ferry captain",)),
                        human, place="raft")
    c.people.add_person("singer", Person("Jin Cai", occupations=("Bow singer",)),
                        human, place="raft")
    c.tell("singer", "call", "A crossing chant", "Two short knocks mean take in the rope.")
    c.tell("singer", "kin", "The bride", "My mother is in the stern. Do sing her favourite.")
    s = c.souls
    s.trace("voice", "singer", basis="The sounding board holds a singer's final note.")
    s.provide("board", Support("Pearwood board", "The living river bears one last note.",
                               place="raft"))
    s.prepare("guest", "voice", Safeguard("ghost", "board", "the raft floats",
                                           "Let the note gather a voice from the wet timber.",
                                           memories=(0,)))
    s.die("voice", cause="The ice broke under Jin last winter.", remains="Buried upriver.",
          continuation="The last note stays in the board.")
    c.advance(YEAR // 2)
    s.intervene("guest", trigger="the raft floats", result="A second voice joins the chorus.",
                successor="guest", person=Person(
                    "Low Note", spiritual_source="Wet pearwood under the wedding raft.",
                    development="Wants a singer's wage and an ordinary seat at the feast."),
                body=Body("River ghost", senses=("vibration",), needs=("Wet timber",),
                          traits=("Speaks through boards touching the river",)))
    c.establish("quiet", "A waxed seam cuts the guest off from the stern.")
    c.social.propose("hire", "guest", ("guest", "host"),
                     "A seat by the bow and a singer's wage for leading the bridal crossing.")
    c.social.answer("hire", "guest", "accept")
    c.tell("host", "chair", "A voice under the bow",
           "You set a cup out for me. How am I to sit in a cup? Fetch a proper stool.")
    c.tell("host", "fee", "The raft answers your heel",
           "Pay me what you pay the other singers and I'll take the lead.")
    return c


def tap(c: Chronicle, *, stern=False):
    """A quiet physical test with no automatic answer from the singer."""
    mind = c.people._active("host").mind
    if (c.atlas.position("host") != "raft" or not mind.can_direct("host")
            or not mind.can_sense("host") or "touch" not in c.people.body("host").senses):
        raise ValueError("the captain must be able to reach the board")
    if (not stern and c.atlas.position("guest") == "raft"
            and c.people.experience("guest").state == "active"
            and c.people.mind("guest").can_sense("guest")
            and "vibration" in c.people.body("guest").senses):
        c.people.perceive("guest", "vibration", "tap", "Along the grain",
                          "Two quick knocks just beside the bow seat.")
    c.people.perceive("host", "touch", "tap", "Under your heel",
                      "A dull thud." if stern else "A long tremor through the wood.")
