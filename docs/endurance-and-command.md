# Package XXXV · When to stop the fight

“Keep his spear away while I mend the arm. If the mirrors start tracking me again, cut the thread that guides them.”

A player can give that instruction once. The keeper identifies the trained responses and the target. When the spear changes hands, the mirrors disappear or the fight reaches the crowded end of the bridge, reconsider what the order permits.

## Decisions at the table

| Situation | Keeper judgment | Engine responsibility |
| --- | --- | --- |
| Another wound on the same arm | What was hit, what repair is possible and who can make space? | [Local recovery](repair-load.md) prices overlapping repairs and retains interrupted work. |
| A counter might use the last free channels | What can the fighter sense and how much flow do they want to leave available? | [Defensive flow](flow-reserve.md) checks the combined burst and the actual impact. |
| Swords or beasts act independently | Which instructions were given and which enemies can they identify? | A working can offer a legal, paid release from its ordered list. A creature with a mind, motives and reserves of its own remains a participant. |
| The same contest lasts for hours | What remains unchanged, how long is plausible and what matters enough to interrupt? | One shared interval settles support, expenditure, local rates, renewal and review points. |
| A battle reaches the market | Which physical goods or structures were there, where were they and what evidence survives? | [Scar inspection](scar-consequences.md) checks the footprint and changes real supply, routes, habitats, springs or gates. |

Describe what the viewpoint can perceive. A player might feel the next shell form slowly. An enemy might see a tremor or hear a gap between wingbeats. Opposing reserve totals, instructions and hidden triggers belong in the keeper briefing until someone learns them. A depleted reserve or a lost arm can justify a request for terms. The character's purpose, ability to escape and trust in the opponent still matter.

## Direct an autonomous technique

Continue from an existing [maintained working](sustained-arts.md). The example uses a test fixture that creates a live contest and teaches Yu three releases. In a campaign the owner must already know each release and its `Release.working` must identify the ability that produced this particular working.

```python
from tests.test_combat_orders import school, river, screen, bind, sting
from tests.test_regeneration import damage
from living_wuxia import Chronicle, Move

c = river(16)
school(c)
c.sustained.direct("river", "flight", "bo",
    ("threat", screen), ("repair", bind), ("opening", sting),
    evidence="Watch Bo, cover the hand and pin him during a moult")
assert c.sustained.instruction("river", "yu", "bo") is None
assert c.combat.decide("river", "bo", "yu", Move("Swing")).reply == screen
damage(c)
c.regeneration.begin("mend", "yu", "arm", evidence="Trade the torn layer for a husk")
c = Chronicle.loads(c.dumps())
assert c.combat.propose("river", "yu", "bo") == bind
assert not c.combat.get("river").history
```

A cue offers the first currently feasible release against the named opponent. For multiple formations, check them in the order their maintenance began. Name a different target or change priorities with another `direct` call. Use `c.sustained.recall("river", "flight", reason="Let him approach")` to withdraw the order while keeping the wings aloft.

| Cue | Available response |
| --- | --- |
| `threat` | Guard, parry or counter a readable incoming move. |
| `repair` | While the owner's pulse is running, guard or parry a threat, or initiate a bind, interruption or attack. |
| `disrupt` | Interrupt a particular hostile working that is still active. The move names its working key. |
| `opening` | Take an established opening with an attack, bind or touch. |
| `pursue` | Attack, bind or touch a visible opponent already within reach. |

The ordinary NPC proposal and response paths consult these instructions. Explicit approaches, a chosen response and the keeper's reading of the scene remain available. For a protected player, read `c.sustained.instruction` with the opponent and optionally `incoming=move`. Follow the player's actual delegation. Pause for an unanticipated risk or a fresh choice. An instruction grants no additional turn, remote perception, free ally action or automatic hit.

Use `c.combat.resolve` for contact. The target still gets a response. A release can use the practitioner's own live domain and pays its actual cost. The normal timing, support, injury, outlet, pressure and exposure checks apply. Unit count changes upkeep. It does not multiply the number of strikes. A broken working loses its instructions. A fresh cast needs fresh orders. A sustained pressure contest already being metered needs no extra strike until something changes.

## Pass over an unchanged contest

Two Realm IX rivals hold opposite banks. Their challenge allows a week. Either wants to reconsider at nine tenths of their original full store. The keeper has established that both are maintaining their positions, with no fresh attack or unaccounted threat in progress.

```python
from tests.test_enduring_combat import river

c = river(9)
terms = dict(activity="Hold the banks", intensity="prolonged",
             review_at=(("yu", "qi", 90), ("bo", "qi", 90)))
forecast = c.combat.sustain("banks", "river", 7 * 1440, preview=True, **terms)
assert c.now == 0
receipt = c.combat.sustain("banks", "river", 7 * 1440, **terms)
assert forecast == receipt
assert receipt.elapsed == 2 * 1440
assert receipt.stops == ("yu · qi at 90%", "bo · qi at 90%")
assert not c.combat.get("river").closed
```

Each threshold is a whole percentage of that body's actual capacity. Choose one per measured pool. Realm I uses stamina. Later bodies can track both stamina and qi. A threshold already reached needs a decision now. This applies to the requested interval alone. Continuing below a threshold requires a fresh decision. An entry is a prompt to reconsider tactics, never a compulsory retreat.

The first due question, stage review, ward or working expiry, earlier depletion or selected threshold stops the interval. Ties stay together. Keep any remaining watch open while handling a due question. The normal [encounter guidance](enduring-combat.md) still applies to real injuries, broken supports and aggressive exchanges. New targets, arrivals, changes of intent or material dangers belong at the point they arise. When an arrival has a known time, schedule a turning before advancing the contest.

## Continuing an older campaign

New orders, threshold holds, paid reconstruction, flow reservations and confirmed scar consequences use journal version `lw-55`. Existing releases, injuries and outcomes replay at their recorded terms. New choices apply going forward. Keep private campaign files outside the repository.
