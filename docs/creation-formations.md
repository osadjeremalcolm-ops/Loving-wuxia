# V · Formations, arrays, inscriptions, talismans and seals

The old river gate has enough power for two hard impacts. The third will get through.
The abbot can order the watch to reserve the wall for the strongest attacks, ask a keeper
to bring a charged stone, or risk meeting the third blow with his own protection.

## Run the river gate

Use a measured XI cultivator called Yu with at least 120 billion uncommitted qi and the
ordinary outlet of 50 billion. This example establishes an existing array with an empty
well. For a new construction, use the studio process below.

```python
from living_wuxia.formations import Anchor

f = c.formations
f.install("wall", "yu", "Bell at Low Water", kind="array", grade=25, quality=3,
          rank=11, roles=("guard",), radius_m=12, topology="ring",
          anchors=(Anchor("bell", -8), Anchor("quay", 8), Anchor("chain", 0, 6)),
          evidence="The old posts still carry the same note")
for amount in (50, 50, 20):
    f.charge("wall", "yu", amount * 10**9, evidence="Fed through the low return")
price = f.activate("wall", "yu", 600, evidence="The third post answered")
preview = f.estimate("wall", 8)
```

The charge came out of Yu's real reserve. Three measured releases respected the outlet.
The local ten-minute watch costs five billion up front and fifteen million per second,
leaving 106 billion available for impacts. At sound quality a block costs 0.075 percent
of the reference store times the square of the pressure absorbed.

| Incoming pressure | Absorbed | Spent | Remaining store | Through |
|---|---|---|---|---|
| 8 | 8 | 48,000,000,000 | 58,000,000,000 | 0 |
| 8 | 8 | 48,000,000,000 | 10,000,000,000 | 0 |
| 8 | 3 | 6,750,000,000 | 3,250,000,000 | 5 |

For adjudicated siege hits outside personal combat, call
`f.intercept("wall", 8, evidence="The ram struck the chain")` once per impact.
For an encounter, use `f.protect("wall", "yu", "yu", evidence="Cover the watch")`.
The combat resolver spends the screen automatically between pre-raised wards and a
practitioner's own reactive art. A miss costs no impact energy. Read
`f.impact(event, body)` afterward. Recording a second siege hit would double-charge the wall.

## Build a new core

Draft a studio `Blueprint` for the chosen realm and grade. Name the physical requirements
and include labour, expenses, station or Dao conditions as appropriate. Apply actual lots
through `c.creation.apply`, let the campaign clock cover the labour, finish through
`c.studio.finish`, then field-test the final revision through `c.creation.test`.
Pass the proven work key as `core=` at installation. The builder must hold the intact,
unmarketed, uncommitted object. The new work inherits its grade, realm and quality and
cannot skip its complexity or Dao requirements. The installed core remains in the
provenance record and cannot be sold, transferred or installed a second time.

## Thirty-six operating decisions

| # | Decision | Consequence in play |
|---|---|---|
| 1 | Choose the work | `install` distinguishes formation, array, inscription, talisman and seal. Roles can overlap. |
| 2 | Grade the construction | Forty-four grades share the creation scale. More advanced construction can improve support within the combat cap. |
| 3 | Measure finish | Quality affects paid activation, upkeep, pulse expense, impact efficiency and component wear. |
| 4 | Set complexity | Eight levels. Coordination beyond a simple pair increases the power bill. |
| 5 | Choose the realm | All thirty use the energy and reach tables. Realm I uses a wound spring and stamina. Higher workings draw qi. |
| 6 | Establish scope | A measured radius beyond usual reach and higher-world applications need an explicit authority. Oversized fields pay for the enlarged footprint. |
| 7 | Measure anchors | Every `Anchor` has local coordinates, a distinct key and surviving integrity. |
| 8 | Set a central heart | A broken first node disables central and directional circuits. |
| 9 | Close a ring | Three or more anchors must all survive. One cut opens the circuit. |
| 10 | Aim a directional field | Facing selects the covered half of the disk. The centre line counts. |
| 11 | Distribute a network | Explicit links determine the largest connected group. Broken bridges can defeat a numerical majority. |
| 12 | Provide fallback | An independent quorum can keep a damaged work running at reduced strength. |
| 13 | Establish custody | `permit` changes another user's authority. Spending rights at an estate are checked separately. |
| 14 | Inscribe an object | The physical `host` must exist and be in the operator's hands. A listing prevents use. |
| 15 | Transfer a talisman | `hand_over` transfers the bearer of a loose, unused token locally. |
| 16 | Set a trigger | Activation checks the cue. An ignited token cannot be charged or activated again. |
| 17 | Seal a function | Name the exact functions and target. The progression owner suspends those uses, preserving attained rank and stored balances. |
| 18 | Lend a function | An aid can temporarily support practice. A concurrent seal still wins. Local expiry follows changes of clock rate. |
| 19 | Size the store | The standard vessel holds twelve percent of the realm reference. Explicitly measured capacities are supported. |
| 20 | Charge personally | A personal release checks current quality, reserve, outlet, circulation and injury. |
| 21 | Draw from a vein | `charge(..., estate=...)` needs sufficient concentration, local permission and previously delivered formation allocation. |
| 22 | Feed a stone | `charge(..., stone=...)` drains whole assayed units. Only usable content reaches the array. |
| 23 | Pay upkeep | `quote` previews activation and the entire local term. Ending early returns no power. |
| 24 | Guard a body | `protect` selects local dependants, covered damage and a minimum pressure. One screen responds per impact. |
| 25 | Release an attack | `bind` registers a specific `Move.formation` order. Timing, positions, action and local charge are checked again at use. |
| 26 | Coordinate control | Strike, guard and control buy force, defence or circumstances. Combined battlefield help stays within four points. |
| 27 | Staff a station | Each ordered substitute needs the named function, consent, presence and bodily control. Injury can force a change of operator. |
| 28 | Deploy a weapon group | `volley` requires two live blades. Actual weapons pay their releases and take contact wear. The GM establishes contact. |
| 29 | Gather cultivation supply | `gather` transfers stored power into an unrefined intake lot and charges handling. Personal refinement remains separate. |
| 30 | Support production | `nurture` spends once on a local planting. Improved quality still faces bed capacity, season, expiry and irrigation limits. |
| 31 | Use a gate | `conduct` sends power through an existing permitted passage. Its opening, direction and throughput still apply. |
| 32 | Change a clock | `watch` temporarily changes a child world's rate for a paid interval, advances the real campaign and restores the prior rate. |
| 33 | Assign a spirit | A named spirit and mandate permit automatic defence of designated bodies without the keeper's continued presence. The GM interprets its intent. |
| 34 | Require a Dao | Check the operator's real path, comprehension and suppression. A title alone gives no authority. |
| 35 | Investigate and conceal | `investigate` records successful discoveries. `known` limits targeted counters. `observe` charges both an alarm and an opposing veil. Only a detected subject enters the alarm record. |
| 36 | Counter, fail and repair | `counter` pays for the GM's measured damage. Lost topology ends a working and releases its seal. `repair` spends on inactive components. A separate ignition is required. |

`brief` and `circuit` are private keeper views. The GM determines what a person could
learn from a sound, flash, injury or witnessed failure. Use the ordinary testimony
records for disclosures. A field's stored number alone never declares the outcome of a
siege, the truth of a report or a practitioner's willingness.
