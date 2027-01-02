"""Urban commissions and a finite consignment between neighbouring capitals."""

from dataclasses import dataclass, replace
from math import ceil
from random import Random
from types import SimpleNamespace

from .background import (Ambition, CheckPassage, Deliver, FinishBatch, Haul, InspectDelivery,
                         Purchase, Reprice, StartBatch, StockStall)
from .commerce import Market
from .harvest import Crop
from .identity import Person, Practice
from .motives import Heard
from .origin_peoples import KIN, body
from .sovereign_lands import DAY
from .services import Service
from .simulation import After
from .wayfarer_trade import offers as _counter_offers
from .workshops import SupplyOrder, Workshop


@dataclass(frozen=True, slots=True)
class _Industry:
    material: str
    price: int
    craft: str
    product: str
    stages: tuple[tuple[str, int], ...]
    buyer: str
    test: str


# One sale unit makes one blank. A city serves its neighbourhood, the seat equips
# public offices and the metropolis supports specialised trades in large runs.
_INDUSTRIES = {
    "city": (
        _Industry("Coil of river brass", 3, "Wire drawer", "Fish basket clasp",
                  (("Draw wire", 8), ("Bend hooks", 4)), "Fish market porter",
                  "Each clasp holds when the lid is pulled."),
        _Industry("Strip of sole leather", 2, "Cobbler", "Cliff boot sole",
                  (("Cut to size", 6), ("Set studs", 2)), "Quarry outfitter",
                  "The studs sit below the welt."),
        _Industry("Cake of indigo", 3, "Dyer", "Blue mourning sash",
                  (("Vat dye", 4), ("Rinse", 8)), "Funeral singer",
                  "The damp cloth leaves no mark on white silk."),
        _Industry("Pearwood block", 2, "Block cutter", "Medicine label stamp",
                  (("Cut the relief", 2), ("Pull proofs", 6)), "Dispensary clerk",
                  "Each impression gives the full dose and warning.")),
    "dynasty": (
        _Industry("Plate of smoke quartz", 5, "Lens grinder", "Eclipse screen",
                  (("Grind faces", 2), ("Mount screens", 4)), "Calendar official",
                  "There are no bright pits in the dark glass."),
        _Industry("Bundle of mulberry sheets", 3, "Paper sizer", "Rainproof route book",
                  (("Oil leaves", 8), ("Stitch spines", 4)), "Courier captain",
                  "The ink stays legible under drops of water."),
        _Industry("Spool of unbleached silk", 4, "Cord twister", "Examination seal cord",
                  (("Twist strands", 8), ("Knot seals", 3)), "Examination steward",
                  "The knot cannot be loosened without breaking a coloured strand.")),
    "kingdom": (
        _Industry("Bar of bell bronze", 4, "Bell founder", "Flood warning bell",
                  (("Cast bells", 4), ("Tune lips", 2)), "Dyke warden",
                  "The note carries across the canal."),
        _Industry("Slab of red soapstone", 3, "Seal carver", "Split warehouse tally",
                  (("Saw halves", 6), ("Carve paired marks", 2)), "Granary registrar",
                  "The cut marks agree only on matching halves."),
        _Industry("Length of cork oak", 3, "Float turner", "Buoy for a night ferry",
                  (("Turn floats", 4), ("Cut lamp sockets", 6)), "Crossing warden",
                  "The wick stays above the ripples with a full cup of oil.")),
    "empire": (
        _Industry("Pair of horn plates", 4, "Saddler", "Relay stirrup",
                  (("Steam horn", 4), ("Bind loops", 3)), "Remount officer",
                  "The loop takes a rider's weight without splitting."),
        _Industry("Bolt of scarlet hemp", 5, "Banner maker", "Garrison standard",
                  (("Cut pennants", 6), ("Sew edging", 2)), "Muster clerk",
                  "The border stays flat in a headwind."),
        _Industry("Strip of black bamboo", 3, "Rule maker", "Tribute measure",
                  (("Straighten wood", 4), ("Engrave marks", 2)), "Weights inspector",
                  "The marks fall exactly on the bronze master rule.")),
    "metropolis": (
        _Industry("Reel of cloud silk", 6, "Loom master", "Breath counting veil",
                  (("Wind bobbins", 9), ("Weave gauges", 4)), "Meditation hall attendant",
                  "The loose threads rise separately on each breath."),
        _Industry("Billet of striped iron", 5, "Swordsmith", "Blunt examination blade",
                  (("Forge blanks", 4), ("Balance hilts", 3)), "Martial examiner",
                  "Each blade balances two fingers from its guard."),
        _Industry("Disc of white jade", 7, "Lapidary", "Meridian teaching wheel",
                  (("Polish faces", 6), ("Inlay paths", 2)), "Physicians' tutor",
                  "The paths are distinct even under a blindfold.")),
}

