"""The ash ferry. The treaty has two signatures. Does it make the last boat?"""

from .background import (Ambition, Ballot, CountVotes, FieldAction, Haul, HoldPost, Invite,
                         March, Muster, Negotiate, OpenPost, Relay, SeekGoods, Shop, SignTreaty,
                         StandDown, StockStall, TableMotion, Traverse)
from .chronicle import Chronicle
from .commerce import Market
from .courts import Polity
from .diplomacy import Compact, Mandate
from .forces import Command, Objective
from .geography import Claim, Place, Route
from .harvest import Crop
from .identity import Body, Person
from .institutions import Institution
from .motives import Heard
from .personality import Experience, Goal, Temperament


def before_ferry(*, late=False):
    """Only the departure of the returning envoy varies. Both chambers vote the same way."""
    if type(late) is not bool:
        raise TypeError("choose whether the envoy leaves late")
    c = Chronicle()
    bell = 17 * 60
    c.add_world("gorge", reading=bell)
    for site, name in (("hall", "Hall of Six Reeds"), ("pass", "Ash Pass"), ("bank", "Ember Bank")):
        c.atlas.add_place(site, Place("gorge", name))
    c.atlas.add_route("ridge", Route("hall", "pass", duration=6, capacity=4))
    c.atlas.add_route("ferry", Route("pass", "bank", mode="ferry", duration=4,
                                     departures=(bell + 19,), capacity=4))
    c.atlas.add_route("ford", Route("bank", "pass", duration=5))
    c.atlas.set_claim("orchard", Claim("pass", "Mulberry families", "Pick fallen fruit"),
                      reason="The ferry rope passes below the trees.")
    for who, name, site in (("keeper", "Keeper of the night hearth", "pass"), ("mei", "Mei", "pass"),
                            ("lu", "Lu", "hall"), ("bo", "Bo", "hall"), ("yan", "Yan", "hall"),
                            ("wen", "Captain Wen", "hall"), ("shi", "Shi", "hall"),
                            ("tao", "Tao", "bank")):
        c.people.add_person(who, Person(name), Body("Human", senses=("hearing", "sight")), place=site)
    c.atlas.set_budget("mei", "ferry", 4, reason="One loaded crossing")
    for who, duration in (("wen", 6), ("lu", 6), ("mei", 5)):
        c.atlas.set_budget(who, "walk", duration, reason="Before nightfall")
    for name, founder in (("reed", "lu"), ("ember", "shi")):
        c.institutions.found(name, Institution(name, "River council", "hall", "Keep the ferries",
                             "Landing dues", "Ferrymen", "Mark agreements in ash"),
                             founder=founder, reason="Two banks, two rolls",
                             powers=("appoint", "table", "procedure", "sign"))
    c.courts.charter("reed", Polity("Shrine seals", "Upland road", "Tolls", "Winter election"))
    for officer, office, powers in (("bo", "Ferrymen", ("boat",)), ("yan", "Kilns", ("fire",)),
                                    ("wen", "Captain", ("command/watch", "implement/ash"))):
        c.institutions.grant("reed", officer, office, by="lu", reason="Autumn sitting", powers=powers)
    c.courts.procedure("reed", "passage", ("boat", "fire"), by="lu", reason="Both seals required")
    wording = "Remove the chain at Ash Pass and let the hearth boats cross."
    draft = Compact(wording, ("pass",), ("post/ash",), "Two seals", "Reopen the sitting")
    seats = (Mandate("reed", "sign", "Safe passage", "Firewood", "Lift the chain", "chain"),
             Mandate("ember", "sign", "No levy", "Warmth", "Open the winter ford"))
    marks = ("reed-1", "reed-2", "reed-3")
    c.forces.commission("watch", Command("wen", "Secure the landing", "One shift",
                        "On relief", "Fit", "Rice from the hall"), promised=3)
    c.forces.ask("winch", Objective("pass", "Can the watch secure the winch?", ("watch",),
                                   "Leave the mulberry trees standing"))
    c.harvest.reap("rice", Crop("Rice", "daily portion", "hall", "wen", 1, 4,
                   "Hall", "Hall", "Wen", "Rations", "Travel cakes"))
    c.harvest.reap("ash", Crop("Sleeping ash", "jar", "pass", "mei", 1, 3,
                   "Mei", "Mei", "Mei", "Dues paid", "Banked coals", weight=1))
    c.commerce.open("embers", Market("bank", "Sleeping ash", "jar", 7, 5, 9, 1, 10),
                    source="Ash for the warming beds")
    c.commerce.stall("mat", "embers", "mei", terms="Three sealed jars")
    c.markets.fund("mei", 6, "The crossing fee")
    c.markets.fund("tao", 21, "Infirmary fuel")

    def plan(at, key, actor, place, action, reason, *, retry=False):
        c.background.plan(key, Ambition(actor, place, reason, (action,), target=1),
                          first=bell + at, reason=reason, period=10 if retry else None,
                          through=bell + at + 10 if retry else None)

    plan(1, "table", "lu", "hall", TableMotion("reed", "chain", "passage", wording,
         "Keep the chain until morning."), "Hear the ferrymen and the kilns.")
    plan(2, "talks", "lu", "hall", Negotiate("truce", "shi", draft, seats), "Compare both copies.")
    plan(3, "boat", "bo", "hall", Ballot("reed", "chain", "boat", "yes", wording),
         "Let the boatmen earn their winter pay.")
    plan(4, "fire", "yan", "hall", Ballot("reed", "chain", "fire", "yes", wording),
         "The infirmary needs the embers.")
    plan(5, "close", "lu", "hall", CountVotes("reed", "chain", wording), "Count the two seals.")
    plan(6, "first", "shi", "hall", SignTreaty("truce", "ember", wording, "Landing council"),
         "Promise access to the ford.")
    plan(7, "second", "lu", "hall", SignTreaty("truce", "reed", wording, "Vote of the chambers"),
         "Bind the council to the vote.")
    plan(1, "muster", "wen", "hall", Muster("watch", "reed", marks), "Three guards reported.")
    plan(8, "march", "wen", "hall", March("watch", "reed", marks, "ridge", "pass", 6, "rice"),
         "Reach the winch under the morning orders.")
    answer = "The watch has the windlass."
    plan(11, "field", "wen", "pass", FieldAction("watch", "reed", marks, "winch", 3, answer,
         "The rope is intact."), "The ferrymen surrender the handle without a fight.")
    plan(12, "bar", "wen", "pass", HoldPost("ash", "reed", "watch", "winch", answer,
         ("ferry",), "Three locks on an iron chain.", guards=2), "Secure the chain until relieved.")
    plan(25 if late else 15, "return", "lu", "hall", Traverse("ridge", "pass", 6,
         subject="accord/truce"), "Bring the countersigned order down the ridge.")
    plan(16, "tell", "lu", "pass", Relay("wen", "accord/truce", "Lu"),
         "Read the new agreement aloud.", retry=True)
    release = "Unship the chain and coil it under the winch."
    plan(17, "lift", "wen", "pass", OpenPost("ash", "reed", 1, treaty="truce"), release, retry=True)
    c.personality.set("wen", Temperament(("duty",)), reason="Account for every guard.")
    c.personality.pursue("relieve", "wen", "pass", (
        Goal("Send the watch home", "duty", (StandDown("watch", "reed", marks, "Chain lifted"),),
             requires=(Heard("post/ash", statement=release),)),
    ), first=bell + 29, reason="Release the detachment only after observing relief.")

    plan(10, "fuel", "tao", "bank", SeekGoods("embers", 3, 7, 20), "Heat the infirmary beds.")
    c.personality.set("mei", Temperament(("hearth",)), reason="Never waste a live ember.")
    aim = "Get the jars onto the last boat"
    c.personality.pursue("cross", "mei", "pass", (
        Goal(aim, "hearth", (Haul("ferry", "bank", 4, stock="ash", crop="ash", quantity=3,
                                  mode="ferry", payee="boatmen", fee=6),)),
    ), first=bell + 23, reason="Catch the only loaded crossing before dusk.")
    plan(24, "pitch", "mei", "bank", StockStall("mat", "activity/cross/1"), "Offer the hot jars.")
    plan(25, "buy", "tao", "bank", Shop("embers"), "Take the jars to the warming beds.")
    plan(31, "home", "mei", "bank", Traverse("ford", "pass", 5), "Walk back by the winter ford.")
    c.personality.pursue("request", "mei", "pass", (
        Goal("Share the next firing", "hearth", (Invite("keeper", "hearth",
             "I got the jars across. Will you teach me how to bank a flame until spring?", "Mei"),),
             requires=(Experience(aim, "success"),)),
        Goal("Keep the coals alive", "hearth", (Invite("keeper", "hearth",
             "I missed the crossing. May I bury the coals in your hearth for the night?",
             "Mei"),), requires=(Experience(aim, "setback"),)),
    ), first=bell + 33, reason="Only the keeper may open the night hearth.")
    c.intervals.begin("dusk", "keeper", bell + 60, activity="Bank the shrine fire.",
                      limits="Stay at the hearth.", interrupt_for="Someone asks to use the fire.")
    return c


def ash_pass(*, late=False):
    c = before_ferry(late=late)
    if c.background.run().due != ("review/request/1",):
        raise RuntimeError("Mei has yet to reach the night hearth.")
    c.scenes.pause("keeper", "A spark runs uphill along the incense thread. At the threshold "
                   "Mei holds out both hands to the heat. A black thumbprint marks her cheek.",
                   location="Ash Pass · The last ferry", company=(("mei", "Mei"),),
                   last="hearth", awaiting="What do you say or do?")
    return c
