# Package XXIV · Balance and progression calibration

The bowl stops ringing. You have to find the return without the second beat. Do you take half an hour to rehearse, spend stamina on a quick attempt or draw on the qi you need for the journey home?

## Play the opening exercise

Use new filenames. Start with a Crown adept to make all three methods available. An untrained life can practise the same balance sequence without qi.

```sh
python3 -m living_wuxia --new --origin crown --form eel --standing merchant --choose training adept --choose coins 8 --seed 4 --save home.json
python3 -m living_wuxia --resume home.json --paths
python3 -m living_wuxia --remember home.json --thread chime --after 7 --save reminder.json
python3 -m living_wuxia --journey reminder.json --way practice --option pulse --panel auto --save pause.json
python3 -m living_wuxia --resume pause.json --panel quests
python3 -m living_wuxia --play-on pause.json --panel auto --save drill.json
python3 -m living_wuxia --resume drill.json --panel cultivation
python3 -m living_wuxia --resume drill.json --keeper --pacing --course foundation
```

At the chime you have paid 7/20 stamina and 7/20 qi. Thirteen minutes remain. No test has taken place. Continue once to pay the remainder and see whether you can settle the load. You can try another exercise from `drill.json`. The opening seed fixes the character. Live practice rolls are fresh and the journal records them for replay.

| Method | Local minutes | Stamina | Qi | Held | Partial | Missed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `measured`, the default | 30 | 2 | 0 | 11 | 3 | 6 |
| `brisk` | 15 | 3 | 0 | 9 | 3 | 8 |
| `pulse` | 20 | 1 | 1 | 12 | 3 | 5 |

The last three columns count all 20 possible die faces on the first exercise for a rested practitioner with typical cultivation aptitude and a Common root. The numbers describe the exercise alone. The keeper can check the current counts with `--keeper --pacing`. Players see the action, costs, result and next task. Unexamined roots and private aptitude stay off the player sheet.

The opening sequence has three distinct challenges.

1. **Settle** the load. Cultivation practice helps you find the point of balance.
2. **Shift** direction. Comprehension matters when adapting to the missing cue. The root grade gives no advantage on this question.
3. **Recover** the rhythm. Demonstrate a return after deliberately breaking the pattern. Whether the change lasts outside the exercise still needs evidence.

The proposed difficulties are 12, 13 and 14. Measured preparation adds two, brisk adds zero and pulse adds three. Pulse draws on a demonstrated, unsealed ability to gather and retain qi. Every approach ends with an unaided test. Cultivation, comprehension or Dao aptitude contributes up to three on its own question. Above average, highly talented and genius mark the three increases. For a cultivator already working with a current, Good and Heaven mark two small improvements to the cultivation test. The overall potential label never adds a second bonus.

Finishing with at most a quarter of the stamina pool costs two points. A miss records a lesson worth one on this task. A partial result identifies a correction worth two instead. Repeating that correction cannot stack the bonus. The training record keeps the work spent on either outcome. Rest, injuries, commitments, the site and changes of body can all affect the next attempt. Ordinary known exercises still use [the usual practice and training rules](phase-07.md).

## What does rushing cost?

The playtest ran the opening course twice for each of 102 generated characters. Each pair started from the same save and used the same sequence of die faces. A character rested only when the next attempt would cost more stamina than they had left. The figures include that rest time.

| Approach | Median time | Median attempts | Characters needing rest | Total rests |
| --- | ---: | ---: | ---: | ---: |
| Brisk | 120 minutes | 6 | 63 of 102 | 153 |
| Measured | 150 minutes | 5 | 23 of 102 | 27 |

Brisk practice saved half an hour at the median. Its extra demand on stamina matters before setting out on a road or entering a contest. Neither route raised anyone's realm. Pulse practice was tested separately because it depends on a real qi supply.

Reproduce the comparison with `python3 -m tests.practice_comparison`. The [paired playtest](../tests/practice_comparison.py) uses age 45, all 34 supported combinations of region and prior training, and generation seeds 4, 14 and 24. It weights these starts equally. It does not estimate the distribution of talent or outcomes in the entire Reed Sky.

## Choose how to restore one qi

Both alternatives below start from the same `home.json`. The balance starts at two of three qi. Choose one route for continued play.

```sh
python3 -m living_wuxia --journey home.json --way low --world-seed kelp --save low.json
python3 -m living_wuxia --journey low.json --way wild --save ground.json
python3 -m living_wuxia --journey ground.json --way survey --save markers.json
python3 -m living_wuxia --resume markers.json --paths
python3 -m living_wuxia --journey markers.json --way meditate --panel auto --save spring.json
```

A successful survey at the spring lets the adept practise for 45 minutes, paying two stamina and no copper. Two fresh measures of water must reach the spring during this watch. The wild crop draws on the same supply. A dry spell or another claim can interrupt the plan. Earlier deliveries cannot finance this session.

```sh
python3 -m living_wuxia --journey low.json --way city --save landing.json
python3 -m living_wuxia --journey landing.json --way streets --save quay.json
python3 -m living_wuxia --journey quay.json --way inn --save loft.json
python3 -m living_wuxia --resume loft.json --paths
python3 -m living_wuxia --journey loft.json --way meditate --option room --panel auto --save incense.json
```

At an open inn the quiet room takes 15 minutes, one stamina and two copper. Its price equals half a four-copper shift, two fifths of a five-copper shift or a third of a six-copper shift. Check `--paths` for the local wage comparison and spendable money. The host must attend. Each visit consumes one of four cones from that inn's first box. There is no automatic restock. The host receives the payment on completion. Reserved money cannot pay twice.

