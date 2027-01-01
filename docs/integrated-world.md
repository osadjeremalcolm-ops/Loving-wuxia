# Package XIII · Lantern Weir and the living world

Su holds a lamp over the river. The wick dies the moment she steps off the bank. The school could spare enough spirit qi for one more attempt if the keepers of the spring broke its seal. On the other side of the wall, the last five lamp pears are setting.

You keep the ferry. A watch begins at six. Try either opening from the repository root. Each save needs a new filename.

```sh
python3 -m living_wuxia --lantern-weir share --save school.json
python3 -m living_wuxia --lantern-weir keep --save grove.json
python3 -m living_wuxia --resume grove.json
```

Both openings stop for your decision. The private journal contains the votes and what other people know. Keep it separate from the scene you show a player.

## A morning in two histories

The keeper can inspect the whole experiment in [lantern_weir.py](../living_wuxia/lantern_weir.py). Only Bo's ballot changes. The lamp tenders have already voted in favour. The charter requires both seals.

| Local time | Bo agrees to share | Bo keeps the grove's allocation |
| --- | --- | --- |
| 06:01 | Xie Du dies. His boat seal awaits a hearing. | The same death and outstanding debt. |
| 06:04–06:05 | Su receives the ruling and opens the school branch. | The fallback leaves the seal intact. |
| 06:06 | Yun petitions Lan as Du's adopted daughter. | Lan receives the same petition. |
| 06:09 | Su refines four measures into three qi. | The school has received none. |
| 06:11 | Sixteen measures have reached the grove. Four pears set. | Twenty-two measures have reached the grove. Five pears set. |
| 06:12–06:15 | Yun leaves the crop alone. Su spends one qi on the walk and two on the crossing. | Yun clips four pears, leaves a seed pear and puts the basket on her mat. |
| 06:17–06:20 | Mei cannot buy the basket. Shi is still owed forty copper. Lan holds the petition. | Mei pays forty copper. Yun pays Shi. Lan grants the boat seal. |
| 06:30 | Su wants to test her light beyond the boom. | Yun asks where her father used to turn in the fog. |

The spring supplies two measures per local minute. Before 06:05 the grove gets ten. Two equal demands then split the next twelve measures by 06:11. A pear uses four measures and this tree can set at most five. Every ripe pear could still be cut. Leaving one for seed and only filling a complete basket are Yun's choices. Giving the school a share has a cost the council can see without prescribing how a different grower must behave.

Run each Python example below on its own.

### Inspect both outcomes

```python
from living_wuxia.lantern_weir import lantern_weir

school = lantern_weir()
grove = lantern_weir(divert=False)
assert school.atlas.delivered_at("root", 371) == {"grove": 16, "school": 6}
assert "travel flame" in school.progression.available("su")
assert school.households.claim("clay").remaining == 40
assert grove.households.can_act("xie", "boats", "yun")
assert grove.markets.balance("shi") == 40
assert grove.wilds.history("trees")[0].available("Lamp pear") == 1
print(grove.scenes.inspect())
```

### Take away the buyer

A keeper can change the morning before it runs. The orchard still produces the same fruit. A buyer, a sale and a payment are separate events.

```python
from living_wuxia.lantern_weir import before_weir

c = before_weir(divert=False)
c.background.cancel("buy", reason="The inn has closed for repairs.")
stop = c.background.run()
assert stop.reason == "endpoint"
assert c.harvest.available("activity/pick/1") == 4
assert c.households.claim("clay").remaining == 40
assert not c.recap.observer("keeper")
```

### Let another passenger pay in advance

An independent forty copper makes a third outcome possible. Both visitors have a reason to approach. The keeper can establish who gets to the ferry first. The player still decides what to do.

```python
from living_wuxia.lantern_weir import before_weir

c = before_weir()
c.markets.fund("yun", 40, "A passenger prepays for winter.")
stop = c.background.run()
assert (stop.reason, stop.due) == ("conflict", ("lantern", "launch"))
assert not c.recap.observer("keeper")
c.background.act("launch", reason="Yun was already under the awning.")
assert c.background.run().reason == "question"
assert c.recap.observer("keeper")[0].source == "Xie Yun"
assert not c.social.agreed("activity/launch/1")
```

