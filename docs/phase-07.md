# Phase VII · The twenty realms, progression, longevity and breakthroughs

The [reviewed chapter](../rules/phase-07.txt) contains all 28 sections. Begin with the person's undertaking. They might want to save a sheet of paper, spend a winter without pain or bring the post home before dark. A change of realm can follow from that work.

Each Python example below starts fresh. To resume an opening from a private journal, import `Chronicle` and replace its scene creation with `c = Chronicle.loads(path.read_text(encoding="utf-8"))` for a Python `Path`. The keeper sees the evidence and hidden causes. Give the player the opening text, their own observations and the words of the people who have spoken to them.

```sh
mkdir -p saves
python3 -m living_wuxia --progression paper --save saves/landing.json
python3 -m living_wuxia --realm 8
```

## Which change has actually happened?

The [realm reference](../living_wuxia/realms.py) follows section 3 of the original prompt. Use `realm(8)` or `realm("World Core Formation")` for the same entry. The common rank is useful when two traditions describe their accomplishments in different language. A local title belongs to the institution that granted it.

| Rank | Common name | Distinction to look for |
|---|---|---|
| 1 | Body Tempering | The body keeps a refinement when the stimulus has gone. |
| 2 | Meridian Opening | A useful current travels under the person's direction and returns or disperses safely. |
| 3 | Qi Gathering | A self-gathered and refined supply remains through a change of activity. |
| 4 | Foundation Establishment | The supporting pattern can correct itself through changing loads. |
| 5 | Inner Seed | A creative relation preserves a change of its own. |
| 6 | Inner World Formation | A bounded interior with distinct places outlasts close attention. |
| 7 | Inner World Expansion | New regions endure and exchange with the old. |
| 8 | World Core Formation | The major exchanges stay coordinated when a favoured source fails. |
| 9 | World Spirit Awakening | The world answers a genuinely new need within its nature. |
| 10 | Law Formation | A defined relation reliably holds under differing conditions. |
| 11 | Domain Formation | The order can be sustained outside the self against local resistance. |
| 12 | World Manifestation | An actual interior feature or process comes into working relation with the exterior. |
| 13 | Heavenly Domain | Several laws or manifestations operate together in a coherent external order. |
| 14 | Lesser World | The creation can sustain its essential existence through a real separation. |
| 15 | Greater World | Profoundly different regions and orders can continue to change together. |
| 16 | World Lord | The practitioner can govern the whole and receive the consequences of a command. |
| 17 | Dao Lord | A principle can be carried beyond the familiar world's authority. |
| 18 | Dao Sovereign | A new governing relation makes something previously impossible take root. |
| 19 | Immortal Realm | The self can renew through loss of ordinary supports of age and embodiment. |
| 20 | Transcendent Realm | The practitioner persists or acts beyond a specified condition that still governed that immortality. |

For every rank, ask what remains difficult. A law that brings a traveller back to freely offered shelter may do nothing for a prisoner. An immortal able to return through reflections may need years to speak a certain name again. Someone who has transcended an old dependence may still keep a promise to a single mortal.

```python
from living_wuxia import REALMS, realm

entry = realm("World Core Formation")
assert entry == REALMS[7] == realm(8)
assert entry.age_band == (1500, 3000)
assert realm(20).advancement is None
```

Enter an established person directly at their attained realm with `progression.establish`. Give a basis and the actual functions available in this life. Use rank zero for someone before the first lasting refinement. To introduce an elder who already fell, establish the earlier attainment and record the loss with its historical cause. The initial entries record what the keeper knows at registration. They do not reconstruct dates centuries before the campaign.

## A bowl of paste

On the [South Wall](../living_wuxia/south_wall.py), Qin Li can hear a missed beat in an account. Yan Tao has carried wet paper since childhood. By noon the same board has taught them different things. The porter sets the paste down level for the first time. A masked dancer sees it.

> “Does that work on stone? My partner's gone home to get married.”

Yesterday's sheets still need paying for. The player can ask for another climb, take the morning's pay, visit the market or turn down the dance. It is possible to learn something useful in each case. Record the actual reason a frame stayed steady.

