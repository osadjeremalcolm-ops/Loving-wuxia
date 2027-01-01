# Universal character creation and dynamic origins

The player can describe a life in one sentence. As contextual GM, identify what the player actually chose, supply any facts already established in the setting, then leave the other fields open. The campaign starts with the resulting people, property and institutions in the same books used on later turns.

**The player owns the first decision.** A clan invitation does not enrol a disciple. A household opinion is evidence of a relationship. A ruined compound might have a new sign, a separate use permit and no living teacher. Let each of those facts have its own consequences.

## Three starts using the same entry point

### “I'm a fifteen-year-old boy born into a cultivation clan. Randomise everything else.”

```python
from living_wuxia import new_draft, CharacterDraft

d = new_draft(origin="world", choices={
    "age": 15, "gender": "Male", "clan": {"kind": "cultivation"}
})
d.fill(seed=0)
print(d.preview())
private = d.dumps()
c = CharacterDraft.loads(private).start()
print(c.scenes.inspect())
```

Omitting the seed draws a fresh life. If the player intends a human boy, add `"people": "human"`. The concept leaves open how large the clan is, who is alive, how wealthy the branch is, who holds the seal, what teaching the boy has seen and whether he can keep a pulse without help. The conditional training draw raises the relative weight of prior instruction fivefold for an explicitly requested cultivation clan. The child can still be untrained. Kinship, personal means, root quality, nine aptitudes and access to a manual have separate records.

### “I woke in a young founder's body. His new sect has no followers. He found an abandoned school.”

```python
from living_wuxia import start_world

c = start_world(seed="one-name", blueprint={
    "people": "human", "age": 21, "gender": "Male",
    "arrival": "transmigrated", "memories": ["Snow on the last train home."],
    "sect": {"kind": "founder", "name": "One Lantern Sect", "grounds": "ruined",
             "members": 0, "previous": "White Cinder Hall",
             "trace": "All the boards have rotted except the one above the well."}
})
assert c.organisations.report("founding").direct == 1
assert c.atlas.position("player") == "beyond"
print(c.panels.render("sect"))
```

The former occupant had already departed. A spent support, closed crossing and selected memories establish the incoming awareness. The body retains its local standing. Family recollections and instructor relationships stay with their witnesses. The founder can inspect the charter, seek a roofer, test the strange board, leave or try anything else. A teacher, staff, working facilities and title to the previous school's property require evidence.

### “I'm the seventh son of a declining ancient house. In another life I was a demonic emperor.”

Use the following as a JSON blueprint. Here the GM established the rent dispute and one brother's private interest. The player chose the lost cultivation, fragmented memory and the family's judgment.

```json
{
  "name": "Mu Xu", "people": "human", "age": 15, "gender": "Male",
  "arrival": "reincarnated", "prior_name": "Demonic Emperor of the Ash Court",
  "prior_rank": 17, "prior_history": "His last campaign ended at the winter pass.",
  "memories": ["A broken throne.", "Someone tying a white knot on a gate."],
  "rank": 0, "history": "This body has never retained a refinement.",
  "location": {
    "habitat": "continental", "biome": "heights", "land": "Cloud Steps",
    "polity": "Nine Summits Empire", "settlement": "isolated",
    "district": "Pass of the Returning Geese", "home": "West Ancestral Court",
    "history": "A landslide closed the military road three winters ago.", "years_ago": 3
  },
  "family": {
    "kind": "birth", "order": 7, "ordinal": "son", "siblings": 6,
    "status": "declining", "history": "The house has kept this pass for thirty generations.",
    "belief": "His channels will never open.",
    "members": [{"role": "sibling-1", "name": "Mu Jian", "state": "home",
                 "ambition": "Find enough rent to redeem our mother's comb."}]
  },
  "clan": {"kind": "cultivation", "name": "Mu Clan", "access": "closed"},
  "sect": {"kind": "none"},
  "keeper": "The fiscal clerk owes Jian a favour. The brother has told nobody.",
  "scene": {
    "company": ["sibling-1"], "speaker": "sibling-1",
    "moment": "A white knot hangs from the gate. Jian is trying to undo it with one hand.",
    "words": "Xu, hold the lamp a little higher, would you?"
  }
}
```

