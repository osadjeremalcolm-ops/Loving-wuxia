# Scale III · The last song of the pears

At dawn the Lark is still tied up on Long Loom. Aunt Ru's pears are humming in their baskets. There is room for one pilot, three baskets and nothing more. Rain Mirror lies 960 km across the Orchard Sea. The fleet leaves at noon.

```sh
python3 -m living_wuxia --terrain
python3 -m living_wuxia --terrain scale
python3 -m living_wuxia --rules S3.4 S3.12
```

Only the first command opens a playable scene. Use `--save` with a new path for a private journal. The complete [keeper's chapter](../rules/scale-03.txt) and the following examples include information the pilot might never learn.

## Two arrivals

Use separate copies to compare choices. In play, make the crossing only after the player chooses it.

```python
from living_wuxia import Chronicle
from living_wuxia.orchard_sail import orchard_sail, passage, sail, wait_for_company

opening = orchard_sail().dumps()
early = Chronicle.loads(opening)
trip = passage(early)
assert trip.load == 4 and trip.arrival - early.now == 1440
assert passage(early, speed=31) is None
print(sail(early, expected=trip).render())
assert early.harvest.available("fruit") == 3
assert early.atlas.budgets("pilot")["sail"] == 360

late = Chronicle.loads(opening)
print(wait_for_company(late).render())
assert late.expeditions.landing("lark") == "loom-pier"
print(sail(late, expected=passage(late)).render())
assert late.harvest.balance("fruit").spoiled == 3
assert late.expeditions.landing("lark") == "mirror-pier"
```

The fruit ages during the wait. The wind supply pays for the journey. Travelling at 40 km/h takes 24 hours. At 32 km/h the trip uses every minute of wind and reaches the pier as the pears spoil. At 31 km/h the uninterrupted trip exceeds the available wind. These speeds, the fruit's lifetime and the Lark's capacity belong to the example.

The waiting choice pauses before the pilot accepts a tow. Establish the terms of a tow or a different means of preservation with the keeper. A fresh preview uses the current world clock, load, route conditions and available wind. Reusing a stale preview cannot silently move the boat. A journey interrupted by a scheduled event needs a decision at the interruption. The eastbound course gives no automatic return or inland connection to Willowwake or Bell Court.

## Account for a discovery

The Reed Sky's conventional surface is divided once. Every named region draws from one row. The count and area left in that row determine the average still available to its uncharted members.

| Primary share | Members | Percentage | Area in km² |
|---|---:|---:|---:|
| Continental land | 3,600 | 30% | 153,000,000,000,000 |
| Island land | Open | 5% | 25,500,000,000,000 |
| Oceans and connected seas | 36 basins | 64% | 326,400,000,000,000 |
| Inland water | Open | 1% | 5,100,000,000,000 |

```python
from living_wuxia import Place, REED_GLOBE
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
assert c.regions.containing("willowwake").place == "long-loom"
assert c.regions.containing("apricot").place == "rain-mirror"
c.atlas.add_place("west", Place("sky", "Western coast"))
c.regions.register("west", "major", 65_000_000_000, reason="The two surveys meet.")
rows = c.regions.report("sky")
assert next(b for b in rows if b.tier.key == "major").remaining_count == 478
assert sum(b.named_km2 + b.remaining_km2 for b in rows) == REED_GLOBE.reference_area_km2
assert c.atlas.plan("willowwake", "west") is None
```

The continent keys are `primordial`, `greater`, `major` and `lesser`. Use `world-ocean`, `greater-ocean`, `lesser-ocean`, `island` or `inland` for the other shares. An island group can have an aggregate allocation. The Ember Stair has one. Register an ocean basin when its identity and extent are established. The Orchard Sea's 24 million km² are a local feature of the marine share. Its parent basin remains to be identified. Include the sea inside that basin's total.

Use `regions.revise` for a correction with a reason and `regions.history` to retrieve earlier figures. Nested primary allocations and non-surface projections are rejected. The keeper still reconciles two differently named coastlines that might be the same land. The engine tracks aggregate allowances and surveyed relationships. It does not draw continental polygons or infer a road from shared ancestry.

## Work with incomplete charts

```python
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
t = c.terrain
assert t.get("orchard-sea", "narrows").minutes_at(40) == (900, 1800)
assert t.get("orchard-sea", "crossing").exact == 960
assert t.get("nine-bends", "length").bands("river") == ("Continental river",)
assert t.get("willowwake", "channel").exact == c.atlas.route("ferry").distance
wood = t.measure("long-loom", "first woodland", 120, 180, unit="km²", reason="Ridge sketches")
assert wood.bands("forest") == ("Local woodland",)
assert wood.minutes_at(12) == (600, 900)
```

A survey retains its units, uncertainty, date and reason. Distances use kilometres, areas use square kilometres and counts use whole numbers. Pass exact integers or fractions. The rate in the last example is twelve square kilometres surveyed per hour. A range can give a planning interval. Calling `exact` on a range raises an error. A written comparison never grants a route. The keeper can inspect `t.profile(place)` or `t.history(place, aspect)`.

A measurement on the original chart and the live course can diverge. The example places the western pier 100,000 km east of the illustrative ferry origin on the equator. Only the 960 km crossing is established between the piers. Use `surface.resurvey` for a corrected landing. The atlas recomputes the linked route, while older reports and survey observations retain what they recorded. Preserve the campaign's bearings when adopting this system on an existing map.

Use `--terrain river-width` to compare a channel, `--terrain mountain-base` to compare a footprint's breadth or `--terrain forest` for forest areas. See `--help` for every table. A boundary belongs to the band starting there. Overlapping ranges return all plausible comparisons. Gaps in a reference table leave the description up to the keeper. Scale never decides hostility or a cultivation check.

## A ladder that sometimes reaches

```python
from dataclasses import replace
from fractions import Fraction
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
a = c.atlas
options = dict(modes=("climb",), speeds={"climb": Fraction(3, 5)})
assert a.plan("sea-stage", "reed-table", **options).arrival == 8
a.report("pilot", "ladder", "Winter inspection")
a.revise_place("reed-table", replace(a.place("reed-table"), elevation=101),
               reason="A warm current under the island")
assert a.plan("sea-stage", "reed-table", **options) is None
assert a.plan("sea-stage", "reed-table", observer="pilot", **options).arrival == 8
assert c.terrain.stratum("bell-reef") == "Continental shelf"
assert a.plan("sea-stage", "bell-reef", modes=("dive",), speeds={"dive": 3}).arrival == 6
```

A vertical route needs two pinned sites at the same position, different signed elevations in metres and one common reference level. Use `c.terrain.vertical(key, origin, destination, mode=..., reach_m=..., reason=...)`. The keeper establishes an actual means of ascent or descent. A site's altitude changes its route length. Drifting away or exceeding the available reach closes the line. Returning can restore reach while leaving weather closures intact. An explicit `atlas.revise_route` detaches the line from the vertical measurement. A folded interior needs its own route.

The mooring, the individual island, the reef and their two lines are worked examples. The keeper chooses when movement happens and checks air, pressure, ability, consent, equipment, licences and return access. Distinct layers share a projection without drawing new primary area.

## Previous campaigns

Loading an earlier journal preserves its edition. Use the existing world key and the adoption steps in [Scale II](scale-02.md) before adding measurements. Register established regions through the atlas and the region records. A read-only area report alone creates no events. The first region, terrain measurement or vertical line introduces `lw-20`. For older sealed handovers select `--through 17`, `--through 18` or `--through 19` respectively for Phase XVII, Scale I or Scale II. The default handover includes all three scales.