```python
from living_wuxia import Demonstration
from living_wuxia.south_wall import south_wall

c = south_wall()
p = c.progression
assert c.training.get("porter").fraction is None
assert c.training.get("clerk").spent == 20
p.offer("landing", "porter", "Carry the paste", kind="natural", course="porter")
p.resolve("landing", "partial", Demonstration(
    "The rim stayed dry", "A shorter last step and a thumb under the rim",
    "uncertain", "A grip that protects the paste"),
    changes="The owner can use the whole bundle", witnesses=("dancer",))
assert p.get("porter").current is None
assert not c.social.agreed("dance")

# A different day supplies evidence without a formal examination.
c.advance(3 * 1440)
walk = c.atlas.plan("shop", "steps", actor="porter")
c.atlas.travel("porter", walk.legs[0])
p.offer("stone", "porter", "Catch a sudden change of footing", kind="natural", course="porter")
p.resolve("stone", "success", Demonstration(
    "The whole body received the rise on stone with both hands empty",
    "The tempered response learned on the bowed board", "independent",
    "A lasting improvement in balance beyond the drying dust"),
    changes="Tao can land softly under a changing load", functions=("soft landing",))
assert p.get("porter").current.name == "Body Tempering"
assert [r.outcome for r in p.results("porter")] == ["partial", "success"]
assert p.get("clerk").rank == 0
```

The three days are one possible sequence of events. If a real emergency has already revealed a durable change, use that evidence. Do not send a pupil back up the stairs to satisfy a timetable. Equally, the grip alone might stay useful for a lifetime.

### A month away from the player

For each person who matters, choose the undertakings they had reason and means to pursue. Give each its own start. Advance a quiet interval once. Record useful work within that person's actual active minutes, including interruptions, guidance, retained gains and setbacks where they happened. Split the interval if access, an injury, a move or a decision changes what follows.

```python
from living_wuxia.south_wall import south_wall

c = south_wall()
t = c.training
t.begin("ledger", "clerk", "Read the watermark accounts")
c.advance(14 * 1440)
t.record("ledger", "Compared bundles with the shopkeeper", spent=600,
         conditions="Slow afternoon trade", guidance="Madam Lu checked the first two pages",
         retained=("Can trace a missing bundle to its delivery",))
t.record("clerk", "Listened to the second landing", spent=90,
         conditions="Only six delivery days", interruption="The carpenter replaced the board")
t.record("porter", "Practised setting a frame on uneven ground", spent=210,
         conditions="Seven mornings at the quay", retained=("Can keep the outer sheets dry in wind",))
assert t.courses("clerk") == ("clerk", "ledger")
assert t.get("clerk").spent == 110
assert c.progression.get("porter").rank == 0
```

An entry closes that undertaking's current reporting window. Check `available` before allocating the next block of work. Two undertakings can share a month. A person cannot spend the same afternoon twice. If one activity genuinely served two ends, charge its duration once and describe both gains. This budget covers the training records. The keeper also accounts for meals, travel, paid work, sleep and duties outside those records.

When a denominator has real meaning, set `steps` and give the measure a name. Mark only the steps actually completed. A setback removes specified steps or gains and preserves the original observations. For open-ended work use `retained`, obstacles and the next plausible avenues of effort. The most important unknown may never fit on a percentage bar.

## A hundred lights on one yoke

Every lamp is lit. The examiner sees the same procession whether the lamps were charged individually, fed through the yoke or supplied by a maker with her own reserve. A bell runner's request for a light creates a small opportunity to find out. A refusal could end the evening without settling the question.

