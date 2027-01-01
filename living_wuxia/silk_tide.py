"""The silk tide. Each bolt carries one household's names across the river."""

from .background import (Ambition, Haul, Invite, ReadBoard, Repay, Reprice, SeekGoods,
                         Shop, StockStall, Traverse, WithdrawOrder)
from .chronicle import Chronicle
from .commerce import Market
from .geography import Place, Route
from .harvest import Crop
from .identity import Body, Person
from .markets import TradeNote
from .personality import Experience, Goal, Temperament


def before_market(*, rain=False):
    """Change only how many bolts the river takes on the loaded crossing."""
    if type(rain) is not bool:
        raise TypeError("choose whether rain reaches the cargo")
    c = Chronicle()
    dawn = 6 * 60
    c.add_world("delta", reading=dawn)
    for site, title in (("steps", "Mulberry Steps"), ("willow", "Willowwake")):
        c.atlas.add_place(site, Place("delta", title))
    c.atlas.add_route("up", Route("willow", "steps", duration=10))
    c.atlas.add_route("down", Route("steps", "willow", duration=10, capacity=21))
    for key, name in (("keeper", "Keeper of the name loom"), ("lin", "Lin"),
                      ("qiu", "Aunt Qiu"), ("su", "Tailor Su"), ("he", "Weaver He")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="steps" if key == "he" else "willow")
    c.atlas.set_budget("lin", "walk", 20, reason="One round trip by the towpath.")
    c.harvest.reap("silk", Crop("Reed silk", "bolt", "steps", "he", 1, 20,
                               "He", "He", "He", "Dye tax paid", "Summer weave", weight=1))
    c.markets.fund("su", 2200, "Twenty-two families paid for a name banner apiece.")
    c.markets.fund("qiu", 1720, "Qiu's winter savings.")
    c.markets.advance("float", TradeNote("qiu", "lin", 1720, 1720, "delta", dawn + 35,
                                        "Return the principal before breakfast.", loan=True))
    c.commerce.open("loom", Market("steps", "Reed silk", "bolt", 80, 60, 95, 5, 3),
                    source="Prices at the dye vats.")
    c.commerce.open("wake", Market("willow", "Reed silk", "bolt", 95, 85, 105, 5, 3),
                    source="Festival prices below the weir.")
    c.commerce.stall("shed", "loom", "he", terms="Whole bolts at the loom.")
    c.commerce.stall("tent", "wake", "lin", terms="Dry bolts only, cash in hand.")

    def plan(at, key, actor, place, action, aim):
        c.background.plan(key, Ambition(actor, place, aim, (action,)),
                          first=dawn + at, reason=aim)

    plan(1, "commission", "su", "willow", SeekGoods("wake", 22, 100, 60),
         "Buy silk for the twenty-two families.")
    plan(2, "look", "lin", "willow", ReadBoard("wake"), "Check the festival orders.")
    plan(3, "lay-out", "he", "steps", StockStall("shed", "silk"), "Air the new weave.")
    plan(13, "out", "lin", "willow", Traverse("up", "steps", 10, subject="market/wake"),
         "Go upriver with the morning quotation.")
    plan(14, "offer", "lin", "steps", SeekGoods("loom", 20, 90, 12, outlet="wake",
         expenses=120, profit=280, within=30), "Leave enough for the porters and a second frame.")
    plan(15, "buy", "lin", "steps", Shop("loom", minimum=20), "Buy one full load.")
    plan(26, "haul", "lin", "steps", Haul("down", "willow", 10, stock="activity/buy/1",
         crop="silk", quantity=20, loss=5 if rain else 0, fee=120, payee="porters"),
         "Pay the porters even for bolts the water takes.")
    plan(27, "pitch", "lin", "willow", StockStall("tent", "activity/haul/1"),
         "Unroll the surviving silk for inspection.")
    plan(30, "review", "lin", "willow", Reprice("tent"), "Count the orders after the bell.")
    plan(31, "sale", "su", "willow", Shop("wake"), "Take as many sound bolts as possible.")
    plan(32, "close", "su", "willow", WithdrawOrder("wake"), "Release the unspent balance.")

    c.personality.set("lin", Temperament(("family", "craft")), reason="Pay Qiu before expanding.")
    repay = "Return the whole float"
    c.personality.pursue("settle", "lin", "willow", (
        Goal(repay, "family", (Repay("float", "qiu"), Repay("float", "qiu", partial=True))),
    ), first=dawn + 35, reason="Qiu accepts a part payment if necessary.")
    c.personality.pursue("request", "lin", "willow", (
        Goal("Ask for work", "family", (Invite("keeper", "loom-work",
             "I still owe Aunt Qiu. Could I work the night treadle for you until we're square?",
             "Lin"),), requires=(Experience(repay, "setback"),)),
        Goal("Weave a second stream", "craft", (Invite("keeper", "loom-work",
             "Qiu has her money. I've enough left for a second frame. Will you teach me to "
             "weave two families' names without crossing the threads?", "Lin"),),
             requires=(Experience(repay, "success"),)),
    ), first=dawn + 38, reason="The keeper alone may offer a place at the loom.")
    c.intervals.begin("watch", "keeper", dawn + 60, activity="Thread the name loom.",
                      limits="Stay in the weaving hall.", interrupt_for="Someone asks for work.")
    return c


def silk_tide(*, rain=False):
    c = before_market(rain=rain)
    if c.background.run().due != ("review/request/1",):
        raise RuntimeError("Lin has not reached the weaving hall.")
    c.scenes.pause("keeper", "The first name floats free of the shuttle. For a breath it hangs "
                   "above the river in your grandmother's handwriting. Lin waits by the treadle.",
                   location="Willowwake · The silk tide", company=(("lin", "Lin"),),
                   last="loom-work", awaiting="What do you say or do?")
    return c
