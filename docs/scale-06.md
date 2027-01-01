# Scale VI · The first knot on the red reed

Wen has five metres to run. Fei has a choice of two metres of dry planks or a metre across loose bamboo. Judge Qiu is watching for the first clean knot. The [complete chapter](../rules/scale-06.txt) gives the measures and the twenty expressions of the Dao of Crossing.

```sh
python3 -m living_wuxia --power
python3 -m living_wuxia --power --save red-reed.json
python3 -m living_wuxia --resume red-reed.json
python3 -m living_wuxia --resume red-reed.json --recall thread
python3 -m living_wuxia --power 3
python3 -m living_wuxia --power scale
python3 -m living_wuxia --power reach
python3 -m living_wuxia --power endurance
python3 -m living_wuxia --power authority
python3 -m living_wuxia --rules S6.3 S6.10 S6.12
```

The first command opens Fei's perspective. Use a fresh name to save a private journal. A rank from 1 to 30 or a table name is a read-only keeper view. [Package XXXII](physical-scale.md) sets the current body, movement, impact and renewal comparisons. The original Scale VI chapter remains available for historical reference. The Python examples below each start independently.

## Resolve a beat in the yard

```python
from living_wuxia import Chronicle
from living_wuxia.reed_race import reed_race, straight_race, read_the_heel, take_the_float

c = reed_race()
before = c.dumps()
assert straight_race(c).margin_us == -22_000
assert c.dumps() == before
other = Chronicle.loads(before)
read_the_heel(c)
take_the_float(other)
assert c.power.race_result("rush").margin_us == 8_000
assert other.power.race_result("rush").margin_us == 14_000
assert c.reserves.get("fei", "stamina").amount == 3
assert other.reserves.get("fei", "stamina").amount == 1
assert c.bouts.get("reed").winner is None
print(Chronicle.loads(c.dumps()).scenes.inspect())
```

In [this continuation](../living_wuxia/reed_race.py) the heel thread gives a real warning. If Wen feints, establish the feint and its consequences first. A positive margin means the responder arrived earlier. Time is measured from the first cue through the later arrival. The [timing service](../living_wuxia/power.py) charges each participant once, advances the common clock once, records the agreed movement in the live bout and preserves the next decision. The GM can offer other approaches, interrupt the exchange or adjudicate the knot using the existing rulings and bout procedures.

## Calibrate a particular use

```python
from living_wuxia import Body, Person, Reserve, benchmark, stage_band
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
c.people.add_person("yu", Person("Yu"), Body("Human"), place="willowwake")
c.progression.establish("yu", 4, basis="Foundation held through winter", functions=("brace",))
c.reserves.set("yu", "qi", Reserve(8, 8, 4), reason="Morning")
assert benchmark(4, "reinforced") == (40_000, 100_000)
assert stage_band("peak", 300) == (540, 900)
c.power.calibrate("lintel", "yu", "reinforced", function="brace", costs={"qi": 3},
                  uses=("grip",), basis="Raised the same weight yesterday")
c.power.check("lintel", 30_000)
c.power.exert("first", "lintel", 30_000, result="The door opens by a hand")
assert c.reserves.get("yu", "qi").amount == 5
```

A calibration names the body, sustained attainment, method, evidence and optional expenditure. Choose `value` for an individual result. Omitting it adopts the lower reference for a band or the sole value for a fixed comparison. Where a figure is qualitative, provide actual evidence and a value for a measurable action. A practitioner can exceed the ordinary band. An established grade or stage never multiplies every attribute.

| Measure | Unit | Additional evidence |
| --- | --- | --- |
| `lift`, `reinforced` | kilograms | Active reinforcement requires a function and a positive cost |
| `sustained` | km/h | Travel mode, enabling function and a matching route |
| `burst` | km/h | Maximum demonstrated short course in `burst_m` |
| `reaction` | microseconds | Initial response to a cue that was perceived |
| `attack`, `detail`, `detection` | metres | Directed reach, focused examination or disturbance detection |
| `impact` | metres | Demonstrated radius of physical disruption, a function and its active price |
| `domain`, `prepared` | metres | Concentrated radius or prepared influence |