## Write a response

The keeper establishes people, motives, sites, physical consequences and the actions that make sense there. Register the initial ambitions, dated life events or ecological changes as usual. Then specify which *completed decisions* can prompt further work. A response waits without occupying a date or reserving a person's time, goods or energy. It becomes an ordinary appointment during the decision that supplied the last requirement.

| Operation | What it starts |
| --- | --- |
| `c.simulation.follow(key, after, ambition, delay=..., reason=...)` | One opportunity to work through an ordinary ambition's ordered options. |
| `c.simulation.pursue(key, after, body, place, goals, delay=..., reason=...)` | A personal decision. Current priorities, memories, refusals, conditions and available options matter when the appointment comes due. |
| `c.simulation.effect(key, after, change, delay=..., reason=...)` | A local `Disturbance`, `Recover`, `Bloom` or `Weathering`. Add `review=True` to pause after a real change. |

The three operations also take `limit` and `window`. Every new rule names earlier plans. Each activation schedules one appointment. A positive finite `limit` defaults to one. Repeating an upstream plan can create several separate appointments up to that limit. A response cannot invoke itself. The runner counts even zero-delay consequences against its normal decision cap.

Use `After("plan")` for a successfully performed option. An available fallback can qualify. Add `option=0` for the first option only, or the appropriate zero-based index for another. With personal goals the index refers to the options in their original flattened order. Use `result="setback"` for a performed action such as a missed return or failed crossing. Use `result="performed"` for either result. A blocked plan, a cancellation, a preview or a decision paused for review supplies no trigger. A vote being counted says nothing by itself about whether the motion passed. Check the disposition in an actual report.

### A real inspection after a physical change

Here a keeper establishes that a sudden release of water loosens the bank. Bo sees the state of the path when he reaches it. The path can reopen before he gets there. Su's reasoning stays private.

```python
from living_wuxia import After, Route, Place
from living_wuxia.background import Ambition, CheckPassage
from living_wuxia.ecology import Disturbance
from living_wuxia.lantern_weir import before_weir

c = before_weir()
c.atlas.add_place("dike", Place("vale", "Clay Dike"))
c.atlas.add_route("path", Route("weir", "dike", duration=7))
c.simulation.effect("slip", After("valve"), Disturbance(
    "canopy", "Mud washes across the path", blocks=False, duration=4,
    routes=("path",), closed=True), delay=1, reason="The first release loosens the bank.")
check = CheckPassage("path", "path-report", "Bo")
c.simulation.follow("visit", After("slip", inspect=True),
    Ambition("bo", "weir", "Check the footpath", (check,)),
    delay=6, reason="Bo returns from the sitting by the dike.")
c.background.run()
assert c.known("bo", "path-report")[-1].statement == check.statement(False)
assert not c.known("keeper", "path-report")
assert c.simulation.trace("visit")[-1] == "activity/slip/1"
```

### Who can respond

An actor can respond to their own work or their own successful life-stage transition. A person who must hear the news needs `heard=Heard(...)`. The triggering action must actually deliver a matching incoming account to that person. Old testimony, a memory of speaking, a secret on the keeper's books and a different listener's receipt cannot qualify. A named source restricts the account history to that source. The latest eligible receipt must still be the original one when the work starts. An optional `within` is inclusive in reference minutes. For a rumour that anyone can correct, leave the source open.

Use `inspect=True` to motivate a local check. An inspection grants no advance report. A traveller's completed journey can prompt a check at the destination. The actual option chosen controls the site. An ordinary lesson in place of that journey cannot affect the destination. This permission continues to restrict revisions of the appointment.

| Local action | What can be learned |
| --- | --- |
| `CountYield` | Remaining units of a documented grade at that source, including a genuine zero. |
| `CheckPassage` | Current closure or delay at a route's departure point. |
| `ReadRuling` | Disposition of a closed motion at its seat, for someone with procedural authority. |
| `VisitService` | Whether a demonstrated service has someone on duty. |
| `ReadSign`, `ReadBoard`, `SightBeast` | The sign, market report or animal evidence permitted by the original action. |

The keeper decides what is perceptible and names the source and subject. Local bodies, senses, authority, time and competing work are checked again in play. A person can use a real relay to carry the report onward.