Reincarnation predates the campaign. The soul trace begins in the present life, with the former identity and rank retained in private history. The current body gains no prior realm, inherited authority, mastery or technique by implication. A historical fragment can be mistaken or incomplete. The keeper determines what a later observation establishes. A family can be convinced the child is talentless while a test remains entirely open. Changing the family's view requires new experience.

## Working as the contextual GM

1. Extract binding facts. Keep player wording or GM intent in `concept`. Use `keeper` for hidden background. Only the structured choices bind generation. There is no phrase matcher. When the player leaves a detail open, let the engine draw or author a fitting detail yourself.
2. For a private review use `d.plan("location")`, `d.plan("family")` and `d.plan("institutions")`. These are detached copies. Inspect `d.facts()` and `d.history()` for the private record and actual tables. Share `d.preview()` only. An unfilled draft can take more `choose` calls. Start a fresh draft for a revised premise after filling.
3. Enter once with `d.start()`. The working copy receives the entire playable opening. If registration fails, discard that copy and resolve the conflicting premise. Nothing has been saved or advanced on the original draft. Use `brief=True` for a short scene.
4. Read `c.continuity.keeper()` privately for the opening premise, cast, relationships and delegated authority. A focused briefing such as `c.continuity.keeper("ambition", "origin", cast=("sibling-1",))` follows evidence held by the relevant people. Give the player `c.continuity.player()`, `c.scenes.inspect()` or the appropriate panels. Describe only what reaches the viewpoint.
5. Take the player's next words or action. Use `c.turns.respond` for their spoken reply to an actual opening speaker. For other intentions use the usual contextual ruling, turn and watch services. Named relatives and workers make their own decisions. The player has delegated no consequential choice. Continue in the same campaign or archive.

## Inputs and consequences

All fields are optional. Structured sections take JSON objects. Dotted scalar choices such as `family.order` work on the command line. Supply a field once. Explicit empty lists can mean intentionally having nothing. Omit a field for its applicable default.

