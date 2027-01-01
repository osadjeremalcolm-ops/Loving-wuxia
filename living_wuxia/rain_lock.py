"""Rain Lock. A family can hear the river again. Who may answer it?"""

from dataclasses import replace

from .background import (Ambition, AwakenBlood, ClaimRight, GrantPart, Interpret, Invite,
                         JudgeRight, PayHouseDebt, Study)
from .census import Census
from .chronicle import Chronicle
from .era_scale import YEAR
from .geography import Place
from .gifts import Gift
from .identity import Body, Community, Person
from .legacies import Legacy
from .lineages import Birth, Development, Passing, BloodTransmission
from .motives import Heard
from .personality import Experience, Goal, Temperament
from .reserves import Reserve


def before_lock(*, short=False):
    """The sole difference between the two histories is one copper in Bo's purse."""
    if type(short) is not bool:
        raise TypeError("choose whether the family is a copper short")
    c = Chronicle()
    c.add_world("reed", reading=300)
    c.atlas.add_place("lock", Place("reed", "The House of Rain Lock"))
    c.people.add_community("xie", Community(
        "House Xie", places=("lock",), sustenance="Steer the flood into the old riverbed.",
        recognition="The lock key may go to any child of the house."), reason="The reed charter")
    form = Body("Human", senses=("hearing", "sight", "touch"))
    for key, name in (("grand", "Xie Zhen"), ("bo", "Xie Bo"), ("lan", "Lan"),
                      ("yun", "Xie Yun"), ("potter", "Clayworker Shi"), ("keeper", "Ferry master")):
        c.people.add_person(key, Person(name, homes=("lock",)), form, place="lock")
    c.censuses.record("village", "lock", Census(310, overnight_guests=4), boundary="The lock walls",
                      meaning="Usual residents", source="Gate roll")
    hearing = Gift("River Ear", "Bloodline", "Rain Lock", "Inner ear", "Hear the undertow",
                   "Follow hidden channels", "Fails in still water", "Distinguish twin currents",
                   expressions=("hear the undertow",))
    c.gifts.grant("old-ear", "grand", hearing, reason="Zhen hears a buried current.")
    c.lineages.record("bo", ("grand",), reason="Zhen's son was born without the River Ear.",
                      blood=(BloodTransmission("bo-ear", "grand", "old-ear", hearing,
                                          share=1, total=4, ticket=3),))
    seal = "The river must knock from below."
    c.lineages.schedule("birth", Birth(
        "fei", Person("Xie Fei", homes=("lock",), development="Child"), form, ("bo", "lan"),
        series="village", blood=(BloodTransmission(
            "fei-ear", "grand", "old-ear", replace(hearing, dormant=seal),
            share=1, total=4, ticket=1),)), place="lock", first=300,
        reason="The midwife ties a blue cord around the youngest wrist.")
    c.lineages.schedule("adult", Development("fei", "Child", "Adult", 18),
                        place="lock", first=300 + 18 * YEAR, reason="Fei comes of age at the lock.")
    c.history.begin_years("register", "potter", 20, activity="Keep the flood marks on the wall.",
                          limits="Stay in the village.", interrupt_for="A missing flood mark.")
    if c.background.run().reason != "endpoint":
        raise RuntimeError("The village history is unfinished.")
    c.intervals.end("Twenty annual marks stand above the gate.")
    dawn = c.reading("reed")
    c.households.recognise("xie", "yun", "bo", "adopted daughter",
                           evidence="Bo and Yun kept matching halves of the adoption plaque.")
    c.households.recognise("xie", "fei", "bo", "son", evidence="The naming record")
    c.households.divide("xie", {"key": "grand", "succession": "lan", "treasury": "bo",
                                "legacy/tiles": "lan", "river boats": "bo"},
                        evidence="Five interests on the reed charter")
    c.souls.trace("zhen", "grand", basis="Zhen's last vigil at the lock")
    c.lineages.schedule("passing", Passing("grand", "zhen", "White hair on the pillow",
                                            series="village"), place="lock", first=dawn + 1,
                        reason="Zhen's last breath leaves with the ebb.")
    c.households.owe("clay", "xie", "potter", 9, unit="copper", terms="Repair the flood tiles.",
                     evidence="Shi's nine copper tally")
    c.markets.fund("bo", 8 if short else 9, "Last night's ferries")
    c.legacies.preserve("tiles", Legacy(
        "Turning the River", "The first lock keeper", "Flood warden", "Spare the lower fields",
        "The key holder", "A clay seal", "A glaze that clouds at first reading", ("opening",)),
        place="lock", uses=1)
    c.reserves.set("fei", "qi", Reserve(3, 3, 3), reason="A night of rest")
    cue = "Three knocks rise through the floor."
    c.tell("fei", "flood", "The tiles beneath his feet", cue)
    c.tell("yun", "stair", "Flood gauge", "Water covers the bottom stair.")

    def plan(at, key, actor, action, reason):
        c.background.plan(key, Ambition(actor, "lock", reason, (action,), target=1),
                          first=dawn + at, reason=reason)

    plan(3, "listen", "fei", AwakenBlood(
        "fei-ear", seal, "flood", cue, 2, "Two currents are running beneath the lock.",
        pool="qi", cost=2, years=18), "Listen to the third knock.")
    plan(4, "claim", "yun", ClaimRight(
        "xie", "key", "grand", "lan", "Read the two halves of our plaque together.",
        relative="bo", relation="adopted daughter"), "Petition for the brass key.")
    plan(5, "pay", "bo", PayHouseDebt("clay", "potter", 9), "Clear the repair bill.")
    plan(6, "judgement", "lan", JudgeRight(
        "xie", "key", "grand", "yun", "activity/claim/1",
        "The house owes nothing. Yun, take the key.", clear=True),
        "Release the key only once the house has paid its workers.")
    plan(7, "admit", "lan", GrantPart("xie", "tiles", "opening", "yun", right="key"),
         "Show the opening pattern to the new holder.")
    glimpse = "The fourth tile faces upstream."
    plan(10, "read", "yun", Study("tiles", "opening", "sight", glimpse, 3),
         "Read the glaze before it clouds.")
    c.personality.set("yun", Temperament(("duty",)), reason="Keep the lower fields dry.")
    aim = "Understand the opening"
    c.personality.pursue("solve", "yun", "lock", (
        Goal(aim, "duty", (Interpret("tiles", "opening", glimpse,
                                      "Lift the fourth gate against the current.", 2),)),
    ), first=dawn + 12, reason="Trace the four channels in the wet clay.")
    c.personality.pursue("request", "yun", "lock", (
        Goal("Open the bypass", "duty", (Invite("keeper", "ferry",
             "The fourth gate opens upstream. Will you hold the ferry steady while I turn the key?",
             "Yun"),), requires=(Experience(aim, "success"),)),
        Goal("Warn the farmers", "duty", (Invite("keeper", "ferry",
             "I still have no way through the lock. Will you take me down to warn the farmers?",
             "Yun"),), requires=(Heard("stair", statement="Water covers the bottom stair."),)),
    ), first=dawn + 15, reason="The ferry is in the keeper's hands.")
    c.intervals.begin("water", "keeper", dawn + 40, activity="Coil the ferry line.",
                      limits="Stay by the landing.", interrupt_for="A request for passage.")
    return c


def rain_lock(*, short=False):
    c = before_lock(short=short)
    if c.background.run().due != ("review/request/1",):
        raise RuntimeError("Yun has yet to reach the ferry.")
    c.scenes.pause("keeper", "A carp swims across the bottom stair. Yun steps over it and puts "
                   "a wet hand on the ferry rail. The rope in your hands draws tight.",
                   location="Rain Lock · Ferry landing", company=(("yun", "Xie Yun"),),
                   last="ferry", awaiting="What do you say or do?")
    return c
