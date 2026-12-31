# Scale IV · A town of 4,200 needs 6,040 wishes

At 11:50 Boatmaster Su sets a bundle of blue leaves beside the steward's baskets. The first few people have already begun folding their wishes. The noon bell is ten minutes away.

```sh
python3 -m living_wuxia --population
python3 -m living_wuxia --population scale
python3 -m living_wuxia --population settlements
python3 -m living_wuxia --population polities
python3 -m living_wuxia --rules S4.9 S4.10 S4.12
```

The first command opens the public scene. It accepts `--save` with a new private journal path. The remaining commands are read-only keeper references. The [complete chapter](../rules/scale-04.txt) covers the other regions, civilisations, historical estimates and family histories.

## Play the fair

```python
from living_wuxia import Chronicle, Count
from living_wuxia.willow_fair import borrow_blue, demand, share_leaves, willow_fair

opening = willow_fair().dumps()
blue = Chronicle.loads(opening)
print(blue.scenes.inspect(topic="roll"))
forecast = demand(blue)
assert forecast.shortfall == Count(40)
print(borrow_blue(blue, expected=forecast).render())
assert blue.harvest.available("blue") == 40
assert blue.reading("sky") == 715

pairs = Chronicle.loads(opening)
print(share_leaves(pairs, expected=demand(pairs)).render())
assert pairs.harvest.available("blue") == 80
assert pairs.reading("sky") == 718
```

The two copies compare alternatives. Use only the player's chosen one in the live chronicle. Both preserve the bell at noon. Su and the figurehead she sees through are one independent person. Naming Su and the steward reveals two of the residents already in the roll. Their named records add zero extra wishes.

| Unit | Calculation | People |
|---|---|---:|
| Usual residents | Town and gardens | 4,200 |
| Residents present | 4,200 less 160 away | 4,040 |
| Overnight | 4,040 plus 900 guests | 4,940 |
| Midday | 4,940 plus 1,100 day visitors | 6,040 |

The fair promises a wish to each person. A food seller would first establish how many people want a meal. A bathhouse could care about the number of bodies. Keep the basis of the estimate explicit. Shortage and spare capacity both retain uncertainty.

```python
from living_wuxia import Change, Count
from living_wuxia.willow_fair import demand, willow_fair

c = willow_fair()
c.censuses.project("willowwake", Change(overnight_guests=900, day_visitors=Count(1040, 1120)),
                   source="The last boat may turn back.")
assert demand(c).people == Count(5980, 6060)
assert demand(c).shortfall == Count(0, 60)
assert demand(c).spare == Count(0, 20)
assert c.population.demand("willowwake", basis="overnight", capacity=5000).spare == Count(60)
```

The 160 absences persist. The new observation supplies the guests and day visitors for this date. The keeper can clarify the return or agree a contingency with the player. The example will refuse a stale plan or an unresolved headcount before spending stock.

## Find the town in the world

```python
from living_wuxia import Count, WORLD_TOTAL
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
p = c.population
assert p.path("willowwake") == ("willowwake", "reach-towns", "middle-reach",
       "nine-bends", "long-loom", "major", "continental", "reed-sky")
assert p.report("reach-towns").unnamed_settlements == 17
assert p.report("reach-towns").unassigned == Count(67_800)
assert p.report("middle-reach").unassigned == Count(0)
assert p.report("reed-sky").residents == Count(WORLD_TOTAL)
assert p.report("willowwake").settlement_sizes == ("Large village", "Small town")
assert c.standards.current("willowwake").at(3) == Count(7)
```

The example uses [the Present of Many Dawns](../living_wuxia/many_dawns.py). An individual town can fit several descriptions. Its established function determines what people call it. The 240,000 people on the Middle Reach already include the 4,200 in Willowwake. The 18 billion below Rain Mirror have a separate underground roll. To obtain a regional density, supply its actual area or bounds from Scale III.

```python
from fractions import Fraction
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
below = c.terrain.get("rain-mirror", "habitable below")
assert c.population.report("rain-mirror-below").density(below.low, below.high) == (Fraction(9, 2), 9)
area = c.regions.get("long-loom").area_km2
assert c.population.report("long-loom").density(area)[0] == Fraction(100, 17)
```

