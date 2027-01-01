# Paper Moons · Independent cultivation

You are painting the starting lines at Tallow Ferry. The race boats are small enough to sit in your palm. Each carries a lamp, and the lamp must stay lit after the boat has passed the last brazier. Bo reaches you at 18:40 with a question.

```sh
python3 -m living_wuxia --paper-moons boast
python3 -m living_wuxia --paper-moons quiet
```

Both openings pause before you answer. The commands print the scene without writing a save. Use `paper_moons()` in a campaign session to keep the unanswered scene. Use `before_festival()` to change circumstances before the competitors act.

## Follow the lamps backstage

Yao and Bo have spent eight years tending the ferry fires. Each already has open meridians. Tonight they are testing the last part of Qi Gathering. Can they carry their own store away from its source and draw on it after releasing the stance?

Only Yao's opinion of her brother's taste for teasing changes between openings. She buys the last reed for three coins, steeps it and carries an ember to the pier. After a successful crossing she can choose to tell him. News goes to a named listener. Bo can use what she says even if she exaggerates the distance. The race judge learns only what reaches the slip.

| What happens to Bo | Yao keeps quiet | Yao boasts |
| --- | --- | --- |
| Second exercise | Walk the arch evenly | Race under the arch |
| First attempt | The light lasts away from the hearth | Fire escapes at the wrist |
| What he keeps | A steady flame | The first exercise and the memory of the failure |
| Next choice | Enter the race | Seek treatment, test a saying about a teapot, recover qi and practise a different return |
| Final result if all goes well | Qi Gathering, one steady flame | Qi Gathering, a charge he can divide between two wicks |
| What remains | Five coins and two qi | Three coins and one qi |
| What he asks | Permission to take the outside lane | Permission to share a boat with his sister |

These are conditional outcomes. Move Doctor Lin onto the ferry and Bo can still understand the return while his wrist prevents a second test. Cancel the purchase and Yao has no charge for the walk. Bo never hears the boast. The schedules, finances, exercise records and results determine which of the available actions can happen.

```python
from living_wuxia import Chronicle, Place
from living_wuxia.paper_moons import before_festival

c = before_festival()
c.background.run(limit=8)
assert c.cultivation.outlook("wick").blockers == ("backwash",)
assert c.training.get("wick").completed == ("light",)
assert not c.known("keeper")
saved = c.dumps()

usual = Chronicle.loads(saved)
assert usual.background.run().due == ("review/contest/1",)
assert [r.outcome for r in usual.cultivation.outlook("wick").attempts] == ["failure", "success"]

delayed = Chronicle.loads(saved)
delayed.atlas.add_place("boat", Place("valley", "Last ferry"))
delayed.atlas.locate("lin", "boat", reason="The boatman calls for help.")
assert delayed.background.run().reason == "endpoint"
assert delayed.training.get("wick").retained
assert delayed.endurance.active("bo")
assert delayed.progression.get("bo").rank == 2
```

The player may say no, ask Bo to demonstrate, call Yao over or alter the terms of the race. Record an answer only once the player gives it. Here is a refusal.

```python
from living_wuxia.paper_moons import paper_moons

c = paper_moons()
print(c.scenes.inspect())
c.social.answer("activity/contest/1", "keeper", "decline")
c.intervals.resolve("review/contest/1", "One flame to a boat tonight.")
c.intervals.end("Finish painting the lines.")
assert not c.social.agreed("activity/contest/1")
```

## Give another practitioner a path

Choose a person whose progress matters to the campaign. Establish their actual attainment, available body, obligations, money, supplies, teachers and ambitions. An anonymous population stays in the census. A named practitioner already tracked there transfers one place on crossing, including in the parent counts. A claim about a rival's success never moves the census.

