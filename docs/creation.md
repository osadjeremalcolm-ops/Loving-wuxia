# Package XXXVII · Free creation in the Reed Sky

A disciple asks, “Could I use the cracked bell above the west stair to hear somebody approach through the rain?” Start with the bell, the weather and what the disciple already knows. If all she wants to do is listen, let her listen. If she wants to build a warning instrument that will work after she leaves, establish a design, its price and who must keep winding it.

The same campaign can hold an idea, a failed prototype, a proven working, a school built around its manufacture and a world held inside its successor. Keep only the records that matter in play. All the examples use a Chronicle called `c`.

## Where to start

| Section | Components | Work | First useful entry |
|---|---:|---|---|
| I | 1–24 | [Shared creation rules](#i--the-24-shared-rules) | `c.studio.draft` |
| II | 25–48 | [Techniques, methods and manuals](creation-paths.md) | `c.pathcraft.technique`, `method` |
| III | 49–78 | [Weapons, equipment and spiritual treasures](creation-treasures.md) | `c.fabrication.begin`, `c.treasures.appraise` |
| IV | 79–110 | [Alchemy, spiritual ingredients and consumables](creation-alchemy.md) | `c.alchemy.define`, `brew` |
| V | 111–146 | [Formations, arrays, inscriptions, talismans and seals](creation-formations.md) | `c.formations.install` |
| VI | 147–182 | [Puppets, artificial life, bodies and incarnations](creation-incarnations.md) | `c.incarnations.assemble` |
| VII | 183–220 | [Buildings, infrastructure and large works](creation-architecture.md), [crafted worlds](creation-worlds.md) | `c.architecture.begin`, `c.worldcraft.found` |

These are 220 design responsibilities. Several deliberately use the same existing function. A worker has one calendar, a vein has one supply history and a fighter has one reserve. In particular, a practitioner using a school kiln is subject to the same conditions as any other customer. Historical surveys establish already-existing facts. During play, commit actual lots, money, time and qi to the creation being made.

## Run the rehearsal

```sh
python3 -m living_wuxia --creation 24 11
python3 -m living_wuxia --workshop
```

The first command compares Peak Heaven against a typical Realm XI practitioner. The second opens a disposable school, forecasts its admissions, repairs the dormitory, enlarges the kitchen, builds a chime and replays the journal. Add `--save PATH` to the rehearsal to keep a private campaign. The source is [reed_workshop.py](../living_wuxia/reed_workshop.py). To stop before commissioning either job, import `abandoned_sect()`.

## I · The 24 shared rules

| # | Decision | Engine effect |
|---|---|---|
| 1 | What is being invented? | `Design` records recipient, essentials, principle, means, preferences, risks and rights. A `Blueprint` rates this particular attempt and its prospects. `studio.draft` places the work with the maker and named collaborators. |
| 2 | What can each function carry? | `grade(index)` resolves four divisions in each of eleven families. `Mechanism.grade` cannot exceed its supporting pieces. A lesser function on a better foundation retains its own rating. |
| 3 | How well did the maker execute it? | `studio.finish` takes the observed Q1–Q5 finish. Workmanship affects eligible output, expenditure and durability. A specialist uses its own measured response once. |
| 4 | How scarce is this work? | `Blueprint.rarity` records Abundant, Common, Local, Uncommon, Rare, Scarce, Restricted, Singular, Unique or Lost. The local economy sets actual stock pressure. A unique ceremonial cup can be physically ordinary. |
| 5 | Which material properties matter? | `creation.apply` consumes an actual lot after any risk decision. `Material` records its behaviour, tell, danger, placement, remnant and qualities. A split lot keeps its original crop. |
| 6 | Do the pieces fit? | `Requirement` sets role, unit count, named material and necessary properties. `studio.shortage` counts a part only in its assigned role. A resonant wooden tongue cannot satisfy a specified iron one. |
| 7 | Who has time and tools? | An agreed `labour` interval books the maker in local minutes. A named `station` occupies a suitable physical slot shared with fabrication. Loss of attention, a missing worker or a damaged station can halt completion. Complexity 1–8 informs the trial the keeper sets. |
| 8 | What professional knowledge is needed? | `studio.assess` checks a required practice and its traits on the actual team. A collaborator can contribute a qualification. `people.practice_history` retains its origin. |
| 9 | Where is the Dao expressed? | An inscription may require the maker's comprehension, the operator's or both. `path` and `stage` bind those checks separately. A suppressed expression fails. An applicable operator saving changes the paid release. |
| 10 | What makes this instance different? | A signed `Finish` records limitations and observations on the work. Individual functions and later refits retain their own supports. Selling the object moves custody without transferring the maker's comprehension. |
| 11 | How does a function actually work? | `studio.bind` connects one `Mechanism` and `Function` to one or more finished pieces, possible terrain, an agreement and finite charges. `preview` measures the selected output and `use` settles it. |
| 12 | What pays for it? | `Blueprint.costs` debit completion. An operation uses a measured reserve cost or a named qi tier at its own reference realm. Reserves enforce actual amount, outlet and injury. A percentage release scales payment and wear. |
| 13 | Who can operate it? | Check carrier, physical access, place, required traits, available functions, Dao and restrictions. A successful short-lived aid enters `progression.available`. A seal can suppress its use. |
| 14 | What if a prototype fails? | Use `creation.test` for observed successes and failures on a specific revision. Unproven supports appear in `preview().cautions`. For an attempted failure with `success=False`, charge the use and wear and give zero output. For work abandoned before use record salvage through `creation.abandon`. |
| 15 | What wears out? | `studio.remaining` tracks shared physical endurance across the functions on a part. `restore` consumes matching local stock. Repair does not replace spent charges. When refitting, account for all preserved and severed connections. |
| 16 | Can it grow or wake? | A lineage can branch up to its stated potential. `treasures.refit` handles nourishment and awakening. `incarnations.awaken` gives an independent being a separate life. Neither ownership nor intelligence proves cooperation. |
| 17 | Can the work become a personal art? | `pathcraft.trial`, `practice` and `switch` distinguish the design, learned technique and active circulation. A demonstration in another body does not grant personal attainment. |
| 18 | How does knowledge survive? | `pathcraft.copy`, `teach`, `study`, `extend` and `proof` keep omissions, demonstrated chapters and independent reproduction separate. Legacies retain access to physical transmissions. |
| 19 | Is it a finite preparation? | `alchemy.use` spends a serving and `settle` releases eligible doses. Spoilage, onset, interaction, adverse effects and treatment use the real patient and the serving's clock. |
| 20 | Does it depend on a place? | `architecture.status` and `formations.circuit` check support, operators and effective sites. A proven core installed in a formation leaves the pool of transferable articles. |
| 21 | Is the creation alive? | `incarnations`, `people` and `forms` maintain distinct bodies, minds, memory, attention and transitions to independence. A manufactured body starts with empty reserves. |
| 22 | Can it support another world? | `worldcraft.found` takes a proven material core, support and a paid opening. Clocks, surveyed plots, dependencies, access, law and later history remain in the world services. |
| 23 | What can an NPC pay, teach or manufacture? | Use the same services with that person's body and estate. `studio.quote` compares local prices and exact divisions. Treasury, labour, custody, other sales and current stock remain live. An appraisal alone moves no money. |
| 24 | What should the player see? | `creation_guide` compares all 44 grades and 30 realms. `studio.brief` gathers live records for the keeper. `disclose` records individual testimony. A brief with `observer=` returns only those accounts. New events replay under `lw-57`. Earlier campaigns retain their minimum format until a new action requires it. |

## Reading grades in context

Within a row the divisions are Low, Middle, High and Peak. Overlaps are intentional. Realm is the rating of an operation or the attainment of a person, depending on the question. A reference range cannot promote its owner. Test the actual casing, supply, working and operator. Dedicated vessels and stored releases can have real material limits.

| Family | Grade numbers | Usual practitioner range |
|---|---|---|
| Common | 1–4 | Mortal–III |
| Uncommon | 5–8 | II–IV |
| Rare | 9–12 | III–V |
| Exceptional | 13–16 | IV–VII |
| Earth | 17–20 | VI–IX |
| Heaven | 21–24 | VIII–XI |
| Saint | 25–28 | X–XIV |
| Legendary | 29–32 | XIII–XVII |
| Divine | 33–36 | XVI–XXI |
| Immortal | 37–40 | XIX–XXV |
| Primordial | 41–44 | XXIII–XXX |

| Finish | Eligible output | Endurance | Cost |
|---|---:|---:|---:|
| Q1 Rough | 60% | 50% | 150% |
| Q2 Serviceable | 80% | 75% | 120% |
| Q3 Sound | 100% | 100% | 100% |
| Q4 Excellent | 115% | 130% | 90% |
| Q5 Masterwork | 130% | 165% | 80% |

A market's division weights are 100%, 119%, 141% and 168% of the family reference, before replacement floors, freight and local demand. Each new family doubles that reference. These are appraisal defaults. Compare offers, stock and actual buyers when valuing a legendary inheritance. A measured output and a bounded equipment factor describe different questions. Never count the same advantage again in a contested ruling.

## A keeper's turn

```python
from living_wuxia.reed_workshop import abandoned_sect, chime

c = abandoned_sect()
chime(c)
terms = c.studio.preview("listen", "yan", percent=50)
# The player accepts the shortened signal. Resolve what it can reach in the rain.
receipt = c.studio.use("listen", "yan", percent=50, target="west stair",
                       result="The lowest six steps are audible from the gate")
assert receipt.output == 15 and receipt.cost == 1
assert "hear the west stair" in c.progression.available("yan")
c.advance(60)
assert "hear the west stair" not in c.progression.available("yan")
```

An example of what Lan might hear in play follows.

> The chime gives a thin double knock. Lan lifts her wet sleeve off the rail. “That was the sixth step. Whoever's down there has stopped moving.”

The identity and intent of the visitor remain open. The player can inspect the chime, call down the steps or let the stranger come closer. Keep the trigger, supply, unobserved faults and exact measurements private until there is a reason to reveal them.

The [integrated campaign test](../tests/test_studio.py) puts eight kinds of creation in one journal. The [grade and realm exercise](../tests/test_creation_grid.py) varies the maker and the material independently. Rival schools can use exactly the same actions without rehearsing every day of their past.
