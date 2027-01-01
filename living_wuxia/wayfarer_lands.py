"""Generate one neighbouring catchment from a stable address on the Reed Sky.

The generator is used only on a new road. The ordinary atlas, census, site
histories and service books keep the result. A return uses their current state.
"""

from dataclasses import dataclass
from random import Random

from .census import Census
from .demography import settlement_bands
from .geography import Place, Route
from .surveys import Site
from .traces import SignOfPassage


@dataclass(frozen=True, slots=True)
class Terrain:
    high: tuple[str, ...]
    low: tuple[str, ...]
    forms: tuple[str, ...]
    names: tuple[str, ...]
    sites: tuple[str, ...]
    sight: str
    sign: str
    ending: str


# Follow the land already in play. A foothill can descend to a river or
# rise to a ridge. The next mile need not cross an ecological boundary.
TERRAINS = {
    "orchard": Terrain(
        ("orchard", "forest", "steppe"), ("orchard", "river", "orchard"),
        ("human", "fox", "crane"), ("Quince", "Graft", "Pear", "Plum", "Pollen"),
        ("Bee Steps", "Root Wall", "Grafting Wood"),
        "A single plum tree runs along the entire street, grafted from garden to garden.",
        "Bits of blue glaze glitter between the roots.",
        "The shards fit the base of a pot. The roots have grown right through the drain hole."),
    "steppe": Terrain(
        ("steppe", "heights", "karst"), ("river", "steppe", "orchard"),
        ("human", "crane", "fox"), ("Mane", "Flint", "Lark", "Saddle", "Wheat"),
        ("Salt Lick", "Kite Heath", "Whistling Grass"),
        "The wind turns a row of woollen horses on their pins. One always faces home.",
        "Short lengths of horsehair catch on a line of pegs.",
        "The last peg sits in a shallow circle of old hoofprints. This was a tethering ring."),
    "tidal": Terrain(
        ("tidal", "river", "karst"), ("tidal", "tidal", "river"),
        ("eel", "human", "crane"), ("Nacre", "Oyster", "Foam", "Coral", "Pearl"),
        ("Shell Flats", "Hollow Reef", "Brine Pools"),
        "The wet line on each doorpost is picked out in mother-of-pearl.",
        "A row of pale shells breaks the dark line of the tide.",
        "Each shell sits above a buried pot. Tidal water still fills the old salt pans."),
    "kiln": Terrain(
        ("kiln", "karst", "heights"), ("kiln", "forest", "river"),
        ("ember", "human", "sapling"), ("Cinder", "Smoke", "Flue", "Copper", "Coal"),
        ("Hot Scree", "Warm Ravine", "Obsidian Fan"),
        "A kettle sings at every doorway. None of the kettles has a fire beneath it.",
        "Cold iron rings emerge from the clinker in pairs.",
        "The pairs converge on a square of fired clay. They once held a cooling rack."),
    "heights": Terrain(
        ("heights", "karst", "heights"), ("forest", "heights", "steppe"),
        ("crane", "human", "ember"), ("Rim", "Cloud", "Kite", "Wing", "Bell"),
        ("Echo Ledge", "Rain Shelf", "Feather Crags"),
        "Children lower painted plumb lines over the rim to measure the wind.",
        "Knots of faded cord hang from a row of iron eyes.",
        "The last cord is tied to a bell clapper. The wind once rang a warning here."),
    "forest": Terrain(
        ("forest", "karst", "heights"), ("forest", "orchard", "river"),
        ("sapling", "human", "fox"), ("Cedar", "Root", "Moss", "Spore", "Leaf"),
        ("Moving Shade", "Rain Brake", "Amber Hollow"),
        "Every house has a loose floorboard where a root can come up to hear the family.",
        "Parallel cuts run through a row of fallen trunks.",
        "The cuts end at a hollow stump lined in beeswax. It was a resonator."),
    "river": Terrain(
        ("river", "forest", "orchard"), ("river", "tidal", "river"),
        ("human", "eel", "sapling"), ("Willow", "Reed", "Heron", "Ferry", "Silt"),
        ("Rush Beds", "Old Channel", "Drowned Bend"),
        "Half a bridge stands in a field of barley. The river turns a mile short of it.",
        "Old mooring stones disappear into the reeds.",
        "The last stone still holds a broken paddle. The channel ends in a bed of dry clay."),
    "karst": Terrain(
        ("karst", "kiln", "heights"), ("karst", "river", "forest"),
        ("human", "ember", "fox"), ("Lime", "Cave", "Jade", "Chalk", "Drip"),
        ("Sinkholes", "Flute Caves", "Milky Spring"),
        "A stone flute beside the well plays a lower note with each bucket drawn.",
        "Someone cut a series of cups into the pale stone.",
        "The cups collect falling water. Under the lip of each is a mark for a different hour."),
}