For a keeper's view, `c.cultivation.outlook(course)` collects the current and highest ranks, target realm, remaining steps, blocked work, retained discoveries, spent time, pending attempts and resolved outcomes. `outlook.target.question` and `outlook.target.achievement` give the question to answer. `outlook.scale` supplies the historical obstacle, lifespan context and available age comparisons. A lifespan comparison never adds years to the practitioner.

Here a ferryman has practised for years. His last problem is returning the current when the pole loses purchase. The keeper has settled in advance what a successful dry turn will demonstrate for this person. The engine checks whether he can actually perform it.

```python
from living_wuxia import Body, Chronicle, Demonstration, Person, Place, Reserve
from living_wuxia.background import Ambition, Cross, Rehearse
from living_wuxia.cultivation import Finding

c = Chronicle()
c.add_world("shore")
c.atlas.add_place("slip", Place("shore", "Reed Slip"))
for who in ("du", "player"):
    c.people.add_person(who, Person(who.title()), Body("Human"), place="slip")
c.progression.establish("du", 1, basis="The pole no longer splits his palms.")
c.reserves.set("du", "breath", Reserve(3, 3, 2), reason="Off duty")
c.training.begin("pole", "du", "Release a stranded current", target=2, steps=("turn",))
proof = Demonstration("When the pole slipped free, the current returned through his heel.",
                      "Dry turn on the slip", "independent", "A safe return without the pole.")
c.cultivation.prepare("heel", "du", "slip", "pole", "reverse", "a strained knee",
    pool="breath", cost=2, findings=(
        Finding("dry turn", "success", proof, "A return route opened.", functions=("heel return",)),
    ))
c.background.plan("ferry", Ambition("du", "slip", "Finish the return", (
    Cross("heel"), Rehearse("pole", "dry turn", 8, "turn", pool="breath", cost=1),
), target=1), first=10, period=10, reason="Practise between boats.")
c.intervals.begin("watch", "player", 35, activity="Count passengers.",
                  limits="Stay aboard.", interrupt_for="A visitor boards.")
assert c.background.run().reason == "endpoint"
assert c.progression.get("du").rank == 2
assert c.reserves.get("du", "breath").amount == 0
assert c.cultivation.outlook("pole").spent == 8
assert not c.known("player")
```

An ordered ambition tries its preferred action first each time. Du practises because the crossing initially requires an unfinished step. On his next opportunity the same ambition can cross. Only the primary action earns target credit. A failed crossing or missed return earns none. In a personality plan each goal has its own first choice, priority and memory of setbacks. Use `Pursuing("pole", step="turn")` to care about unfinished work, `obstacle=` to investigate a particular impediment or `gain=` to act on something retained. These conditions concern the actor's own next realm. Attach `Crossing` to their own history and `Heard` or `View` to a rival's words or reputation.

## What can change between attempts

- **Work and instruction.** `Rehearse` books real time for pupil and any available tutor. `Drill` adds a witnessed return to a specific practice standard. Different rhythms and consecutive returns can matter. A broken return can inform the next decision. It cannot complete a step. A keeper can also require named work or an established measure.
- **Materials.** `Purchase` transfers a particular lot. `Refine` consumes the accessible, fresh portion in its holder's possession. `Distill` draws on existing raw intake, including a vein allocation. Specify potency, compatible method, possible yield, time and any release cost. The outlet, capacity, freshness, ownership and available minutes constrain the result. The same input cannot be spent twice. Deliberate sacrifice of innate essence needs a separate ruling.
- **Insight.** `Reflect` tests the latest received words on a subject or the last guided exercise. A clue may be mistaken. Partial understanding preserves its stated scope. To remove an obstruction, establish how the principle worked in a different application. A single received account or lesson can fund one inquiry. The Dao record retains the interpretation. A new physical demonstration may still be necessary.
- **Failure.** A finding may specify an exact step to reopen, a new obstacle and a particular injury. Only the listed accomplishments are lost. A second attempt requires fresh practice. The time before the injury, the last failed attempt or the arrival at the training place cannot be reused for a new bout on the prepared course.
- **Care.** `Recuperate` takes time to restore a specified ordinary reserve. `Mend` requires the right injury, treatment, review, available clinician, evidence and any agreed payment. Both parties need time. Healing one condition leaves others in force. A discovery about a technique cannot pay a doctor or close a wound.
- **News.** `Announce` offers a local account of a real crossing once to each listener. Recognition can change a personal view through an existing speech reaction. The listener gets the words, with their source and time. They receive no private training record. The speaker may still withhold the news.

