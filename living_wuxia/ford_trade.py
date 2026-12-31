"""Warm Ford's two harvests, bonded loft and toll accounts. All prices are local."""

from dataclasses import dataclass
from fractions import Fraction

from .cosmology import WorldProfile
from .districts import PublicFund
from .era_scale import YEAR
from .ford_school import SchoolYear, school_year
from .ford_war import WarYear, campaign
from .gates import Gate
from .geography import Place
from .harvest import Crop, Store
from .identity import Body, Person
from .inner_trade import InnerFarm, export, pick
from .interiors import Interior
from .routes import Passage


PURSE = 120_000
KITCHEN = 2_300
GRANARY = "ford loft"
FUND = "ferry dues"
ACCOUNTS = ("grain boats", "growers", FUND, "diggers", "warehouse")
FARM = InnerFarm("chestnuts", Crop(
    "Bread chestnuts", "daily portion", "grove", "wren", 10, 60, "The grafting circle",
    "The tree households", "The orchard council", "Winter meals and next planting",
    "Wren weighs the fruit"), 2 * YEAR, 150, 50, km2_per_bed=Fraction(1, 100))


@dataclass(frozen=True, slots=True)
class FordYear:
    year: int
    terraces: int
    harvest: int
    imported: int
    drawn: int
    stored: int
    reserve: int
    shortfall: int
    war: WarYear | None
    school: SchoolYear
    sold: int
    relief: int
    receipts: int
    treasury: int


def open_trade(c, *, wide, stores):
    """A council-owned two-year orchard. Its inward calendar runs twice as fast."""
    c.people.add_person("yuan", Person("Yuan of the Branch", homes=("ford",)),
                        Body("Human"), place="ford")
    c.progression.establish("yuan", 6, basis="A living grove survives the closing of its gate.")
    c.practitioners.track("middle-reach", "yuan", martial=False, source="The orchard compact")
    c.longevity.register("yuan", 430, reason="Branch register")
    c.add_world("burr", 2, parent="sky")
    c.atlas.add_place("grove", Place("burr", "The orchard inside a chestnut burr"))
    c.people.add_person("wren", Person("Wren", homes=("grove",)), Body("World Spirit"),
                        place="grove")
    c.longevity.register("wren", 87, reason="First flowering of the witness tree")
    c.interiors.found("burr", Interior("grove", "Two hooked spines", "The warm spring",
                                      spirits=("wren",),
                                      renewal="The spring feeds two turns of the wheel per outer year."),
                      founder="yuan", reason="A lasting wood")
    c.cosmos.chart("burr", WorldProfile("The Burr", "Yuan's branch", "Warm spring"),
                   parent="sky", reason="The spring feeds the wood.")
    c.inner_worlds.survey("burr", 1, plots={"grove": Fraction(1, 10)},
                          evidence="Ten measured hectares under graft.")
    c.inner_worlds.plant(FARM, evidence="A two-year crop in every grove")
    c.link("husk", Passage("burr", "sky", first_opening=YEAR, period=YEAR, opening_duration=1))
    c.gates.open("husk", Gate("grove", "ford", ("cargo",), capacity=400 if wide else 100,
                              unit="daily portion"), reason="The council votes an annual share.")
    c.markets.fund("grain boats", PURSE, "The buying houses pool their working capital.")
    c.districts.open(FUND, PublicFund("ford", "Ford council"))
    if stores:
        c.harvest.set_store(GRANARY, Store("ford", "Cold raised floor", weight_limit=1350),
                            reason="Three racks of 450 measures")


def _chestnuts(c, year, steward):
    h = c.harvest
    farm = c.inner_worlds.farm(FARM.key)
    source = pick(c, farm, evidence="Ten crews bring in the second autumn crop.")
    h.use(source + " residents", farm.residents, reason="Orchard winter meals")
    h.use(source + " seed", farm.seed, reason="Sow the new beds")
    amount = min(h.available(source), c.gates.get("husk").capacity)
    key = f"bread-{year}"
    export(c, farm, source, key, amount, gate="husk", recipient=steward,
           evidence="The council releases the agreed share.")
    if h.available(source):
        h.use(source, h.available(source), reason="Fruit left behind feeds the grove herds.")
    delivery = h.receive(key)
    if year == 240:
        h.allocate(key, "last-load", 80, holder=steward, reason="East kitchen's share at the pier")
    h.use(key, h.available(key), reason="The ferry kitchen serves chestnut bread.")
    return delivery.quantity


