"""Local goods and a finite import journey between two visited settlements."""

from dataclasses import dataclass
from random import Random

from .background import Ambition, Haul, Purchase, Reprice, StockStall
from .commerce import Market
from .harvest import Crop
from .identity import Person
from .origin_peoples import KIN, body
from .personality import Goal, Temperament
from .services import Service
from .simulation import After


@dataclass(frozen=True, slots=True)
class _Trade:
    product: str
    price: int
    craft: str
    need: str


# Each entry is one sale unit. The work gives local demand an independent cause.
_TRADES = {
    "orchard": (
        _Trade("Grafting knife sheath", 3, "Grafting tutor", "Protect the pupils' new knives."),
        _Trade("Cake of pear wax", 2, "Pear grower", "Seal the cuts on the winter stock.")),
    "steppe": (
        _Trade("Plaited mane cord", 2, "Tent maker", "Tie down the northern wall of the dye tent."),
        _Trade("Felt stirrup pad", 3, "Horse trainer", "Fit the two youngest remounts.")),
    "tidal": (
        _Trade("Pearl diving weight", 3, "Pearl diver", "Balance a new line for the next ebb."),
        _Trade("Coil of kelp twine", 2, "Net maker", "Knot a finer mesh around the fry beds.")),
    "kiln": (
        _Trade("Glazed wick cup", 2, "Lamp maker", "Finish the lamps for the night school."),
        _Trade("Fireproof clay sleeve", 4, "Flue keeper", "Line the joints of the new chimney.")),
    "heights": (
        _Trade("Bamboo wind vane", 3, "Glider pilot", "Check the updraft on the landing ledge."),
        _Trade("Spool of kite silk", 4, "Kite maker", "Mend the signal kites before dusk.")),
    "forest": (
        _Trade("Bundle of bark paper", 3, "Letter writer", "Copy the dry season petitions."),
        _Trade("Cake of pine resin", 2, "Bowyer", "Bind the horn tips of the practice bows.")),
    "river": (
        _Trade("Reed fish trap", 3, "Ferryman", "Set a trap under each ferry landing."),
        _Trade("Jar of hull pitch", 2, "Boatwright", "Caulk the seams in the mail boat.")),
    "karst": (
        _Trade("Limestone ink slab", 4, "Stone carver", "Rub the names on the weathered tablets."),
        _Trade("Ball of marking chalk", 2, "Cave guide", "Mark the bends beyond the last skylight.")),
}
_SURNAMES = ("Wu", "Song", "Han", "Xu", "Du", "Shen", "Lu", "Tang", "Jiang", "Wei")
_GIVEN = ("Ai", "Mei", "An", "Ning", "Hong", "Rong", "Shuo", "Ling", "Zhi", "Yun")


@dataclass(frozen=True, slots=True)
class Offer:
    """Keeper identifiers and the visible terms of one available sale."""

    stall: str
    vendor: str
    stock: str
    name: str
    price: int
    quantity: int


def offers(c, land):
    """Current local inspection. Do not use to refresh a distant player's memories."""
    return counters(c, land.town, (land.prefix + "/stall", land.prefix + "/imports"))


def counters(c, town, keys):
    rows = []
    for key in keys:
        stock = c.markets._stock.get(key)
        if stock is None:
            continue
        quote = c.services.quote(key)
        service = quote.service
        lot = c.harvest.lot(stock)
        amount = c.harvest.available(stock)
        if service.capacity is not None:
            amount = min(amount, int(service.capacity))
        if (not quote.possible or not amount or service.unit != "copper"
                or quote.total.denominator != 1 or quote.total <= 0
                or service.place != town or lot.place != town
                or c.harvest.crop(lot.crop).name != service.what
                or c.people._owners.get(lot.holder) != service.provider
                or c.atlas.position(lot.holder) != town):
            continue
        rows.append(Offer(key, lot.holder, stock, service.what, int(quote.total), amount))
    return tuple(rows)


def market_view(c, land):
    """Only goods and prices visible at the stalls, never future deliveries."""
    items = [f"{row.name} · {row.quantity} available at {row.price} copper each."
             for row in offers(c, land)]
    return " ".join(items) or "The counters have nothing on offer just now."


def _worker(c, land, key, name, job, rng, *, visiting=None):
    kin = KIN[land.form]
    speech = (land.language,) if not visiting else (land.language, visiting.language)
    person = Person(name, homes=(land.town,), languages=speech, occupations=(job,),
                    communities=(land.prefix + "/locals",))
    shape = body(dict(people=land.form, appearance=rng.choice(kin.appearances)))
    c.people.add_person(key, person, shape, place=visiting.town if visiting else land.town)
    c.longevity.register(key, rng.randint(kin.adult, kin.elder - 1), reason="Market roll.")


