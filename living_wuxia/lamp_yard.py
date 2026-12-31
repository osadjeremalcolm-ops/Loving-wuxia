"""XII.15. How many lamps will keep the drying floor lit?"""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .workshops import Investment, SupplyOrder, Workshop

WEEK = 7 * 1440


def lamp_yard() -> Chronicle:
    c = Chronicle()
    c.add_world("reach")
    c.atlas.add_place("floor", Place(
        "reach", "The North Reed Yard", landmarks=("A reed mat for every window",
                                                     "A bell cast without a tongue"),
    ))
    for key, name, trade in (
        ("partner", "Mo Dan", "Mat weaver and silent partner"),
        ("buyer", "Ji Bi", "Overseer of the counting house"),
        ("tuner", "Ru", "Mender of bells"),
    ):
        c.people.add_person(key, Person(name, occupations=(trade,)),
                            Body("Human", senses=("sight", "hearing")), place="floor")
    c.markets.fund("partner", 120, "The price of twelve woven screens")
    c.markets.fund("buyer", 400, "Lighting allowance issued by the counting house")
    w = c.workshops
    w.open("lamps", Workshop(
        "floor", "yard", "Singing lamps", "lamp", WEEK,
        (("cast", 12), ("glaze", 10), ("tune", 6)), 12,
        "A master tunes each lamp against an empty bell. Two apprentices cast and glaze.",
        "The weavers permit morning smoke if the mats dry clean.",
    ), reason="A clear note warns clerks before their wicks fail.")
    w.invest("lamps", Investment(
        "partner", 120, "One fifth of the summer surplus", "Lose up to the stake",
        "Open the books as the summer nets come down.", "Sell the share first to a weaver.",
    ))
    w.supply("lamps", 12, source="One basket of measured bronze and glaze from the old shed.")
    w.order("clerks", "lamps", SupplyOrder(
        "buyer", "buyer", "floor", 8, 50, "reach", WEEK,
        "Take up to eight sound lamps this week. Replace failures at the yard's expense.",
    ))
    c.establish("ash", "Blue ash from a broken screen in the flue will speckle the new mats.")
    c.tell("partner", "capacity", "The master taps the lip of the bell",
           "I can tune six before the river rises. Ru says she can match me for twenty copper.")
    c.tell("partner", "clerks", "Ji Bi puts eight wick hooks on the floor",
           "Fifty each. Find me a ninth desk and I might take a ninth lamp.")
    c.tell("partner", "floor", "The mat weaver at the door",
           "If the smoke stains this batch, will you buy the screens yourself?")
    return c


def lamp_week(c: Chronicle, *, second=False, bad_firing=False):
    """One possible week. The existing crew's draw and the visitor's wage differ."""
    w = c.workshops
    if c.now or w.blanks("lamps") != 12:
        raise ValueError("start at the counting house order")
    c.markets.pay("yard", "crew", 40, "Agreed weekly draw for the household crew")
    if second:
        c.markets.pay("yard", "tuner", 20, "Ru agrees to work until the river rises.")
        w.retool("lamps", (("cast", 12), ("glaze", 10), ("tune", 12)),
                 means="Ru tunes a second row against a bell on loan from the weavers.",
                 reason="Each tuner has time for six lamps.")
    quantity = 10 if second or bad_firing else 6
    w.start("reed", "lamps", quantity, reason="The clerks need light for the flood accounts.")
    c.advance(WEEK)
    losses = (("glaze", 5),) if bad_firing else ()
    run = w.finish("reed", losses=losses,
                   finding="Five shells crack in the glaze. Save the bronze." if bad_firing
                   else "The bells agree on the pitch of every lamp.")
    count = min(8, run.remaining)
    w.send("desks", "clerks", "reed", count, reason="Ji Bi carries the hooks to the test beam.")
    w.inspect("desks", count, judgement="Each lamp sings while there is still oil in the cup.")
    w.collect("clerks", count * 50, reason="The counting house pays on inspection.")
    return w.sale("clerks")
