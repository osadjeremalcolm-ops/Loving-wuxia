# Package XXXV · Leave room for the bell

“You can finish the thrust with both hands. How much will you leave for the spear coming back?”

A cultivator can have most of their qi left and still be unable to deliver enough in one second. A standing order lets the player or keeper decide how strongly to prioritise protection before the next exchange. Nobody has to issue an instruction for every hit.

## Give a standing order

Start with the learned bell in [Protective arts](protective-arts.md). Between actions, set the percentage of the live outlet to hold for passive protection.

```python
c.protection.attune("bo", "bell", reserve_flow=40, keep=10,
                    evidence="Leave two fifths of each burst for the bell")
limit = c.protection.release_limit("bo")
```

These two percentages have different jobs.

- `reserve_flow=40` limits discretionary releases to 60% of the available burst. The bell can draw more than its reserved share if the rest is still free.
- `keep=10` stops automatic protection from spending the last tenth of the stored pool. Bo can spend that qi deliberately.

The order is free. Only actual discharges, upkeep and landed impacts cost anything. A depleted pool, hostile technique, exhausted outlet or loss of support can still defeat protection. Realm I uses stamina. Realms II–XXX use qi, limited by the lesser of actual output and circulation. A weakened channel can shrink both shares.

The character and each contact can start with `reserve_flow` in their optional `defence` settings. Supply at least one learned protective art. Reissuing `attune` replaces the complete order. Use a whole percentage from 0 to 100. Zero restores the original handling. A value of 100 still allows unpriced moves, surrender and protective interceptions.

## Check the next decision

At a live outlet of 50 billion qi, reserving 40% leaves 30 billion for active use. A 15 billion signature art amplified to 18.75 billion leaves 11.25 billion for a further release during that second. A proposed second full signature would exceed the order. A keeper can suggest a lighter method, more time or a deliberate change of order.

The engine checks the complete cost at release, including equipment, support and amplification. Charging a large technique, forcing an impaired limb and starting a healing pulse also use this allowance. An interrupted paid pulse still counts. Each burst runs for a local second from its first payment. Retuning and save reloads preserve spent flow. Continuous effort and maintenance keep their own measured rates.

Use `c.combat.preview` to check the proposed exchange. An unaffordable release fails before commitment. `c.protection.release_limit(body)` returns the remaining allowance now, before separate balance and technique limits. It returns `None` without an active flow order. `c.protection.preview(action, margin=...)` estimates a landed hit at the proposed contact time under the order. The actual result remains on `impact.interception`.

The keeper can explain the tradeoff through the practitioner's senses. A bell already ringing thin might prompt a warning before a costly riposte. Let the player decide whether to take that risk. An opponent sees only what the fiction establishes.

The first positive flow order records a version `lw-55` event. Earlier orders retain their original defaults and event format.
