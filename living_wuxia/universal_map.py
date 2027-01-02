"""Resolve a keeper's district, then record it once in the ordinary atlas and civic books."""

from fractions import Fraction
from random import Random

from .census import Census
from .continents import TIERS
from .courts import Polity
from .demography import CONTINENT_TOTALS, HABITATS, SETTLEMENT_TYPES
from .era_scale import DAY, YEAR
from .geography import Claim, Place, label
from .harvest import _count
from .identity import Body, Person
from .institutions import Institution
from .origin_regions import Habitat, Region, SURVEYED_LANDS, _community, _roads, _supply
from .sovereign_lands import CONTINENT, continent, resident_rolls
from .surface import Bearing
from .wayfarer_lands import TERRAINS, _NAMES
from .wayfarer_society import _GOVERNMENTS, _TRADITIONS
from .wayfarer_trade import _GIVEN, _SURNAMES
from .wayfarer_wilds import _BEDS


_TIERS = {t.key: t for t in TIERS}
_KNOWN = {**SURVEYED_LANDS, "Long Meridian": ("greater", _TIERS["greater"].average_km2)}
_KNOWN_COUNTS = {
    ("Long Loom", "continental"): 360_000_000_000, ("Rain Mirror", "continental"): 90_000_000_000,
    ("Ember Stair", "island"): 95_000_000, ("Rain Mirror", "underground"): 18_000_000_000,
    ("Long Meridian", "continental"): CONTINENT_TOTALS["greater"] // _TIERS["greater"].count,
}
_SURFACES = {
    "continental": tuple(CONTINENT_TOTALS), "island": ("island",),
    "aquatic": ("world-ocean", "greater-ocean", "lesser-ocean", "inland"),
    # These two rolls count the people above or below an existing allocation.
    "underground": tuple(_TIERS), "sky": tuple(_TIERS),
}
_BIOMES = {
    "continental": ("orchard", "steppe", "kiln", "heights", "forest", "river", "karst"),
    "island": ("tidal", "orchard", "kiln", "forest", "heights"),
    "aquatic": ("tidal", "tidal", "river"), "underground": ("karst", "kiln", "karst"),
    "sky": ("heights", "forest", "heights"),
}
_SETTLEMENTS = {
    "isolated": (30, 199, "Outposts"), "village": (200, 9_999, "Village"),
    "town": (10_000, 149_999, "Town"), "city": (150_000, 19_999_999, "City"),
    "metropolis": (20_000_000, 500_000_000, "Metropolis"),
    "capital": (1_000_000, 500_000_000, "Capital"),
}
_NUMBERS = ("area_km2", "population", "years_ago", "festival_day", "walk", "haul")
_COORDS = ("latitude", "longitude")
_WORDS = (
    "land", "polity", "district", "home", "market", "beyond", "language", "biome",
    "settlement", "habitat", "tier", "history", "custom", "festival", "vendor", "carrier",
    "steward", "lane", "path",
)


def _draw(rng, weights, eligible):
    """Use integer tickets, including when filtering the full planetary census."""
    eligible = set(eligible)
    rows = [(key, n) for key, n in weights.items() if key in eligible]
    if not rows:
        raise ValueError("incompatible or unknown location choices")
    ticket = rng.randrange(sum(n for _, n in rows))
    for key, n in rows:
        if ticket < n:
            return key
        ticket -= n


def _coordinate(n):
    if type(n) not in (int, str):
        raise ValueError("give degrees as an integer or exact decimal or fraction text")
    try:
        return Fraction(n)
    except (ValueError, ZeroDivisionError):
        raise ValueError("invalid district coordinate") from None