def _caravan(c, land, parent, source, name, rng, now):
    """A purchase at the previous town must actually arrive before it can be resold."""
    p = land.prefix
    trader = p + "/trader"
    _worker(c, land, trader, name, "Pack trader", rng, visiting=parent)
    units = min(source.quantity, rng.randint(2, 4))
    # Longer legs cost more at the receiving council's scales.
    toll = 1 + land.minutes // 15
    cost = units * source.price
    delivered = (cost + toll + units - 1) // units
    c.markets.fund(trader, cost + toll + 1, "Trading purse with one copper for the walk home.")
    c.atlas.set_budget(trader, "walk", land.minutes, reason="One loaded trip back from market.")
    rule = Market(land.town, source.name, c.harvest.crop(c.harvest.lot(source.stock).crop).unit,
                  delivered + 1, delivered, delivered + 3, 1, 15)
    c.commerce.open(p + "/exchange", rule, source="Local buyers pay for carriage on this road.")
    c.commerce.stall(p + "/imports", p + "/exchange", trader,
                     terms="Quote the delivered lot by the piece.")
    buy = Purchase(source.stall, source.vendor, source.stock, units, cost, keep=toll + 1)
    # A clerk can weigh only one order at a time, even when several new roads open.
    occupied = {row.at for row in c.background.agenda(place=parent.town)}
    at = now + rng.randint(3, 9)
    while at in occupied:
        at += 1
    c.background.plan(p + "/load", Ambition(trader, parent.town, "Buy a full pack.", (buy,), target=1),
                      first=at, reason="Wait for a turn at the scales.")
    haul = Haul(p + "/road", land.town, land.minutes, stock=f"activity/{p}/load/1",
                crop=c.harvest.lot(source.stock).crop, quantity=units,
                fee=toll, payee=p + "/council", keep=1)
    stages = (
        ("load", "haul", parent.town, haul, land.minutes, "Carry the pack to the town scales."),
        ("haul", "unpack", land.town, StockStall(p + "/imports", f"activity/{p}/haul/1", cover=True),
         2, "Count the pieces before laying them out."),
        ("unpack", "review-price", land.town, Reprice(p + "/imports", "cover"),
         rule.interval, "Review the margin against sales and outstanding bids."),
    )
    for before, key, place, action, delay, reason in stages:
        job = Ambition(trader, place, reason, (action,), target=1)
        c.simulation.follow(p + "/" + key, After(p + "/" + before), job, delay=delay, reason=reason)


def market(c, land, parent=None):
    """Create the local batch once. Only a still-open parent counter can attract a trader."""
    rng = Random(land.seed + "/trade")
    p = land.prefix
    now = c.reading(c.atlas.place(land.town).world)
    source = None
    parent_product = None
    if parent:
        # A sold-out parent batch still identifies the neighbouring craft.
        # Its current availability affects only the import, never the local draw.
        parent_product = c.harvest.crop(parent.prefix + "/stock").name
        source = next((row for row in offers(c, parent) if row.stall == parent.prefix + "/stall"),
                      None)
    trade = rng.choice([item for item in _TRADES[land.biome] if item.product != parent_product])
    size = ("hamlet", "village", "town").index(land.size)
    quantity = 5 + size * 3 + rng.randrange(3)
    price = max(1, trade.price + int(land.minutes >= 18) - int(size == 2))
    names = [surname + " " + rng.choice(_GIVEN) for surname in rng.sample(_SURNAMES, 3)]
    vendor, customer = p + "/vendor", p + "/customer"
    _worker(c, land, vendor, names[0], "Stall keeper", rng)
    _worker(c, land, customer, names[1], trade.craft, rng)
    c.harvest.reap(p + "/stock", Crop(
        trade.product, "piece", land.town, vendor, 1, quantity, names[0], names[0], vendor,
        "Dues paid", "Made locally for the market at " + land.town_name, weight=1))
    c.services.set(p + "/stall", Service(land.town, trade.product, price, provider=vendor),
                   reason="Price for one piece from the current batch.")
    c.markets.bind_stock(p + "/stall", p + "/stock", "The vendor's own goods.")
    needed = 2 + size
    c.markets.fund(customer, needed * price + 1, "A craft worker's materials purse.")
    c.personality.set(customer, Temperament(("craft", "thrift")), reason=trade.need)

    def order(n):
        return Purchase(p + "/stall", vendor, p + "/stock", n, n * price, keep=1)

    c.personality.pursue(p + "/local-order", customer, land.town, (
        Goal(trade.need, "craft", (order(needed),), target=1),
        Goal("Take one piece to test the fit.", "thrift", (order(1),), target=1),
    ), first=now + land.minutes + rng.randint(10, 25), reason="Call at the stall after work.")
    if source:
        _caravan(c, land, parent, source, names[2], rng, now)
