"""XII.17. The pots finish long before the road opens."""

from .chronicle import Chronicle
from .gates import Gate
from .geography import Place
from .identity import Body, Person
from .interiors import Interior
from .routes import Passage
from .workshops import SupplyOrder, Workshop

DAY = 1440
NOTE = "A note of winter rain when the cup fills"


def dawn_basket(*, song=False) -> Chronicle:
    c = Chronicle()
    c.add_world("coast")
    c.add_world("kiln", 3, parent="coast")
    c.atlas.add_place("oven", Place("kiln", "Crane Door above the Red Kiln"))
    c.atlas.add_place("tea", Place("coast", "One Step Tea House"))
    c.people.add_person("potter", Person("Shen Li", occupations=("Cup maker",)),
                        Body("Human", senses=("touch", "hearing", "sight")), place="oven")
    c.people.add_person("singer", Person(
        "Su", occupations=("Voice of the furnace",), origin="A drop of sleet on a hot roof.",
    ), Body("Furnace spirit", senses=("hearing", "heat")), place="oven")
    c.people.add_person("host", Person("Bo", occupations=("Keeper of the One Step",)),
                        Body("Human", senses=("sight", "hearing")), place="tea")
    c.interiors.found("kiln", Interior(
        "oven", "Through the iron crane's beak", "The hearths of the valley",
        spirits=("singer",), contingency="A cold hearth still lets a basket out at dawn.",
    ), founder="singer", reason="Su shaped a valley in the curl of the first steam.")
    c.link("basket", Passage("kiln", "coast", DAY, DAY, 1, payload_limit="One covered basket"))
    c.gates.open("basket", Gate("oven", "tea", ("cargo",), 12, "cup"),
                 reason="The keeper lowers a single basket at first light.")
    c.markets.fund("host", 360, "The tea house has put aside the full price.")
    c.markets.fund("potter", 12, "Saved from the last firing")
    w = c.workshops
    w.open("cups", Workshop(
        "oven", "potter", "White porcelain", "cup", DAY, (("fire", 4),), 12,
        "Four places at the lip of Su's furnace each inner day.",
        "Su grants the shelf for eighteen cups and can sing once over each batch at unpacking. "
        "Cold work needs a separate agreement.",
    ), reason="Tea for the shrine's guests")
    w.supply("cups", 18, source="Two rows of nine thrown cups under wet cloth.")
    w.order("tea", "cups", SupplyOrder(
        "host", "host", "tea", 18, 20, "coast", 2 * DAY,
        "Twenty per accepted cup by draft at the coastal exchange. Keep any broken pieces.",
        effect=NOTE if song else "",
    ))
    c.establish("hinge", "The keeper has hidden a split hinge beneath the new ribbon.")
    c.tell("potter", "tea", "The tea keeper's order, tucked inside yesterday's basket",
           "Eighteen cups in two coastal mornings. " +
           ("All must sing as I pour." if song else "I'll take them plain."))
    c.tell("potter", "gate", "The crane keeper folds the last ribbon",
           "The shrine takes three places every dawn. The rest are yours if the crane can bow.")
    return c


def _fire(c, batch, count):
    w = c.workshops
    run = w.start(batch, "cups", count, reason="Bo's order")
    c.advance(c.reference_duration("kiln", run.line.duration(count)))
    effect = w.sale("tea").order.effect
    w.finish(batch, finding="Every rim clears its neighbour.", effect=effect,
             life=DAY if effect else None)


def _shrine(c):
    c.gates.transfer("basket", 3, unit="cup", cargo="Shrine incense cups",
                     reason="The keeper honours the shrine's prior claim.")


def _handover(c, key, batch, count):
    c.workshops.send(key, "tea", batch, count, gate="basket",
                     reason="Bo lifts the lid on the coast.")
    c.workshops.inspect(key, count, judgement="Bo tests every cup with the first pot of tea.")


def first_load(c: Chronicle):
    """The shrine physically occupies three of twelve places. Bo accepts nine."""
    _fire(c, "first", 12)
    _shrine(c)
    _handover(c, "morning", "first", 9)


def last_six(c: Chronicle):
    """Finish the order with half a coastal day to spare."""
    _fire(c, "last", 6)


def second_load(c: Chronicle):
    """Use the next basket after the wait and any renewal have been resolved."""
    w = c.workshops
    account = w.sale("tea")
    c.harvest._present(account.order.receiver, account.order.destination)
    if (w.batch("first").remaining != 3 or w.batch("last").remaining != 6
            or account.unshipped != 9):
        raise ValueError("repack for the actual stock and outstanding demand")
    effect = account.order.effect
    if effect and any(w.property_of(key) != effect for key in ("first", "last")):
        raise ValueError("Bo requires a note in every cup")
    trip = c.gates.preview("basket", "cargo", 12, unit="cup")
    if trip is None or trip.entry != c.now:
        raise ValueError("the keeper needs a full basket now")
    _shrine(c)
    _handover(c, "held", "first", 3)
    _handover(c, "new", "last", 6)
