# Character creation · What the register can prove

A boy can be a birth member of a cultivation family, live in a camp and spend his mornings glazing scent beads. A young sect master can have exactly two copper and no dry place to sleep. This guide shows what a keeper can establish before either of them makes a first choice.

## Translate a concept into commitments

Use `--choose FIELD VALUE` on `--new` or a regional `--create` draft. A free-text `--concept` remains a private note. The keeper decides which facts the player's words establish. These choices select the six-district Reed Sky roll automatically. Use `--origin sky` to begin an empty regional draft or choose a specific district. The separate Tern Harbour roll retains its original three households.

| Choice | Established at entry | Can also specify |
| --- | --- | --- |
| `birth cultivation-clan` | Birth register, a practising parent, a local family art and a limited reading licence | `clan` and `clan_size` |
| `arrival transmigrated` | An awareness from another world, the present body and a single carried impression | `memory` for that impression |
| `founding ruined-sect` | The sole founder of a new school occupying a damaged outer court | `school` for the new name |

The three facts are independent. A native can found a school. A traveller can wake at home. A founder can retain family ties without enrolling a single relative. A character can live at a sect lodge under `--standing sect` without being born into a cultivation clan. Opening a draft, reading a record or making a roll spends no world time.

## A child of the Winter Pollen Clan

```sh
python3 -m living_wuxia --create --origin sky --choose age 15 --choose gender Male --choose birth cultivation-clan --fill --seed 76552250 --save birth.draft.json.gz
python3 -m living_wuxia --create birth.draft.json.gz --enter --save lesson.json.gz
python3 -m living_wuxia --resume lesson.json.gz --panel family
python3 -m living_wuxia --speak lesson.json.gz --say "What happens if I loosen this one?" --save question.json.gz
python3 -m living_wuxia --resume question.json.gz --verify
```

The first three choices are binding. On this draw Small Pear is a speaking fox from Bitter Quince, fifteen years old and untrained. To specify a human child, include `--form human` on the first command. Use fresh filenames for the second history. Omit the seed for independent random draws.

The [regional roll](../living_wuxia/origin_rolls.py) selects an eligible district, form, household, condition of the road and history of training. Family names use a separate draw associated with the district. Register sizes use illustrative weights of 40, 35, 17, 6, 2 and 1 for 64, 136, 291, 789, 2,048 and 7,500 people. These are example assumptions across branches, independent of the number present at the house. A keeper may supply an exact size of at least two. The recorded name, place and family determine the parent. The standard personal draws still determine roots, weapon affinity and the nine potentials. The player sees an untested root until evidence reveals more.

A keeper can consult `c.lineages.ancestors("player")`, `c.organisations.report("birth-clan")` and `c.households.kin("birth-clan", "player")`. The [parent's teaching](../living_wuxia/birth_clans.py) and the child's study are separate records. The first question is real dialogue. Replying leaves the lesson, the practice roll and the player's decision open.

| District | Family art | An invitation to try |
| --- | --- | --- |
| Bitter Quince | The Returning Weight | Shift one hanging weight without stirring its neighbour. |
| Seven Wells | The Quiet Remount | Stop a spool with a loose rein before it touches brass. |
| Eel Crown | Pearl in the Ebb | Let a returning wave carry a pearl through a coral arch. |
| Red Roof | Cinder Screen | Protect a ring of ash when the vent opens. |
| High Nest | Cupfall | Catch a falling cup on its ribbon. |
| Grove That Walks | The Listening Root | Track a rolling seed under three cedar boards. |

`c.legacies.admitted("birth-clan/manual", "player", "outer leaf")` checks permission. A reading requires actual access to the manual. The inner leaf needs a separate grant. Demonstrating a technique requires its own evidence. The clan keeps control of its seal, offices and spending.

## The first name on a wet roll

```sh
python3 -m living_wuxia --new --form human --choose age 21 --choose gender Male --choose arrival transmigrated --choose founding ruined-sect --seed 22678751 --save founder.json.gz
python3 -m living_wuxia --resume founder.json.gz --panel sect
python3 -m living_wuxia --resume founder.json.gz --recall before
python3 -m living_wuxia --journey founder.json.gz --way market --save exchange.json.gz
python3 -m living_wuxia --journey exchange.json.gz --way grounds --save return.json.gz
python3 -m living_wuxia --resume return.json.gz --verify
```

This example assumes the young man founded One Lantern Sect before the crossing. The former occupant had already departed. The new awareness wakes in the same public identity. The register, local language, body, training and obligations still matter. The newcomer can read the household slip and the district grant. The old household's conversations and private experience are not copied into the newcomer's memory.

The [dream crossing](../living_wuxia/other_life.py) records a prior person, an expended support, a closed passage and one selected recollection. The scene uses a railway platform as the last memory. Supply `--choose memory "The last winter I saw the sea."` to change it. The family learns nothing of the crossing automatically. The new `lw-48` journal event checks the previous trace, destination, eligibility, timing and capacity. It is limited to first entry into a freshly registered, unclaimed resident. It cannot displace someone in an existing campaign. This scenario does not model competing minds sharing a body.

The [independent charter](../living_wuxia/ruined_grounds.py) uses the local institution, admissions, population, claims and works records. The former school survives as site history. The new roll has one person, no followers and no sect treasury. The permit covers use of the court and repairs to one roof. It gives no title to old teachings, vaults or the underlying land. The player may leave. The demonstration route takes eleven minutes in each direction at Bitter Quince. Other districts have different routes and departures.

### When the player asks to rebuild or recruit

The keeper can frame the work using available materials and willing workers. Check the current grant and authority with `ruined_grounds.begin_repair(c, stage, by="player")`. Settle any agreed payment, pass the actual duration and inspect the result with `c.districts.finish("founding/roof", finding, uses=...)`. Register a usable facility only when the inspection establishes it. A repaired roof alone cannot supply meals, teaching or an applicant's assent.

The first opening is `founding/intake`. Its initial supported capacity is zero. The school can issue an invitation. To appoint a disciple, establish provision for a resident or commuter and obtain an answer through the ordinary admission process. See [tested repair and recruitment examples](../tests/test_ruined_grounds.py). These are keeper operations. The city's `--way found` and public recruitment round still belong to a different charter.

### Keep the two histories separate

The same local name can recur in independent campaigns. A test character, their family and any trial actions have no effect on another game. Keep journals private. A player-facing reading copy can be created with `--resume FILE --folio NEW.html`.
