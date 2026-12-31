"""XII.4. One cargo travels on an escort manifest and becomes local stock on delivery."""

from .chronicle import Chronicle
from .escorts import Escort
from .geography import Place, Route
from .harvest import Crop
from .identity import Body, Person
from .services import Service


def wet_silk() -> Chronicle:
    c = Chronicle()
    c.add_world("reach")
    c.atlas.add_place("steps", Place("reach", "Mulberry Steps"))
    c.atlas.add_place("quay", Place("reach", "Willowwake Silk Landing"))
    c.atlas.add_route("tow", Route("steps", "quay", duration=240, capacity=20))
    for who, name, where in (("factor", "Lin", "steps"), ("buyer", "Su", "quay"),
                             ("liner", "Deng", "quay")):
        c.people.add_person(who, Person(name), Body("Human"), place=where)
    m = c.markets
    m.fund("factor", 1720, "The proceeds of two winter runs")
    m.fund("buyer", 1800, "The inn's screens need replacing")
    m.fund("liner", 90, "Deng's workshop purse")
    m.pay("factor", "weaver", 1600, "Twenty bolts of plain lining silk at eighty")
    m.pay("factor", "carter", 60, "Carriage along the towpath")
    m.pay("factor", "porter", 40, "Wrapping and handling")
    e = c.escorts
    manifest = {f"bolt{i}": "dry" for i in range(20)}
    e.open("run", Escort("factor", "steps", "quay", 600, ("factor",), ("tow",),
                         losses="Lin carries the risk of rain."), manifest)
    trip = e.plan("run", "factor", manifest.keys())
    e.travel("run", "factor", manifest.keys(), trip.legs[0])
    for key in ("bolt0", "bolt1"):
        e.inspect("run", key, condition="stained", source="The bottom of the cart got wet.")
    e.deliver("run", "factor", manifest.keys(), evidence="Lin counts the load into the stall.")
    m.pay("factor", "quay", 20, "Stall dues")
    for grade, price in (("dry", 100), ("stained", 45)):
        count = sum(e.cargo("run", k).condition == grade for k in manifest)
        description = f"{grade} lining silk"
        c.harvest.reap(grade, Crop(description, "bolt", "quay", "factor", 1, count,
                                  "Mulberry Steps", "Village weavers", "factor",
                                  "Paid up", "Lin holds the quay receipt."))
        c.services.set(grade, Service("quay", description, price, provider="factor"),
                       reason="Lin's two local offers after sorting the load")
        m.bind_stock(grade, grade, "This shipment alone is on the stall.")
    c.establish("use", "Deng wants the silk for lining the coffins of two paper emperors.")
    c.tell("factor", "condition", "Your tally", "Eighteen dry, two stained bolts. All dues paid.")
    c.tell("factor", "inn", "Su", "A hundred apiece for every clean length.")
    c.tell("factor", "marks", "Deng",
           "Those two with the tide marks. Forty-five each, if you'll keep my name off the bill.")
    return c
