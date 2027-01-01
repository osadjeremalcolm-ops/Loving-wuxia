"""The Split Oar. A quiet agreement upstream can change a race downstream."""

from .background import Ambition, Invite
from .background_social import Overture, Respond, Support
from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Community, Person
from .motives import Heard, View
from .personality import Goal, Reaction, Temperament
from .relationships import Response


def before_race(*, helped=True) -> Chronicle:
    """Open the clerk's watch at dawn. Only Xiu's opening purse differs."""
    if type(helped) is not bool:
        raise TypeError("choose whether Xiu can afford both gifts")
    c = Chronicle()
    dawn = 5 * 60
    c.add_world("river", reading=dawn)
    c.atlas.add_place("shed", Place("river", "Nine Bends · Upper boat shed"))
    c.atlas.add_place("lock", Place("river", "Nine Bends · Lower lock"))
    c.atlas.add_place("stall", Place("river", "Nine Bends · Willow Tea Stall"))
    c.people.add_community("willow", Community("Willow household", places=("stall",)),
                           reason="A river family keeps the tea stall beside the towpath.")
    human = Body("Human", senses=("sight", "hearing"))
    c.people.add_person("clerk", Person("Race clerk"), human, place="lock")
    c.people.add_person("mother", Person("Auntie Qing", communities=("willow",)), human,
                        place="stall")
    c.people.add_person("tan", Person("Tan", communities=("willow",)), human, place="shed")
    c.households.recognise("willow", "tan", "mother", "daughter",
                           evidence="Qing's entry in the family book.")
    c.social.record("tan", "mother", "rivercraft", "trusts her eye",
                    reason="Qing steered the salt barges through nine years of floods.")
    c.tell("tan", "winter-advice", "Mother",
           "Choose a crewmate by what they do on dry land.")
    c.people.add_person("xiu", Person("Xiu"), human, place="shed", capacity=2)
    # Xiu can attend to a carved body and her own. Only the carving is downstream.
    c.people.attach("xiu", "fisher", Body("Kingfisher of blue cedar", senses=("sight", "hearing")),
                    place="lock", reason="Xiu carved a second throat for the long river.")
    c.people.attend("xiu", ("xiu", "fisher"))

    c.social.record("tan", "xiu", "racing", "rival",
                    reason="Xiu took the spring pennant by a fingernail.")
    c.social.record("tan", "xiu", "steering", "sure hands",
                    reason="Xiu threaded the flood arch with a cracked rudder.")
    c.relationships.watch("tan", Response(
        "aid", "neighbours", "stands by the family",
        "Xiu remembered both of Mother's requests before asking anything of us.",
        toward="xiu", after=2))
    c.relationships.watch("tan", Response(
        "joined", "crew", "partner", "Tan chose to put her rival in the bow for one race.",
        toward="xiu", subject="pair"))
    c.relationships.watch("xiu", Response(
        "accepted", "crew", "partner", "Tan agreed to take the stern for one race.",
        toward="tan", subject="pair"))
    c.relationships.watch("xiu", Response(
        "declined", "crew", "racing separately", "Tan wants her own wake today.",
        toward="tan", subject="pair"))

    c.markets.fund("xiu", 7 if helped else 6, "Dawn fish money")
    for item, at, purpose in (
        ("splints", 5, "Willow splints for the roof of Mother's flooded tea stall"),
        ("cloth", 10, "Oilcloth for the same roof before the rain returns"),
    ):
        c.background.plan(item, Ambition("xiu", "shed", purpose, (
            Support("tan", 2, purpose, keep=3),
        )), first=dawn + at, reason="Xiu must keep three coppers for her passage home.")

    c.background.plan("pair", Ambition("xiu", "shed", "Race the Split Oar together.", (
        Overture("tan", "pair", "The Split Oar still has two seats. Take the stern? "
                 "One race, half the purse each, and tomorrow we go back to being enemies.", "Xiu"),
    )), first=dawn + 13, reason="Xiu needs a stern hand who can read the ninth bend.")
    c.personality.set("tan", Temperament(("independence", "partnership"), reactions=(
        Reaction("Tan will risk the family boat with someone both skilled and dependable.",
                 when=(View("mother", "rivercraft", "trusts her eye"),
                       Heard("winter-advice", source="Mother"),
                       View("xiu", "steering", "sure hands"),
                       View("xiu", "neighbours", "stands by the family")),
                 prefer=("partnership",)),)),
        reason="Tan has spent all winter training for a rematch.")
    c.personality.pursue("reply", "tan", "shed", (
        Goal("Keep the rematch.", "independence", (
            Respond("xiu", "pair", "decline", "Thank you for the splints. "
                    "I'm keeping my own wake today. Try to keep up.", "Tan"),)),
        Goal("Race together today.", "partnership", (
            Respond("xiu", "pair", "accept", "I'll take the stern. Half the purse, "
                    "and tomorrow I beat you by a whole boat length.", "Tan"),)),
    ), first=dawn + 16, reason="The tags go up soon.")

    c.personality.set("xiu", Temperament(("together", "alone")),
                      reason="Xiu would rather face Nine Bends with Tan at her back.")
    c.personality.pursue("tag", "fisher", "lock", (
        Goal("Enter as a pair.", "together", (
            Invite("clerk", "tag", "Tan and I want the last tag for the Split Oar. "
                   "Will you enter us together?", "Xiu"),),
             requires=(View("tan", "crew", "partner"),)),
        Goal("Enter alone.", "alone", (
            Invite("clerk", "tag", "Just me in the little red skiff today. "
                   "Will you hang that last tag for me?", "Xiu"),),
             requires=(View("tan", "crew", "racing separately"),)),
    ), first=dawn + 20, reason="Xiu asks only after hearing Tan's answer.")

    c.intervals.begin("desk", "clerk", dawn + 30, activity="Keep the entry desk until half past.",
                      limits="Hold the last tag.", interrupt_for="A request for the tag.")
    return c


def split_oar(*, helped=True) -> Chronicle:
    """Run to the first request at the desk. Leave the bronze tag unclaimed."""
    c = before_race(helped=helped)
    if c.background.run().reason != "question":
        raise RuntimeError("No request reached the lock.")
    c.scenes.pause(
        "clerk", "The last bronze tag rocks on its hook. A blue cedar kingfisher taps "
        "its beak against the inkstone. On the third tap the grain of its throat opens "
        "like a little fan, and Xiu's voice comes through.",
        location="Lower Lock · The Split Oar", company=(("fisher", "Xiu's kingfisher"),),
        last="tag", awaiting="What do you say or do?")
    return c
