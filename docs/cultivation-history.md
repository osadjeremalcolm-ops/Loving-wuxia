# Package XXXI · A life before the first scene

**At six hundred, reaching Domain Formation is ordinary for a practitioner who succeeds at that crossing.** Most people have no such career. The planetary census still counts residents, the root tables still describe aptitude, and neither table dictates which character a keeper may put in a scene.

The comparison follows the former prodigy ages through Immortal Realm, with Domain Formation at 600. The two faster examples describe exceptional histories. From Transcendence onward, use a local calendar where one survives. A trillion lived years in a retreat need not put a trillion years on the Reed Sky calendar.

| Crossing | Successful practitioner | Genius | Prodigy |
| --- | ---: | ---: | ---: |
| 1 · Body Tempering | 7 | 5 | 3 |
| 2 · Meridian Opening | 9 | 7 | 4 |
| 3 · Qi Gathering | 12 | 9 | 5 |
| 4 · Foundation Establishment | 16 | 12 | 7 |
| 5 · Inner Seed | 22 | 16 | 10 |
| 6 · Inner World Formation | 32 | 22 | 13 |
| 7 · Inner World Expansion | 48 | 32 | 18 |
| 8 · World Core Formation | 75 | 48 | 25 |
| 9 · World Spirit Awakening | 130 | 80 | 40 |
| 10 · Law Formation | 250 | 140 | 65 |
| 11 · Domain Formation | 600 | 300 | 120 |
| 12 · World Manifestation | 1,000 | 500 | 200 |
| 13 · Heavenly Domain | 2,500 | 1,200 | 450 |
| 14 · Lesser World | 6,000 | 3,000 | 1,000 |
| 15 · Greater World | 15,000 | 7,000 | 2,500 |
| 16 · World Lord | 40,000 | 20,000 | 6,000 |
| 17 · Dao Lord | 180,000 | 80,000 | 20,000 |
| 18 · Dao Sovereign | 2,000,000 | 750,000 | 150,000 |
| 19 · Immortal Realm | 30,000,000 | 10,000,000 | 2,000,000 |
| 20 · Transcendent Realm | 100,000,000 | 30,000,000 | 5,000,000 |
| 21 · Heaven Thread | 250,000,000 | 75,000,000 | 12,000,000 |
| 22 · Constellation Weaving | 600,000,000 | 180,000,000 | 30,000,000 |
| 23 · Star Sea Regent | 1,500,000,000 | 450,000,000 | 75,000,000 |
| 24 · Heaven Axis | 4,000,000,000 | 1,200,000,000 | 200,000,000 |
| 25 · Universe Sovereign | 10,000,000,000 | 3,000,000,000 | 500,000,000 |
| 26 · Myriad Heavens | 25,000,000,000 | 7,500,000,000 | 1,250,000,000 |
| 27 · Samsara Weaver | 60,000,000,000 | 18,000,000,000 | 3,000,000,000 |
| 28 · Lord of Many Shores | 150,000,000,000 | 45,000,000,000 | 7,500,000,000 |
| 29 · Primordial Embryo | 400,000,000,000 | 120,000,000,000 | 20,000,000,000 |
| 30 · Origin Ancestor | 1,000,000,000,000 | 300,000,000,000 | 50,000,000,000 |

Run `python3 -m living_wuxia --history 11` to check a single comparison or `--history realms` to see all of them with their obstacles and illustrations of longevity. The figures above are cumulative ages at success. The next interval from Domain Formation to World Manifestation on the first path is 400 years. A practitioner who first forms a domain at 900 could compare a further 400 years against the health of that body. The keeper still needs evidence of a manifested world before recognising the crossing.

## A six-hundred-year-old practitioner

```python
from living_wuxia import WorldDraft

d = WorldDraft(choices={
    "name": "He Qiu", "age": 600, "people": "human",
    "talent": "Typical or below", "profession": "district water keeper",
    "career": {"pace": "practitioner"},
}).fill(seed=23)
assert d.career().crossings[-2:] == (250, 600)
c = d.start()
review = c.lifetime_balance.review("player")
assert review.state.rank == 11
assert review.path[0].years == (400, 200, 80)
```

Qiu's law of return now works across a marked bank. A mill owner accuses Qiu of stealing water. Let the player see which way the water is moving and where the marks end. The school that kept the examination records has lost its register. The missing register gives the mill owner a reason to doubt the claim of mastery. The accusation alone changes neither the flow nor the protagonist's rank.

Use `career.pace` to request a successful example life. An explicit rank takes precedence. A named training stage also fixes the opening rank. An age on its own leaves the ordinary opportunity draw in place. Ageing during play never grants an attainment.

## A ten-year-old Origin Ancestor

```python
from living_wuxia import Chronicle, start_world

c = start_world(seed="rain", blueprint={
    "people": "human", "age": 10, "rank": 30, "name": "Su An",
    "career": {
        "cause": "The collapsing sky chose the only child who answered its last prayer.",
        "price": "The old keeper remembers a promise made in An's name.",
    },
    "scene": {
        "moment": "There are two moons in your breakfast bowl. Rain falls from the smaller one. "
                  "The water climbs the rim, spells a single word on the table, and waits. Mother.",
        "awaiting": "What do you do?"
    }
})
story = c.lifetime_balance.background("player")
assert story.route == "inheritance"
assert story.crossings == (10,) * 30
assert c.progression.get("player").rank == 30
assert c.training.get("foundation").target is None
assert Chronicle.loads(c.dumps()).lifetime_balance.background("player") == story
```

