"""Optional Phase II geography. Each call builds a separate, unplayed map."""

from dataclasses import replace
from fractions import Fraction

from .chronicle import Chronicle
from .geography import Place, Route
from .interiors import Habitat
from .many_dawns import many_dawns
from .surface import Bearing, REED_GLOBE


def ordinary_air(c, place):
    """Apply only to sites established as ordinary open ground in these examples."""
    gravity = c.surface.globe(c.atlas.place(place).world).gravity_g
    c.interiors.habitat(place, Habitat(conditions=("breathable air", f"{gravity} g")),
                        reason="Open ground with ordinary air and weight.")


def reed_sky(*, cosmology: bool = False) -> Chronicle:
    """Build the fair-weather River of Nine Bends and Rain Mirror examples.

    Local minute zero is midnight. A mode assumes the traveller has arranged
    the relevant transport. A flight also needs a speed. The orchard tag models
    permission for ordinary use, leaving trespass for a separate GM ruling.

    Bell Court names three districts. For trips through the city use east-rim
    or west-rim at Sunmarket, apricot on the ledge, east-floor or west-floor
    in the Underpaint. Heights are relative to the rim. The charted map adds a one-way
    coastal crossing. Both inland roads to the coast remain uncharted.
    """
    c = Chronicle()
    c.add_world("sky")
    if cosmology:
        c.cosmos.reed_sky("sky")
    _middle_reach(c)
    _rain_mirror(c)
    if cosmology:
        c.surface.measure("sky")
        # An illustrative equatorial survey.
        c.surface.pin("willowwake", Bearing(0, 0), reason="The ferry pole marks the origin.")
        c.surface.pin("white-ox", Bearing(REED_GLOBE.longitude_span(Fraction(3, 5)), 0),
                      reason="Six hundred metres north across the river.")
        c.surface.pin("quay", Bearing(0, REED_GLOBE.longitude_span(20)),
                      reason="The direct flight runs east to Shell Bell Quay.")
        for key in ("flight", "flight-return"):
            c.surface.follow(key, reason="A clear direct line between landings.")
        for site in ("willowwake", "white-ox", "quay"):
            ordinary_air(c, site)
        _shores(c)
        many_dawns(c)
    return c


def _middle_reach(c: Chronicle) -> None:
    add_place = c.atlas.add_place
    add_route = c.atlas.add_route
    add_place("middle-reach", Place(
        "sky", "Middle Reach", aliases=("River of Nine Bends",),
        description="The river flows east between the north and south roads.",
    ))
    add_place("willowwake", Place(
        "sky", "Willowwake", parent="middle-reach",
        description="A ferry market on the high south bank.",
        landmarks=("Ropewalk", "Silkworm Gate", "Low practice yard"),
    ))
    add_place("mulberry", Place(
        "sky", "Mulberry Steps", parent="middle-reach",
        description="Silkworm terraces west of Willowwake on the south bank.",
        landmarks=("Old towpath", "Ninety worn steps"),
    ))
    add_place("white-ox", Place(
        "sky", "White Ox Landing", parent="middle-reach",
        description="Shallow water and sand on the north bank.",
        landmarks=("Plank causeway", "Drovers' inn"),
    ))
    add_place("dapple", Place(
        "sky", "Dapple Pass", parent="middle-reach",
        description="The north road climbs here from White Ox Landing.",
        landmarks=("Boundary lodge",),
    ))
    add_place("quay", Place(
        "sky", "Shell Bell Quay", parent="middle-reach",
        description="A deep turning pool east of Willowwake on the south bank.",
        landmarks=("Stone piers", "Sunning pier"),
    ))
    add_place("hollow", Place(
        "sky", "Teacup Hollow", parent="middle-reach",
        description="A ridge village in the Cloud Comb hills south of Willowwake.",
        landmarks=("Covered drying floors", "High saddle"),
    ))

    add_route("mulberry-road", Route("mulberry", "willowwake", duration=270, distance=18))
    add_route("mulberry-road-return", Route("willowwake", "mulberry", duration=270, distance=18))
    # Freight timings are under way only. No public freight timetable is given.
    add_route("mulberry-freight", Route(
        "mulberry", "willowwake", mode="freight", duration=180, distance=21,
    ))
    add_route("mulberry-freight-return", Route(
        "willowwake", "mulberry", mode="freight", duration=360, distance=21,
        description="Upstream under tow.",
    ))

    # Adopt a 06:00 dawn and 18:00 dusk. The last departure is at 17:30.
    day = 24 * 60
    dawn = 6 * 60
    crossings = tuple(range(dawn, 18 * 60, 30))
    for key, origin, destination in (
        ("ferry", "willowwake", "white-ox"),
        ("ferry-return", "white-ox", "willowwake"),
    ):
        add_route(key, Route(
            origin, destination, mode="ferry", duration=15, distance=Fraction(3, 5),
            departures=crossings, period=day,
            description="Ordinary crossings with no delay for livestock.",
        ))

    add_route("pass", Route("white-ox", "dapple", duration=420, distance=24))
    add_route("pass-return", Route(
        "dapple", "white-ox", duration=315, distance=24,
        description="Allow five hours and fifteen minutes for the descent.",
    ))
    add_route("south-road", Route("willowwake", "quay", duration=390, distance=26))
    add_route("south-road-return", Route("quay", "willowwake", duration=390, distance=26))
    add_route("boat", Route(
        "willowwake", "quay", mode="boat", duration=240, distance=30,
        departures=(dawn, 12 * 60), period=day,
    ))
    add_route("boat-return", Route(
        "quay", "willowwake", mode="boat", duration=480, distance=30,
        departures=(dawn,), period=day,
        description="Assume one morning tow after the overnight stay.",
    ))
    add_route("flight", Route("willowwake", "quay", mode="flight", distance=20))
    add_route("flight-return", Route("quay", "willowwake", mode="flight", distance=20))

    add_route("ridge", Route(
        "willowwake", "hollow", duration=240, distance=12, excludes=("full-width-cart",),
    ))
    add_route("ridge-return", Route(
        "hollow", "willowwake", duration=180, distance=12, excludes=("full-width-cart",),
    ))
    add_route("cuttings", Route("hollow", "quay", duration=360, distance=22))
    add_route("cuttings-return", Route("quay", "hollow", duration=480, distance=22))
    add_route("orchard", Route(
        "mulberry", "hollow", duration=360, distance=19, requires=("orchard-permission",),
        description="By leave during open hours, outside picking season.",
    ))
    add_route("orchard-return", Route(
        "hollow", "mulberry", duration=300, distance=19, requires=("orchard-permission",),
        description="Assume five hours downhill through open gates.",
    ))