The same body can have several methods. Reassess after an attainment revision or change of form. An injury can block the kind, travel mode, named function or another required use. Temporary aid must last through the required movement. For prolonged work use the continuous expenditure rules below. A discrete exertion records only its immediate cost and private result.

## Fly an actual route

```python
from living_wuxia import Body, Person, Reserve
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
c.people.add_person("lan", Person("Lan"), Body("Human"), place="willowwake")
c.progression.establish("lan", 4, basis="Holds the blade in flight", functions=("sword riding",))
c.reserves.set("lan", "qi", Reserve(8, 8, 4), reason="At the landing")
c.atlas.set_budget("lan", "flight", 20, reason="Time under the wind screen")
c.power.calibrate("sword", "lan", "sustained", mode="flight", function="sword riding",
                  costs={"qi": 3}, basis="Practised over open water")
trip = c.power.plan("sword", "flight")
assert trip.arrival - trip.start == 15
c.power.travel("sword", trip.legs[0])
assert c.atlas.position("lan") == "quay"
assert c.atlas.budgets("lan")["flight"] == 5
assert c.reserves.get("lan", "qi").amount == 5
```

The live route determines access, distance, exposure, delay and any existing budget. Costs here cover one leg. Replan after a change. A scheduled interruption before the end requires separate resolution. An instant portal needs its established passage. Ordinary speed cannot substitute for the passage.

## Separate detection from action

```python
from living_wuxia import Body, Person, reach
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
c.people.add_person("yan", Person("Yan"), Body("Human"), place="willowwake")
c.progression.establish("yan", 4, basis="Foundation established")
for kind in ("attack", "detail", "detection"):
    c.power.calibrate(kind, "yan", kind, basis="Measured from the south bank")
assert c.power.at_place("detection", "white-ox").at_high == "full"
assert c.power.at_place("detail", "white-ox").at_high == "outside"
assert c.power.footprint("attack", 100, radius_m=2).at_high == "partial"
assert reach(9).assess("detection", 500_000).at_high == "unknown"
assert not c.known("yan")
```

The [reach tables](../living_wuxia/reach.py) describe geometry under favourable conditions. The outer detection distance for World Spirit Awakening needs an individual ruling because the earlier figure was ambiguous. Focused examination and directed attacks retain their own values. A surface comparison requires two surveyed surface locations. Establish intervening layers, obstructions, concealment and any actual knowledge separately.

For a learned technique, calibrate a reach tied to a required function of the art. Use `c.power.invoke(use, key, art, distance_m, target=..., result=..., radius_m=...)` once for the measured activation. It delegates the cost, learning, prerequisites, occupied slots, laws and duration to Arts. Use `duration` for a continuing effect. Geometric coverage alone grants no hit, sensory account, domain supremacy or damage. Apply actual injuries, environmental changes, testimony and subsequent effects through their existing owners.

## Run a sustained exchange

```python
from living_wuxia import Body, CombatPace, Person, Reserve, preview_tempo, sustain_tempo
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
c.people.add_person("an", Person("An"), Body("Human"), place="willowwake")
c.progression.establish("an", 3, basis="Maintains an independent reserve")
c.reserves.set("an", "qi", Reserve(50, 100, 20), reason="Half full")
c.intervals.begin("watch", "an", 60, activity="Hold a shield", limits="Stay at the gate",
                  interrupt_for="Arrival of the relief")
pace = CombatPace("an", "qi", "intense", cycle=1, use="guard", benchmark="low")
assert preview_tempo(c, pace).boundary.duration == 10
effort = sustain_tempo(c, "first", pace, reason="Hold against the rain")
assert effort.flows[0].after == 0
```

Use a demonstrated duration in local minutes for an individual pace or where the [comparison](../living_wuxia/tempo.py) depends on a calendar, world or Dao. Supply concurrent paces together. Actual capacity, outlet, replenishment, scheduled decisions and expiring support determine the stopping point. Use ordinary `Pace` for a specific cost or a supported period of rest. Recovery of a lost function requires evidence in Endurance even after reserves refill.

The journal stays at its previous version until it uses newer records. Power measurements, exertions and timed exchanges introduce `lw-23`. A sealed Scale V handover opens with `--through 22`. A sealed Scale VI handover opens with `--through 23`. The default edition now includes [Scale VII](scale-07.md). The original measured map keeps its Scale V records until the campaign adopts specific methods.
