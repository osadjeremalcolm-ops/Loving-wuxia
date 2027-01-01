# Moth Rice at the North Ferry

At the third scrape of a keel, Auntie Dou turns her basket upside down. Cook Luo has six coppers left and a crew to feed. The miller has one measure of seed rice. If the red knot comes off that sack, what will they sow on the lower field?

```sh
python3 -m living_wuxia --living-world --save ferry.json
python3 -m living_wuxia --resume ferry.json
python3 -m living_wuxia --resume ferry.json --recall seed
```

Choose a fresh filename. Keep the journal private. The opening is a stopping point for play with a GM. The resume commands read the saved scene and the player's recollection. The player can bargain, walk away, suggest another source, ask about the crew or try something the GM never anticipated.

## What happened before the question

The [ferry example](../living_wuxia/moth_rice.py) starts at 06:00. The miller agrees to stay with the seed for up to an hour. Luo starts with twelve coppers. The stall offers two measures at three coppers apiece. Luo's first preference is to buy one measure whenever a boat docks. His second is to ask the miller.

| River | Luo's purse | Dou's basket | Elapsed at the distant sect | Lan's recorded practice |
| --- | ---: | ---: | ---: | ---: |
| 06:00 | 12 | 2 | 0 minutes | 0 minutes |
| 06:10 | 9 | 1 | 20 minutes | 15 minutes |
| 06:20 | 6 | 0 | 40 minutes | 30 minutes |
| 06:30 | 6 | 0 | 60 minutes | 45 minutes |

Lan practises taking a second person's weight across a broken span. The clock at Swallow's Ledge runs twice as fast as the river clock. Five minutes of each twenty are left for resetting the ropes. No messenger has come down. The miller hears Luo's words and knows nothing of Lan's progress.

The third purchase fails its stock check. If Dou had another measure and the quote still held, Luo could buy that instead. The engine never interprets his speech as permission to take another person's property. The earlier two purchases put real lots in Luo's hands. Feeding the crews would require a further issue or use of the food.

## Continue from the save

The following Python examples run in the repository after the shell commands above. Use only the branch the player actually chose. Keep the initial save intact. Record a fresh scene pause after narrating the consequences.

```python
from pathlib import Path
from living_wuxia import Chronicle, Service

def load_ferry():
    return Chronicle.loads(Path("ferry.json").read_text(encoding="utf-8"))

c = load_ferry()
offer = c.background.history("ferry")[-1]
assert c.intervals.due() == (offer.review,)
assert c.harvest.available("seed") == 1
assert not c.social.agreed(offer.event)
```

If the miller keeps the seed and ends the watch, no cash or goods change hands.

```python
c.social.answer(offer.event, "miller", "decline")
c.intervals.resolve(offer.review, "Yun keeps the seed for spring.")
c.intervals.end("Go home to sow.")
assert c.harvest.available("seed") == 1
assert c.markets.balance("luo") == 6
```

If the miller agrees **and hands over the seed**, the GM records both decisions. This branch starts again from the same unresolved save.

```python
c = load_ferry()
offer = c.background.history("ferry")[-1]
c.social.answer(offer.event, "miller", "accept")
assert c.social.agreed(offer.event)
assert c.harvest.available("seed") == 1
c.services.set("deal", Service("quay", "Moth rice", 6, provider="miller"),
               reason="Yun unties the red knot.")
c.markets.buy("deal", "luo", "miller", stock="seed", share="third")
c.intervals.resolve(offer.review, "Luo pays for the measure.")
c.intervals.end("Find seed for the lower field.")
assert c.harvest.lot("third").holder == "luo"
assert c.markets.balance("miller") == 6
```

If the player asks a question, leave the offer open. Use `c.scenes.say` for an audible response. Changing the terms needs a fresh proposal. A request to borrow seed, repay in grain or bring the crew to the mill has different participants and consequences.

## Give someone in another campaign a goal

