"""The Drowned Register. One pilgrim's name for every boat lost on the Salt Cut."""

from .adventures import Method, Trigger
from .background import (Ambition, Approach, Interpret, Invite, Search, Study,
                         Traverse, Undertake)
from .chronicle import Chronicle
from .endurance import Injury
from .geography import Place, Route
from .identity import Body, Person
from .leads import Opportunity
from .legacies import Legacy
from .motives import Heard, View
from .personality import Goal, Temperament
from .reserves import Reserve
from .surveys import Site
from .traces import SignOfPassage


def before_ebb(*, trust=True):
    """Change only whether Nian trusts the ferryman's timing."""
    if type(trust) is not bool:
        raise TypeError("choose Nian's opinion of the ferryman")
    c = Chronicle()
    noon = 12 * 60
    c.add_world("cut", reading=noon)
    for key, title in (("jetty", "Widows' Jetty"), ("lock", "The Drowned Register")):
        c.atlas.add_place(key, Place("cut", title))
    c.atlas.add_route("steps", Route("jetty", "lock", duration=8))
    c.atlas.add_route("towpath", Route("jetty", "lock", duration=15))
    c.atlas.add_route("back", Route("lock", "jetty", duration=10))
    for who, name in (("keeper", "Keeper of the floodgate"), ("nian", "Nian"),
                      ("su", "Su"), ("peng", "Old Peng")):
        c.people.add_person(who, Person(name), Body("Human", senses=("hearing", "sight")),
                            place="jetty")
    rumour = "The tide will uncover the bell before the incense burns through."
    for who in ("nian", "su"):
        c.tell(who, "ebb", "Old Peng", rumour)
        c.reserves.set(who, "qi", Reserve(3, 3, 2), reason="Ready for the ebb.")
        c.atlas.set_budget(who, "walk", 26, reason="One journey there and back.")
    c.social.record("nian", "peng", "tides", "reliable" if trust else "doubtful",
                    reason="Nian remembers Peng's advice in the flood.")
    c.markets.fund("pilot chest", 4, "Four copper for a missing pilot's name.")
    c.surveys.describe("lock", Site("Record the lost", "Counterweights", "River crabs",
                                  "Shells set into the bronze", "A loaded chain"), reason="Low tide.")
    c.legacies.preserve("shell", Legacy(
        "Last roll call", "The pilots' guild", "Remembering a voice in salt",
        "Let the dead report their own loss", "The next keeper", "A returned echo",
        "One breath in a sealed shell", ("names",)), place="lock", uses=1)

    def plan(at, key, actor, place, action, aim):
        c.background.plan(key, Ambition(actor, place, aim, (action,)),
                          first=noon + at, reason=aim)

    sign = "A bell without a clapper hangs above one dry footprint."
    c.adventures.seed("bell", Opportunity("lock", "Pilots", "Ebb tide", "Answer the roll",
                       "The chain will take one person's weight", "footprint"), at=noon + 5,
                       duration=37, places=1,
                       notice=SignOfPassage("Bronze stair", sign, "sight", "The seal is exposed."))
    opened = Site("Record the lost", "Free chain", "River crabs", "An open shell", "Rising tide")
    c.adventures.prepare("bell", "hum", Method(
        4, "success", "The shell opens at the pitch of a winter foghorn.",
        signs=("notice/bell",), pool="qi", cost=2, legacy="shell", part="names",
        site=opened))
    c.adventures.prepare("bell", "pull", Method(
        4, "partial", "A boatman's sleeve comes free. The bell falls through the ice.",
        signs=("notice/bell",), pool="qi", cost=1,
        injury=Injury("palm", "rope burn", "chain", "No grip", "scar", "salve", "tie a knot",
                      blocked=("grip",)),
        site=Site("Record the lost", "Snapped chain", "River crabs", "A torn sleeve", "Thin ice")))
    c.adventures.seed("divers", Opportunity("lock", "Pilots", "A fallen bell", "Mark the hole",
                       "Thin ice", "rescue"), trigger=Trigger("partial", "bell"), duration=30,
                       places=1, notice=SignOfPassage("Ice", "Bubbles rise under the torn sleeve.",
                                                       "sight", "A pocket of air below the lock."))
    c.adventures.seed("witness", Opportunity("lock", "Pilots", "The last roll has sounded",
                       "Copy the names before the water returns", "Vanishing script", "copy"),
                       trigger=Trigger("inheritance spent", "shell"), previous="bell",
                       duration=15, places=1, notice=SignOfPassage(
                           "Salt rim", "A name beads on the bronze in white salt.", "sight",
                           "A voice has left the shell."))
    c.adventures.prepare("witness", "copy", Method(
        3, "success", "A rubbing of the pilot's name survives.", signs=("notice/witness",),
        reward=4, fund="pilot chest", requires_site=opened))

    c.personality.set("nian", Temperament(("kin",)), reason="Her father vanished on the Cut.")
    c.personality.pursue("short", "nian", "jetty", (
        Goal("Take the exposed steps", "kin", (Traverse("steps", "lock", 8, subject="ebb"),),
             requires=(View("peng", "tides", "reliable"), Heard("ebb", source="Old Peng"))),
    ), first=noon + 9, reason="Risk the steps only on a trusted tide.")
    plan(16, "long", "su", "jetty", Traverse("towpath", "lock", 15, subject="ebb"),
         "Take the safe path to find a missing boatman.")
    for who, at, method in (("nian", 12, "hum"), ("su", 19, "pull")):
        plan(at, f"look-{who}", who, "lock", Search("footprint", "check the stair", 2,
             ("sight",), ("notice/bell",)), "Look for a foothold.")
        plan(at + 1, f"try-{who}", who, "lock", Approach(
            "bell", "The stair can bear me", "Stand on the dry print", statement=sign),
            "Take the single foothold.")
        plan(at + 6, f"work-{who}", who, "lock", Undertake("bell", method),
             "Give the register a voice." if who == "nian" else "Haul the sleeve out of the ice.")

    words = "Pilot Qiao, alive when the sluice was shut."
    plan(23, "read", "nian", "lock", Study("shell", "names", "hearing", words, 4, lead="bell"),
         "Listen for her father's voice.")
    plan(28, "think", "nian", "lock", Interpret("shell", "names", words,
         "My father was trapped upstream when the gate shut.", 4), "Compare the voice with memory.")
    plan(29, "rim", "su", "lock", Search("copy", "look for salt", 3, ("sight",),
         ("notice/witness",)), "Read what the tide left.")
    plan(30, "offer", "su", "lock", Approach("witness", "The guild needs a copy", "Take a rubbing"),
         "Save a name even after losing the place.")
    plan(34, "ink", "su", "lock", Undertake("witness", "copy"), "Claim the pilots' fee.")
    plan(45, "home", "su", "lock", Traverse("back", "jetty", 10), "Return before high water.")
    c.personality.set("su", Temperament(("rescue", "truth")), reason="Look after the living first.")
    c.personality.pursue("request", "su", "jetty", (
        Goal("Borrow the diving rope", "rescue", (Invite("keeper", "sluice",
             "There's a sleeve under the lock. Lend me your bell rope and I'll dive for him.", "Su"),),
             requires=(Heard("result/bell", source="pull"),)),
        Goal("Check the record", "truth", (Invite("keeper", "sluice",
             "Qiao's name came up in salt. May I see who ordered the gate shut that night?", "Su"),),
             requires=(Heard("result/witness", source="copy"),)),
    ), first=noon + 46, reason="Ask the keeper before touching the gate or its records.")
    c.intervals.begin("watch", "keeper", noon + 60, activity="Splice the bell rope.",
                      limits="Stay at the jetty.", interrupt_for="A visitor asks for help.")
    return c


def drowned_register(*, trust=True):
    c = before_ebb(trust=trust)
    if c.background.run().due != ("review/request/1",):
        raise RuntimeError("No request has reached the jetty.")
    c.scenes.pause("keeper", "The tide has reached the third knot in your rope. Su comes up "
                   "the steps sideways, one shoulder against the wind. A crab clings to his cuff.",
                   location="Widows' Jetty · The Drowned Register", company=(("su", "Su"),),
                   last="sluice", awaiting="What do you say or do?")
    return c
