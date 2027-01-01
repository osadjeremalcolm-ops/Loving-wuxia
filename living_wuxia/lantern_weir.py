"""Lantern Weir. Two seals, one spring and a ferry with no lamp."""

from .background import (Ambition, Ballot, ChannelQi, ClaimRight, CountVotes, CountYield,
                         Cross, Forage, Invite, JudgeRight, PayHouseDebt, Rehearse, SeekGoods,
                         SetDraw, Shop, StockStall, TableMotion)
from .chronicle import Chronicle
from .commerce import Market
from .courts import Polity
from .cultivation import Finding
from .ecology import Bloom
from .geography import Place
from .identity import Body, Community, Person
from .institutions import Institution
from .lineages import Passing
from .motives import Heard
from .personality import Goal, Temperament
from .progression import Demonstration
from .reserves import Reserve
from .simulation import After
from .veins import Vein
from .wilds import Ecology, TreasureSource


def before_weir(*, divert=True):
    """Change just the orchard delegate's ballot. Everything else runs from the same start."""
    if type(divert) is not bool:
        raise TypeError("choose whether the orchard delegate lends the school a share")
    c, dawn = Chronicle(), 360
    c.add_world("vale", reading=dawn)
    c.atlas.add_place("weir", Place("vale", "Lantern Weir"))
    c.people.add_community("xie", Community(
        "House Xie", places=("weir",), sustenance="Orchard ferries",
        recognition="An adopted child can take the boat seal."), reason="The orchard charter")
    for who, name in (("keeper", "Keeper of the night ferry"), ("su", "Su"),
                      ("lu", "Lu"), ("bo", "Bo"), ("yun", "Xie Yun"), ("lan", "Lan"),
                      ("shi", "Potter Shi"), ("mei", "Mei"), ("old", "Xie Du")):
        c.people.add_person(who, Person(name, homes=("weir",)),
                            Body("Human", senses=("sight", "hearing", "touch")), place="weir")

    def job(actor, action, aim):
        return Ambition(actor, "weir", aim, (action,), target=1)

    def plan(at, key, actor, action, aim):
        c.background.plan(key, job(actor, action, aim), first=dawn + at, reason=aim)

    def follow(key, trigger, actor, action, delay, aim):
        c.simulation.follow(key, trigger, job(actor, action, aim), delay=delay, reason=aim)

    c.atlas.add_vein("root", "weir", Vein(0, 2, 2, 2))
    c.atlas.set_draw("root", {"grove": 2}, reason="The lamp pears drink until the dew dries.")
    draw = SetDraw("root", "school", 2, institution="reed", motion="share")
    c.institutions.found("reed", Institution(
        "Weir council", "River council", "weir", "Keep ferries running", "Landing dues",
        "Growers and lamp tenders", "Seal the valve in clay"), founder="su",
        reason="Joint custody of the spring", powers=("appoint", "table", "procedure", draw.office))
    c.courts.charter("reed", Polity("Two seals", "Weir banks", "Ferry tolls", "Election"))
    for who, power in (("lu", "lamp"), ("bo", "farm")):
        c.institutions.grant("reed", who, power, by="su", reason="Morning sitting", powers=(power,))
    c.courts.procedure("reed", draw.office, ("lamp", "farm"), by="su", reason="Both seals required.")
    plan(1, "table", "su", TableMotion("reed", "share", draw.office, draw.terms,
         "Leave the whole flow in the grove."), "Hear the lamp tenders before the dew dries.")
    plan(2, "first", "lu", Ballot("reed", "share", "lamp", "yes", draw.terms),
         "Light the crossing in fog.")
    plan(3, "vote", "bo", Ballot("reed", "share", "farm", "yes" if divert else "no", draw.terms),
         "Weigh the grove's debts against another night on a dark river.")
    plan(4, "count", "su", CountVotes("reed", "share", draw.terms), "Read both seals.")
    follow("valve", After("count", heard=Heard("ruling/share", statement=draw.terms)),
           "su", draw, 1, "Break the clay only on a joint ruling.")

    c.progression.establish("su", 2, basis="Eight winters keeping the lanterns alight on shore.")
    c.reserves.set("su", "qi", Reserve(0, 6, 3), reason="Spent on the night watch.")
    c.training.begin("ember", "su", "Carry a light over water", target=3, steps=("carry",))
    c.cultivation.prepare("wake", "su", "weir", "ember", "wake the wick", "a burnt channel",
        pool="qi", cost=2, findings=(
            Finding("walk", "success", Demonstration(
                "Su walked the wet boom with both hands in the river. The wick stayed lit.",
                "Boom test", "independent", "The light can feed on a moving breath."),
                "Su can sustain a flame on running water.", functions=("travel flame",)),))
    follow("charge", After("valve"), "su",
           ChannelQi("root", "school", 4, "qi", 3, "Draw through a hollow reed", 4), 4,
           "Gather the school's first four measures.")
    follow("drill", After("charge"), "su", Rehearse("ember", "walk", 4, "carry", pool="qi", cost=1),
           5, "Walk to the far end of the boom.")
    follow("light", After("drill"), "su", Cross("wake"), 1, "Try the wick without oil.")
    follow("lantern", After("light"), "su", Invite(
        "keeper", "river", "Will you take me out beyond the boom? I want to try this in the fog.",
        "Su"), 15, "Ask before testing the flame on a working ferry.")

    c.wilds.add("canopy", Ecology("weir", "Lamp pear trees", "Catch light in dew", "Shade"))
    c.wilds.register("trees", TreasureSource(
        "canopy", "fruit", "A graft from the old landing", "First dew", "Holds a little dawn",
        "Wrap in rushes", "House Xie"), renewal=18)
    c.ecology.schedule("bloom", Bloom("trees", "Lamp pear", 5, vein="root", branch="grove",
                       per_unit=4), first=dawn + 11, reason="Pear skins set as the last dew burns off.")
    tally = CountYield("trees", "Lamp pear", "harvest", "Yun")
    follow("tally", After("bloom", inspect=True), "yun", tally, 1, "Count the ripe pears by hand.")
    follow("pick", After("tally", heard=Heard("harvest", statement=tally.statement(5))),
           "yun", Forage("trees", "Lamp pear", 4, 2, "Clip the stems", "One seed pear", keep=1,
                         weight=1), 2, "Never strip the last pear for a sale.")
    c.commerce.open("market", Market("weir", "Lamp pear", "fruit", 10, 8, 12, 1, 5),
                    source="The lantern fair")
    c.commerce.stall("mat", "market", "yun", terms="A basket of four")
    c.markets.fund("mei", 40, "The inn's breakfast purse")
    plan(8, "order", "mei", SeekGoods("market", 4, 10, 25), "Find four pears for the inn.")
    follow("display", After("pick"), "yun", StockStall("mat", "activity/pick/1"), 1,
           "Put the morning basket on the mat.")
    plan(17, "buy", "mei", Shop("market"), "Take the basket while the skins are cool.")

    c.households.divide("xie", {"treasury": "yun", "boats": "old", "succession": "lan"},
                        evidence="Three separate seals on the orchard charter")
    c.households.recognise("xie", "yun", "old", "adopted daughter", evidence="The adoption cup")
    c.souls.trace("du", "old", basis="Du's last vigil at the landing")
    c.lineages.schedule("passing", Passing("old", "du", "A last breath in the orchard"),
                        place="weir", first=dawn + 1, reason="Du dies at first light.")
    c.households.owe("clay", "xie", "shi", 40, unit="copper", terms="Replace the stove tiles.",
                     evidence="Shi's tally")
    plan(6, "petition", "yun", ClaimRight("xie", "boats", "old", "lan",
         "My cup still fits the ring in Father's. Let me take the boats.",
         relative="old", relation="adopted daughter"), "Petition for the boat seal.")
    plan(18, "pay", "yun", PayHouseDebt("clay", "shi", 40), "Settle the potter's tally.")
    right = "right/3/xie/boats"
    follow("judgement", After("petition", heard=Heard(right)), "lan", JudgeRight(
        "xie", "boats", "old", "yun", "activity/petition/1",
        "No claim remains on the house. Take the boat seal.", clear=True), 14,
        "Check the deed and unpaid claims before giving up the seal.")
    c.personality.set("yun", Temperament(("duty",)), reason="Keep the old orchard crossing open.")
    c.simulation.pursue("launch", (After("pay"), After("judgement", heard=Heard(right))),
        "yun", "weir", (Goal("Open the crossing", "duty", (Invite(
            "keeper", "river", "Will you show me where Father used to turn the boats in the fog?",
            "Xie Yun"),)),), delay=10, window=5, reason="Take the first watch with the ferry keeper.")
    c.intervals.begin("morning", "keeper", dawn + 45, activity="Splice a frayed mooring rope.",
                      limits="Stay at the landing.", interrupt_for="Someone asks to put out.")
    return c


def lantern_weir(*, divert=True):
    c = before_weir(divert=divert)
    stop = c.background.run()
    if stop.reason != "question" or not stop.decisions or stop.due != (stop.decisions[-1].review,):
        raise RuntimeError("The ferry keeper has yet to be asked.")
    actor = c.background.revisions(stop.decisions[-1].key)[-1].owner
    name = c.people.person(actor).name
    c.scenes.pause("keeper", f"You pull the last splice tight. {name} catches the loose end "
                   "before it slips into the water. Fog has swallowed the far bank.",
                   location="Lantern Weir · Ferry landing", company=((actor, name),),
                   last="river", awaiting="What do you say or do?")
    return c