```python
from living_wuxia import Current, Demonstration
from living_wuxia.south_wall import hundred_lamps

c = hundred_lamps()
p, r = c.progression, c.reserves
assert c.training.blockers("supply") == ("source",)
p.offer("road", "maker", "Light a fresh wick away from the yoke",
        kind="natural", course="supply")
r.intake("maker", "dusk", 3, source="Gathered the last light after setting the yoke down")
r.refine("maker", "dusk", "light", 3, method="Turn the field", yielded=2)
c.advance(12)
c.channels.use("maker", (Current(("thread",), 1),), conditions=("wick",),
               costs={"light": 1}, reason="Relit the runner's lamp while walking")
c.training.resolve("supply", "source", reason="The light was gathered after leaving the yoke")
p.resolve("road", "success", Demonstration(
    "Bei lit a wick after changing pace and retained a charge", "Her own refined daylight",
    "independent", "An independent supply survives a change of work"),
    changes="She still has light for one more wick", functions=("carry light",),
    witnesses=("child",))
assert p.get("maker").current.name == "Qi Gathering"
assert r.get("maker", "light").amount == 1
assert not c.known("child")
```

The channel use already paid for the light. Charge only additional costs at the crossing. A witness list establishes who was there to perceive a relevant part of the feat. The keeper checks actual sight lines, senses and any distant connection. The child may have seen a wick flare without knowing what sustained it. Give the child that observation separately with `tell` or `people.perceive`. A public honour, a private achievement and an informed diagnosis can arrive on three different days.

## Choosing how to resolve a crossing

Use `offer` for the actual next realm. A directed effort creates a proposal for the practitioner and any named companions. Present the foreseeable risk in language they understand and take each answer independently. The last answer to those terms counts. A decline can simply stand. If the basis changes, open a fresh attempt. A voluntary effort cannot be relabelled as an accident under its old key.

Use `kind="natural"` for an unforced development and `kind="consequence"` for an effect already set in motion. Neither gives the keeper licence to choose a new commitment on the player's behalf. A dream garden can hold its shape while a student sleeps. Inviting a stranger inside it is another decision entirely.

| Evidence basis | What the keeper has established |
|---|---|
| `uncertain` | The observable result is real. Its source or durability is unresolved. |
| `borrowed` | Something outside supplied the disputed function temporarily. The person may have learned plenty. |
| `independent` | The practitioner actually sustains the relevant change. Ordinary tools may still be involved. |
| `integrated` | A dependable relationship sustains the change. Name its continuing dependency. |

A success needs a durable independent or integrated achievement. A linked undertaking must have no unresolved obstacle. The keeper decides whether the evidence actually meets the central transformation. A completed checklist alone can never make that decision. A partial result records exactly what endured. A failure or interruption can preserve a useful observation. A real collapse requires a separate account of the lost structure, affected work and any surviving functions.

```python
from living_wuxia import Demonstration
from living_wuxia.south_wall import south_wall

c = south_wall()
p = c.progression
p.establish("owner", "Law Formation", basis="Wet ink can hold a promise within her own world")
p.offer("boundary", "owner", "Recognise the order already sustained at the gates", kind="natural")
p.resolve("boundary", "success", Demonstration(
    "A new gate takes the promise after the western post is lost",
    "The keeper and the bronze posts renew each other", "integrated",
    "The sanctuary can sustain its order on unfamiliar ground",
    dependency="A living agreement with the keepers of the posts"),
    changes="The sanctuary can move its boundary", functions=("sustain sanctuary",))
assert p.get("owner").current.name == "Domain Formation"
```

This alternative history gives the shopkeeper a second occupation. The sanctuary's original builders have gone. Ask who can recognise a failure, renew the arrangement and sustain a replacement. Breaking a living compact to prove that it was real would destroy the very achievement under examination.

## An uninterrupted night's sleep

[Fu Wan](../living_wuxia/renewal.py) has spent years waking to steady the returns. She can feel an early hammer blow in the cot rope. The question tonight is whether she can let go.