The inheritance passes as one living structure. A daughter heaven raised by the first can keep its rivers without the founder's help. Its refusal to follow An's law supplies evidence of independence. An has ten years of bodily life, retains no automatic memory of the dying sanctuary and can still get hungry. Give the other sky a voice through an actual message, a witness or a working passage when one reaches the scene. The child decides whether to answer. The keeper should establish any presently accessible heaven, anchor, defender or route through the corresponding world services before resolving an intervention.

## Choosing a past

| Field | Meaning |
| --- | --- |
| `rank` | 0 through 30, at any nonnegative whole age. An ordinary talent draw can coexist with any attainment. |
| `career.pace` | `practitioner`, `genius` or `prodigy`. Selects the comparison. With neither rank nor training supplied the engine finds the last crossing at or before the given age. |
| `career.route` | `practice` dates crossings in bodily years. `inheritance` transfers the whole structure at once. `seclusion` gives practice its own clock. By default an earlier crossing than even the prodigy example uses inheritance. |
| `career.attained` | Body age at the final pre-entry crossing. It may be zero and cannot exceed the opening age. The default is the earlier of the chosen comparison and the opening age. |
| `career.years` | Interior years of practice. Supplying this selects seclusion unless a conflicting route is specified. It leaves bodily age, campaign time and recorded training minutes intact. |
| `career.cause`, `career.price` | Private explanation and an unresolved consequence for the keeper. Establish a real loan, obligation or pursuing NPC separately when the premise calls for one. |
| `career.proof` | The demonstrated result. The player's own `history` overrides this. On an ordinary native opening the cultivation result is visible. Causes and unresolved consequences stay private. |
| `functions`, `method`, `goal` | Override the player's retained abilities, practice name and opening exercise. Authored abilities, resources, costs and available routes still govern what can be attempted. |

With a fully authored `history` and `functions`, the engine preserves the player's account. Add `career` to request dated milestones too. Above Qi Gathering the engine can supply missing evidence or a default function. Use `d.career()` for private review before accepting the draft. A routine opening with no generated account returns `None`. After entry use `c.lifetime_balance.review(body).render()` for a keeper's assessment of the past, current state and remaining path. The private record survives loading, regression and later birthdays. The live progression history starts with one established state. Retrospective ages create no completed courses, rolls, payments, gifts or witness accounts.

### Give other characters the same range

The same `career` object works on a family member, a contact, or an instructor in an existing clan or sect. Relatives and contacts use `age`. An instructor uses `teacher_age` on the branch. With rank XI and no age a human instructor or contact is normally 600. A pinned age always wins. Keep the ordinary kinship chronology consistent, such as making an older sibling older than the player. A traveller's `prior_rank` can reach 30 while the receiving body's rank remains a separate choice.

```python
from living_wuxia import start_world

c = start_world(seed=3, blueprint={
    "age": 15, "rank": 1,
    "sect": {"kind": "disciple", "teacher_age": 10, "rank": 30},
    "contacts": [{
        "name": "Min", "age": 600, "role": "rival", "view": "Curious",
        "history": "Met at the ferry.", "career": {"pace": "practitioner"}
    }]
})
assert c.lifetime_balance.background("sect/teacher").rank == 30
assert c.lifetime_balance.background("contact/0").rank == 11
```

A contact's shared history explains how the two people met. Their private cultivation evidence stays separate. Ask what a witness actually observed before turning a private career into public reputation.

## What the character can spend

A new player's body, a relative, a branch instructor and a contact can all draw on the same opening comparison. Age and the route through the past give no extra release. The body at its present attainment determines the default. A previous incarnation keeps its own record.

In Package XXXII, [refined qi](energy.md) follows the same measure in a cultivator, their school and the market. Meridian Opening begins with a small circulating charge. A typical rested Domain Formation cultivator holds one trillion qi, can release fifty billion and has 120 stamina. The GM can supply individual measurements and evidence. A normal breakthrough spends qi and opens empty capacity. An existing personal prognosis takes precedence over the current human lifespan comparison.

### Reading a Package XXXI save

The following convention describes the earlier personal units. Earlier journals retain those balances and costs when loaded.

Through Qi Gathering the original small pools remain available. Above it, use `n = rank − 3`. Starting stamina is `18 + floor(102 n / 8)` and qi capacity is `3 + floor(1197 n² / 64)`. The default outlet is one tenth of each capacity rounded down, with a minimum of two. This places Domain Formation at the existing control practitioner's 1,200 qi and 120 qi outlet. A fully rested practitioner has 120 stamina and a 12 stamina outlet there. Short sleep still reduces the player's starting amount.

These are personal working units. A full pool does not specify damage, skill, range or permission to exercise a foreign law. Set `qi`, `qi_capacity`, `qi_outlet`, `stamina` and `stamina_outlet` explicitly on the player blueprint for an individual comparison. The GM can record a different measured reserve and reason for any body through `c.reserves.set`. Later advancement preserves the actual balances unless further changes are established. [Combat examples](realm-combat.md) show how those amounts interact with simultaneous channel draws, extra release costs and recovery time.
