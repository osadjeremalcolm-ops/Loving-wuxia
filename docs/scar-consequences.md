# Package XXXV · What the flood took

At the ferry, the fight has ended. A ferryman points to the missing sacks below the loading stair. The road was surveyed before the duel. The tea and the mirror that lights the warehouse were only identified when he unlocked the door.

## Running the inspection

Keep using the [original battlefield survey](battlefield-damage.md) for known roads, habitats, springs and buildings. When an actual release leaves a physical scar, a keeper can also settle newly discovered damage before the ground is restored. The keeper identifies the assets at risk, their position and cover, and the evidence for what happened. Most scars need no additional entry. A scar on an empty projection can stay empty.

This example uses a small river court and an operating two-way mirror from the tests. Six of ten sacks are gone. The ferry office has a record of the stock before the fight.

```python
from tests.test_scar_consequences import court, mirror, stock, strike

c = court()
mirror(c)
stock(c)
event = strike(c)
d = c.battlefield_damage

# Private, read-only inspection at the outer edge of the four-metre scar
assert d.inspect(event, "stock", "sacks", 4700, resistance=10).force == 7
assert c.economy.ask("yard", "tea") == 20
d.expose(event, "stock", "sacks", 4700, resistance=10, lost=6,
         evidence="Four sacks are dry. Six seals surfaced in the river.")
assert c.harvest.balance("sacks").lost == 6
assert c.economy.ask("yard", "tea") == 26

d.expose(event, "gate", "up", 700, resistance=28,
         evidence="The receiving glass split along its frame.")
assert c.gates.preview("up", "cargo") is None
assert c.gates.preview("down", "cargo") is not None
c.expressions.repair(event, evidence="The ferry hands refilled the bank.")
assert c.gates.preview("up", "cargo") is None
c.gates.reopen("up", reason="A glassworker replaced the damaged pane.")
assert c.economy.stock("yard", "tea") == {"sacks": 4}
```

Use the combat line's signed millimetres. The original footprint determines distance, altitude, full force in the inner half and half force rounded up near the rim. Resistance comes off the result. Inspection returns `None` if the asset is outside the footprint or protected against the full impact. It spends nothing. A committed effect appears in `d.damage(event)` and persists through save and reload.

| Feature | What changes | What restores it |
| --- | --- | --- |
| `route` | Each point adds 15 minutes of delay. Five points close the route. | Repair the scar. Independent obstructions remain. |
| `habitat` | Disturbance on the habitat's clock. Five points block renewal. | Resolve the particular pressure in `c.wilds`. |
| `spring` | Each point lowers the shared vein's condition by one, down to zero. | Document the restoration through `c.husbandry.revise`. |
| `gate` | Five points close the named direction and cut workings carried through it. | Reopen the repaired gate. Interrupted arts require a fresh cast. |
| `stock` | Enter the observed number of lost units from an existing local lot. The market sees the reduced inventory. | Replenish supplies through play. Repairing the ground leaves the loss on the books. |

The engine rejects a second application to the same feature, including aliases for a shared spring. The original survey stands even for misses. A newly split lot or a gate reopened after the strike cannot be charged to it. Other scars remain independent.

Keep the inspection private until the characters have a way to learn the result. Farm recovery, emergency purchases, accusations and relief efforts depend on who witnessed the damage and who can act. Continue through the existing economy, ecology and social systems when those decisions matter.
