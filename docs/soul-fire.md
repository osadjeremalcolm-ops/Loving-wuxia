# XL · Personal fires and cultivation through work

Rong Xia has promised two portions of dew to the infirmary. During the firing she keeps frost on one dish while ash glows in the other. A rival draws heat from her left hand. The keeper asks what she is prepared to risk to reunite the two flames.

The patient cares about the medicine. Rong Xia cares about what she can repeat when the brass control ring comes off. Settle these outcomes separately.

## One working example

Start with an active maker named `yu`, ingredients in the hall and an existing alchemical formula accepting a blue flame. The [alchemy guide](creation-alchemy.md) covers ingredients, the station and the recipe. The complete test fixture in [test_soul_fire.py](../tests/test_soul_fire.py) uses Realm XI, two portions, Grade 13 and a quality-five furnace. A keeper can use any suitable path or laboratory.

```python
c.cultivation.begin("yu", path="Soul-fire alchemy", evidence="Returning Ember Scripture")
c.flames.kindle("coal", "yu", name="Winter flame", origin="Southern kiln",
                grade=13, traits=("blue",), heat=2, control=2,
                evidence="Survived three nights outside")
job = c.alchemy.brew("batch", "seasons", "hall", "yu", lots={"heart": "reed"},
                     portions=2, skill=3, evidence="A split temperature",
                     soul_fire="coal", cultivate=True)
bill = c.flames.firing("batch")
c.advance(job.duration)  # At equal clock rates with no intervening decisions.
result = c.fabrication.finish("batch", faculty="Dual heat",
                              evidence="Frost survives the rising steam")
work = c.cultivation.contributions("yu")[-1]
```

The flame draws from the maker at ignition. The calendar charges the actual job interval once. Each portion still needs ingredients. A qi-restoring product still draws its own measured fuel from the estate. The personal return carries a learned pattern and refunds no energy. Selling, serving and copying the recipe confer no second cultivation credit.

Use `cultivate=True` for work the maker personally performs as part of a path. This also works with a plain `fabrication.begin` project, including forging a weapon, making a tool or writing a manual. A cold preparation can support a resonance path without a fire. Omit the flag for ordinary commercial production. A practising maker on a paid dispensary commission needs an explicit `permission` account of the permitted experiment. Keepers decide whether a specific action genuinely trains the named path.

## Working limits

- **Custody.** A fire has an individual key, an origin, an owner and a body. A formula can require its name or one of its demonstrated traits. `requires` lists traits the operator needs. A sentient fire needs a recorded agreement at kindling. Use `lend(key, borrower, evidence=..., agreed=True)` for a handover and omit the borrower to return it. The lender cannot use the same fire during the loan. A seal, refusal or extinction prevents operation. `condition` records voluntary withdrawal as `withheld`. A destroyed ember cannot simply be toggled back on.
- **Heat and control.** Registered fires supply both workshop inputs within −2 to +2. The maker cannot stack hand-entered bonuses. Each four divisions of shortfall, rounded up, lowers heat by one. A hotter fire from a higher major grade with negative effective control scorches a delicate recipe. Purity loss and taint penalise control once per 25 points. Half the strain limit costs another point.
- **Sustainment.** Each started interval of `persistence` local minutes consumes one unit of tolerance. Add a unit for each major grade short of the work. Pay one ordinary release per unit at the recipe's realm, adjusted for control, purity and the fire's percentage efficiency. Unranked work uses the maker's reference. Before circulating qi, the maker pays stamina. The fire and any tool drawing on the same reserve must fit the outlet together. `repair` buys back one unit of tolerance and clears up to 25 taint with a personal release.
- **Existing workshops.** Untracked furnace fires keep the established `flame`, `heat` and `control` controls. Name-only declarations cannot stand in for an already registered fire. Personal fires can power furnaces, forges and kitchens.

## What returns

| Workshop result | Personal result | Consequences |
|---|---|---|
| Sound product | Clean return | Keep the product. Record the paid exercise and any demonstrated faculty. |
| Sound product | Lost return | Keep the product. Set `returned=False`. The fire takes strain and taint. |
| Spoiled product | Clean return | Set `returned=True` and supply evidence. The viable technique can survive the lost ingredients. |
| Spoiled product | Lost return | The fire takes an extra strain and 25 taint. The maker can still learn from the attempt. |
| Abandoned project | Unresolved | The opening costs remain spent. No completed work or evolution proof exists. |

By default a successful batch returns cleanly and a spoiled batch does not. Supply the observed outcome whenever it differs. A loan or failed return allows reduced practice credit and leaves no independent faculty. Repeating the corrected movement without the school’s ember can establish an independent result later. Judge a genuine realm achievement or integration separately through `c.cultivation.demonstrate`. A high-quality medicine alone establishes neither.

## How the fire changes

Use `c.flames.evolve("coal", "batch", "deepen", evidence="The branch closes without the ring")` after a demonstrated independent return. A given firing can support one change. The keeper supplies why the change is justified.

| Change | Additional terms | Persistent result |
|---|---|---|
| `deepen` | None | Improve control one step, up to +2. |
| `divide` | `other` gives a fresh key and `name` identifies the child | Transfer one spare unit of tolerance to an independently tracked branch. Both still draw from their operator's actual reserve. A sentient parent must agree. |
| `assimilate` | `other` identifies a compatible, unstrained, untainted donor | Inherit its properties and requirements. The donor is extinguished. A sentient donor must agree. |
| `transform` | Supply a new `name` and `traits` | Replace the former properties and reverse heat. A prior branch can preserve the old recipe. |
| `reassess` | `other` identifies a second completed job | Advance one division after two independent returns of at least Q3 above the current grade. Both observations are spent. |

Inspect `c.flames.get(key)`, `history(key)` and `firing(job)` privately. Reveal only what the player can see or identify. The site, its funds, the alchemist, the spiritual fire and the eventual consumer retain their own histories.