| Area | Keeper choices and effect |
| --- | --- |
| Place | [location guide](universal-map.md) covers five habitats, nine area tiers, eight terrains, coordinates, government, census, history, festivals, exchanges and new roads. `site` is `home`, `market` or `beyond`. A founder opens at `beyond`. The three anchors can carry any suitable names. |
| Kin | [family guide](universal-kin.md) covers birth, adoption, deceased parents, no household, ordinal, status, ties, obligations, beliefs, ages, NPC work and private motives. The named local roll can include 99 siblings. |
| Affiliation | [clan and sect guide](universal-institutions.md) covers overlapping rolls, instructors, teaching, rights, membership counts, resources, founders, repair and recruitment. `{"kind":"none"}` explicitly excludes a clan or sect. `birth`, `clan_size`, `founding` and `school` accept the regional shorthand. |
| Identity | `name`, `surname`, `address`, `age` in full years, `gender`, `birthplace`, `appearance`, `development`, `personality`, `voice`, `ambition`, `health`, `standing`, `profession`, `education` and `reputation`. Personality is a tendency. The player's conduct can change it. `languages` supplements the district language. `ancestry`, `citizenship`, `faiths`, `skills` and `inherited` are lists of established descriptions. |
| Body | `people` selects the human, fox, crane, eel, ember or sapling baseline. `body` can define `form`, `senses`, `needs`, `traits`, `conditions`, `travel_tags`, `familiarity` and positive `pace` in minutes of travel per effort. A custom body defaults to the human baseline. Specify its real differences, including the appearance and any adaptations. The GM resolves unusual anatomy, infant dependence and environmental survival. |
| Other lives | `arrival` selects `native`, `transmigrated` or `reincarnated`. Choose `prior_name`, `prior_rank` and `prior_history` privately. Use `memory` or `memories` for personal fragments. An empty list carries none. An omitted list gives one sample fragment. This path supports one current awareness and a present-day opening. |
| Aptitudes | `root`, `quality`, `weapon`, `potential`, `talent`, `comprehension`, `combat`, `profession_potential`, `weapon_potential`, `dao`, `leadership` and `beast` use [existing tables](../living_wuxia/starting_arts.py). `constitution` uses the Scale V cohort. A special draw establishes a dormant Listening Marrow gift. Use `"constitution":"No special constitution"` with custom `gifts` to replace the default. Knowledge still requires evidence. |
| Cultivation | Ordinary `training` uses `untrained`, `initiate`, `practitioner`, `teacher` or `adept`. The alternative `rank` accepts 0 through 30 at any age. Above 3 give `history` and a nonempty list of lasting `functions` or let the engine supply missing details. The optional [career](cultivation-history.md) records an earlier life, its costs and its proof. Set `method` and `goal` as needed. A rank alone confers no teaching office. `stamina` and `stamina_outlet` govern physical expenditure. From Meridian Opening, set `qi`, `qi_capacity`, `qi_outlet` and `qi_centre`. A player or contact can have an [individual energy profile](energy.md) under `energy`. On an art the same key describes the release tier, grade and duration. Higher attainment alone supplies no arbitrary combat multiplier. |
| Possessions | `coins` is personal copper. A missing `items` list gives a small kit and provisions. `items: []` starts empty. Each custom item needs `name` and optionally `source` and `condition`. An item can carry a full [SpiritStone](../living_wuxia/markets.py) in `stone` or a [Legacy](../living_wuxia/legacies.py) in `legacy`. Item IDs begin at `origin/item/0`. Possession, permission to read and actual understanding remain separate. |
| Obligations | A `debt` object needs a positive `principal`, `total`, `due` in local minutes and `terms`. `creditor` defaults to `vendor` or identifies a living person. The loan proceeds were already spent. The opening purse remains exact. Settle the balance through `c.markets.settle("origin/debt", amount, reason)`. |
| Extraordinary abilities | `gifts` takes full [Gift](../living_wuxia/gifts.py) records. `arts` entries need a full [Ability](../living_wuxia/arts.py) in `ability` and learning `evidence`. Add `costs` where applicable. Keys begin at `origin/gift/0` and `origin/art/0`. Dormancy, prerequisites, spending and release limits apply in play. See the [advanced start test](../tests/test_universal.py). |
| People outside the family | `contacts` entries require `name`, `role`, shared `history` and their own `view`. Optionally include `people`, `age`, `rank`, `career`, `functions`, `priorities`, `site` and `secret`. The first is `contact/0`. Local acquaintances remember the resident even if the resident has just changed minds. |
| Scene | Supply `circumstance` or `scene.moment`. Within `scene`, `company` lists observed IDs present, `speaker` and `words` give actual dialogue, and `awaiting` leaves an open question. An authored moment can have silence. `company: []` permits solitude. An unknown, absent or inaudible speaker cannot begin a conversation. |

## Drawing and keeping a save

Scale IV habitat and settlement weights apply to unconstrained geography. Personal probabilities are local estimates. To use a conditional sample, try `"weights": {"people": {"human": 4, "fox": 1}, "quality": {"Common": 3, "Good": 1}}`. Only actual scalar draws accept weights. Use positive integer weights on supported outcomes. Explicit `tickets` use one-based positions in the resulting tables. A private aptitude reroll needs a reason. A seed reproduces generated choices. It is private because it can reveal the hidden results.

```sh
python3 -m living_wuxia --create --origin world --choose age 15 --choose gender Male --choose birth cultivation-clan --fill --seed 0 --save review.json.gz
python3 -m living_wuxia --create review.json.gz --enter --save first.json.gz
python3 -m living_wuxia --resume first.json.gz --panel family
python3 -m living_wuxia --resume first.json.gz --verify
```

To use an authored JSON file, run `python3 -m living_wuxia --new --blueprint life.json --save life.json.gz`. Keep the blueprint, full draft, seed, archive, journals and keeper briefing private. Reloading an entered campaign replays recorded events, including the original survey, without regenerating the opening. The existing Tern and six regional paths remain available unchanged.