Use `population.link` after a census observation to describe an existing subset. The parent includes these people already. The keeper establishes that the returns are disjoint. The engine checks shared world, unique linked boundary, interval capacity, remaining settlement count and complete settlement totals. Different names for a single place can require investigation. Independent specialist lists, school registers and secondary surveys can stay unlinked.

```python
from living_wuxia import Census, Count, Place
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
c.atlas.add_place("red-bend", Place("sky", "Red Bend", parent="middle-reach"))
c.censuses.record("bend", "red-bend", Census(6800), boundary="Both sides of the bend",
                  meaning="Usual residents", source="Winter roll")
c.population.link("bend", "reach-towns", settlements=1, source="One of the original eighteen")
assert c.population.report("reach-towns").unassigned == Count(61_000)
assert c.population.report("reach-towns").unnamed_settlements == 16
assert c.population.report("middle-reach").residents == Count(240_000)
```

## What changed since the last return?

Use the following operations according to what the keeper actually knows.

- A birth, awakening or death on a linked roll propagates once to every enclosing account. Use the narrowest established series. Named lives and bodies have their own histories. Apply a demographic event only once.
- A transfer between two known branches uses `population.move`. Establish travel, consent, arrival and any changes to named homes separately. The transfer changes the resident rolls at the current instant. It never sails a ship or moves a character.
- Single-sided `settled` and `left` on a linked series mean arrivals from or departures beyond the whole linked population. Where the other end is unknown, preview the local arithmetic with `record.totals.project(change)` or use a separate unlinked observation until the movement is resolved.
- A correction through `administrative_added`, `administrative_removed` or a new direct count on an existing series affects only that boundary's share. A new boundary or meaning needs a distinct series. A regional surface roll linked with `regional=True` follows a corrected continental tier. A change between habitats requires new evidence.
- Keep other worlds on separate roots even when they share a clock. Visitors and absences stay local because a resident away from town can still be inside the district.

```python
from living_wuxia import Change, Chronicle, Count, WORLD_TOTAL
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
c.censuses.project("willowwake", Change(newly_absent=8), source="Eight crew away")
c.censuses.project("quay", Change(overnight_guests=8), source="Lodging register")
c.population.move("willowwake", "quay", 8, already_away=8, from_guests=8,
                  source="The eight have settled at the quay")
assert c.population.report("willowwake").residents == Count(4192)
assert c.censuses.latest("quay").totals.overnight == Count(18_008)
assert c.population.report("middle-reach").residents == Count(240_000)
c.censuses.project("quay", Change(awakenings=2), source="Two new independent spirits")
assert c.population.report("reed-sky").residents == Count(WORLD_TOTAL + 2)
assert Chronicle.loads(c.dumps()).dumps() == c.dumps()
```

A resident correction or transfer that would overdraw a branch fails before any register changes. The existing census arithmetic uses independent bounds. Where correlated estimates could overfill a complete parent, establish a narrower observation before posting the event.

## Choose the population for a character

A partition is a complete breakdown of an exact census on one question. The world has distinct `peoples` and `settlements` partitions. Long Loom has a `polities` breakdown whose subject states stay inside their parent totals. Use `population.history(series, axis)` for earlier evidence. A revised census requires a fresh partition before a new draw. Retain the original basis of any draw already made.

```python
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
c.lives.begin("visitor", "Any resident of the Reed Sky", concept="A visitor of unknown origin")
table = c.population.weigh("visitor", "reed-sky", "peoples", field="Origin")
assert table.total == 1_200_000_000_000_000
assert c.lives.draw("visitor", "Origin", ticket=360_000_000_000_001).value == "beast"
```

The fixed ticket checks a boundary. Omit it for the existing draw method. A birthplace chosen by the player or a local census can justify different weights. The optional `apportion` helper turns a chosen set of ratios into whole numbers without losing anyone to rounding. Calling it never writes a census or assigns anyone a culture.

## Earlier campaigns

Reading an old journal does not populate its world. The unqualified `reed_sky()` keeps the original geography example. Existing campaigns can link their own census series after checking definitions. Do not seed the example over existing records. A population event introduces `lw-21`. Use `--through 17` for a sealed Phase XVII handover, then 18, 19 or 20 for Scales I, II or III. Use `--through 21` for Scale IV. The default handover now includes [Scale V](scale-05.md) and the measured map also records practitioner rolls. Use `--rules all` to assemble the entire unabridged prompt.
