"""XII.1–2. The same rent in a month with five fewer boats."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Community, Person
from .services import Service


def rain_wages(days: int = 15) -> Chronicle:
    """Open at reckoning, after the household's routine expenses were met."""
    if type(days) is not int or not 15 <= days <= 30:
        raise ValueError("this opening needs enough paid work to cover routine costs")
    c = Chronicle()
    c.add_world("reach")
    c.atlas.add_place("landing", Place("reach", "White Ox Landing"))
    c.people.add_community("pot", Community("House of the Shared Ladle", places=("landing",),
                                          households="Grandmother Tan, Yi and little Plum"),
                           reason="All three eat from the same pot.")
    for who, name, job in (("porter", "Yi", "Porter"), ("ama", "Tan", "Retired dyer"),
                           ("plum", "Plum", "Errand runner"), ("aunt", "Lou", "Rice seller")):
        c.people.add_person(who, Person(name, occupations=(job,)), Body("Human"), place="landing")
    c.households.recognise("pot", "porter", "ama", "grandchild", evidence="The dye register")
    c.households.owe("roof", "pot", "aunt", 60, unit="copper", terms="Due after the last boat.",
                     evidence="Lou paid for a roof patch when the tiles blew off.")
    for key, what, amount, terms in (
            ("bread", "Millet cake", 1, "Hot from the plate"),
            ("grain", "Ten daily portions", 20, "Uncooked grain"),
            ("room", "Month in a room", 180, "Paid in advance, shared stove"),
            ("carry", "Porter", 40, "Full paid day, no retainer")):
        c.services.set(key, Service("landing", what, amount, terms=terms),
                       reason="Willowwake prices still hold on this side of the water.")
    m = c.markets
    m.fund("dock", 1200, "The hiring chest opens with thirty days of wages.")
    m.pay("dock", "pot", days * 40, f"Yi's {days} paid days this month")
    m.pay("pot", "aunt", 180, "Ninety daily grain portions")
    m.pay("pot", "landlord", 180, "Next month's room")
    m.pay("pot", "cook", 180, "Vegetables, oil, salt and fuel")
    m.pay("pot", "street", 50, "Thread, soap, lamp wick and other small costs")
    c.establish("stove", "The landlord has set aside a second room's rent for a stove repair.")
    c.tell("porter", "work", "Hiring board",
           "Rain took five days off the tally." if days == 15 else f"{days} paid days this month.")
    c.tell("porter", "book", "Grandmother Tan",
           f"There's {m.balance('pot')} in the pot. We owe Lou sixty. Will you take it round?")
    c.tell("porter", "offer", "Plum",
           "She's got those heavy sacks by the stairs again. Ask if she wants a hand.")
    return c