def _rain_mirror(c: Chronicle) -> None:
    add_place = c.atlas.add_place
    add_route = c.atlas.add_route
    add_place("rain-mirror", Place(
        "sky", "Rain Mirror", description="Limestone country across the Orchard Sea.",
    ))
    add_place("sunmarket", Place(
        "sky", "Sunmarket", parent="rain-mirror", aliases=("Bell Court",), elevation=0,
        description="The upper square rings a hole beside the orchard.",
    ))
    add_place("apricot", Place(
        "sky", "Apricot Walk", parent="rain-mirror", aliases=("Bell Court",), elevation=-60,
        landmarks=("Paper makers' yard",),
    ))
    add_place("underpaint", Place(
        "sky", "The Underpaint", parent="rain-mirror", elevation=-240,
        aliases=("Underpaint", "Bell Court"), landmarks=("Painted fish", "Blue heron"),
    ))
    add_place("west-rim", Place("sky", "West Stairhead", parent="sunmarket", elevation=0))
    add_place("east-rim", Place("sky", "East Cradle", parent="sunmarket", elevation=0))
    add_place("west-floor", Place("sky", "Stair Foot", parent="underpaint", elevation=-240))
    add_place("east-floor", Place("sky", "Cradle Foot", parent="underpaint", elevation=-240))

    add_route("rim", Route("east-rim", "west-rim", duration=15))
    add_route("rim-return", Route("west-rim", "east-rim", duration=15))
    add_route("floor", Route("west-floor", "east-floor", duration=10))
    add_route("floor-return", Route("east-floor", "west-floor", duration=10))

    # Place the tight turn in the upper stair. Vertical drops don't measure
    # the length of either stairway, so walking distances remain unspecified.
    add_route("upper-stair", Route(
        "west-rim", "apricot", duration=20, excludes=("assembled-bed",),
    ))
    add_route("upper-stair-return", Route(
        "apricot", "west-rim", duration=30, excludes=("assembled-bed",),
    ))
    # Assume balconies directly above one another for a demonstrated aerial crossing.
    for key, origin, destination in (
        ("balcony", "east-rim", "apricot"),
        ("balcony-return", "apricot", "east-rim"),
    ):
        add_route(key, Route(origin, destination, mode="flight", distance=Fraction(3, 50)))
    add_route("lower-stair", Route("apricot", "west-floor", duration=60))
    add_route("lower-stair-return", Route("west-floor", "apricot", duration=90))

    # Hourly service in fair conditions, reversing on the half hour. Give
    # the returning lift the same travel time as the stated descent.
    add_route("lift", Route(
        "east-rim", "east-floor", mode="lift", duration=12, distance=Fraction(6, 25),
        departures=(0,), period=60, description="No intermediate stop on the ledge.",
    ))
    add_route("lift-return", Route(
        "east-floor", "east-rim", mode="lift", duration=12, distance=Fraction(6, 25),
        departures=(30,), period=60,
    ))
    # Use the east terminals for the two-day cart road in both directions.
    add_route("cart-road", Route(
        "east-rim", "east-floor", mode="cart", duration=2 * 24 * 60,
        description="By the mountain village, natural ramp and river road.",
    ))
    add_route("cart-road-return", Route(
        "east-floor", "east-rim", mode="cart", duration=2 * 24 * 60,
    ))