Both methods restore up to one qi, limited by the existing pool. Neither creates an ability, refills innate essence or heals a wound. Ordinary `rest` remains a separate half-hour recovery of up to six stamina.

## Test a guard

```sh
python3 -m living_wuxia --journey home.json --way guard --option intense --panel auto --save guard.json
python3 -m living_wuxia --journey guard.json --way guard --option prolonged --panel auto --save return.json
python3 -m living_wuxia --resume return.json --panel changes --since home.json
```

Each guard lasts one local minute with effort spread over quarter-minute cycles. The example adept spends 9/10 stamina on rapid changes and 3/20 on prolonged movement. Finishing the movement grants no technique or victory. In a fight, use the evidence for the actual action, opposition and conditions.

For these solo drills, a full store before Body Tempering supports three intense or fifteen prolonged minutes. From Body Tempering onwards, the drill uses the conservative end of the [Scale VI comparisons](scale-06.md). Where the upper realms require a calendar or individual method, supply a demonstrated duration in local minutes. The GM retains control of the length of a fight.

```python
from living_wuxia import new_campaign
from living_wuxia.tempo import CombatPace

c = new_campaign(origin="crown", choices={"training": "adept", "people": "eel"}, seed=4)
b = c.scenes.body()
pace = CombatPace(b, "stamina", "intense", cycle=1, use="guard", benchmark="low")
budget = c.combat_balance.budget(pace)
assert budget.duration == 20
c.exploration.go("guard")
assert c.combat_balance.budget(pace).duration == 19
```

Combine the simultaneous demands on each store into one pace. `budget(*paces)` compares exhaustion and expiring support in reference minutes, with local durations per store. During an open interval use `preview(*paces)` and `exert(key, *paces, reason=...)` on the same service so that earlier events and decisions can stop the effort.

## Judge a breakthrough

The opening course is a short drill. An untrained character finishes it with better evidence of balance and no assigned realm target. The keeper can establish a new undertaking aimed at Body Tempering when there is a method to pursue. An initiate through adept already has a targeted course. Completing the exercises makes room for a separate demonstration.

The following example uses a scripted keeper fixture to isolate the last decision. The high faces demonstrate the exercises. The later observation at the ferry is the keeper's separate judgement that the underlying change held through a disruption. Supply that observation only after it has happened in play.

```python
from living_wuxia import Demonstration, new_campaign

c = new_campaign(origin="crown", choices={"training": "adept", "people": "eel"}, seed=4)
body = c.scenes.body()
who = c.scenes.player()
for task in ("settle", "shift", "recover"):
    step = c.balance.step(body, face=20)
    c.turns.plan(task, body, step.clause.text, (step,), limits="One exercise.")
    assert c.turns.run(task).reason == "complete"

needed = ("gather and retain qi",)
check = c.balance.examine("foundation", requires=needed)
assert check.ready and c.progression.get(who).rank == 3
c.balance.offer("wake", "foundation", "Recover on a ferry with no second chime.",
                risk="The current may disperse.", requires=needed)
c.progression.answer("wake", who, "accept")
proof = Demonstration("A passing wake broke the beat. The pattern restored itself.",
                      "Observed aboard the ferry", "independent", "Self-correcting return")
crossing = c.progression.resolve("wake", "success", proof, changes="The foundation holds.",
                                 body=body, costs={"qi": 1})
assert crossing.after.rank == 4
```

`examine` checks the next realm, unfinished work, obstacles, the current version of each course standard, other pending attempts and any lasting functions required for this method. A loan cannot stand in for an independent function. `offer` invites the participants. Declining or withdrawing frees the practitioner to work. A fresh answer changes their decision. The keeper must still show a durable independent or integrated result, account for costs and confirm the current conditions. A new seal or lost step can block a previously agreed success. Failure, interruption and partial improvement remain distinct.

Use this route for a directed examination with agreed criteria. For a natural change, keep the existing progression ruling. For independent NPCs, the [Paper Moons trials](cultivation-lives.md) still handle their own evidence and decisions.

A keeper can set `c.balance.step(body, "tides", focus="dao", difficulty=15)` for another feasible, named return exercise in a course targeting the next realm. The indicated difficulty range of 12–17 covers these exercises, including character-specific advantages. The character must actually have the means to undertake the work. An entire civilisation or a new law cannot be earned by passing a short drill. Use the established world, consent and law records for those consequences.

## Compare a long life

```python
from living_wuxia import new_campaign

c = new_campaign(origin="crown", choices={"people": "eel", "training": "adept"}, seed=4)
body = c.scenes.body()
review = c.lifetime_balance.review(body, "foundation")
assert review.path[0].rank == 4
assert review.path[0].years == (4, 3, 2)
assert review.path[-1].rank == 30 and review.path[-1].years is not None
print(review.render())
```

The three figures are intervals between Qi Gathering and Foundation Establishment in the practitioner, genius and prodigy histories from Scale IX, recalibrated in [Package XXXI](cultivation-history.md). The engine adds those intervals to the actual body's age and converts them to reference time at today's clock rate. The keeper can see whether the current renewal forecast would come due first. That calls for review. It neither ends a life nor extends one.

A rank-zero illustration starts with 180 days to Body Tempering. Pass `first=0` to `project(body, first=0)` to examine an immediate first crossing. There is no universal completion date for Transcendence. At Origin Ancestor the projection is empty. Regression retains the highest past attainment.

## Replaying earlier campaigns

Old journals remain valid. The first assessed practice, meditation or calibrated examination uses format `lw-47`. Interrupted turns retain their remaining duration and actual expenditure. Loading a completed assessment checks its recorded face and consequences without rolling again. Guard drills reuse ordinary timed turns. Reading the keeper's review adds nothing to the journal.
