"""XII.5. An opening bid, two interests and the possibility of a third claim."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .markets import Listing, Ware


def mourning_jar() -> Chronicle:
    c = Chronicle()
    c.add_world("reach")
    c.atlas.add_place("hall", Place("reach", "Dry Moon saleroom"))
    for who, name in (("owner", "Mistress Luo"), ("clerk", "Pine Needle"),
                      ("healer", "Wen"), ("collector", "Lord Chai"), ("niece", "Hua")):
        c.people.add_person(who, Person(name), Body("Human"), place="hall")
    m = c.markets
    m.register("moon", Ware("Jar of the four moons", "Seal intact, fine glaze",
                            "hall", "owner", "owner"), "Luo has the warehouse warrant.")
    m.fund("collector", 400, "Chai's monthly allowance for the private collection")
    m.fund("healer", 330, "Wen's dispensary purse")
    m.consign("moon", Listing("clerk", 220, 20, "Turn the jar without lifting the lid. "
                              "Cash and immediate handover under the warehouse warrant.",
                              deposit=40))
    m.bid("moon", "collector", 260, 300, "A folded slip passed to the clerk")
    c.establish("seal", "The four crescents record the family matriarch's last winter at home.")
    c.tell("niece", "seal", "An old drawing", "Your grandmother's winter mark is under the glaze.")
    c.tell("healer", "terms", "Pine Needle",
           "A deposit of 40. Minimum 220. You may turn the jar, but the seal stays on.")
    c.tell("healer", "contents", "Your assistant",
           "I smell crushed snow lotus. It might be coming from the lid.")
    c.tell("healer", "bidder", "Lord Chai",
           "If you win it, will you let me pay to have the lid lifted whole?")
    return c
