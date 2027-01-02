# Package XXXV · How long can the arm keep healing?

A shuttle master can usually mend a pierced forearm before the spear comes round again. If the next thrust tears the same muscle, she can still do it just as quickly. Doing it again takes more qi. Her choices include making space, letting a companion cover her, holding the wound stable or paying for the grip she needs immediately.

The keeper identifies the wound, the methods the character can actually use and the time the enemy gives them. The existing [injury and treatment rules](trauma.md) decide whether a pulse can repair that damage. The patient still has to survive the interval. Time, payment and remaining tissue damage come from the same engine records as before.

## Running a scene

For an existing injury on an embodied fighter, ask for a private estimate before spending anything.

```python
load, seconds = c.regeneration.load(body, incident)
offer = c.regeneration.quote(body, incident)
print(offer.repairs, offer.costs, offer.surcharge)
```

The surcharge is included in the quoted costs. The ordinary injury briefing shows repeated work at the site and the local seconds to clear it if left alone. The clock continues during other actions, even after the fight closes. An attack on the other hand has its own history. A right forearm and a right arm overlap. A right wrist and a right shoulder remain separate. For unfamiliar anatomy, keep the same precise site names.

If the fighter commits, call `c.regeneration.begin` with the same options and a fresh pulse key. Use the encounter clock as usual and call `finish` when due. A paid attempt leaves its load even if a new hit forces `interrupt`. A rejected quote or an unaffordable attempt has no effect. A fresh technique, a change from gift to art or another injury key cannot reset the tissue's history. Switching to a functional repair halves the additional charge and preserves its usual limits. Stabilisation protects against one aggravation without rebuilding tissue, adding load or paying a surcharge.

Keep the opponent's information private. A character can see the opposing hand tremble or a layer of silk peel away. Identifying how much qi the opponent has left requires separate evidence.

## Calibration

For a Realm XVI body with ordinary control and purity, six uninterrupted 18-point physical repairs on the same arm produced these prices. Each paid pulse ran for a fifth of a local second. The next started immediately.

| Payment | Share of reference reserve |
| --- | ---: |
| First | 0.025% |
| Second | 0.183% |
| Third | 0.634% |
| Fourth | 1.348% |
| Fifth and sixth | 1.525% |

At each payment take the largest amount the pulse proposes to repair on a single layer, capped at 24. Divide it by the smaller of 12 and the patient's realm number plus two. An 18-point physical repair alongside a 13-point vitality repair therefore adds 1.5 at XVI. This contribution fades linearly from payment over three ordinary flesh-pulse durations or six local seconds, whichever is longer. Each contribution expires independently, following the body through changes in local time.

Add the remaining contributions at overlapping sites and square that sum. Multiply by the smaller of three standard pulse prices and one eighth of the surcharge ceiling. The added cost is capped at one signature release, or six stamina at Realm I, before the functional adjustment. The standard pulse price is one stamina at I and the patient's normal defence or deep signature price at II–XXX. Learned arts keep their own cost floors, time requirements and limits. A depleted reserve, impaired circulation or qi set aside for defence can make an immediate repair unaffordable.

Saves through `lw-54` retain their recorded prices, including unfinished treatment. New payments use the `lw-55` reconstruction event. The original wounds and any prior care remain in the same journal.