### Let news arrive, then change it

```python
from living_wuxia import After
from living_wuxia.background import Ambition, Relay
from living_wuxia.lantern_weir import before_weir
from living_wuxia.motives import Heard

c = before_weir(divert=False)
report = Heard("harvest", within=10)
c.simulation.follow("news", After("tally", heard=report),
    Ambition("yun", "weir", "Tell Bo the count", (Relay("bo", "harvest", "Yun"),)),
    delay=4, reason="Catch Bo on the way to the stall.")
while not c.simulation.history("news"):
    assert c.background.run(limit=1).reason == "limit"
c.tell("yun", "harvest", "The second picker", "One of those pears is cracked.")
c.background.run()
assert "superseded" in c.background.history("news")[0].outcome
assert not c.known("bo", "harvest")
```

## Timing, evidence and cost

- `delay` runs in the destination's local minutes from the last required event. It sets a completion date. Leave enough time for a whole sitting, trip or working period after the decision to begin. If the clock rate changes, the local date stands.
- A tuple of `After` conditions requires all of them. Keep only the latest eligible occurrence of each. A `window` bounds the gap between the first and last in reference minutes. The bound includes equality. Matching consumes that set of evidence once. Yun needs both her own payment and a grant she actually received within five minutes of each other.
- `waiting(key)` gives the inputs still missing or stale for a live rule. `history(key)` returns each activation, including the originating events, reference time, resulting appointment and local date. If the actor has died, changed bodies or become protected before activation, look for an obstacle and no appointment. A spent opportunity counts against the limit.
- `simulation.cancel(key, reason=...)` stops future activations. Use `background.cancel` on a scheduled ambition to withdraw that appointment. To find repeat keys, read the activation history. Descendants can listen to the parent rule or a specific later occurrence.
- `SetDraw` changes one branch's requested rate under the stated house interest or institutional power. A motion requires current authority, the proper procedure, exact terms, a received ruling and an unused mandate. Actual delivery still depends on the vein and competing demands. `atlas.delivered_at` reads cumulative deliveries at a historical local minute.
- `ChannelQi` debits unspent deliveries from a whole local sitting, observes reserve capacity and any release cost, and records its useful yield. Manual draws, crops and cultivators share the same physical supply. A blocked attempt cannot claim the stock. A use of qi carries no automatic breakthrough.
- The runner checks all claims at an instant. Use its existing conflict, lifespan, question, pause and limit stops. The keeper rules on genuine uncertainty. A player retains their own answers.

## Review a timeskip and continue from a save

```python
from living_wuxia import Chronicle
from living_wuxia.lantern_weir import before_weir

c = before_weir(divert=False)
private = c.recap.mark()
public = c.recap.mark("keeper")
assert c.background.run(limit=7).reason == "limit"
c = Chronicle.loads(c.dumps())
stop = c.background.run()
review = c.recap.keeper(private)
assert review.pending == stop.due
assert {"commerce", "ecology", "families"} <= set(review.by_system())
assert c.simulation.cause("launch") == ("activity/pay/1", "activity/judgement/1")
assert c.simulation.trace("display")[0] == "activity/bloom/1"
assert len(c.recap.observer("keeper", public)) == 1
print(c.recap.observer("keeper", public)[0].statement)
```

A keeper recap lists background decisions in execution order, totals by plan and revision, and outstanding questions raised in that slice. Filter with `participant`, `place` or `system`. Use `cause` for direct triggers and `trace` for their ancestry. These links explain which decisions scheduled a response. Ordinary requirements such as stock, prices and the outstanding balance still live in the relevant books. Check those records to explain why an independent purchase or payment succeeded.

A listener's recap contains only their incoming accounts. Keep a separate mark for each viewpoint on the same campaign branch. A starting mark excludes previous entries even at the same instant, and an ending mark includes everything through that cut. Numeric times include both ends. The recap is derived from existing records and creates no new game events.

Responses, the six new actions and shared allocations use `lw-37`. Earlier journals retain their recorded outcomes. If an old campaign used separate ledgers for a branch's crops and cultivation, the engine reconciles existing claims when that supply next needs to be shared. It preserves earlier outcomes without charging any overlap against future deliveries. The original rulebook and the Scale IX edition remain in force.