_FAMILIES = ("Luo", "Xie", "Zhen", "Zhao", "Mu", "Gu", "Fang", "Jin", "Xia", "Dai")
_GIVEN = ("Qiu", "Zhu", "Chun", "Xun", "Yue", "Li", "Wan", "Rui", "Bao", "Jun")


def offers(c, realm, site):
    """Inspect only this city's counters, using the same sale rules as smaller towns."""
    if not site or site not in (realm.city, realm.seat, realm.metropolis):
        return ()
    return _counter_offers(c, SimpleNamespace(prefix=site, town=site))


def trade_view(c, realm, site):
    """Show a public workshop sign and attended counters, never private orders or plans."""
    if not site or site not in (realm.city, realm.seat, realm.metropolis):
        return ""
    line = c.workshops.get(site + "/workshop")
    signs = [f"{line.means} · {line.product}."]
    for row in offers(c, realm, site):
        source = "Imported" if row.stall == site + "/imports" else "Local"
        signs.append(f"{source} · {row.name} · {row.quantity} available at {row.price} copper each.")
    if len(signs) == 1:
        signs.append("The counters have nothing on offer just now.")
    return " ".join(signs)


def _resident(c, realm, site, key, name, job, rng, *, visiting=None):
    kin = KIN[realm.form]
    shape = body(dict(people=realm.form, appearance=rng.choice(kin.appearances)))
    languages = (realm.language,)
    if visiting:
        shape = replace(shape, travel_tags=(*shape.travel_tags, "freight-seal"))
        if visiting.language != realm.language:
            languages += (visiting.language,)
    person = Person(name, homes=(site,), occupations=(job,), languages=languages,
                    citizenship=(realm.name,), familiar_skills=(job,),
                    communities=(realm.prefix + "/citizens",))
    c.people.add_person(key, person, shape, place=visiting.seat if visiting else site)
    c.longevity.register(key, rng.randint(kin.adult, kin.elder - 1), reason="Guild register.")
    c.souls.trace(key, key, basis="Individual entry in the guild roll.")
    c.people.set_practice(key, job, Practice(True, available=True), reason="Guild licence.")
    c.progression.establish(key, 0, basis="Conventional guild training.")


def _follow(c, key, cause, who, site, action, delay, reason):
    job = Ambition(who, site, reason, (action,), target=1)
    c.simulation.follow(key, cause, job, delay=delay, reason=reason)


