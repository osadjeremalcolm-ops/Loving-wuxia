"""The Long Meridian. Draw one country at a time from a continental roll."""

from dataclasses import dataclass
from random import Random

from .census import Census
from .continents import TIERS
from .demography import (CONTINENT_TOTALS, HABITATS, WORLD_TOTAL, apportion, polity_bands,
                         settlement_bands)
from .geography import Place, Route, label
from .origin_peoples import KIN
from .realm_map import REED_SKY

DAY = 24 * 60
CONTINENT = "long-meridian"
_GREATER = next(t for t in TIERS if t.key == "greater")
_SOURCE = "Opening survey of the Long Meridian · usual residents"
# Polity band, capital band, millions of residents, thousands of km²,
# millions at the seat, share of residents who cultivate in the hinterland.
_SCALE = {
    "kingdom": ("Great kingdom", "Great city", (80, 270), (1500, 9500), (6, 19), 8),
    "dynasty": ("Imperial dynasty", "Metropolis", (480, 2650), (9000, 92000), (24, 94), 16),
    "empire": ("Great empire", "Imperial metropolis", (4800, 27000), (85000, 900000), (120, 460), 31),
}
_NEAR = {0: "kingdom", 1: "dynasty", 2: "empire", -1: "empire", -2: "dynasty"}
_COLOURS = ("Azure", "White", "Red", "Hollow", "Jade", "Silver", "Seven", "Sleeping",
            "Winter", "Cinnabar", "Bronze", "Wild", "Ink", "Yellow", "Twin", "Night")
_SIGNS = ("Gourd", "Pine", "Ibis", "Cloud", "Sword", "Star", "Reed", "Lotus",
          "Kite", "Wren", "Tiger", "Gate", "Snow", "Orchid", "Pearl", "Crane")
_STREETS = (
    ("Lantern Quay", "Fishers trade the light caught in their nets to the night ferries."),
    ("Rain Steps", "On each landing a potter has tuned a different jar to the rain."),
    ("Pilgrim Ford", "Ferry crews let a passenger pay the river with a song."),
    ("Mulberry Ward", "Weavers unroll last year's flood marks down the dyke."),
    ("Drum Bridge", "A drum under the span sounds for every laden cart that crosses."),
)
_SEATS = (
    ("Mirror Court", "Clerks hang the day's petitions face down above a reflecting pool."),
    ("Oath Terrace", "Even at noon the shadow of a broken oath pillar falls across the stairs."),
    ("Vermilion Hall", "A bell rings once for every village excused the grain levy."),
    ("West of Heaven", "A procession of paper horses carries the names of the frontier dead."),
)
_CENTRES = (
    ("Nine Ascents", "Swords rise from the valley in schools, each keeping its master's rhythm."),
    ("Sea of Cauldrons", "Apprentices catch the dew from a roof of interlocking pill furnaces."),
    ("Mountain of Letters", "Every terrace carries a single brush stroke of the mountain's sutra."),
)


