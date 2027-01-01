# Thunder Orchard and the fifth bell

The gardeners plant hush trees along the rim of a stone bowl. Where two apricots hang from the same fork, one catches the thunder and the other drinks the echo. The children at the bell school use them to practise a difficult part in silence. When they get it right their teacher cuts the fruit in half and lets them eat the noise.

You keep the bronze bells on Bell Street. Four children have come to learn the dawn peal. Mei has sent Lu up the path with a basket lined in felt.

```sh
python3 -m living_wuxia --thunder-orchard four
python3 -m living_wuxia --thunder-orchard five
```

Each run stops at Mei's question. Decide what you do at the shrine. You may ask what she saw, check the rafters, strike the fifth bell, offer a different courtyard or refuse. The player keeps that choice.

## What the keeper of the game can see

In [the scene](../living_wuxia/thunder_orchard.py) only the quantity in Lu's gathering plan changes. A creature already lives on the cliff. Lu has the same customer, the same load to take to town and the same four minutes of walking in both runs. No one has told Mei what happened in the orchard.

| Local time | Four picked | Five picked |
| --- | --- | --- |
| 06:06 and 06:08 | Six green fruits form and ripen. | The same six ripen. |
| 06:11 | Lu cuts four stalks. A pair remains. | Lu cuts five stalks. The last fruit hums. |
| 06:13 and 06:14 | Su hears no warning. The cliff stays quiet. | Su hears the hum. The echo reaches the nests and shale falls onto the path. |
| 06:19 | Su has no damage to treat. | Su finishes hanging a clay fruit. The stones are still falling. |
| 06:20 and 06:21 | Lu brings four apricots to town. Bent Reed stays in the nest. | The path is closed. Bent Reed reaches the town by air. Lu keeps the five fruits uphill. |
| 06:23 and 06:24 | Mei buys the fruit for 40 copper. | Mei sees the heron. The stall has no fruit to sell. |
| 06:28 and 06:30 | The pair on the tree bursts in the sun. | The road clears. The lone fruit bursts. |
| 06:32 | The tree forms six more green fruits. | Only thirteen of the eighteen minutes needed since repair have elapsed. |
| 06:34 | Mei asks you to play. | Mei asks permission to bind the clappers. |

A fruit that ripens in two minutes is a property of this particular graft. Choose suitable growth times, visible signs, travel costs and animal motives for each habitat. The engine follows registered sites and individuals during delegated time. It does not populate every distant forest, assume every dependency carries every disease or grant a character access to private records.

Run each Python example independently from the repository root.

```python
from living_wuxia.thunder_orchard import thunder_orchard

quiet, loud = thunder_orchard(), thunder_orchard(fifth=True)
assert quiet.commerce.sales("market")[0].total == 40
assert not loud.commerce.sales("market")
assert loud.hunts.history("reed")[-1].tenure == "visitor"
assert loud.known("mei", "eaves") and not loud.known("keeper", "eaves")
assert not loud.known("mei", "habitat/canopy")
print(loud.scenes.inspect())
```

### Catch an echo halfway

At 06:13 the gardener has heard the warning. Suppose another gardener already has an echo jar on the wall. After you establish that its mouth catches the pulse half a minute later, enter that finding. Nothing else in the scene needs rewriting.

```python
from fractions import Fraction
from living_wuxia import Recover
from living_wuxia.thunder_orchard import before_picking

c = before_picking(fifth=True)
c.ecology.schedule("catch", Recover("canopy", "activity/pick/1"),
                   first=373 + Fraction(1, 2), reason="The jar catches the returning echo.")
assert c.background.run().due == ("review/request/1",)
assert c.atlas.position("reed") == "grove"
assert c.commerce.sales("market")[0].total == 40
left = c.harvest.lot("activity/pick/1")
assert (left.quantity, left.place) == (1, "grove")
assert c.harvest.available("activity/pick/1") == 0
assert len(c.wilds.history("tree")) == 2
print(c.background.history("spread/4/echo/activity/pick/1")[0].outcome)
```

The remaining fruit is still at the orchard while Lu is in town. He cannot eat it from Bell Street. If the jar were a scarce item someone had to use, give that person a `RestoreHabitat` action with the actual lot, cost and time instead of entering a natural recovery.

## Building a living habitat

Register each member after its direct supports. Describe what it contributes and the conditions that actually matter. Choose the links on which effects can travel. A support can feed several sites. A direct link carrying floodwater need not transmit a parasite. Use separate links for consequences with different timing. Each active link reacts once per upstream episode. Its stated effect applies to **every active pressure** on that support, so separate the supports when only some causes should propagate.

```python
from living_wuxia import Body, Chronicle, Disturbance, Ecology, Person, Place

c = Chronicle()
c.add_world("valley")
c.add_world("inner", 2)
c.atlas.add_place("bank", Place("valley", "Carp Gate"))
c.atlas.add_place("bed", Place("inner", "The Root Chamber"))
c.people.add_person("wen", Person("Wen"), Body("Human"), place="bank")
c.wilds.add("rain", Ecology("bank", "Rain pond", "Catches water", "Seepage"))
c.wilds.add("hair", Ecology("bed", "Root hairs", "Draw seepage", "Cool air", ("rain",)))
c.ecology.connect("seep", "rain", Disturbance("hair", "Tips curl", duration=6),
                  lag=4, reason="The seepage dries up.")
c.ecology.schedule("dry", Disturbance("rain", "A white tide line", duration=5),
                   first=3, reason="The pond drains into a fissure.")
c.intervals.begin("rest", "wen", 15, activity="Wait for a letter.", limits="Stay at the gate.",
                  interrupt_for="The courier arrives.")
assert c.background.run().reason == "endpoint"
event, = c.background.history("spread/4/seep/activity/dry/1")
assert (event.when, event.local) == (5, 10)
assert c.wilds.pressure(event.event).local_end == 16
assert not c.known("wen", "habitat/hair")
```

