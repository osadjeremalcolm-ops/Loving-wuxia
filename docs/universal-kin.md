# Families on the Reed Sky

Use `family` to describe the household that raised the person. Use `clan` for a wider lineage, its teaching, membership and powers. A family can be poor while its clan owns half the valley. A family can also believe a child has no talent while the child's spiritual potential remains untested.

## A seventh son

In this example the family wants the missing half of a lease. The player's older brother is working on his own copy. The GM decides whether he will share it. The player decides whether to ask.

```json
{
  "name": "Mu Yun",
  "people": "human",
  "age": 15,
  "family": {
    "kind": "birth",
    "name": "Mu House of the Western Steps",
    "status": "declining",
    "history": "The court took the terraces after a fire destroyed the tax ledger.",
    "duty": "Bring back a copy of the missing half of the lease.",
    "belief": "His channels will never open.",
    "treasury": 4,
    "order": 7,
    "ordinal": "son",
    "siblings": 6,
    "parents": 2,
    "grandparent": true,
    "members": [
      {"role": "parent", "name": "Mu He", "rank": 3, "state": "home"},
      {"role": "second-parent", "name": "Li Yun", "state": "deceased"},
      {"role": "sibling-2", "name": "Mu Ji", "age": 20, "state": "away",
       "profession": "scribe", "attitude": "Wants Yun to earn his trust.",
       "ambition": "Reconstruct the lease.", "exercise": "matching the edges of torn paper"},
      {"role": "kin-aunt", "relation": "aunt", "name": "Mu Xue", "age": 48,
       "profession": "architect", "state": "home"}
    ]
  }
}
```

## What to bind

All these choices can be left to the seed. The local roll records named people with individual bodies, locations, motives and histories. For distant branches and large populations use the organisation census.

| Family field | Meaning |
| --- | --- |
| `kind` | `birth` records descent. `adopted` records recognition and rights without attributing the adoptive parents' bloodline to the child. `orphan` preserves descent from deceased parents. `{"kind":"none"}` skips the entire household and takes no other family fields. |
| `name`, `status`, `history`, `duty` | The house's full name, fortunes, shared past and expectation. The generated statuses are `established`, `declining`, `rising` and `displaced`. Other descriptions are accepted. A duty records an expectation and leaves the player's response open. |
| `belief` | A private view held by the family about this character. The GM decides how and when that opinion is expressed. |
| `treasury` | Nonnegative whole coins in a separate household account. No automatic right to spend them. |
| `parents`, `grandparent` | One or two recorded parents. Set the boolean `grandparent` to include or omit the first parent's parent. A blank in the roll leaves the unrecorded person's fate open. |
| `order`, `ordinal`, `siblings` | One-based order among children, sons or daughters. `ordinal` takes `child`, `son` or `daughter`. Named siblings exclude the player, with up to 99 on this local roll. The first `order - 1` are older and the rest younger. In a seventh-son draw these six older siblings are brothers. Add other relatives outside this count with `kin-` roles. |
| `members` | A list of partial overrides. Each role occurs once. Missing names and details are filled in automatically. |

Each member's `role` is also their persistent person ID. Use `parent`, `second-parent`, `grandparent`, `sibling-1` through `sibling-99`, or a unique ID such as `kin-guardian`. Supply a `relation` for extra kin. This label records how the house describes the relationship. Only the parent and sibling roles in a birth or orphan household establish descent for the player. The GM can record further ancestry through the lineage service when it becomes established.

A member may specify `name`, whole years of `age`, `people` (human, fox, crane, eel, ember or sapling), `profession`, cultivation `rank` (0–30), a private [career](cultivation-history.md), and a private `attitude` towards the player. Set `state` to `home`, `away` (at the local market), or `deceased` (a memorial entry at opening, age at death). Use `ambition` for a personal objective. Pair it with `exercise` to schedule one relevant rehearsal during ordinary background time for a living relative aged five or older. A custom ambition by itself leaves the method to the GM. No one spends time before play begins.

## After entry

```python
from living_wuxia.universal import start_world

c = start_world(seed="western-steps", blueprint=blueprint)
ties = c.households.kin("hearth", "player")
ancestors = c.lineages.ancestors("player")
holder = c.households.holder("hearth", "treasury")
balance = c.markets.balance("hearth")
opinion = c.social.standing("sibling-2", "player")
work = c.training.history("hearth/sibling-2")
```

The household keeps the first living adult on the roll as treasurer. When all are minors or deceased the treasury has no holder. An adult keeper also maintains a `house-roll` institution with the player's recorded duty. The family's private opinions, individual ambitions and full genealogy are GM information. A transmigrated newcomer receives no household history from these records alone. Give them evidence through a meeting, letter or inspection in play.