@dataclass(frozen=True, slots=True)
class Nation:
    """Founding figures. Later migrations, changes of office and prices have their own records."""

    index: int
    seed: str
    kind: str
    name: str
    language: str
    form: str
    population: int
    area: int
    provincial: int
    capital: int
    centre: int
    city_name: str
    seat_name: str
    centre_name: str
    freight_minutes: int
    crossing: int

    @property
    def prefix(self):
        return f"nation/{self.index}"

    @property
    def territory(self):
        return self.prefix + "/territory"

    @property
    def city(self):
        return self.prefix + "/city"

    @property
    def seat(self):
        return self.prefix + "/seat"

    @property
    def metropolis(self):
        return self.prefix + "/metropolis" if self.kind == "empire" else None

    @property
    def sites(self):
        return (self.city, self.seat) + ((self.metropolis,) if self.metropolis else ())

    @property
    def inland(self):
        return self.index - (1 if self.index > 0 else -1) if self.index else None

    def validate(self, world):
        for value in (self.language, self.name, self.city_name, self.seat_name):
            label(value)
        if self.metropolis:
            label(self.centre_name)
        polity, seat = _SCALE[self.kind][:2]
        if (any(type(n) is not int for n in (self.index, self.population, self.area, self.provincial,
                                             self.capital, self.centre, self.freight_minutes, self.crossing))
                or self.seed != world + "/" + self.prefix or self.form not in KIN
                or _NEAR.get(self.index, self.kind) != self.kind
                or polity not in polity_bands(self.population, self.area)
                or "Established city" not in settlement_bands(self.provincial)
                or seat not in settlement_bands(self.capital)
                or (self.metropolis and "Grand cultivation city" not in settlement_bands(self.centre))
                or (not self.metropolis and (self.centre or self.centre_name))
                or self.provincial + self.capital + self.centre >= self.population
                or not 1440 <= self.crossing < self.freight_minutes <= 5760):
            raise ValueError("invalid country or settlement scale")