Choose a few people whose circumstances matter to the current story. Use cohorts or historical summaries for the wider population. The keeper supplies the intention, the acceptable courses of action and the reason this person would pursue them. The [scheduler](../living_wuxia/background.py) checks their present situation whenever the local date arrives. A different setting can use the same actions without any ferry, sect or harvest scenario.

This independent example starts a fresh campaign. A novice wants to demonstrate her balance before the kiln fires. She will prepare if she cannot yet attempt the crossing.

```python
from living_wuxia import Body, Chronicle, Person, Place
from living_wuxia.background import Ambition, Rehearse, SeekBreakthrough

c = Chronicle()
c.add_world("valley")
c.atlas.add_place("kiln", Place("valley", "Red Clay Kiln"))
for key in ("potter", "jun"):
    c.people.add_person(key, Person(key.title()), Body("Human"), place="kiln")
c.progression.establish("jun", 1, basis="Stood firm on the wheel.")
c.training.begin("wheel", "jun", "Centre the clay", target=2, steps=("turn",))
goal = Ambition("jun", "kiln", "Hold a bowl steady on a spinning wheel", (
    SeekBreakthrough("wheel", "Return through stillness", "A twisted knee"),
    Rehearse("wheel", "wheel stance", 15, step="turn"),
), review_after=2)
c.background.plan("apprentice", goal, first=20, period=20,
                  reason="Jun wants to earn a place beside her grandmother.")
c.intervals.begin("firing", "potter", 90, activity="Mind the kiln.",
                  limits="Stay by the fire.", interrupt_for="A cry for help.")
report = c.background.run()
assert (report.when, report.reason) == (40, "question")
assert c.training.get("wheel").spent == 15
assert c.progression.get("jun").rank == 1
assert c.progression.pending("jun") == ("activity/apprentice/2",)
```

The GM judges the evidence, witnesses, risk and aftermath through `c.progression.resolve`. Record the outcome on the pending review with `c.intervals.resolve`. A failed attempt can lead to new instruction, recovery or a different goal. A retry on that course requires fresh work. The potter only learns what reaches them.

## Nine actions and the books they affect

| Action | What must be true | What changes |
| --- | --- | --- |
| `Purchase` | A named provider can sell fresh, accessible local stock under today's quote, price ceiling and retained balance. The seller's own shop hours count as service. | A separate lot moves to the buyer. Whole coppers change hands. |
| `Contribute` | A willing payer has enough spendable personal money above their reserve. | A local public fund collects the contribution. |
| `Disburse` | A bill is due, its fund has cash and the signatory still has the specified power in the custodian institution. | The outstanding amount goes to the recorded recipient. |
| `Provision` | The local muster can be fed for whole days from the donor's portions while leaving the reserve. | Stock falls by present headcount times days. A private calendar entry prevents another background issue for this command at this post during the covered time. |
| `TakeWatch` | The volunteer has a current appointment, the required ability to act and time for the duty plus recovery. | The forces book reserves both periods, converted to reference time at the current rate. |
| `Petition` | A delegate at the seat holds the power to table a motion under the applicable procedure. | An actual motion opens. Every vote remains undecided. |
| `Rehearse` | The pupil has enough active time, a clear window, any required reserve and an available qualified tutor where specified. | The course records the work and optional step. Calendar time is booked for everyone involved. Any stated cost is spent. |
| `SeekBreakthrough` | The target is the next realm, prerequisites are complete, there is actual practice and the practitioner has no pending crossing. | The NPC proposes and accepts their own attempt. The GM rules on the result. |
| `Invite` | The named guest is present and can hear the speaker. | The offer enters the social book with the speaker's assent. The guest hears the words and retains their answer. |

Import these actions from `living_wuxia.background`. Its `Petition` is a motion before a worldly court. The existing `living_wuxia.Petition` concerns Heaven.

