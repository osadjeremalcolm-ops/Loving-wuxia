"""A working district on the Reed Sky before anyone chooses a life there."""

from types import MappingProxyType

from .background import Ambition, Haul, Purchase
from .census import Census
from .era_scale import ReedDate, reed_date
from .geography import Place, Route
from .harvest import Crop
from .identity import Body, Community, Person
from .motives import Heard
from .personality import Goal, Temperament
from .services import Service
from .simulation import After


# This roll covers a specific group of residents. Each appears under one trade,
# including residents who divide their time between two family businesses.
HOUSEHOLDS = (("ferry", 144), ("kiln", 72), ("clinic", 24))
PLACES = MappingProxyType({
    "harbour": "Tern Harbour",
    "ferry": "Net Loft",
    "kiln": "Swallow Kiln",
    "clinic": "Rain Cup Dispensary",
    "market": "Bell Market",
    "weir": "Pear Weir",
})
WALKS = MappingProxyType({"ferry": 4, "kiln": 7, "clinic": 5})
_OPENING = reed_date(6 * 60 + 20)
DATE = f"{_OPENING.year} OF · First month, day {_OPENING.day} · Early spring"
HISTORY = ("Before the river changed course, the market bell hung over deep water. "
           "Now the fish sellers hang their scales from its old mooring rings. "
           "Last night's rain took a bite out of the bank at Pear Weir.")


def _shore(c):
    c.add_world("sky", reading=_OPENING.minute)
    c.cosmos.reed_sky("sky")
    c.surface.measure("sky")
    c.history.reed_sky("sky")
    c.atlas.add_place("harbour", Place(
        "sky", PLACES["harbour"], description="A former anchorage inside a bend in the river."))
    for key, detail in (
        ("ferry", "The net racks stand on stilts above the fishing boats."),
        ("kiln", "A line of clay swallows runs along the ridge of the firing shed."),
        ("clinic", "Porcelain cups catch the first drops of rain from a tiled roof."),
        ("market", "Mooring rings as broad as a cartwheel surround the old bronze bell."),
    ):
        c.atlas.add_place(key, Place("sky", PLACES[key], parent="harbour", description=detail))
    c.atlas.add_place("weir", Place(
        "sky", PLACES["weir"], description="The bank keeps the river out of the pear orchards."))
    for site, duration in (*WALKS.items(), ("weir", 18)):
        path = "Bank path" if site == "weir" else "Covered lane above the flood marks"
        for origin, destination in ((site, "market"), ("market", site)):
            c.atlas.add_route(f"{origin}-{destination}", Route(
                origin, destination, duration=duration, description=path))

    c.establish("old-bend", "The river cut a new channel. The bell tower survived on dry land.")
    c.history.record("old-bend", "sky", place="market", ago=417,
                     source="A survey cut into the bell tower's stone footing.")
    c.establish("bank-breach", "Overnight rain carried the outer face of the bank into the river.")
    c.history.record("bank-breach", "sky", place="weir", date=ReedDate(50, None, 5, 23 * 60),
                     source="The last watch on the fifth festival night.")
    c.people.add_community("tern", Community(
        "Tern Harbour", places=("harbour",), languages=("Harbour speech",),
        beginnings="The old anchorage became a market when the channel shifted.",
        sustenance="Fish, fired clay and medicinal plants from the mudflats.",
        learning="Boat crews teach children to hear the river through clay.",
        customs=("River qi makes an unglazed cup hum just before the tide turns.",
                 "At spring fairs children race to silence a humming cup with one finger.",
                 "A visiting cultivator may test roots at the fair. The boat fare buys no lesson."),
    ), reason="Customs shared across the three lanes.")
    c.censuses.record("hearths", "harbour", Census(sum(n for _, n in HOUSEHOLDS)),
                      boundary="The fishing, ceramics and dispensary households of Tern Harbour",
                      meaning="Residents aged 12 to 60 inclusive, counted once by primary household",
                      source="The spring roll of the three trades.")


def _breakfast(c):
    for key, name, home, trade, age in (
        ("su", "Su Lan", "market", "Baker", 42),
        ("wei", "Wei Jin", "weir", "Bank mender", 29),
    ):
        person = Person(name, homes=(home,), languages=("Harbour speech",), occupations=(trade,))
        c.people.add_person(key, person, Body("Human", senses=("sight", "hearing", "touch")),
                            place="market")
        c.longevity.register(key, age, reason="Age at the spring market.")
    c.harvest.reap("buns", Crop("Sesame bun", "bun", "market", "su", 1, 8,
                   "Su Lan", "Su Lan", "Su Lan", "Flour paid for", "First steamer of the day",
                   shelf_life=12 * 60, weight=1))
    c.services.set("bun-stall", Service("market", "Sesame bun", 2, provider="su"),
                   reason="Two coppers for a bun dusted with black sesame.")
    c.markets.bind_stock("bun-stall", "buns", "Only the first steamer is ready.")
    report = "Two people are still packing the bank."
    c.tell("wei", "bank-breach", "The night watch", report)
    c.markets.fund("wei", 4, "Breakfast money for the pair working through the night.")
    c.personality.set("wei", Temperament(("crew",)), reason="Everyone eats before going home.")
    c.personality.pursue("bank-breakfast", "wei", "market", (
        Goal("Buy the two night workers breakfast.", "crew",
             (Purchase("bun-stall", "su", "buns", 2, ceiling=4),),
             requires=(Heard("bank-breach", source="The night watch", statement=report),), target=1),
    ), first=6 * 60 + 32, reason="Wei reaches the front of the queue at 06:32.")
    # Without a purchase there is no package to carry home. A blocked bank
    # path after the sale still leaves the buns in Wei's hands at the market.
    path = c.atlas.route("market-weir")
    c.atlas.set_budget("wei", "walk", path.duration, reason="Enough for the return trip.")
    c.simulation.follow("bank-delivery", After("bank-breakfast"), Ambition(
        "wei", "market", "Bring the buns back to the bank.",
        (Haul("market-weir", "weir", path.duration, stock="activity/bank-breakfast/1",
              crop="buns", quantity=2),), target=1,
    ), delay=path.duration, reason="Wei sets out as soon as Su ties the parcel.")


def district(c):
    """Prepare a fresh campaign. Leave the viewpoint, household and first action open."""
    _shore(c)
    _breakfast(c)