HOME = {"tern": "river", "quince": "orchard", "basin": "steppe", "crown": "tidal",
        "roof": "kiln", "tables": "heights", "grove": "forest"}
_ROADS = {"high": "The upper road follows a line of stone markers.",
          "low": "The lower road follows the channels cut for rainwater."}
_NAMES = ("White", "Black", "Vermilion", "Still", "First", "Last", "Long", "Little",
          "Night", "Spring", "Jade", "Bright", "Double", "Nine", "Distant", "Sleeping")
_SIZES = {"hamlet": (105, 199, ("Hearths", "Crofts", "Fold")),
          "village": (201, 2900, ("Village", "Ward", "Green")),
          "town": (3001, 45000, ("Market", "Gate", "Crossing"))}


@dataclass(frozen=True, slots=True)
class Land:
    """Immutable founding record. Current prices, rights and conditions live elsewhere."""

    origin: str
    gate: str
    trail: str
    seed: str
    biome: str
    size: str
    population: int
    form: str
    language: str
    name: str
    town_name: str
    wild_name: str
    minutes: int
    approach: int
    bypass: bool

    def validate(self, c):
        """Check the durable record against its founding evidence, without drawing again."""
        if self.size not in _SIZES or self.biome not in TERRAINS:
            raise ValueError("unknown settlement or terrain")
        low, high, _ = _SIZES[self.size]
        if not low <= self.population <= high or not settlement_bands(self.population):
            raise ValueError("settlement size disagrees with the register")
        groups = dict(c.population.current(self.prefix + "/residents", "people").groups)
        if set(groups) != set(TERRAINS[self.biome].forms) or max(groups, key=groups.get) != self.form:
            raise ValueError("resident groups disagree with the roll")
        if (c.atlas.place(self.wild).description != TERRAINS[self.biome].sign
                or c.traces.get(self.prefix + "/mark").site != self.wild):
            raise ValueError("the surveyed terrain does not match")
        if self.bypass:
            cut = c.atlas.route(self.prefix + "/cut")
            if cut.origin != self.wild or cut.destination != c.atlas.route(self.prefix + "/road").origin:
                raise ValueError("wrong return path")

    @property
    def prefix(self):
        return f"reach/{self.origin}/{self.gate}/{self.trail}"

    @property
    def territory(self):
        return self.prefix + "/territory"

    @property
    def town(self):
        return self.prefix + "/town"

    @property
    def wild(self):
        return self.prefix + "/wild"

    @property
    def way(self):
        return "high" if self.trail[-1] == "h" else "low"