def resolve(seed, config):
    """Omitted habitat and settlement use Scale IV. Other local odds are scenario choices."""
    if not isinstance(config, dict) or config.keys() - {*_WORDS, *_NUMBERS, *_COORDS}:
        raise ValueError("unknown location field")
    fixed = {k: label(v) if k in _WORDS else _count(v) if k in _NUMBERS else str(_coordinate(v))
             for k, v in config.items()}
    if fixed.get("festival_day", 1) > YEAR // DAY or fixed.get("walk", 2) < 2:
        raise ValueError("give a day in the year and allow at least two minutes for the lane")
    if fixed.get("land") in _KNOWN:
        known_tier, known_area = _KNOWN[fixed["land"]]
        if (fixed.setdefault("tier", known_tier) != known_tier
                or fixed.setdefault("area_km2", known_area) != known_area):
            raise ValueError("this name already has a surveyed tier and area")
    if "tier" in fixed and fixed["tier"] not in _TIERS:
        raise ValueError("unknown primary region tier")
    if "biome" in fixed and fixed["biome"] not in TERRAINS:
        raise ValueError("unknown neighbouring terrain")

    rng = Random(f"{seed}/location")
    possible = [h for h, choices in _SURFACES.items()
                if h == fixed.get("habitat", h) and ("tier" not in fixed or fixed["tier"] in choices)]
    habitat = _draw(rng, HABITATS, possible)
    # A named tier without a specified layer means a site on that surface.
    if "tier" in fixed and "habitat" not in fixed:
        habitat = possible[0]
    tiers = _SURFACES[habitat]
    weights = CONTINENT_TOTALS if habitat == "continental" else {k: _TIERS[k].area_km2 for k in tiers}
    tier = _TIERS[fixed.get("tier", _draw(rng, weights, tiers))]
    area = fixed.get("area_km2", tier.average_km2 or rng.randint(4000, 5_000_000))
    reserve = _TIERS["greater"].average_km2 if tier.key == "greater" else 0
    if area > tier.area_km2 - reserve - int(bool(tier.count)):
        raise ValueError("leave area for all remaining regions, including Long Meridian")

    bound = CONTINENT_TOTALS[tier.key] if habitat == "continental" else HABITATS[habitat]
    bound = _KNOWN_COUNTS.get((fixed.get("land"), habitat), bound)
    settlement = _draw(rng, SETTLEMENT_TYPES, (
        k for k, (lo, hi, _) in _SETTLEMENTS.items()
        if fixed.get("settlement", k) == k and lo <= fixed.get("population", lo) <= bound
        and (k in ("metropolis", "capital") or fixed.get("population", lo) <= hi)))
    lo, hi, kind = _SETTLEMENTS[settlement]
    biomes = _BIOMES[habitat]
    if habitat == "aquatic":
        biomes = ("river",) if tier.key == "inland" else ("tidal",)
    biome = fixed.get("biome", rng.choice(biomes))
    terrain, culture = TERRAINS[biome], _TRADITIONS[biome]
    colours = rng.sample(_NAMES, 6)
    words = rng.sample(terrain.names, 5)
    title = {"continent": "Continent", "ocean": "Ocean", "inland": "Waters",
             "island": "Isles"}[tier.category]
    land = fixed.get("land", f"{colours[0]} {words[0]} {title}")
    polity = fixed.get("polity", f"{colours[1]} {words[1]} " +
                       rng.choice(("Kingdom", "League", "Empire", "Protectorate")))
    district = fixed.get("district", f"{colours[2]} {words[2]} {kind}")
    names = [s + " " + rng.choice(_GIVEN) for s in rng.sample(_SURNAMES, 3)]
    history = rng.choice((
        f"When {polity} sent its first surveyor, the people of {district} hid the best "
        f"tools for {culture.work}. Their tax is still paid in days of labour.",
        f"After a quarrel over {culture.landmark}, two neighbouring households set up "
        f"the first public school of {culture.work} in {district}.",
        f"Travellers escaping a succession war carried the art of {culture.work} to "
        f"{district}. Their descendants still keep a gate open for strangers.",
    ))
    result = dict(
        habitat=habitat, tier=tier.key, area_km2=area, biome=biome, settlement=settlement,
        population=rng.randint(lo, min(hi, bound)), land=land, polity=polity, district=district,
        home=f"{words[3]} Court", market=f"{colours[3]} {words[4]} Exchange",
        beyond=f"{colours[4]} {rng.choice(terrain.sites)}", language=f"{words[2]} dialect",
        history=history, years_ago=rng.randint(12, 620), custom=culture.custom,
        festival=f"{colours[5]} {words[3]} Fair", festival_day=rng.randint(2, YEAR // DAY),
        vendor=names[0], carrier=names[1], steward=names[2], walk=rng.randint(4, 12),
        haul=rng.randint(7, 18), lane=terrain.sight,
        path=f"Stone markers lead past {culture.landmark}.",
        latitude=str(Fraction(rng.randint(-90000, 90000), 1000)),
        longitude=str(Fraction(rng.randint(-180000, 180000), 1000)),
    )
    if habitat == "aquatic":
        result["lane"] = "An air vault shelters the street. " + result["lane"]
        result["path"] = "A dry passage runs beside the swimming channel."
    result.update(fixed)
    Bearing(*(_coordinate(result[k]) for k in _COORDS))
    return result


def _region(d):
    """A local repair depends on supplies that the player can buy first."""
    biome = d["biome"]
    tradition, bed = _TRADITIONS[biome], _BEDS[biome]
    rng = Random(d["district"] + "/" + d["beyond"])
    good, use, fault = rng.choice((
        ("Roll of reed mesh", "Tie fresh mesh across the beds.", "The birds have torn the nets."),
        ("Bundle of marker stakes", "Stake out the paths between the beds.",
         "Pack animals have trampled the unmarked beds."),
        ("Length of cedar board", "Replace the broken planks above the beds.",
         "Planks from the old walkway have fallen into the beds."),
    ))
    h = Habitat(species=bed.role, role=bed.activity, damage=fault, sign=bed.loss,
                repair=use, minutes=rng.randint(12, 45), grade=bed.grade, maturity=bed.ripe,
                use=bed.use, reserve="Leave the outer growth to seed the next bed.",
                wait=bed.renewal_days * DAY, yield_size=rng.randint(3, 10))
    need = rng.randint(2, 5)
    return Region(
        name=d["district"], land=d["land"], language=d["language"], history=d["history"],
        ago=d["years_ago"], record="Annals of " + d["district"], custom=d["custom"],
        festival=d["festival"], day=d["festival_day"],
        work=(tradition.work, "copying land deeds", "watching the harvest"),
        names=(d["vendor"], d["carrier"], d["steward"]), home=d["home"], market=d["market"],
        beyond=d["beyond"], lane=d["lane"], walk=d["walk"], tag="narrow-footing",
        shortcut="A line of narrow posts leads across the yard.", path=d["path"],
        haul=d["haul"], return_period=None, vendor=d["vendor"], carrier=d["carrier"],
        trade="Keeper of " + bed.role, good=good, price=rng.randint(1, 4),
        stock=need + rng.randint(1, 4), need=need, personal="Keep a spare for repairs at home.",
        habitat=h)


def _government(c, d):
    style, succession, weakness, _ = Random(d["polity"]).choice(_GOVERNMENTS)
    c.people.add_person("steward", Person(
        d["steward"], homes=("market",), languages=(d["language"],),
        communities=("locals",), occupations=("District steward",)),
        Body("Human", senses=("sight", "hearing", "touch")), place="market")
    c.longevity.register("steward", 43, reason="The district appointment book.")
    c.institutions.found("polity", Institution(
        d["polity"], style, "market", "Hear local petitions and maintain the paths.",
        "Market dues", "District residents", succession, community="locals"),
        founder="steward", reason="Inauguration of the local bench.",
        powers=("appoint", "procedure", "table", "judge", "execute", "reform", "sign", "spend"))
    c.courts.charter("polity", Polity("District appointment book", d["district"], weakness, succession))
    c.atlas.set_claim("jurisdiction", Claim("district", "polity", "civil jurisdiction"),
                      reason="Local jurisdiction of " + d["polity"])


def establish(c, location):
    """Create one local survey, with no player memories or automatic affiliations."""
    d = location
    r = _region(d)
    c.add_world("sky", reading=380)
    c.cosmos.reed_sky("sky")
    c.surface.measure("sky")
    c.history.reed_sky("sky")
    source = "District survey of " + d["land"]
    parent = d["tier"] if d["habitat"] == "continental" else d["habitat"]
    if d["land"] == "Long Meridian":
        continent(c)
        c.atlas.add_place("region", Place("sky", d["land"], parent=CONTINENT))
        if d["habitat"] == "continental":
            parent = CONTINENT
    else:
        resident_rolls(c)
        c.atlas.add_place("region", Place("sky", d["land"]))
        c.regions.register("region", d["tier"], d["area_km2"], reason=source)
        total = _KNOWN_COUNTS.get((d["land"], d["habitat"]))
        if total:
            c.censuses.record("region", "region", Census(total), boundary=d["land"],
                              meaning="Usual residents of the specified layer.", source=source)
            c.population.link("region", parent, regional=parent == d["tier"], source=source)
            parent = "region"
    c.atlas.add_place("polity", Place("sky", d["polity"], parent="region"))
    c.atlas.add_place("district", Place("sky", r.name, parent="polity", description=r.history))
    point = Bearing(*(_coordinate(d[k]) for k in _COORDS))
    layer = {"underground": "underground", "sky": "sky", "aquatic": "submerged"}
    c.surface.pin("district", point, layer=layer.get(d["habitat"], "surface"), reason=source)
    c.censuses.record("district", "district", Census(d["population"]),
                      boundary=r.name, meaning="Usual residents of this settlement.", source=source)
    c.population.link("district", parent, settlements=1, source=source)
    _roads(c, r)
    _community(c, r)
    _government(c, d)
    _supply(c, r)
    return {"District": f"{r.name} · {d['polity']} · {r.land}", "Local custom": r.custom,
            "Language": r.language, "Local history": r.history, "Festival": r.festival}
