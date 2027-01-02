# XL · A life of cultivation

Rong Xia can make two good pills and still lose control of her own flame. She can also spoil the medicine and discover how to keep frost on one hand while the other glows. Pay for a single firing, settle the medicine, then ask what she can do again tomorrow.

Run two short scenes and their save checks. Supply a number from 1 to 30 for a keeper's reference to a realm, its internal stages and ten possible demonstrations.

```sh
python3 -m living_wuxia.path_examples
python3 -m living_wuxia.path_examples 11
```

[The wild opening](beast-openings.md) puts the player in the shallows as an ordinary carp. [Beast cultivation](beast-cultivation.md) follows a salt horn through a feeding, a long sleep and a choice of adaptations. [The soul-fire workshop](soul-fire.md) covers the consequences of a lost return, borrowed power and a fire that can refuse.

## The first ruling

Ask what the character actually does, what the work costs and what still works when circumstances change. Pick the service that owns that activity. Let the player describe it in their own language. Keep private scores, threats, hidden bloodlines and alternative answers out of the scene.

```python
from living_wuxia import Chronicle, start_world

c = start_world(seed=82, blueprint={
    "people": "human", "age": 600, "rank": 11,
    "cultivation": {
        "path": "Body cultivation", "stage": "middle",
        "evidence": "Held the bridge in a shifting current.",
        "refinement": 32, "achievement": 17, "integration": 10
    }
})
a = c.cultivation
who = "player"
assert a.get(who).progress == 59
c.training.begin("arch", who, "Feel where the stone gives way")
price = a.minimum(who, 10, pool="qi")
c.advance(10)
entry = a.train(who, "pier", course="arch", minutes=10, pool="qi", amount=price,
                evidence="Shifted the load along the arch.", faculty="Sense the load")
assert entry.refinement > 0
assert a.get(who).stage == "middle"
a.demonstrate(who, "rival", achievement=2,
              evidence="Shielded a single pier inside a rival domain.")
assert a.get(who).stage == "middle"
a.review(who, evidence="Kept the shield on that pier when the support boat capsized.")
assert a.get(who).stage == "late"
assert c.progression.get(who).rank == 11
assert Chronicle.loads(c.dumps(compact=True)).dumps() == c.dumps()
```

The 10 minutes are local to the scene. Use the time and interruption services when the choice is still open. An exercise can be settled retrospectively only for an available interval. The engine checks course ownership, attention, travel, duties, prior work, recent seals, injuries and the supporting chapter. A previously borrowed function can support rehearsal while the loan remains valid. It cannot become an independent faculty through that rehearsal.

## How the four stages work

One hundred points describe readiness for review. Forty come from refinement, forty from establishing the realm's defining ability and twenty from integrating that ability. A change in readiness never advances the character by itself.

| Condition | Required readiness | What has held | Capacity | Outlet and circulation | Density | Combat adjustment |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Newly advanced | On crossing | A first result, still unsettled | 55% | 80% | 90% | +0 |
| Early | 0 | Repeatable performance | 75% | 90% | 95% | +0 |
| Middle | 25 | Adaptation to a change | 100% | 100% | 100% | +1 |
| Late | 60 | Performance under opposition | 140% | 115% | 110% | +1 |
| Peak | 90 | Full scope of the present achievement | 200% | 130% | 125% | +2 |

Capacity includes density. The volume adjustment is capacity divided by density. Additional capacity starts empty. An unsustainable surplus dissipates on contraction. A measured individual and an active method still have their own adjustments. At Domain Formation, Middle provides a reference trillion qi and a 50 billion outlet. Peak provides two trillion and a 65 billion outlet. A 100 billion release still needs a solution to the delivery problem. A bodily or spiritual measurement takes priority over a stage estimate. The combat system uses the assessed stage once, even when an older attunement remains in the record.

- **Time and supplies**. A discretionary exercise costs at least one stamina unit per hour or an ordinary qi release per hour at the demonstrated discipline, prorated. A named alternative reserve uses its own units. A workshop, native activity or foundation exercise has its own costs. Never charge an additional discretionary exercise for the same work.
- **Pace**. Four active hours per local day over the difference between two reference attainment ages yield forty refinement at ordinary aptitude and quality three. This is a calibration for ordinary study. The engine preserves exact fractional work. Aptitude ranges from 80 to 200 percent. Quality from zero to five scales productive time from 70 to 120 percent. Dependent work gets half credit. A keeper can document a genuine change from an encounter, opportunity or long history directly with `demonstrate`. A duplicate source or repeated proof cannot count again.
- **Bottlenecks**. An `obstruction` records a cause, remedy and observation. Clear it with changed evidence. When the outcome is uncertain, use `review(..., uncertain=True)` with the existing d20 ruling. Base difficulties are 12, 14 and 16. A partial result keeps the prior stage and the work. A retry needs a changed circumstance. A settled demonstration needs no die.
- **Foundations**. The [method exercises](method-progression.md) retain their existing effects. With at least fifteen integration, an exceptional foundation can trade a ten percent gain for a ten percent loss on a different energy property. A replacement retires the previous trade. The next major realm needs fresh assessment.
- **Breakthroughs**. Peak and 100 allow the ordinary attempt. A specific alternative feat with a reason can replace preparation through `exception`. The established progression service still owns consent where applicable, the cost and the durable change. Rank zero can make a first natural crossing. Realm XXX has no next rank. Age and shape impose no promotion or ceiling.

