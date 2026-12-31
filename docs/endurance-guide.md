# Beneath the millwheel

The miller pays his children a copper to sit on the step and listen. On a busy morning they can tell from the rope whether their father is grinding barley or polishing rice.

This morning the wheel is doing neither. Every turn sends a pale ring up Spring's cuff. A dart comes over the water, and the ring runs out along a curtain of reeds.

Halfway through the queue a potter stops to lash the wheel of his cart. Spring can hear every word of the man's argument with his son.

That is how she knows the rope has fallen silent.

## What is being sustained?

Read [XVII.8–10](../rules/phase-17.txt) with [bodily reserves and channels](phase-06.md), [agreed contests](phase-05.md), [life and death](phase-10.md) and [time in other people's lives](interval-guide.md). Each passage below runs independently. The present tense describes one possible campaign. An actual player can choose differently at any of these openings.

| Opening after `python3 -m living_wuxia --balance` | What has already happened | What remains open |
|---|---|---|
| `wind` | A courier has got the mail under cover and rested for forty minutes. | Can the courier still make the turn over the houses? |
| `siege` | The rope has stopped singing. The curtain still holds. | What should the people on the steps do with fifteen cartloads of clay? |
| `bell` | Two musicians have come back for a third morning. One thread has snapped. | Is the singer willing to change register, yield or ask for another arrangement? |

Begin with a demonstrated performance. A healthy courier can glide eight times from rest in a familiar wind. A boatwoman can pole a loaded barge upstream for two hours before her hands start slipping. A spirit can listen to the roots of one tree all winter while rooted and hear three heartbeats across open water. Use the measure that matters to the decision. A short walk to the stall can leave the traveller pleasantly warm. Keep that ordinary account until a closer comparison becomes useful.

## XVII.8 · Three commitments, one current and a quiet interval

At Sunblind Pass the mail travels in loose sheets because ink sticks to the inside of a sealed envelope. A courier of the kite kin learns to keep a still pocket of air between the upper and lower covers. Shan has just learnt what happens when a crosswind gets in.

```python
from living_wuxia.wind_steps import wind_steps

c = wind_steps()
entries = c.reserves.history("courier", "wind")
assert [e.reserve.amount for e in entries] == [8, 7, 6, 4, 3, 5]
assert [e.delta for e in entries[1:]] == [-1, -1, -2, -1, 2]
assert c.scenes.resume().clock == "08:50"
```

The first minute contains three separate releases. The [channel work](../living_wuxia/wind_steps.py) pays for both glides and the double turn as Shan makes them. The current lasts ten minutes and costs one measure. It ends when the string is fast. Forty minutes under the awning restore one measure every twenty minutes. A left turn is still a problem. A four-measure burst is beyond the outlet even if Shan feels completely rested.

```python
from living_wuxia.channels import Current
from living_wuxia.wind_steps import wind_steps

c = wind_steps()
snapshot = c.dumps()
fast = c.channels.preview("courier", (Current(("sole",), 4),), costs={"wind": 4})
assert not fast.possible
assert any("outlet" in issue for issue in fast.issues)
assert c.dumps() == snapshot
```

What if Shan asks whether a left bank would clear the ridge? The first limitation is already known. Settle the question about the manoeuvre without sending Shan over the edge. A land route, a different way to turn or a repair could all matter next.

```python
from living_wuxia.wind_steps import wind_steps

c = wind_steps()
vent = c.endurance.active("courier")["vent"]
answer = c.rulings.direct("ridge", "courier", "Take the ridge by a left bank.",
                          possible=False, basis=vent.function)
assert not answer.success and answer.face is None
c.rulings.settle("ridge", "Shan recognises the limitation before leaving the roof.")
assert c.reserves.get("courier", "wind").amount == 5
assert c.reading("pass") == 530
```

A burst and a continuous effect have different commitments. An arrow already loosed is spent when someone slams the shutter shut. A protective current interrupted by that shutter at the end of a minute has run for a minute. A formation that takes a stone to warm up and then draws gently can have both kinds of cost. Spend the stone on commitment. Enter the steady rate only when the formation actually begins to draw.

For the next example Shan asks Aunt Feng to wait. A second courier will arrive in five minutes and needs a clear place to land. Shan holds down the letters and listens through the sail. This is one period of simultaneous work.

```python
from fractions import Fraction
from living_wuxia.endurance import Pace
from living_wuxia.reserves import Reserve
from living_wuxia.wind_steps import wind_steps

c = wind_steps()
c.reserves.set("courier", "stamina", Reserve(6, 6, 1),
               reason="Six five-minute holds at the rail from rest.")
c.intervals.begin("clear", "courier", 535, activity="Brace and listen.",
                  limits="Keep both feet on the roof.", interrupt_for="The incoming whistle.")
stand = Pace("courier", "stamina", per=5, draw=1, uses=("brace",))
listen = Pace("courier", "wind", per=10, draw=1, uses=("hear sail",))
report = c.endurance.step("landing", stand, listen, reason="Five minutes at the rail.")
assert report.boundary.endpoint
assert c.intervals.end("The next bundle landed.").elapsed == 5
assert c.reserves.get("courier", "stamina").amount == 5
assert c.reserves.get("courier", "wind").amount == Fraction(9, 2)
assert c.reading("pass") == 535
```

Use a fresh effort key for each change of pace. Reusing `landing` raises an error before another minute passes. Enter one combined pace for each affected body and pool. If listening and a separate art spend the same qi at once, establish their compatibility through the actual passages. Combine both demands in the gross draw. The outlet must support that draw even if an ally can replace it all.

`per` measures the local minutes in one established release cycle. `draw` and `restore` describe the amounts passing during that cycle, spread evenly across it. Treat a method that works only in whole pulses as separate releases at their actual times. Keep the demonstrated cycle consistent. Changing the unit to sneak a larger single release through the outlet would give Shan an ability that has yet to be developed.

## XVII.9 · Two hours of cover

Spring has twelve rings of power. Under the fleet's steady assault she spends three per quarter hour while the turning wheel supplies two. For the first comparison let the rope run all the way to relief.

```python
from living_wuxia.reed_screen import FED, reed_watch

c = reed_watch()
before = c.dumps()
forecast = c.endurance.preview(FED)
assert forecast.boundary.duration == 120
assert c.dumps() == before
actual = c.endurance.step("relief", FED, reason="Two hours under the steady rain of darts.")
assert actual == forecast
flow, = actual.flows
assert (flow.drawn, flow.restored, flow.after) == (24, 16, 4)
assert c.intervals.end("The relief reached the steps.").elapsed == 120
```

Twenty-four charges passed through a cuff that could store only twelve. Spring still has four. Separate the rate of supply from the space available to hold a surplus. In a version of the assault where the fleet runs out of darts early, notice where the spare power goes.

```python
from living_wuxia.endurance import Pace
from living_wuxia.reed_screen import FED, reed_watch

c = reed_watch()
c.endurance.step("rain", FED, until=330, reason="Half an hour of heavy fire.")
light = Pace("keeper", "screen", per=15, draw=1, restore=2)
row = c.endurance.step("drizzle", light, reason="Only one boat still shooting.")
flow, = row.flows
assert (flow.before, flow.after, flow.overflow) == (10, 12, 4)
```

`restore` expresses an actual source the keeper has established. In this example the mill has running water for the whole interval. A friend's finite store needs its own entry in the same operation. Establish compatibility, transmission loss and access first. Here Da's drinking bowl holds six charges in a glaze made for this very cuff. With the wheel idle, Da chooses to keep Spring supplied until the glaze goes dark.

```python
from living_wuxia.endurance import Pace
from living_wuxia.reed_screen import reed_watch
from living_wuxia.reserves import Reserve

c = reed_watch()
c.reserves.set("potter", "glaze", Reserve(6, 6, 2), reason="The bowl in Da's hands.")
offer = Pace("potter", "glaze", 15, draw=2, uses=("hold bowl",))
receive = Pace("keeper", "screen", 15, draw=3, restore=2)
part = c.endurance.step("bowl", offer, receive, reason="Direct contact at the steps.")
assert part.depleted == (("potter", "glaze"),)
assert part.boundary.duration == 45
assert c.reserves.get("keeper", "screen").amount == 9
assert c.intervals.current().elapsed == 45
```

The first empty store stops this calculation. It can be the donor's. Decide what happens to the contact and the assistance before authorising more work. No background task keeps drawing from an empty bowl. The keeper links the two rates and checks that the donor actually provides what the receiver can use. For a finite consignment delivered earlier, retain its actual custody and the existing intake or refinement record. Recounting it as a continuing supply would spend it twice.

### When the line goes quiet

Now open `siege`. Here an axe has freed a trapped boat at the cost of the mill rope. At the first question the potter cares about the cartloads of clay. The archers on the lake can see the curtain. They have no view of the cuff beneath Spring's sleeve.

```python
from living_wuxia.reed_screen import reed_screen

c = reed_screen()
assert c.now == 60
assert c.intervals.current().paused
assert c.reserves.get("keeper", "screen").amount == 8
assert not c.known("archer", "line")
assert c.known("archer", "screen")[-1].statement == "The curtain still spans the steps."
assert c.scenes.resume().last.source == "Da"
```

Suppose Spring orders the clay abandoned and asks to keep the curtain overhead while the people run. The forty remaining minutes are conditional. A new archer, a runner, a surrender or a slackening of the wind can change the calculation.

```python
from living_wuxia.reed_screen import ALONE, reed_screen

c = reed_screen()
c.scenes.say("leave", "keeper", "queue", "Leave the clay. Get the children through first.",
             source="Spring", to=("potter",))
c.intervals.resume("Hold the curtain in place until the people are through or the cuff empties.")
outlook = c.endurance.preview(ALONE)
assert outlook.boundary.duration == 40
assert outlook.boundary.when == 100
assert outlook.depleted == (("keeper", "screen"),)
assert c.reading("lake") == 360
```

The unchanged-pressure branch below follows the last two charges all the way down. With only two remaining the pace can continue for another ten minutes. The curtain loses its source at 06:40. Which boats have gone, which darts are already in flight and who has found shelter all require their own evidence.

```python
from living_wuxia.reed_screen import ALONE, reed_screen

c = reed_screen()
c.intervals.resume("Keep holding the curtain while the queue moves.")
c.endurance.step("half-hour", ALONE, until=390, reason="The carts still jam the road.")
assert c.reserves.get("keeper", "screen").amount == 2
last = c.endurance.step("last", ALONE, reason="The crowd still needs cover.")
assert last.boundary.duration == 10 and not last.boundary.endpoint
assert c.intervals.end("No charge remains.").elapsed == 100
assert c.reading("lake") == 400
assert c.people.experience("keeper").state == "active"
```

Change one fact. A runner reaches the steps after seven minutes, saying the rope can be joined. A runner's confidence can be misplaced. Decide who can get to the wheel and how long a repair actually takes.

```python
from fractions import Fraction
from living_wuxia.intervals import Turning
from living_wuxia.reed_screen import ALONE, reed_screen

c = reed_screen()
c.intervals.resume("Hold until something changes.")
c.intervals.schedule("runner", Turning("lake", 367, "Footsteps", "What has the runner seen?"))
part = c.endurance.step("wait", ALONE, reason="The far bank continues shooting.")
assert part.boundary.due == ("runner",)
assert part.flows[0].after == Fraction(33, 5)
c.intervals.resolve("runner", "Someone has brought new rope.", interrupt="Who goes to the wheel?")
assert c.intervals.current().elapsed == 67
```

A scheduled question on another clock can also stop the work. Each pace uses the time experienced in the body’s present world. The shortest reference duration controls the shared advance. Review every tied question at the same instant. The order in which keys appear in a tuple never confers initiative.

`endurance.step` advances the existing span exactly once and owns all its listed flows for that segment. Check the returned `boundary.due`, `depleted` and `boundary.endpoint` before narrating beyond it. A depletion can require a new choice without a scheduled question. The keeper decides whether the remaining permission covers another segment. Direct travel and ordinary time advances do not run a continuous effect in the background.

## XVII.10 · A broken string

The valley fair gives its opening dance to two musicians. The first to sound a white bell by sympathetic vibration chooses the tune. The second owes the first a dance. A stone hare has spent two mornings pounding a drum with one hind foot. Red Plum, a silkworm spirit, has answered every stroke. They stop at noon, work their stalls, eat, sleep and return with the lantern. The rhythm exhausts Hollow Heel twice as quickly as Red Plum. He also recovers twice as fast.

```python
from fractions import Fraction
from living_wuxia.bell_silk import bell_silk

c = bell_silk()
assert c.intervals.current().elapsed == 2 * 1440 + 30
assert c.endurance.get("sleep-0").boundary.duration == 1080
assert c.reserves.get("singer", "breath").amount == Fraction(29, 2)
assert c.reserves.get("drummer", "breath").amount == 14
assert c.bouts.get("bells").status == "paused"
assert c.bouts.get("bells").winner is None
```

At the third dawn the arch sings back. A silver thread snaps. To Red Plum's ear a high note now comes from two places. Hollow Heel hears two voices. He might accuse a second performer of hiding in the crowd. Knowing which thread has snapped, or why, would take more evidence.

```python
from living_wuxia.bell_silk import bell_silk

c = bell_silk()
injury = c.endurance.active("singer")["thread"]
assert injury.blocked == ("high trill",)
assert not c.known("drummer", "string")
c.endurance.require("singer", "low note", "speak")
try:
    c.endurance.require("singer", "high trill")
except ValueError as exc:
    assert "thread" in str(exc)
else:
    raise AssertionError("A torn string should prevent that trill.")
```

Use `injure` once on a fresh key for a particular body. Record the site, sign, cause, loss of function, danger, care and a way to check again. Use `blocked` for explicitly unavailable functions. Pass those same names in `Pace.uses` or call `require` before a deliberate one-off action. The keeper matches the action to the functions it needs. A less reliable but possible use can change the terms of a contest. Apply that change once. If the affected structure is already a mapped channel, maintain its actual throughput with a channel restriction and cite this incident in its history.

The judge could permit the original competition to continue in a lower register. Here the player has explicitly chosen to try it, Hollow Heel is willing, and both are still on the floor.

```python
from living_wuxia.bell_silk import bell_silk
from living_wuxia.endurance import Pace

c = bell_silk()
c.bouts.exchange("bells", "resume", "Ember raises the lantern.")
c.intervals.resume("A minute of bass, then listen.")
test = c.endurance.step("bass", Pace("singer", "breath", 60, draw=1, uses=("low note",)),
                        Pace("drummer", "breath", 60, draw=2, uses=("drum",)),
                        until=c.reading("vale") + 1, reason="A low call and a soft roll.")
assert test.boundary.duration == 1
assert c.bouts.get("bells").winner is None
```

If Red Plum chooses the dance instead, close the contest on the concession. The snapped thread and the dance still matter. A friend might know how to join the silk. A tailor might ask to hear the doubled note before it disappears.

```python
from living_wuxia.bell_silk import bell_silk

c = bell_silk()
result = c.bouts.exchange("bells", "concede", "I'll take that dance.", actor="singer")
c.intervals.end("Red Plum yielded.")
assert result.winner == "drummer"
assert "thread" in c.endurance.active("singer")
```

Consider a later branch in which the pair spend an hour at a silk joiner's stall. A full breath reserve alone cannot establish the condition of a string. Keep both observations.

```python
from dataclasses import replace
from living_wuxia.bell_silk import bell_silk
from living_wuxia.chronicle import Chronicle

c = bell_silk()
c.bouts.exchange("bells", "concede", "The dance is yours.", actor="singer")
c.intervals.end("The contest is over.")
torn = c.endurance.active("singer")["thread"]
c.advance(60)
c.reserves.recover("singer", "breath", 1, reason="An hour of quiet at the stall.")
joined = replace(torn, care="The joiner tied the silver ends with moon silk.")
c.endurance.reassess("singer", "thread", joined, evidence="The knot holds under tension.")
assert c.reserves.get("singer", "breath").amount == 15
assert "thread" in c.endurance.active("singer")
c.endurance.reassess("singer", "thread", None, evidence="A single clear echo at full pitch.")
later = Chronicle.loads(c.dumps())
later.endurance.require("singer", "high trill")
assert len(later.endurance.history("singer", "thread")) == 3
```

For a lethal encounter, return to [Phase X](phase-10.md) and section 40. Resolve protection that can reach the person in time. A depleted reserve alone settles no death. Once a tracked life genuinely ends, the soul record governs any surviving existence. Keep the consequences for companions and the city, and let the player decide whether and whom to follow.

Here is a separate possible ending at the mill. In this telling the wheel itself was a spirit. The keeper has established how its last living root was severed and that no other anchor survived. It leaves behind a silent wheel and the people who depended on it. A miller may be able to grind grain by hand. He cannot send another ring along that rope.

```python
from living_wuxia.identity import Body, Person
from living_wuxia.reed_screen import ALONE, reed_watch
from living_wuxia.reserves import Reserve

c = reed_watch()
c.people.add_person("wheel", Person("Many Teeth"), Body("Willow spirit"), place="mill")
c.souls.trace("willow", "wheel", basis="One living root, one wheel.")
c.reserves.set("wheel", "sap", Reserve(6, 6, 2), reason="The last spring flood.")
c.souls.die("willow", cause="A returning axe cut the spirit's sole root.",
            remains="A millwheel and a stand of golden leaves.")
assert c.souls.get("willow").state == "gone"
assert c.reserves.get("wheel", "sap").amount == 6
assert c.endurance.preview(ALONE).boundary.duration == 60
```

At the fair, on the day after the dance, Hollow Heel takes a copper to the mill and asks the children whether they can hear an extra note. His left foot has started tapping to something under the ground.