def _shores(c: Chronicle):
    """The named part of the Reed Sky. Uncharted peers remain in the totals."""
    a, t = c.atlas, c.terrain
    chart = "The charts of the two shores"
    a.add_place("long-loom", Place("sky", "Long Loom"))
    a.add_place("ember-stair", Place("sky", "Ember Stair"))
    a.add_place("orchard-sea", Place("sky", "Orchard Sea"))
    for key, tier, area in (("long-loom", "major", 61_200_000_000),
                            ("rain-mirror", "lesser", 18_360_000_000),
                            ("ember-stair", "island", 3_800_000)):
        c.regions.register(key, tier, area, reason=chart)
    a.add_place("western-range", Place("sky", "Western mountains", parent="long-loom"))
    a.add_place("caravan-pass", Place("sky", "Caravan pass", parent="western-range",
                                      elevation=2400))
    a.add_place("nine-bends", Place("sky", "River of Nine Bends", parent="long-loom"))
    a.revise_place("middle-reach", replace(a.place("middle-reach"), parent="nine-bends"),
                   reason=chart)
    a.add_place("tables", Place("sky", "Crane Tables"))
    for place, measures in (
        ("long-loom", {"east-west span": 360_000, "north-south span": 240_000}),
        ("western-range", {"length": 170_000, "mean width": 8_000, "widest": 15_000,
                           "common peaks": (5, 12), "exceptional peaks": (30, 80),
                           "supernatural peaks": (200, 400)}),
        ("nine-bends", {"length": 280_000, "source elevation": 7, "channel": (2, 12),
                        "floodplain": (50, 200), "delta": 4000}),
        ("middle-reach", {"settlement corridor": 1200}),
        ("willowwake", {"channel": a.route("ferry").distance}),
        ("orchard-sea", {"length": 12_000, "mean width": 2_000,
                         "narrows": (600, 1200), "crossing": 960,
                         "mean depth": (2, 5), "basins": (12, 18), "trenches": (50, 100)}),
        ("tables", {"flight": (Fraction(3, 10), 3), "docking": (Fraction(1, 50), Fraction(1, 10)),
                    "migration": (3000, 8000), "high passage": 12}),
    ):
        for aspect, reading in measures.items():
            args = reading if isinstance(reading, tuple) else (reading,)
            t.measure(place, aspect, *args, reason=chart)
    t.measure("rain-mirror", "habitable below", 2_000_000_000, 4_000_000_000, unit="km²",
              reason="Overlapping cavern floors are counted separately.")
    t.measure("orchard-sea", "area", 24_000_000, unit="km²",
              reason="A regional sea within the existing marine share.")
    t.measure("tables", "individual island", Fraction(1, 2), 800, unit="km²", reason=chart)
    t.measure("tables", "inhabited islands", 40, 80, unit="count", reason=chart)

    # Only the crossing length is fixed. This example sets the western pier
    # 100,000 km east of the ferry for a convenient local map projection.
    west = 100_000
    east = west + t.get("orchard-sea", "crossing").exact
    for key, name, region, km in (("loom-pier", "Long Loom pier", "long-loom", west),
                                  ("mirror-pier", "Rain Mirror pier", "rain-mirror", east)):
        a.add_place(key, Place("sky", name, parent=region, elevation=0))
        c.surface.pin(key, Bearing(0, REED_GLOBE.longitude_span(km)), reason=chart)
        ordinary_air(c, key)
    a.add_course("orchard-out", "loom-pier", "mirror-pier", mode="sail",
                 requires=("pilot",), capacity=4, reason="Pilots tested the eastbound run.")

    # An independent vertical example in mid-channel. The current position
    # places the deck 80 m below a table during its seasonal descent.
    mooring = Bearing(0, REED_GLOBE.longitude_span((west + east) / 2))
    c.surface.pin("tables", mooring, layer="sky", reason="The fleet’s winter meeting point")
    for key, name, parent, height, layer in (
        ("sea-stage", "Pilots’ platform", "orchard-sea", 0, "surface"),
        ("reed-table", "Reed Table", "tables", 80, "sky"),
        ("bell-reef", "Bell Reef", "orchard-sea", -300, "submerged"),
    ):
        a.add_place(key, Place("sky", name, parent=parent, elevation=height))
        c.surface.pin(key, mooring, layer=layer, reason="A plumb line at the winter mooring")
    for key, dest, mode, reach, load in (("ladder", "reed-table", "climb", 100, 1),
                                         ("dive-line", "bell-reef", "dive", 350, 2)):
        t.vertical(key, "sea-stage", dest, mode=mode, reach_m=reach, capacity=load,
                   reason="The tenders inspect the line before lowering it.")