Set dates and recurrences in the site's local minutes. A scheduled bout records the immediately preceding minutes. Plan around work, travel, calendar bookings and changing clock rates. Use sparse appointments for long retreats, with a review after repeated stalls if useful. The player retains their decisions and the ordinary interval boundaries still stop the simulation.

## When the keeper decides

A `Trial` binds the named body, site, course, method, risk, standards, necessary functions, reserve and optional cost. A `Finding` says what one particular exercise would prove under those conditions. Give materially different exercises distinct work names. Include `gains` for insights that must already be retained. The keeper authors the evidence and judges its meaning. The engine can check the records and the conditions, but cannot judge whether a sentence describes convincing proof.

1. A blocked, incomplete, unaffordable or out-of-order attempt stays closed. The actor may choose an alternative. A pending crossing prevents another one.
2. A single matching finding can settle a voluntary crossing. Success requires a durable independent change or a lasting integration with an identified dependency. Failure, interruption and partial progress keep the current rank. All four spend the specified crossing cost when resolved. A partial result must record what survived. The attempt history keeps that evidence distinct from a course's retained insights.
3. Missing or ambiguous evidence, a changed form, a rebuilt basis, altered requirements, or a borrowed function standing in for a permanent one sends the accepted attempt to the keeper. A guided bout cannot certify independent success. The keeper can also omit all findings or use `SeekBreakthrough` to request a ruling every time. Review leaves the crossing cost and result outstanding.
4. To settle a review, inspect `c.progression.attempt(event)` and `c.cultivation.outlook(course)`. Record the ruling with `c.progression.resolve`, including body, actual costs, evidence and consequences. Apply any specific injuries or setbacks. Then resolve the interval question. Revise any ongoing aim if the ruling changes what the NPC wants. The original decision remains a request in the history.

Here the same ferry festival has an additional practitioner. The keeper has heard two explanations of her ability. The guide's example uses an interrupted attempt and records what it cost.

```python
from living_wuxia import Body, Demonstration, Person, Reserve
from living_wuxia.background import Ambition, Cross, Rehearse
from living_wuxia.paper_moons import before_festival

c = before_festival()
c.people.add_person("fen", Person("Fen"), Body("Human"), place="yard")
c.progression.establish("fen", 1, basis="The winter swims changed her lungs.")
c.reserves.set("fen", "breath", Reserve(2, 2, 2), reason="Ready to dive.")
c.training.begin("dive", "fen", "Return the cold current", target=2, steps=("surface",))
c.cultivation.prepare("cold", "fen", "yard", "dive", "surface", "a lost breath",
                      pool="breath", cost=1)
c.background.plan("swim", Ambition("fen", "yard", "Test the channel", (
    Cross("cold"), Rehearse("dive", "surface", 2, "surface"),
)), first=1023, period=4, through=1027, reason="Try before the first launch.")
assert c.background.run().due == ("review/swim/2",)
event, = c.cultivation.outlook("dive").pending
assert c.reserves.get("fen", "breath").amount == 2
c.progression.resolve(event, "interrupted",
    Demonstration("A passing oar lifted her before she turned.", "Race marshal", "uncertain"),
    body="fen", costs={"breath": 1}, changes="The independent return remains untested.")
c.intervals.resolve("review/swim/2", "Fen leaves the water to let the boats pass.")
assert c.reserves.get("fen", "breath").amount == 1
assert c.progression.get("fen").rank == 1
assert c.background.run().due == ("review/contest/1",)
```