def generate(world, index, language):
    seed = f"{world}/nation/{index}"
    rng = Random(seed)
    kind = _NEAR.get(index, rng.choice(("kingdom", "dynasty", "kingdom", "dynasty", "empire")))
    _, _, population, area, capital, _ = _SCALE[kind]
    # A seeded odd stride visits every pair once before the next circuit.
    # Finding a country by a different route must never change its name.
    names = Random(world + "/standard")
    circuit, pos = divmod(index * 2 if index >= 0 else -2 * index - 1, 256)
    pos = (names.randrange(256) + pos * names.randrange(1, 256, 2)) % 256
    sign = _COLOURS[pos // 16] + " " + _SIGNS[pos % 16]
    if circuit:
        sign += f" of Circuit {circuit + 1}"
    city, seat = rng.choice(_STREETS)[0], rng.choice(_SEATS)[0]
    centre = rng.choice(_CENTRES)[0] if kind == "empire" else ""
    return Nation(index, seed, kind, sign + " " + kind.title(), language, rng.choice(tuple(KIN)),
                  rng.randint(*population) * 1_000_000, rng.randint(*area) * 1000,
                  rng.randint(260_000, 990_000), rng.randint(*capital) * 1_000_000,
                  rng.randint(540, 1680) * 1_000_000 if centre else 0,
                  sign + " " + city, sign + " " + seat, sign + " " + centre if centre else "",
                  rng.randint(52, 96) * 60, rng.randint(24, 46) * 60)


def _include(c, series, place, number, parent, *, regional=False, city=False):
    c.censuses.record(series, place, Census(number), boundary=c.atlas.place(place).name + " · " + series,
                      meaning="Usual residents, one per independent person", source=_SOURCE)
    c.population.link(series, parent, settlements=1 if city else None, regional=regional, source=_SOURCE)


def resident_rolls(c):
    """Use one Reed Sky count, whether play first names a country or a local district."""
    try:
        root = c.population.root("sky")
    except KeyError:
        root = "reed-sky"
        if root not in c.atlas._places:
            c.atlas.add_place(root, Place("sky", "Reed Sky"))
        _include(c, root, root, WORLD_TOTAL, None)
        for key, number in HABITATS.items():
            _include(c, key, root, number, root)
        for key, number in CONTINENT_TOTALS.items():
            _include(c, key, root, number, "continental")
    if c.population.path("greater") != ("greater", "continental", root):
        raise ValueError("the continental survey requires the greater continent roll")


def continent(c):
    resident_rolls(c)
    if CONTINENT in c.atlas._places:
        if (c.regions.get(CONTINENT).tier != "greater" or c.atlas.place(CONTINENT).name != "Long Meridian"
                or c.population.membership(CONTINENT).parent != "greater"):
            raise ValueError("the Long Meridian survey conflicts with the current map")
        return
    c.atlas.add_place(CONTINENT, Place("sky", "Long Meridian"))
    c.regions.register(CONTINENT, "greater", _GREATER.average_km2, reason=_SOURCE)
    _include(c, CONTINENT, CONTINENT, CONTINENT_TOTALS["greater"] // _GREATER.count,
             "greater", regional=True)


def _ranks(number, percent):
    return tuple(apportion(number * percent // 100, {str(i): n for i, n in enumerate(REED_SKY)}).values())


def settle(c, realm):
    p = realm.prefix
    c.atlas.add_place(realm.territory, Place("sky", realm.name, parent=CONTINENT))
    _include(c, p + "/residents", realm.territory, realm.population, CONTINENT)
    weights = {key: 7 if key == realm.form else 1 for key in KIN}
    for site, name, number, sights in zip(
        realm.sites, (realm.city_name, realm.seat_name, realm.centre_name),
        (realm.provincial, realm.capital, realm.centre), (_STREETS, _SEATS, _CENTRES),
    ):
        description = next(words for suffix, words in sights if name.endswith(suffix))
        c.atlas.add_place(site, Place("sky", name, parent=realm.territory, description=description))
        roll = site + "/residents"
        _include(c, roll, site, number, p + "/residents", city=True)
        c.population.partition(roll, "forms", apportion(number, weights), source=_SOURCE)
        c.markets.fund(site + "/bureau", 120, "Opening appropriation for casual shifts.")


def classify(c, realm):
    """Reserve places for actual teachers even where a proportional estimate gives zero."""
    rate = _SCALE[realm.kind][-1]
    ordinary = realm.population - realm.provincial - realm.capital - realm.centre
    counts = [_ranks(ordinary, rate)]
    for site, percent in zip(realm.sites, (12, rate + 6, 58)):
        roll = site + "/residents"
        named = sorted(c.people.residents(site))
        number = c.population.report(roll).residents.low
        ranks = list(_ranks(number - len(named), percent))
        for person in named:
            rank = c.progression.get(person).rank
            if rank:
                ranks[rank - 1] += 1
        counts.append(ranks)
        c.practitioners.classify(roll, ranks, source=_SOURCE)
        for person in named:
            c.practitioners.track(roll, person, martial=False, source=_SOURCE)
    c.practitioners.classify(realm.prefix + "/residents", tuple(map(sum, zip(*counts))), source=_SOURCE)


def service(src, dest, time, hours, mode, description):
    return Route(src, dest, mode=mode, duration=time, period=DAY,
                 departures=tuple(h * 60 for h in hours), capacity=6, description=description)


def lines(realm, parent):
    """The inward and outward passenger boats share a border with bonded freight."""
    p = realm.prefix
    for key, src, dest in (("/capital", realm.city, realm.seat), ("/province", realm.seat, realm.city)):
        yield p + key, service(src, dest, 300, (6, 12, 18), "barge", "Provincial sky barge")
    if realm.metropolis:
        for key, src, dest in (("/ascent", realm.seat, realm.metropolis),
                               ("/descent", realm.metropolis, realm.seat)):
            yield p + key, service(src, dest, 660, (5, 17), "sword", "Sect sword convoy")
    if parent:
        for key, src, dest in (("/outward", parent.seat, realm.seat), ("/inward", realm.seat, parent.seat)):
            yield p + key, service(src, dest, realm.crossing, (8,), "ferry", "Continental cloud ferry")
        yield p + "/freight", Route(parent.seat, realm.seat, mode="walk", duration=realm.freight_minutes,
                                    capacity=24, requires=("freight-seal",), description="Bonded freight")


def feeder(land, hub):
    yield land.prefix + "/relay", service(land.town, hub.city, 720, (7, 19), "relay", "Long Meridian relay")
    yield land.prefix + "/local", service(hub.city, land.town, 720, (7, 19), "relay", "District relay")
