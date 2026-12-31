"""XIV.1–4, 15. Two riders, a public undertaking and a private purchase."""

from .chronicle import Chronicle
from .courts import Polity
from .districts import PublicFund
from .geography import Place
from .identity import Body, Person
from .institutions import Institution
from .markets import TradeNote


def day_one() -> Chronicle:
    c = Chronicle()
    c.add_world("river")
    c.atlas.add_place("low", Place("river", "Hall of the Second Harvest"))
    c.atlas.add_place("high", Place("river", "Oxhide Granary"))
    for key, name, place in (
        ("king", "King Jian", "low"), ("sister", "Princess Yu", "low"),
        ("keeper", "Keeper Mu", "low"), ("rider", "Hui", "low"),
        ("courier", "Gan", "low"), ("officer", "Wu", "high"),
        ("carpenter", "Old Bee", "high"), ("seller", "Bai", "high"),
        ("miller", "Su", "high"), ("judge", "Judge Yin", "high"),
    ):
        c.people.add_person(key, Person(name), Body("Human", senses=("hearing",)), place=place)
    i = c.institutions
    i.found("valleys", Institution(
        "Kingdom of the Second Harvest", "Hereditary monarchy", "low",
        "Restore seed grain to the flooded lands.", "A share of good harvests",
        "Three valleys", "Two seals open a store. One judge can answer for both."),
        founder="keeper", powers=("appoint", "recognise"),
        reason="Mu accepts the new seal after the waters take the old one.")
    for who, role, powers in (("king", "king", ("crown",)),
                              ("judge", "circuit judge", ("emergency",)),
                              ("officer", "granary officer", ("begin", "purchase", "unseal"))):
        i.grant("valleys", who, role, by="keeper", powers=powers, reason="The hall witnesses.")
    c.courts.charter("valleys", Polity(
        "Each family can ask for seed.", "Mounted clerks ford the high rivers.",
        "A strong melted current can keep a clerk on the bank for a week.",
        "Unbegun personal warrants await confirmation at the change of reign."))
    c.courts.recognise("valleys", "king", by="keeper", reason="The last valley returns its seal.")
    c.letters.write("move", "king", "work", "Move Oxhide Granary to higher ground.",
                    source="A warrant under the king's thumbprint", carrier="rider")
    c.courts.issue("valleys", "move")
    c.markets.fund("carpenter", 12, "A winter of sharpening saws.")
    c.districts.open("granary", PublicFund("high", "officer", "seed grain"))
    c.markets.fund("granary", 80, "Seasonal purchases.")
    return c


def upland_stakes() -> Chronicle:
    """Open on the fourth day. Time zero was breakfast on day one."""
    c = day_one()
    c.advance(1440)
    c.people.set_state("king", "ended", reason="The king died in the seed court.")
    c.courts.recognise("valleys", None, by="keeper", reason="The throne stands empty.")
    c.letters.write("mourning", "keeper", "court", "The king died on the second morning.",
                    source="The black seal", carrier="courier")
    c.advance(2880)
    c.atlas.locate("rider", "high", reason="Three days along the bridle road.")
    c.letters.deliver("move", ("officer", "carpenter"))
    c.tell("carpenter", "timber", "Bai",
           "Twelve now and eighteen on delivery. Shall I put your name in the book?")
    c.tell("carpenter", "work", "Wu", "Leave room for the children. They have a song for him.")
    return c


def morning(c):
    """A possible fifth morning if Old Bee chooses to put his name down."""
    c.institutions.require("valleys", "officer", "purchase")
    if (c.now != 4320 or "carpenter" not in c.letters.recipients("move") or
            c.markets.balance("carpenter") < 12 or c.districts.free("granary") < 60):
        raise ValueError("use the day four opening")
    c.advance(1440)
    c.courts.rely("move", "carpenter", "Drive four stakes. Pay Bai from my own purse.")
    c.markets.advance("beams", TradeNote("carpenter", "seller", 12, 30, "river", 7200,
                                        "Deliver four roof beams to the high field."))
    c.districts.commit("season", "granary", "miller", "seed grain", 60,
                       authority="Wu's ordinary power to purchase seed.")
    c.districts.pay("season", 60, receipt="Su's spring tally.")


def noon(c):
    if c.now != 5760:
        raise ValueError("start at breakfast on the fifth day")
    c.advance(240)
    c.atlas.locate("courier", "high", reason="The funeral rider finally finds the stakes.")
    return c.letters.deliver("mourning", ("carpenter", "officer"))


def succeed(c):
    c.institutions.grant("valleys", "sister", "queen", powers=("crown",), by="keeper",
                         reason="The assembly accepts Yu's petition.")
    c.courts.recognise("valleys", "sister", by="keeper", reason="Three seals return.")