## Twenty possible tests of attainment

Choose evidence appropriate to this life. The [realm definitions](../living_wuxia/realms.py) supply the shared criteria. These are possible observations for twenty different practitioners. Each can become a long investigation. Keep the ruling open whenever the required history, consent, world behaviour or price remains unsettled.

| Realm | What the keeper could investigate |
| --- | --- |
| 1 · Body Tempering | A quarry singer loses the echo that sustained her. Does the change to her lungs survive a winter away from the stone? |
| 2 · Meridian Opening | A ferryman loses his pole. Where does the current leave his body when the usual route is gone? |
| 3 · Qi Gathering | After a lantern maker walks out of the brazier court, can he light a fresh wick with his own stored charge? |
| 4 · Foundation Establishment | After a night of broken sleep aboard a rolling ship, which part of a weaver's pattern restores its own order? |
| 5 · Inner Seed | A brewer leaves a single sour note in an inward spring. Does the spring preserve a change of its own between visits? |
| 6 · Inner World Formation | An explorer returns after a long distraction. Which landmarks and distances on the far bank have persisted? |
| 7 · Inner World Expansion | How has an inland salt road changed the rainy uplands over three cycles of trade and runoff? |
| 8 · World Core Formation | When two river valleys need water at once, how do the buried bells balance the exchanges as demand shifts? |
| 9 · World Spirit Awakening | A migrating orchard meets an unfamiliar frost. How does the world recognise and answer that new need? |
| 10 · Law Formation | Under what repeatable conditions does a freely given name carry sound across a silent plain? Where does it fail? |
| 11 · Domain Formation | Can a musician sustain an area of still air beyond her body, locate its moving edge and renew it as walkers pass through? |
| 12 · World Manifestation | What actually crosses when a tide from the interior enters a public harbour? Which quay bears the damage? |
| 13 · Heavenly Domain | When the musician departs, how do rain, quiet and the feeding cycle sustain the sanctuary outside her world? |
| 14 · Lesser World | Which essential cycles continue when ordinary support is withdrawn for a safe interval, and who agreed to that trial? |
| 15 · Greater World | Can a delta where time follows the tide survive the loss of its border with a mountain people who age by the sun? |
| 16 · World Lord | How does a deliberate change to a world's migration routes reach every region, and what consequence returns to its lord? |
| 17 · Dao Lord | Can a judge apply the same principle of restitution in a realm of ancestral memory and another where memories are traded away? |
| 18 · Dao Sovereign | What previously impossible exchange becomes lawful between the two realms, and which old protections still operate? |
| 19 · Immortal Realm | Once an embodiment ends, what renews the same person, under which conditions, at what cost and with what remaining risks? |
| 20 · Transcendent Realm | Which condition of that renewal has been crossed? What obligations still bind the person who crossed it? |

Later courses may be prepared together. Progression still takes one threshold at a time and stops at twenty. The realm record does not create an interior, populated civilisation, agreement, resurrection or external effect. Use the relevant world, identity, soul, law, longevity and consent records for those changes. An NPC at the summit may pursue art, repair, teaching, reconciliation or political ambition indefinitely.

## Persistence and checks

The existing Scale IX rules edition remains intact. New trials, practice actions and cultivation conditions use journal format `lw-31`. Replay reconstructs the opportunities and consequences, including a failed attempt, material spent, local time, medical evidence, insights and the exact question still before the player. A schedule without the new features can retain its previous format.

```sh
python3 -m unittest tests.test_cultivation tests.test_background_insight tests.test_background_recovery tests.test_background_refining tests.test_paper_moons
```

The long-life test follows one practitioner from rank zero through twenty separate questions, including two reloads. Its dates and pre-approved answers are synthetic fixtures. They prescribe no advancement speed, odds of success or universal route through the realms.