def _spend(c, key, recipient, amount, work):
    d = c.districts
    d.commit(key, FUND, recipient, work, amount, authority="The Warm Ford council")
    d.pay(key, amount, receipt=work)


def _irrigation(c, year):
    # Three excavations, each financed entirely by earlier tolls. Every signed
    # receipt corresponds to one working terrace in the following season.
    built = len(c.markets.entries("diggers"))
    if built < 3 and c.districts.free(FUND) >= 1800:
        _spend(c, f"cut-{year}", "diggers", 1800, "Bring the next terrace under irrigation")
    return built


def _draw(c, year, urgent, limit):
    h = c.harvest
    drawn = reserve = 0
    for old in range(max(1, year - 3), year):
        key = f"rack-{old}"
        try:
            lot = h.lot(key)
        except KeyError:
            continue
        reserve += lot.quantity
        # Rotate the oldest stock at three years. Release younger stock in
        # war or crop failure up to the amount authorised by the council.
        if drawn < limit and lot.quantity and (urgent or old == year - 3):
            n = min(lot.quantity, limit - drawn)
            h.use(key, n, reason="Oldest dry grain goes to the ferry kitchens first")
            drawn += n
    return drawn, reserve


def season(c, year, steward, *, tutor, yield_per_plot, war, stores, emergency=False):
    """One accounting season. The harvest is the ford's assessed share of each plot."""
    imported = _chestnuts(c, year, steward)
    # The first four plots lie above the enemy's camp during each war.
    plots = 20 + _irrigation(c, year) - (4 if war else 0)
    h = c.harvest
    grain = f"millet-{year}"
    harvest = h.reap(grain, Crop(
        "Steam millet", "daily portion", "ford", steward, plots, yield_per_plot,
        "Terrace households", "The water crews", "The ford compact", "The ferry kitchens",
        "The sworn measure", shelf_life=4 * YEAR, weight=1)).quantity
    urgent = war or harvest + imported < KITCHEN
    limit = max(450, KITCHEN - harvest - imported) if emergency else 450
    drawn, reserve = _draw(c, year, urgent, limit) if stores else (0, 0)
    if drawn > 450:
        c.establish(f"extra-ration-{year}", f"The council released {drawn - 450} extra portions.")
        c.history.record(f"extra-ration-{year}", "sky", place="ford", source="Kitchen petition")
    owed = KITCHEN - drawn - imported
    h.use(grain, min(harvest, owed), reason="The kitchen's annual share of millet")
    shortfall = max(0, owed - harvest)
    levy = campaign(c, year, grain=grain, steward=steward, tutor=tutor) if war else None
    stored = 0
    if stores and not war:
        stored = min(450, h.available(grain), 1350 - reserve + drawn)
        if stored:
            rack = f"rack-{year}"
            h.allocate(grain, rack, stored, holder="yuan", reason="Set aside the winter share")
            h.stow(rack, GRANARY, reason="Store on the raised floor")
    # Each offered place needs a surety of 180 portions in hand. Only the
    # admission feast is consumed. Ordinary terms are supported by ferry work.
    school = school_year(c, year, tutor=tutor, places=min(6, h.available(grain) // 180))
    if school.admitted:
        h.use(grain, 20 * school.admitted, reason="Millet cakes for the incoming class")
    remaining = h.available(grain)
    loads = 0 if levy and levy.closed else remaining // 10
    receipts = loads + min(loads, 60)
    if loads:
        h.use(grain, 10 * loads, reason="Delivered in ten-portion sacks to the grain boats")
        m = c.markets
        m.pay("grain boats", "growers", receipts, "The first sixty sacks earn a second copper.")
        if receipts >= 3:
            c.districts.collect(FUND, "growers", receipts // 3, basis="One third in ferry dues")
    relief = h.available(grain)
    if relief:
        h.use(grain, relief, reason="Distribute the unsold balance to neighbouring households")
    if stores and c.districts.free(FUND) >= 3:
        _spend(c, f"rack-care-{year}", "warehouse", 3, "Seal cracks in the raised floor")
    return FordYear(year, plots, harvest, imported, drawn, stored, reserve + stored - drawn,
                    shortfall, levy, school, 10 * loads, relief, receipts, c.districts.free(FUND))