```python
from living_wuxia import Demonstration, Renewal
from living_wuxia.renewal import long_night

c = long_night()
p, t = c.progression, c.training
work = t.get("bells")
assert 100 * work.fraction == 75
assert work.remaining == ("bell", "breath")
assert c.longevity.forecast("founder").remaining == 18

# Only after Fu Wan elects to try and the keeper establishes the observation.
p.answer("rest", "founder", "accept")
t.resolve("bells", "last pair", reason="The pattern recovered from an off-beat strike by itself")
p.resolve("rest", "success", Demonstration(
    "Both returns steadied without a waking hand", "The pattern now corrects itself",
    "independent", "A foundation that redistributes strain on its own"),
    changes="The founder can sleep through the next watch", costs={"qi": 2},
    witnesses=("doctor",))
c.longevity.revise("founder", Renewal(245, loss=20), reason="The old crack still draws warmth")
assert p.get("founder").current.name == "Foundation Establishment"
assert c.longevity.forecast("founder").remaining == 73
assert t.get("bells").fraction == work.fraction
```

The tally counts returns tested under casting strain. A conclusive demonstration of self-correction can settle the founding question before the shop finishes those trials. If the last two trials really took place, record their minutes and mark them complete. Never interpret six out of eight as a chance of success. A completely prepared crossing needs no invented mishap.

The forecast uses the same instant on both sides of the change so the arithmetic is clear. A total expectancy of 190 years, less 20 lost to the crack and 152 already lived, leaves 18. A revised total of 245 with the same injury leaves 73. The new foundation does not reset the founder's birthday. Advance any actual duration separately. Use `rejuvenate` when a remedy really restores a condition and name the price. Spend any applicable reserves once at the time of the remedy.

### Two clocks in one life

Register a body's current age when it matters. The examples use a fixed year of 365 local days. Change `year_minutes` at registration for a different convention. Each body's location sets its elapsed exposure. The person's chosen clock body sets their experience. A dormant body can age while another vessel carries a waking mind. A person recorded as dormant accumulates no active practice time.

```python
from living_wuxia import Body, Place
from living_wuxia.renewal import long_night

c = long_night()
c.add_world("echo", 60, parent="sky")
c.atlas.add_place("inner", Place("echo", "The hollow of the bell"))
c.people.attach("founder", "listener", Body("Listening spirit"), place="inner",
                reason="The founder learnt to lend the bell an ear")
c.people.attend("founder", ("listener",))
c.people.set_clock_body("founder", "listener", reason="The mind follows the ringing")
before = c.longevity.exposure("founder")
c.advance(60)
after = c.longevity.exposure("founder")
assert after.elapsed - before.elapsed == 60
assert after.mind_active - before.mind_active == 3600
```

The physician on the coast waits an hour. Nothing here moves an appointment or changes the expiry of a medicine. Keep each promise and supply on the clock that actually governs it. Time in an inner place can buy an opportunity to practise there. It cannot establish that a sleeping hand on the coast performed a thousand hammer strokes.

## The town on the third island

An eruption destroyed one of Shao Jin's three regulating islands. A generation has since built a town on the cooled lava. The remaining two islands shared the last tide. On this morning's tide, water starts rising in both channels. What happens when only one channel is under load?

- If one side takes the other's excess, whole-world coordination still exists. The elder is at World Core Formation with diminished capacity.
- If the channels rise independently and the regions exchange only locally, Inner World Expansion survives. The former realm and all prior knowledge remain in the history.
- If a foreign hand carries the surge, record its duration and source. Observe the next tide before declaring permanent recovery.

```python
from living_wuxia import Chronicle
from living_wuxia.renewal import assess_core, three_islands

before = three_islands().dumps()
a, b = Chronicle.loads(before), Chronicle.loads(before)
assert assess_core(a, coordinated=True).rank == 8
loss = assess_core(b, coordinated=False)
assert (loss.rank, loss.highest) == (7, 8)
assert b.martial.mastery("elder", "drum") == "Mastered"
assert b.longevity.forecast("elder").overrun == 120
assert b.people.experience("elder").state == "active"

p = b.progression
p.influence("borrow", "elder", "aid", ("regulate tides",),
            source="An ally opens a spare sluice", duration=30)
assert "regulate tides" in p.available("elder")
b.advance(30)
assert "regulate tides" not in p.available("elder")
assert b.people.experience("potter").active == 90
assert p.get("elder").rank == 7
```