The receiving world runs twice as fast. A four-minute delay there takes two minutes at Carp Gate. Changing its rate moves the projected arrival. The scheduled local date stays fixed. Relief before arrival averts the effect. Once the tips curl they need their own six minutes of recovery.

| Operation | What happens |
| --- | --- |
| `c.ecology.schedule` | Use an absolute local `first`, an optional recurrence `period` and an optional inclusive last date `through`. Each actual change can demand a keeper review with `review=True`. |
| `Disturbance` | Record a perceptible sign and choose whether it blocks formation. A duration schedules relief. A listed local route can close or acquire a delay. A different fog, siege or landslide keeps its own effect. |
| `Recover` | End one named pressure. Earlier losses, landslides already triggered elsewhere and the histories of travellers survive. A later attempt to resolve it again records why it could do nothing. |
| `Bloom` | Attempt a finite formation. Account for the previous stock, local conditions, renewal and blocking damage first. Omitting renewal when registering a source makes it singular. |
| `Weathering` | Convert a grade, or lose stock by omitting `into`. Specify `amount` for a maximum. `age` counts from the latest increase of that grade. Require a particular active `pressure` or a quiet window with `undisturbed=True`. Picked lots age separately. |

### Follow the actual qi

For a vein-fed source give `Bloom` its local vein, branch and positive `per_unit`. The branch earns its share of delivered flow after registration. Another process may already have used some of it. Only a successful formation commits units. Older eligible unspent flow survives a later registration. Decide explicitly whether a source needs a vein at all.

```python
from living_wuxia.thunder_orchard import before_picking

c = before_picking()
c.atlas.set_draw("root", {"orchard": 1, "kiln": 3}, reason="The potters fire a second kiln.")
assert c.background.run(limit=1).reason == "limit"
assert c.atlas.delivered("root")["orchard"] == 6
assert c.wilds.history("tree")[0].formed == 3
c.background.run()
assert not c.commerce.sales("market")
assert c.atlas.position("lu") == "grove"
assert not c.known("mei", "eaves")
```

Lu cannot fill a four-fruit basket with three. A `Forage` plan can offer a smaller alternative, reserve a minimum with `keep`, set a shelf life and record a measured unit weight. If the remainder reaches the specified threshold, an authored `sign` can start a new disturbance. A meal uses `EatShare` with a specific grade and lot. Decide whether the food is suitable. Healing, poison and cultivation effects belong to the relevant actions. A `Haul` may refer to that gatherer's planned `activity/<plan>/<occurrence>` as both crop and stock. The journey still needs a real, accessible load at departure.

### What a living creature can do

Use [background ambitions](living-world.md) or personal goals for each of these actions. Existing beast, hunt and companion records follow the same individual across its travels. The game master supplies the species, life history, choices, evidence and findings of uncertain encounters.

| Actions | Limits and consequences |
| --- | --- |
| `Migrate`, `SetRange` | Choose a route and time. A disturbance must have been active at departure. A shortage needs an established local count. Travel spends the animal's movement budget and checks the route. Settling can explicitly add or relinquish territory. |
| `SightBeast`, `ReadSign`, `RestoreHabitat` | A present observer must be able to sense the sign. A caretaker needs the relevant report, time and any specified supplies. Reporting the cause to others takes another act. |
| `LearnCue`, `AnswerCue` | Allow enough uninterrupted time. A tutor requires both parties to agree to the exact `lesson.terms`. A later cue can prompt a performance or refusal once. A guardian response can require a continuing promise, a current roll and time to answer. |
| `MatureBeast`, `BeginChange`, `ResolveChange` | Verify lived time at the previous stage, or establish a path and settle its opening with evidence. A failed attempt can cost food and qi. A declined or interrupted choice cannot spend them. Only stable or partial findings can write a lasting physical change. |
| `SignalPartner`, `RingBell` | Record assent or refusal with a motive and way out, or relay the sensation of an attuned bond. Neither grants unlimited obedience or knowledge. |
| `Pounce`, `RecoverProof`, `PayBounty` | A hunting release checks the living participants, tactic, lures and resources. A protected target needs personal adjudication. Set `review=True` to stop before release. Proof needs a recorded death and recoverable remains. A sponsor needs funds and authority to settle the claim once. |

### Resume without deciding for the player

```python
from living_wuxia import Chronicle
from living_wuxia.thunder_orchard import before_picking

c = before_picking(fifth=True)
while True:
    stop = c.background.run(limit=1)
    c = Chronicle.loads(c.dumps())
    if stop.reason != "limit":
        break
assert stop.due == ("review/request/1",)
assert len(c.social.answers("activity/request/1")) == 1
# Only after the player declines
c.social.answer("activity/request/1", "keeper", "decline")
c.intervals.resolve("review/request/1", "Keep the clappers loose.")
c.intervals.end("Step down to check the bell.")
assert not c.social.agreed("activity/request/1")
```

Read `c.background.agenda()` for projected dates. Habitat entries have no owner. `c.background.history(key)` includes failed attempts. When two actions could use the same stock, change a sign while someone reads it or close the very road a traveller needs, inspect `stop.disputed`. Give one due plan priority with `c.background.act(key, reason=...)` and resume. Independent animals can respond to the same warning together.

Use `c.background.cancel(key, reason=...)` for an outstanding appointment. Ending an already active pressure takes `c.wilds.resolve` or a recovery. Both the planned cause and the actual consequences persist through the journal and archive. New ecological events use `lw-35`. Existing campaigns retain their earlier format until they need a new event.
