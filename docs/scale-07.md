# Scale VII · Six Harvests

A silver branch dips through the roof of the tally house. Twelve baskets will fill the dispensary order. Gardener Ya needs twelve live cuttings to save the bank. There are twenty. Lan keeps the tally, and the decision is yours.

```sh
python3 -m living_wuxia --worlds
python3 -m living_wuxia --worlds --save lan.json
python3 -m living_wuxia --resume lan.json --recall bank
python3 -m living_wuxia --worlds 8
python3 -m living_wuxia --worlds scale
python3 -m living_wuxia --worlds people
python3 -m living_wuxia --rules VIII.7 S7.5 S7.8 S7.10 S7.16
```

The command opens a scene from Lan’s perspective. The GM can continue freely in the chronicle. The numerical commands are private references and create no session. See the [sixteen new sections](../rules/scale-07.txt) for the worldbuilding and the [opening](../living_wuxia/six_harvests.py) for an example built entirely from game records.

## Make a choice in the garden

At the opening, six ninety-day seasons have passed inside and just ninety days have passed outside. The previous five pickings have left 64 dried baskets on the racks after three deliveries. Twenty more are fresh. The crews have already used the household and seed shares. Ya can try to bind the bank with the living roots. Let Lan decide whether to risk sending dried herbs, ask what the contract permits, find another way to support the hillside or do something else.

```python
from living_wuxia import Chronicle
from living_wuxia.six_harvests import six_harvests, fill_order, mend_bank

start = six_harvests().dumps()
delivery = Chronicle.loads(start)
fill_order(delivery)
assert delivery.harvest.shipment("lift-4").quantity == 12
assert delivery.harvest.shipment("lift-4").received is None

repair = Chronicle.loads(start)
mend_bank(repair)
assert repair.harvest.lot("bank-roots").holder == "ya"
assert len(repair.gates.history("bough")) == 3
assert repair.scenes.player() == "lan"
```

These are alternative continuations. A shipment leaves the goods on the receiving shelf until `delivery.harvest.receive("lift-4")` succeeds. Assigning the roots leaves the repair to play. The outside keeper has no account of Ya’s request unless a message gets through. The gate permits cargo and power only.

## Measure land and elapsed time

`c.interiors` keeps the physical history and custody. `c.cosmos` records which world supports which. The parent passed to `add_world` sets the clock relationship. The three can change independently. `c.inner_worlds` keeps dated measurements, working land and the requirements of techniques tied to it. Registration creates no route, census, population or automatic entitlement.

```python
from fractions import Fraction
from living_wuxia.six_harvests import six_harvests, SEASON

c = six_harvests()
valley = c.inner_worlds.report("garden", exterior="sky")
assert valley.survey.area_km2 == 360
assert c.inner_worlds.plot("garden", "beds") == Fraction(8, 100)
assert valley.rate == 6 and valley.pace == "exceptional"
assert valley.local_since_survey == 6 * SEASON
island = c.inner_worlds.report("shoot", exterior="sky")
assert island.parent_clock == "garden" and island.rate == 2
assert island.relative_rate == 12 and island.residents is None
assert c.cosmos.crossings("sky", "shoot", mode="body") == ()
assert c.longevity.exposure("lan").elapsed == 6 * SEASON
assert c.longevity.exposure("xu").elapsed == SEASON
```

For a new place, register a clock, an arrival in the atlas and a founder through `c.interiors.found`. Establish the founder’s history through progression. A measured Inner World requires a lasting achievement of at least Inner World Formation. A borrowed function alone cannot supply it. The survey uses the founder’s highest demonstrated rank on its date as context. A subsequent regression, a new keeper or a world exceeding a typical band leaves that history intact. A second interior by the same founder can be surveyed with `branch=` and a description of what separately supports it. Only one is primary. A clock or chart entry alone cannot substitute for an interior.

The plot map is a set of disjoint areas in km². Use integers or exact fractions. A resurvey retains existing plots unless given a complete replacement. A map that would put more land into use than exists is rejected. If the bank takes part of a planted terrace, a forecast or picking that requires all eight hectares fails until the affected planting or the footprint is resolved. Free surface may include unusable terrain.

## Change a clock and check the cost

```python
from living_wuxia.six_harvests import garden, SEASON
from living_wuxia.inner_trade import forecast

c = garden()
farm = c.inner_worlds.farm("moonwort")
fast = forecast(c, farm, "bough", SEASON)
assert (fast.gross, fast.residents, fast.seed, fast.surplus) == (480, 300, 60, 120)
assert (fast.openings, fast.exported, fast.remaining) == (4, 48, 72)
c.inner_worlds.retime("garden", 1, body="xu", function="turn the spring",
                      costs={"qi": 1}, support="The keeper pins the wheel to the river.")
slow = forecast(c, farm, "bough", SEASON)
assert (slow.cycles, slow.openings, slow.exported) == (1, 4, 12)
assert c.reserves.get("xu", "qi").amount == 4
assert c.reading("shoot") == 0 and c.ratio("sky", "shoot") == 2
```