## Personal paths and shared work

`TRADITIONS` holds 48 examples. Each describes an exercise, a development and a vulnerability. `realm_examples(rank)` gives ten possible demonstrations of that rank, including five lives in animal form. `milestones(rank)` gives the four tests within it, the next question and a risk. The GM may replace any example with equivalent evidence. A catalogue entry alone supplies no learned art, power, workshop, partner or Dao stage.

Use `a.design` for a local tradition. A practitioner can follow a personal path without owning a formal manual. `a.discipline` records the rank, stage and evidence of a subsidiary study. An explicit method binding must match a real running chapter. Integrated study and replacement of the primary path require a bridge explaining how the practices fit. Primary and integrated study use the full exercise rate, parallel study three quarters and auxiliary study half. The one interval still belongs to one mind.

For a joint exercise, use `a.invite`, obtain separate answers through `c.social.answer`, then use `a.pair` after both participants have spent the time together. Give each a course, a pool and a cost. The two amounts may differ. A joint faculty needs both minds, continuing agreement, physical presence and capacity. Withdrawal suspends the joint function. Each person keeps their paid work. A learned faculty can satisfy a required function on a known art. The art's own costs, form, Dao, injury and technique checks still apply.

## What each part of the package owns

| Area | Where to resolve the decision |
| --- | --- |
| 1–4 · Stages, evidence, reserves, body and spirit | `cultivation.get`, `demonstrate`, `review`, `refinement`, `energy.profile` and `methods.profile` |
| 5–9 · Foundations, limits, time, history and opposition | `foundation`, `obstruction`, `training`, `development`, `progression` and live combat |
| 10–14 · Traditions, exercises, demonstrated disciplines, alternative bodies and native paths | `design`, `discipline`, `train`, `pathcraft`, `instinct` and the living body |
| 15 · Reciprocal cultivation | `invite`, `pair`, the social agreement, independent reserves and revocable shared functions |
| 16–21 · Personal fires, access, costs, firing, return and evolution | `flames`, `alchemy.brew`, `fabrication.finish` and `cultivation.contributions` |
| 22–27 · Mixed studies, earned functions, alternative proofs, world resources, counterplay and keeper guidance | `studies`, `arts.assess`, `exception`, the actual workshop or world owner, `panel` and `brief` |
| 28–30 · Beginnings, attainment and native anatomy | `start_world`, `instinct.settle`, `instinct.profile`, `energy` and `beasts` |
| 31–33 · Twelve practices, feeding, sleep, native arts and Dao | `practise`, `hibernate`, `wake`, `use`, `harvest`, `reserves` and `dao` |
| 34–37 · Descent, evolution, form, speech, crossing and injury | `branch`, `beasts.resolve`, `inherit`, `lineages`, `people`, `progression`, `endurance` and `integrity` |
| 38–39 · Communities, habitat, markets, death and succession | Existing [lineages](living-lineages.md), [sects](living-sects.md), [ecology](living-ecology.md) and [economy](living-economy.md). Stewardship may repair a named pressure. The keeper adjudicates claims and what survives a death. |

## Existing campaigns and limits

Existing saves retain their old readings until the keeper establishes an assessed path through `c.cultivation.begin(body, path=..., evidence=..., stage=...)`. Choose Middle to preserve the unmodified reference. Assessing a lower stage can reduce the measured store immediately. A newly created wild beast enters native practice automatically. Experienced wild origins default to Middle unless explicitly assessed. Other origins can opt in through the `cultivation` blueprint. A native stamina route may be reassessed for qi once a usable channel exists.

The player panel gives the current path, stage and next test or obstacle. `c.cultivation.brief(body)` includes the private breakdown. A separated vessel needs an assessment of its own. Historical work stays with its original practitioner. The new journal entries use format `lw-60`.

The tests exercise ten example rulings per rank through the common crossing and replay code. These use prepared attainment histories. They check that equivalent demonstrations can enter each rank. They do not simulate three hundred complete lives. The workshop suite samples all 44 grades and all 30 realms. The GM still decides the significance of a real discovery, the requirements of an invented practice and the outcome of a contested succession.