A meal issued through a manual scene is still the keeper's responsibility to reconcile with an outstanding order. Teaching, selling and acting require the relevant bodies and people. A separated body does not inherit an invitation, a job or a standing agreement. A public account needs a bill for discretionary payments. The keeper identifies the charter power for that kind of payment and the unit appropriate to a command's rations.

## Run, interrupt and resume

- `first` is an absolute local minute at the plan's place. `period` repeats in that clock's minutes. `through` includes its final date. Omit `period` for a single opportunity. A plan never moves its actor to the site.
- `target` counts successful first choices. Other options can keep someone going while the main aim is out of reach. `review_after` opens a question after each group of that many consecutive stalls. Success with any option ends the streak.
- `c.background.agenda(owner=..., place=...)` gives the keeper projected dates under current rates. Both filters are optional. `preview(key)` evaluates the choices now without consuming anything. `history(key)` records the choice, obstacles, local and reference times, event identifier, reason and progress. `revisions(key)` retains the prior aims.
- `revise(key, replacement, reason=...)` keeps the person, body, site and dates. It starts a new count. `cancel(key, reason=...)` withdraws future occurrences. Resolve a due question before withdrawing its future dates.
- `c.background.protect(*person_ids)` reserves additional protagonists across bodies. The current interval's principal and the last paused scene's player are always protected. Use the person identifier, even when a different body acts for them.
- Begin a bounded activity with `c.intervals.begin`. Its prose records the player's permission and limits for the GM. Use ordinary turnings for any additional required interruption. The engine does not infer deadlines from prose or award training for the player's wait.
- Call `c.background.run(watch=("jun",), limit=256)` when Jun has a longevity record to monitor. Omit `watch` for no life forecasts. Pass the same watched bodies again on resumption. The runner advances between actual deadlines. A calendar or roster booking blocks incompatible work. The scheduler checks attendance during the local minute of a decision and the completed window of any practice.

| Stop | What the keeper can do |
| --- | --- |
| `question` | Read `report.due`. Handle an ordinary turning, a stalled plan or an unresolved request. A petition, crossing or invitation ends that standing order. Set a fresh one after deciding what follows. |
| `conflict` | Read `report.disputed`. Record precedence with `c.background.act(key, reason=...)` or settle the dispute manually. Run again to recheck stock, cash and other claims. |
| `lifespan` | Examine `report.reassess` and make a fresh assessment. A forecast never kills a person. |
| `paused` | No automatic orders run. Settle coincident questions explicitly at the same instant, then use `c.intervals.resume(answer)` or end the activity. |
| `overdue` | A separate time advance passed the question. Record what actually happened with `c.intervals.resolve`. The runner never backdates a purchase or lesson. |
| `limit` | Save or run another batch under the existing permission. No deadline has been discarded. |
| `endpoint` | The authorised time has elapsed. Close it with `c.intervals.end(reason)`. More time requires a new decision. |

Keeper rulings come before simultaneous automatic work. A shared actor, teacher, supplier, purse, lot, command or court matter can require precedence even if a first choice currently looks blocked. For example, a payment might make that choice affordable. Independent work proceeds in stable key order. Resolve an event with its normal owner as well as recording the outcome of its turning. Writing that a motion passed does not create a vote.

## Persistence and scope

Each standing decision keeps its consequences together in the private journal. Loading repeats the live checks and compares the choice and its receipts. A changed quantity, invented vote or missing transfer will disagree with the recorded result. This consistency check assumes a trusted campaign file. Keep authoritative copies in the archive.

Journals with background events use `lw-27` and the same complete Scale IX rule edition. Earlier saves keep their original formats until a newer event is recorded. Use the updated engine to open the new journals. Existing campaigns acquire no plans automatically. A GM can introduce these orders during play, leave them inactive, or handle a particular turning directly.

See [the scheduler tests](../tests/test_background.py) for two buyers competing over one cup of dates, a watch surviving a succession, a royal levy forcing a grain petition, a tax payment competing with an overdue bill, and a class interrupted at the same bell.