def generate(seed, origin, gate, language, way, parent=None, *, biome=None):
    """A branch depends on its address, never the number or order of previous visits."""
    trail = (parent.trail if parent else "") + way[0]
    local = f"{seed}/reach/{origin}/{gate}/{trail}"
    rng = Random(local + "/land")
    prior = TERRAINS[parent.biome if parent else (biome if origin == "world" else HOME[origin])]
    biome = rng.choice(prior.high if way == "high" else prior.low)
    region = TERRAINS[biome]
    size = rng.choice(("hamlet", "hamlet", "village", "village", "town")
                      if way == "high" else ("hamlet", "village", "village", "town", "town"))
    low, high, suffixes = _SIZES[size]
    if way == "high":
        suffixes = {"hamlet": ("Rest", "Shelters", "Roost"),
                    "village": ("Steps", "Rise", "Pass"),
                    "town": ("Keep", "Court", "Terrace")}[size]
    colour = rng.choice(_NAMES)
    noun = rng.choice(region.names)
    if colour == noun:
        colour = "Green"
    if parent and parent.town_name.startswith(f"{colour} {noun} "):
        colour = "Upper" if way == "high" else "Lower"
    stem = f"{colour} {noun}"
    hill = "Ridge" if way == "high" else "Vale"
    return Land(origin, gate, trail, local, biome, size, rng.randint(low, high),
                rng.choice(region.forms), language, f"{stem} {hill}",
                f"{stem} {rng.choice(suffixes)}", f"{colour} {rng.choice(region.sites)}",
                rng.randint(13, 22) if way == "high" else rng.randint(8, 17),
                rng.randint(4, 9), rng.randrange(3) != 0)


def connect(c, land, start):
    """Register siblings under the existing geographical region, never new continents."""
    a = c.atlas
    p = land.prefix
    region = TERRAINS[land.biome]
    parent = None if land.origin == "tern" else "region"
    a.add_place(land.territory, Place("sky", land.name, parent=parent,
                                    description=_ROADS[land.way]))
    detail = Random(land.seed + "/sight").choice((
        region.sight,
        f"The sign for {land.wild_name} bears the painted tracks of a dozen animals.",
        f"An old map of {land.name} covers the wall. Half the lanes bear earlier names.",
        "On a board under the eaves, a dozen hands have each drawn a different way home.",
    ))
    a.add_place(land.town, Place("sky", land.town_name, parent=land.territory,
                                description=detail))
    a.add_place(land.wild, Place("sky", land.wild_name, parent=land.territory,
                                description=region.sign))
    for name, source, dest, duration, caption in (
        ("road", start, land.town, land.minutes, _ROADS[land.way]),
        ("back", land.town, start, land.minutes, _ROADS[land.way]),
        ("out", land.town, land.wild, land.approach, "The path beyond the last courtyard."),
        ("in", land.wild, land.town, land.approach, "The roofs are visible through the gap."),
    ):
        a.add_route(p + "/" + name, Route(source, dest, duration=duration, description=caption))
    if land.bypass:
        a.add_route(p + "/cut", Route(land.wild, start, duration=max(3, land.minutes - 5),
                                      capacity=2, description="Narrow steps cut for messengers."))
    clue = ("Beneath the last marker, worn steps lead back towards " + a.place(start).name + "."
            if land.bypass else region.ending)
    c.traces.leave(p + "/mark", land.wild, SignOfPassage(
        "The last marker", clue, "sight",
        "An abandoned courier path." if land.bypass else "Remains of earlier work.",
        requires=("close inspection",)))
    c.surveys.describe(land.wild, Site("Seasonal gathering ground", "Local paths",
                      "Foragers and wildlife", region.sign, "Competition for the harvest"),
                      reason="First district survey.")
    c.censuses.record(p + "/residents", land.town, Census(land.population),
                      boundary="Resident households within " + land.town_name,
                      meaning="Usual residents, excluding travellers and the neighbouring settlement.",
                      source="Local hearth register.")
    # The register describes residents. Individual actors are drawn from it when needed.
    rng = Random(land.seed + "/census")
    major = rng.randint(51, 78) * land.population // 100
    other = [form for form in region.forms if form != land.form]
    second = rng.randint(4, land.population - major - 4)
    c.population.partition(p + "/residents", "people", {
        land.form: major, other[0]: second, other[1]: land.population - major - second,
    }, source="The three largest resident groups on the local roll.")