def _commission(c, realm, site, industry, size, rng, names, now):
    """The workshop buys from the same stock a player or export house can exhaust."""
    vendor, maker, buyer = site + "/vendor", site + "/maker", site + "/buyer"
    for who, job in ((vendor, "Materials broker"), (maker, industry.craft), (buyer, industry.buyer)):
        _resident(c, realm, site, who, next(names), job, rng)

    stock, stall = site + "/stock", site + "/stall"
    n, price = 4 + 2 * size, industry.price
    total = n * 3 + rng.randrange(4)
    supplier = c.people.person(vendor).name
    c.harvest.reap(stock, Crop(industry.material, "piece", site, vendor, 1, total,
                              supplier, supplier, vendor, "Dues paid",
                              "From the guild stores of " + realm.name, weight=1))
    c.services.set(stall, Service(site, industry.material, price, provider=vendor),
                   reason="One blank's worth of material.")
    c.markets.bind_stock(stall, stock, "Counted in the broker's shop.")

    shop, contract = site + "/workshop", site + "/commission"
    world = c.atlas.place(site).world
    line = Workshop(site, maker, industry.product, "piece", 60, industry.stages, n,
                    industry.craft + "'s workshop", "The proprietor owns the tools and output.")
    c.workshops.open(shop, line, reason="Guild licence for a single production line.")
    terms = SupplyOrder(buyer, buyer, site, n, price + 2, world, now + DAY // 2, industry.test)
    c.workshops.order(contract, shop, terms)
    c.markets.fund(maker, n * price + 1, "Materials purse and a copper for lunch.")
    c.markets.fund(buyer, n * terms.price, "Funds set aside for the commission.")

    at = now + rng.randint(25, 45)
    order = Purchase(stall, vendor, stock, n, n * price, keep=1)
    c.background.plan(site + "/order", Ambition(maker, site, "Buy blanks.", (order,), target=1),
                      first=at, reason="Bring materials to the shop after the first buyers leave.")
    shift = ceil(line.duration(n))
    batch = f"activity/{site}/begin/1"
    start = StartBatch(shop, f"activity/{site}/order/1", stock, n, order=contract)
    finish = FinishBatch(shop, batch, industry.test, shift)
    _follow(c, site + "/begin", After(site + "/order"), maker, site, start, 5,
            "Count out the purchased blanks.")
    _follow(c, site + "/finish", After(site + "/begin"), maker, site, finish, shift,
            "Complete the run at the slower bench's pace.")
    _follow(c, site + "/deliver", After(site + "/finish"), maker, site,
            Deliver(contract, batch, n), 5, "Set aside the order for collection.")
    # The buyer has their own appointment. They cannot see the maker's decisions.
    inspect = InspectDelivery(contract, f"activity/{site}/deliver/1", n, industry.test,
                              n * terms.price)
    visit = Ambition(buyer, site, "Inspect the delivery and pay.", (inspect,), target=1)
    c.background.plan(site + "/collect", visit, first=at + shift + 20,
                      reason="Return at the agreed hour with payment.")


def _freight(c, realm, parent, source, rng, name, now):
    p, site = realm.prefix, realm.seat
    trader, route = p + "/trader", p + "/freight"
    _resident(c, realm, site, trader, name, "Bonded carrier", rng, visiting=parent)
    units = min(source.quantity, rng.randint(3, 6))
    duration = realm.freight_minutes
    duty = 1 + (duration + DAY - 1) // DAY
    cost = units * source.price
    landed = (cost + duty + units - 1) // units
    c.markets.fund(trader, cost + duty + 1, "Carriage purse with one copper kept in reserve.")
    c.atlas.set_budget(trader, "walk", duration, reason="One loaded journey to the home capital.")
    crop = c.harvest.lot(source.stock).crop
    rule = Market(site, source.name, c.harvest.crop(crop).unit, landed + 1, landed, landed + 3, 1, 60)
    c.commerce.open(p + "/exchange", rule, source="Cost at origin plus the receiving court's duty.")
    c.commerce.stall(site + "/imports", p + "/exchange", trader,
                     terms="The carrier sells from the landed consignment.")

    check = CheckPassage(route, p + "/freight-board", "Freight office")
    at = now + rng.randint(4, 9)
    occupied = {row.at for row in c.background.agenda(place=parent.seat)}
    while at in occupied:
        at += 1
    read = Ambition(trader, parent.seat, "Read the customs board.", (check,), target=1)
    c.background.plan(p + "/check", read, first=at, reason="Check that the crossing runs on time.")
    clear = Heard(check.subject, source=check.source, statement=check.statement(False))
    buy = Purchase(source.stall, source.vendor, source.stock, units, cost, keep=duty + 1)
    _follow(c, p + "/load", After(p + "/check", heard=clear), trader, parent.seat, buy,
            0, "Pay the broker only on a clear posting.")
    haul = Haul(route, site, duration, stock=f"activity/{p}/load/1", crop=crop, quantity=units,
                fee=duty, payee=p + "/court", keep=1)
    _follow(c, p + "/haul", After(p + "/load"), trader, parent.seat, haul, duration,
            "Carry the goods across the border and pay duty on arrival.")
    unpack = StockStall(site + "/imports", f"activity/{p}/haul/1", cover=True)
    _follow(c, p + "/unpack", After(p + "/haul"), trader, site, unpack, 5,
            "Open the bales at the capital scales.")
    _follow(c, p + "/review-price", After(p + "/unpack"), trader, site,
            Reprice(site + "/imports", "cover"), rule.interval,
            "Review bids without selling below landed cost.")


def commerce(c, realm, parent=None):
    """Open the urban counters once. A sold-out neighbour still has a distinct craft."""
    rng = Random(realm.seed + "/commerce")
    now = c.reading(c.atlas.place(realm.seat).world)
    names = (f"{surname} {rng.choice(_GIVEN)}" for surname in rng.sample(_FAMILIES, len(_FAMILIES)))
    neighbour = c.harvest.crop(parent.seat + "/stock").name if parent else None
    for size, role in enumerate(("city", "seat", "metropolis")):
        site = getattr(realm, role)
        if site:
            pool = _INDUSTRIES[realm.kind if role == "seat" else role]
            industry = rng.choice([i for i in pool if i.material != neighbour])
            _commission(c, realm, site, industry, size, rng, names, now)
            if c.economy.keys():
                from .living_world import landing
                landing(c, realm, site, size)
    if parent:
        source = next((row for row in offers(c, parent, parent.seat)
                       if row.stall == parent.seat + "/stall"), None)
        if source:
            _freight(c, realm, parent, source, rng, next(names), now)
