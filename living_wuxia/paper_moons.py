"""Paper Moons. Two lamp makers finish years of practice on the night of the ferry race."""

from .background import (Ambition, Announce, Cross, Drill, Invite, Mend, Purchase,
                         Recuperate, Refine, Reflect, Rehearse)
from .chronicle import Chronicle
from .cultivation import Finding
from .endurance import Injury
from .geography import Place
from .harvest import Crop
from .identity import Body, Person, Practice
from .motives import Crossing, Heard, Pursuing, View
from .paths import Dao
from .personality import Goal, Temperament
from .progression import Demonstration
from .reserves import Reserve
from .services import Service


def before_festival(*, boast=True):
    """Only Yao's opinion of how Bo takes a joke varies."""
    if type(boast) is not bool:
        raise TypeError("choose whether Yao thinks Bo enjoys a challenge")
    c = Chronicle()
    dusk = 17 * 60
    c.add_world("valley", reading=dusk)
    c.atlas.add_place("yard", Place("valley", "Tallow Ferry"))
    for who, name in (("keeper", "Race judge"), ("yao", "Yao"), ("bo", "Bo"),
                      ("wu", "Old Wu"), ("lin", "Doctor Lin")):
        c.people.add_person(who, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="yard")
    for who, charge in (("bo", 6), ("yao", 0)):
        c.progression.establish(who, 2, basis="Eight years drawing lamp fire through open channels.")
        c.reserves.set(who, "qi", Reserve(charge, 6, 3), reason="End of the watch.")
        c.markets.fund(who, 5, "Ferry wages.")
    c.people.set_practice("lin", "cool palm", Practice(True, available=True),
                          reason="On call for the race.")

    def plan(at, key, actor, action, aim):
        c.background.plan(key, Ambition(actor, "yard", aim, (action,)),
                          first=dusk + at, reason=aim)

    c.harvest.reap("leaf", Crop("Moon reed", "stem", "yard", "wu", 1, 1, "Wu", "Wu", "Wu",
                                "Fees paid", "Last reed before the tide", shelf_life=90))
    c.services.set("stall", Service("yard", "Moon reed", 3, provider="wu"), reason="Race day.")
    c.training.begin("ember", "yao", "Carry a light across open water", target=3, steps=("carry",))
    c.cultivation.prepare("wake", "yao", "yard", "ember", "wake the coal", "a burnt channel",
        pool="qi", cost=2, findings=(
            Finding("walk", "success", Demonstration(
                "On the empty pier Yao relit a coal with the reed ash washed from her hands.",
                "Pier test", "independent", "Stored heat outlasts the gathering stance."),
                "She can draw on the heat as she walks.", functions=("travel flame",)),))
    plan(4, "buy", "yao", Purchase("stall", "wu", "leaf", 1, 3), "Buy a stem after work.")
    plan(10, "steep", "yao", Refine("activity/buy/1", "leaf", 1, "qi", 5, "steep", 5,
                                    potency=6), "Distil the white sap before it sours.")
    plan(16, "walk", "yao", Rehearse("ember", "walk", 5, "carry", pool="qi", cost=1),
         "Take a dead coal to the end of the pier.")
    plan(18, "coal", "yao", Cross("wake"), "Try the old crossing without a brazier.")

    taunt = "Mine burns halfway across the river. Still borrowing fire, little brother?"
    c.social.record("yao", "bo", "teasing", "welcome" if boast else "unwelcome",
                    reason="Yao remembers the last race.")
    c.personality.set("yao", Temperament(("play",)), reason="She loves a wager.")
    c.personality.pursue("wager", "yao", "yard", (
        Goal("Tease Bo", "play", (Announce("bo", "ember", taunt, "Yao"),),
             requires=(View("bo", "teasing", "welcome"),)),
    ), first=dusk + 20, reason="Offer a race if he would enjoy it.")

    c.training.begin("wick", "bo", "Keep a light after leaving the hearth",
                     target=3, steps=("light", "carry"))
    c.standards.test("lamp", "wick", "return", target=2, rhythms=("still", "moving"),
                     consecutive=True, source="The ferry guild's two positions")
    c.paths.define("porcelain", Dao("Hollow Vessel", "Leave room for the returning current",
                                    "Pour across a lip", "Kiln workers", "Needs a free outlet"))
    saying = "A teapot with its thumb on the vent spits at its owner."
    c.tell("bo", "vent", "Old Wu", saying)
    insight = "Leave one channel free for the return"
    burn = Injury("wrist", "a red ring", "backwash", "Cannot turn a wick",
                  "scarring", "cool wraps", "turn a ring", blocked=("crossing", "retry"))
    c.cultivation.prepare("spark", "bo", "yard", "wick", "kindle", "a scalded wrist",
        pool="qi", cost=2, standards=("lamp",), findings=(
            Finding("rush", "failure", Demonstration(
                "Both circuits held under the arch. Beyond it the flame ran back up his sleeve.",
                "Pier test", "uncertain"), "The charge escapes at his wrist.",
                reopen=("carry",), obstacle="backwash", injury=burn),
            Finding("steady", "success", Demonstration(
                "At midstream Bo kindled a fresh wick from the charge he gathered ashore.",
                "Pier test", "independent", "A stable supply survives the walk."),
                "One wick burns steadily.", functions=("steady flame",)),
            Finding("retry", "success", Demonstration(
                "Far from the hearth Bo fed two wicks in turn after releasing the stance.",
                "Pier test", "independent", "The second wick draws on his own remaining qi."),
                "He can divide the stored charge between wicks.", gains=(insight,),
                functions=("divided flame",))))
    plan(15, "still", "bo", Drill("wick", "light", 5, "light", pool="qi", cost=1,
                                  standard="lamp", rhythm="still", held=True),
         "Return the flame while standing.")
    c.personality.set("bo", Temperament(("race", "craft")), reason="He hates finishing second.")

    def carry(work, cost):
        return Drill("wick", work, 6, "carry", pool="qi", cost=cost,
                     standard="lamp", rhythm="moving", held=True)

    c.personality.pursue("pace", "bo", "yard", (
        Goal("Outrun Yao", "race", (carry("rush", 2),),
             requires=(Heard("crossing/ember", source="Yao", statement=taunt),
                       Pursuing("wick", step="carry"))),
        Goal("Keep an even pace", "craft", (carry("steady", 1),),
             requires=(Pursuing("wick", step="carry"),)),
    ), first=dusk + 30, reason="Choose a pace under the arch.")

    # Reconsider in this order on each free bell. Only a crossing fulfils the ambition.
    c.background.plan("attempt", Ambition("bo", "yard", "Light the race lantern", (
        Cross("spark"),
        Mend("activity/attempt/1", "lin", "cool palm", 8, "cool wraps", "turn a ring",
             "Bo turned a copper ring without pain.", fee=2, keep=1),
        Reflect("wick", "porcelain", saying, "Give the returning heat its own passage.", 6,
                subject="vent", source="Old Wu", obstacle="backwash", finding="understood",
                scope=insight, transfer="A second outlet stops a copper kettle from jumping."),
        Rehearse("wick", "retry", 6, "carry", pool="qi", cost=2),
        Recuperate("qi", 4, 8, "slow breath"),
    ), target=1), first=dusk + 31, period=12, through=dusk + 91,
        reason="Try again before the last ferry if the wrist and the flame allow it.")

    c.personality.pursue("contest", "bo", "yard", (
        Goal("Enter together", "race", (Invite("keeper", "challenge",
             "Judge, can two flames ride one boat? I'd like my sister to steer.", "Bo"),),
             requires=(Crossing("success", course="wick"), Heard("crossing/ember", source="Yao"))),
        Goal("Enter alone", "craft", (Invite("keeper", "challenge",
             "Judge, I'd like the outside lane. May I run my lamp against the tide?", "Bo"),),
             requires=(Crossing("success", course="wick"),)),
    ), first=dusk + 100, reason="Ask the judge before launching.")
    c.intervals.begin("dusk", "keeper", dusk + 110, activity="Paint the starting lines.",
                      limits="Stay by the slip.", interrupt_for="A racer asks for a ruling.")
    return c


def paper_moons(*, boast=True):
    c = before_festival(boast=boast)
    if c.background.run().due != ("review/contest/1",):
        raise RuntimeError("No racer has reached the judge.")
    c.scenes.pause("keeper", "The river is black between the paper moons. A boat no longer than "
                   "your forearm noses into the wet paint. Bo catches it by its silken mast.",
                   location="Tallow Ferry · Paper Moons", company=(("bo", "Bo"),),
                   last="challenge", awaiting="What do you rule?")
    return c