The outside coast and the inner basin run at different rates. Here the borrowed sluice lasts 30 reference minutes. The potter lives through 90. The elder is 120 years beyond the revised ordinary estimate. In this branch the keeper has established enough residual heat for about half a year. Without that observation, the age band alone tells us very little about the next hour. A forecast reaching zero calls for a ruling on the actual process.

Use a `seal` to restrict functions without changing the underlying attainment. A seal blocks the named function even if a second source could supply it. If the source alone is cut off, end that source with `end`. Durations are in reference minutes and expire at the stated instant. An influence without a duration lasts until ended. `available` lists functions with an accessible source. Check actual competence, attention, equipment and reserves before using one.

### Second ascent

Shao Du brings the old diagram. The paper shows bare rock where a child is now opening a kiln door. If the elder wants to restore the old vent, let the people who live there have their say. A changed design could leave the town intact. The old plan may stay blocked even after the elder solves the deeper problem.

```python
from living_wuxia import Demonstration
from living_wuxia.renewal import assess_core, three_islands

c = three_islands()
assess_core(c, coordinated=False)
p = c.progression
c.training.begin("bypass", "elder", "Keep the town and reroute the tide", target=8)
p.offer("west", "elder", "Try a parallel basin in the west", course="bypass",
        risk="The test might leave the western mills without a tide")
p.answer("west", "elder", "accept")
# One possible outcome after the mills have agreed to a short trial.
c.advance(45)
c.training.record("bypass", "Shared the peak load through the west basin", spent=30,
                  conditions="The reserve sluice was closed", retained=("Working western return",))
result = p.resolve("west", "success", Demonstration(
    "The remaining islands shared a tide when the main intake went dry",
    "A new western return built into the basin", "independent", "Whole-world regulation"),
    changes="The old vent can stay closed", functions=("regulate tides",))
assert result.after.change == "return"
assert (result.after.rank, result.after.highest) == (8, 8)
assert c.training.blockers("repair") == ("settlement",)
assert c.atlas.position("potter") == "basalt"
```

Revisit the heat supply, the harbour ward and the household's view of the elder separately. The return of coordination establishes none of those outcomes on its own. A same-realm repair uses `change` with `repair`. A real loss uses `regression` or `relinquishment` with the surviving rank and functions. An ascent after a loss follows the same evidence rules, and can be quick when the necessary work is already done.

## Tea at the end of the road

At the Inn of Unfinished Evenings the last mirror shows a kettle coming to the boil. The host has renewed herself through reflections for more than a million years. The runner has ten minutes before the post leaves.

```python
from living_wuxia.renewal import last_shelter

c = last_shelter()
assert c.progression.get("host").rank == 19
assert c.longevity.forecast("host").remaining is None
assert c.preview("inside").arrival == 11
assert c.training.blockers("escort") == ("exit",)
assert c.atlas.position("guest") == "inn"
```

Even the earliest inward arrival misses the post. Offer tea on the road, send a message or let the guest leave. The host's problem is different. Can the inn keep an evening after every possible reflection has ceased? If the answer becomes yes, identify the support it has transcended, what still binds the host and how an ordinary visitor could meet her. A return passage for that visitor remains a separate undertaking. There is no prescribed twenty-first realm.

## Review at the table

**Depth.** Look up `training.courses(person)`, `progression.pending(person)`, `progression.results(person)` and `progression.history(person)` after a long absence. Follow one seemingly small gain across a change of work. Ask who now hires the porter, which examiner still doubts the lamp maker and what the founder chooses to do with a free night.

**Originality.** Run the same visible wonder with two different sources. A stone garden in a dream might be a memory, another person's guest chamber or a newly sustained interior. Leave a crack in one stone and follow what preserves it after the scroll leaves town. The answer may change the relationship between host and visitor without changing either person's rank.

**Balance.** Find the hardest live problem. Remove one cause and see what remains. A patron can arrange a meeting between rival teachers. A root can help gather heat. A century of quiet labour can prepare everything except a signal from the far side of a world. When the signal finally arrives, honour the preparation. The sample timings, costs and forecasts are local choices. Campaign play is still needed to judge how often each path opens and how the work feels over many sessions.