An intentional adjustment checks a current keeper or embodied local World Spirit, a living supported world, voluntary control, ability, injury, seals, available reserves and outlet. The charge pays for changing the wheel. Record what sustains the new rate. For continuous expenditure, [sustain_rate](../living_wuxia/seasons.py) can run a funded interval and fall back at exhaustion. For a natural change use `c.change_rate`. Both adjustments apply prospectively. Compare readings across each elapsed interval. Multiplying a new ratio by the entire past gives the wrong ages.

## Keep a working farm

Use an [InnerFarm](../living_wuxia/inner_trade.py) with a distinct planting key, a Phase VIII crop, a local cycle length, resident share and seed share. The optional first ripening is an absolute local date. Specify physical needs, laws and area per bed where they matter. A measured planting registered through `c.inner_worlds.plant` reserves land across seasons and is recovered from the save. `uproot` releases it, retires the key and preserves existing lots. A loose estimate can also be run on an existing Phase VIII interior.

```python
from living_wuxia.six_harvests import garden, SEASON
from living_wuxia.inner_trade import pick, export

c = garden()
farm = c.inner_worlds.farm("moonwort")
c.advance(SEASON // 6)
lot = pick(c, farm, evidence="The foremen confirmed all eight beds.", seed_keeper="ya")
assert c.harvest.available(lot) == 20
assert c.harvest.lot(lot + " residents").quantity == 50
assert c.harvest.lot(lot + " seed").holder == "ya"
c.advance(SEASON // 4 - c.now)
export(c, farm, lot, "first", 12, gate="bough", recipient="min",
       evidence="Lan signs the delivery tally.")
assert c.harvest.receive("first").quantity == 12
assert c.harvest.available(lot) == 8
```

Forecasts cover new ripenings after now through the given horizon in destination minutes. They assume steady rates, labour, habitat and access. Capacity already used, opening and closing instants, prior ripening, transit and expiry matter. The estimate follows the oldest fresh stock first, counts fresh arrivals by the deadline and leaves unsent or spoiled quantities in the remainder. It books no passage, pays no merchant and creates no stock. A harvest needs an actual picking at ripening. Settle weather, labour, claims, emergencies and losses as they arise. Earlier lots remain in the harvest records.

## Use the same gate in a fight

The Curtain of Eight Rains draws on all eight hectares. The existing art has an instantaneous power conduit, a trained function and a minimum charge. `c.inner_worlds.bind` adds the source footprint and physical conditions. One use consumes a leaf that could have carried a basket.

```python
from living_wuxia import Habitat
from living_wuxia.six_harvests import six_harvests

c = six_harvests()
c.arts.invoke("brace", "screen", "xu", target="Ferry steps",
              result="A curtain of roots catches the falling stones.")
assert c.gates.preview("bough", "cargo", 11, unit="basket").entry == c.now
assert c.gates.preview("bough", "cargo", 12, unit="basket").entry > c.now
c.interiors.habitat("beds", Habitat(), reason="The spring has diverted.")
assert not c.arts.active("brace")
assert "spring water" in c.arts.assess("screen", "xu").missing
```

A loss of working ground, physical conditions or supporting connection ends a dependent projection. Restoring the source permits a fresh attempt. A physical footprint establishes the area the technique draws on. For actual consumption, use the relevant reserves or goods. Keep the costs and the changes on both sides of the gate.

## Count homes and inherit a world

```python
from living_wuxia import Count, estimate_inner_worlds
from living_wuxia.six_harvests import garden

c = garden()
opening = estimate_inner_worlds(c.practitioners.current("reed-sky"))
assert opening.primary == Count(6_000_000_000)
assert opening.inhabited[0] == 10_875_957
assert opening.residents[0] == 199_717_683_840_000
assert c.population.report("gardens").residents == Count(2_400)
assert estimate_inner_worlds(c.practitioners.current("gardens")).primary == Count(1)
```

The opening model uses one primary world per exterior host and weights inhabited worlds by realm. The 2,400 valley residents already include Ya. The island has no survey of residents. Do not add either world to the exterior population or count a nested world again as an exterior host. Fractions are estimates. Use actual censuses for lived settlements.

If Xu dies, resolve support and custody separately. `c.interiors.entrust` records the successor’s actual access, claim and response. `release` ends custody. If an independent support has been established, use `c.cosmos.revise` for the new placement. Preserve dated surveys, records of residents and the clock relationship. A destroyed supporting world can interrupt a descendant’s access until the loss is resolved. [Phase VIII](../rules/phase-08.txt) governs the fates of bodies, souls, goods and inhabitants.

A survey, bound technique, registered planting or paid adjustment uses journal version `lw-24`. Reading a table, projecting a population and forecasting produce leave the journal alone. For a sealed handover through Scale VI, open the directory with `--through 23`. A Scale VII handover includes all 25 rule files and uses edition 24 (`--through 24`). [Scale VIII](scale-08.md) shows how a school can negotiate passage through an existing gate.
