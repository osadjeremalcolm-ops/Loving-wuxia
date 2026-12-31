# Phase XVII · Integration, consistency and progression balance

> Nine has left a footprint on the teacher's shoulder. Your cousin holds out a wooden blade. The next ferry leaves at half past.
>
> **Sweet Pea** — Hold my other blade for the second turn? I promise to miss your eyebrows.

The hard part of this morning is remembering that someone on the opposite bank of the river needs a block of ink. Run `python3 -m living_wuxia --balance willow`. The invitation is live. Rui's player has authorised a bowl of noodles, a boat ride, the first demonstration and the journey home. Nobody has accepted a weapon.

Read the [twenty sections of the chapter](../rules/phase-17.txt) alongside [the original prompt](../rules/core.txt). The three companion guides develop the rules with people at particular places and times. The examples in this guide can each be run on their own from the repository root. Some include private information for the GM.

| Question at the table | Relevant sections | Where to look |
|---|---|---|
| Can I do it, and whose move is it? | XVII.1–7 and 17–18 | [The first ring of the bell](ruling-guide.md) |
| How long can the barrier hold under this assault? | XVII.8–10 | [Beneath the millwheel](endurance-guide.md) |
| Which parts of last winter's training count now? | XVII.11–12 and 20 | [Nine marks on a reed](standards-guide.md) |
| Where is the item, what changed about it and who knows? | XVII.13–14 | The morning below, the rice basin and the two games |
| Why did the local joiner matter when Stone Aunt could lift the roof? | XVII.15–16 and 19 | The granary and the inspection roll |
| Is the restored campaign still at the disputed choice? | XVI.13–15, XVII.16 and 20 | The handover below and [private archives](archive-guide.md) |

## Review of depth, originality and balance

**Depth.** Take a small success seriously enough to follow it out of the immediate scene. Rui gets back across the water with money left over. Gan is still waiting for his parcel. The crossing is an achievement. Handing something over requires a further ten minutes, an actual recipient and the player's decision about the errand. Once Gan has it, a fresh question finally becomes possible. Can Rui stay to help hold the paper? A record that simply said “quest complete” on reaching the south bank would have lost two decisions.

**Originality.** The teacher uses a foot movement inherited from flags once flown on the ferry. To the child of a ferryman, the folding hands still mean a closure. An apprentice watching for a martial secret may miss that. A player who asks a cousin to explain the signal has found a lesson, even if the teacher intended to give an entirely different one. Let different uses of a local custom grow out of the same history. Give relatives something to talk about other than the player's potential.

**Balance.** A power matters wherever its actual properties apply. An exceptional visitor can save everyone under a roof before the carpenter has time to stand up. If the visitor can also do this indefinitely, the district will have new possibilities for architecture, housing and land. If the visitor has three minutes, those minutes have a different value. Refusing to let the rescue succeed would make cultivation feel hollow. Awarding the visitor eighty years of maintenance for one palm turn would do the same to the carpenter's life.

**A practical test.** Give the apprentice one consequential choice and run both answers from the same save. Keep the weather and timetable unchanged. Then start again, change only the weather, and follow the first answer. In each case try telling the scene from Gan's end. Until someone comes up the lane, a failed return and a decision to stay can look exactly alike.

## XVII.1–2 · Get the right passage without losing the rest of the book

The command line can assemble the full text from the repository. The reader preserves the original opening, the expanded edition instructions, the phase list and the full chapters. `index` prints the headings. Plain numbers select original sections. Roman numerals select phases. Add a dot and a section number to narrow a chapter. A query never spends time in a campaign.

```sh
python3 -m living_wuxia --rules index
python3 -m living_wuxia --rules 13 39 50 XVII.6
python3 -m living_wuxia --rules V.6 VI.2 VII.2 XVII.11
python3 -m living_wuxia --rules XVII
```

A host can request the same text from Python. To save a single private text copy, write `rule_text("all").encode("utf-8")` to a fresh file opened in `xb` mode. A transferred campaign also needs its own guide and journal. Reading the prompt alone cannot reconstruct a particular history.

```python
from living_wuxia import rule_text

book = rule_text("all")
assert book.startswith(rule_text("core"))
assert book.endswith(rule_text("XVII"))
assert "20. Transcendent Realm" in rule_text("3")
assert "Action Score" in rule_text("39", "XVII.4")
```

These are ways through the text when a particular problem comes up. The [routing section](../rules/phase-17.txt) also gives the original section numbers.

| Begin with | Check before resolving | Carry the result into |
|---|---|---|
| A new life | [Home and population](phase-03.md), [people and customs](phase-04.md), [embodiment](phase-06.md) | [An opening and a view of what is known](life-guide.md) |
| A challenge | [Terms, consent and skill](phase-05.md), [capabilities](phase-07.md), [extraordinary methods](phase-09.md) | [One comparison](ruling-guide.md), then any [institutional consequences](phase-11.md) |
| A new art | Practice, bodily compatibility and a working principle | [Design, testing and instruction](phase-12.md) |
| A breakthrough | The specific transition, the practitioner's body and [the world inside](phase-08.md) | The new functions and any real [ordeal](phase-10.md) |
| A hunt or a rescue | [The individual and its habitat](phase-13.md), access and [the route home](phase-15.md) | Companion decisions, losses and actual witnesses |
| A public work or war | [The map](../rules/phase-02.txt), who has authority and what they can supply | [Political and territorial consequences](phase-14.md) as people learn of them |
| An opening realm | [Origins and passage](../rules/phase-01.txt), local rates, residents and claims | The cost of getting home and anything carried across |
| A long absence | [Which clocks advance and which decisions come due](interval-guide.md) | Actual progress, changing households and a fresh scene |
| A disputed fact | [The speaker, the observer and their evidence](phase-16.md) | A changed opinion, a correction or a decision that remains open |

A player might ask “Can my other body hold the line while I speak?” Start with where the bodies are, whether the same mind can actively direct both, how the line is sustained and whether speaking changes that. If the line is a rope already tied to a post, the answer may require no account of the mind at all. If it is one side of a law maintained by continuous thought, those questions matter. Look up only what can change the answer.

## XVII.3–7 and 17–18 · Decide the stake before seeing a face

At a shutter in a downpour, the woodworker has already tested the fit. There is a roof over the fitting. The rain gives the repair urgency but never touches the socket. The apprentice can attempt the repair. A replacement pin and a practice fitting account for two different facts. The former makes the work possible and the latter helps the hand.

```python
from fractions import Fraction
from living_wuxia.shutter_pin import shutter_pin

c = shutter_pin()
attempt = c.rulings.attempt("pin")
result = c.rulings.result("pin")
assert (attempt.target, attempt.score.total, attempt.threshold) == (13, 3, 10)
assert (attempt.odds.full, attempt.odds.at_least_partial) == (Fraction(11, 20), Fraction(14, 20))
assert (result.face, result.score, result.margin, result.outcome) == (9, 12, -1, "Partial Success")
assert c.markets.ware("latch").condition == c.rulings.consequence("pin")
assert "two eggs" in c.scenes.inspect()
```

The shutter stays closed. The offer of a lamp and two eggs leaves a real choice to the player. They can accept, borrow a lamp, ask to see the other side, try to make the morning boat, propose another arrangement or leave it at that. Only the last move the player actually made is settled.

### Copper and the dyers' cord

Yesterday Auntie Xi had to clap with an egg in one hand. Today she has brought a little wooden hammer. Old Blue knows the challenger from three previous bouts. The challenger can see the wet binding on the staff. Public stakes and concealed advantages enter the same question.

```python
from living_wuxia.wet_cord import wet_cord

c = wet_cord()
attempt = c.rulings.attempt("touch")
assert attempt.score.total == 3
assert attempt.target == 16
assert attempt.threshold == 13
assert "three bouts" not in c.rulings.explain("touch")
assert "three bouts" in c.rulings.explain("touch", exact=True)
```

Use a real engine draw during play unless the group has arranged a different source. The next example gives two stipulated faces on independent copies to examine a boundary. It is a test of the scoring rule. The die is drawn once in each history.

```python
from living_wuxia import Chronicle
from living_wuxia.wet_cord import wet_cord, pass_once

before = wet_cord().dumps()
near, touch = Chronicle.loads(before), Chronicle.loads(before)
assert pass_once(near, face=12).outcome == "Partial Success"
assert pass_once(touch, face=13).outcome == "Success"
assert near.bouts.get("cord").winner == "blue"
assert touch.bouts.get("cord").winner == "little"
assert len(near.bouts.get("cord").exchanges) == 1
```

One finger's width of movement has changed tomorrow's judge. Neither player has surrendered. If these two tell the story at supper, one might dwell entirely on how expensive those trousers were. A local rule that let the challenger keep attacking until a clean miss would support a different story. Decide that before taking the first pass.

### A field check for balance

For a known task, subtract the acting modifier from the target. `python3 -m living_wuxia --odds 11` counts each face without drawing a die. Four useful thresholds appear below in the [reviewed examples](../rules/phase-17.txt).

| Minimum face for full success | Critical failure | Failure | Partial | Success | Strong | Exceptional | Full or better |
|---|---:|---:|---:|---:|---:|---:|---:|
| 6 | 0 | 2 | 3 | 5 | 4 | 6 | 75% |
| 11 | 1 | 6 | 3 | 5 | 4 | 1 | 50% |
| 16 | 6 | 6 | 3 | 5 | 0 | 0 | 25% |
| 22 | 12 | 6 | 2 | 0 | 0 | 0 | 0% |

At 22 the useful question might be how to loosen a hinge so another person can lift the gate. If nothing short of lifting it now would help, establish that fact. An easy task can pose the opposite question. A person certain to cross a room might care whether the children wake up. Decide whether the children could reasonably sleep through it before scoring the approach.

```python
from fractions import Fraction
from living_wuxia import odds

assert odds(11).counts == (1, 6, 3, 5, 4, 1)
assert odds(22).at_least_partial == Fraction(1, 10)
assert odds(6).all_full(4) == Fraction(81, 256)
assert odds(16).any_full(4) == Fraction(175, 256)
```

A roof with four identical slippery tiles usually presents one problem. Four independent requirements at 75% would bring success down to about 31.6%. A loose tile over a sleeping guard, a locked skylight and a dog that can smell the stolen meat could be separate problems. Preserve the effects of solving the first one. If the guard wakes, the climber may abandon the trip before reaching the skylight.

In the other direction, drawing four genuinely fresh lots at 25% gives a little over 68% for one or more full successes. The same guard can remember an earlier request. If a new bribe might change the answer, decide who has heard the earlier exchange and whether offering money adds a danger of its own. Only after that is it sensible to ask about the odds.

## XVII.8–12 · Follow the limiting resource

Spring's reed curtain can keep out the low fleet's darts. The rope from a millwheel feeds the cuff. Someone cuts it to free a boat. The archer on the other side of the river sees that the reeds still stand. Spring hears the mill go quiet. Only one of them can count the rings under Spring's sleeve.

```python
from living_wuxia.reed_screen import ALONE, reed_screen

c = reed_screen()
assert c.reserves.get("keeper", "screen").amount == 8
assert not c.known("archer", "line")
c.intervals.resume("Keep the curtain up until the carts clear or the cuff runs out.")
projected = c.endurance.preview(ALONE)
assert (projected.boundary.duration, projected.boundary.when) == (40, 100)
assert c.now == 60
```

A permanent cut to the line, continuing pressure and no other intervention would exhaust the cuff one hundred minutes after the assault began. If Da convinces the carters to leave the clay behind, the queue may clear sooner. The movement of the queue is a separate fact. If the crew repairs the line, change the rate from that moment. If the fleet sees its quarry get away, ask whether it would keep shooting.

The same care applies during quieter months. Check for work a person actually did. Resolve the teacher's availability, supply of material, rest, illness, other obligations and the kind of improvement the work could produce. A day can provide a hundred decent returns and no new insight. One failed attempt can suggest an experiment worth a season. Give the player something concrete to try.

```python
from living_wuxia.bell_returns import bell_returns, season

c = bell_returns()
calendar = season(c)
assert (len(calendar.available), len(calendar.meetings), calendar.charged_limit) == (48, 8, 20)
plan = calendar.plan(lessons=calendar.meetings, charged=calendar.meetings)
assert len(plan) == 40
assert c.harvest.available("pods") == 20
assert c.standards.report("home").held == 9
assert c.standards.report("yard").longest == 4
```

Counting twenty attempts, eight lessons and forty-eight mornings as seventy-six days of progress would inflate the result. The same error at district scale might create a generation of improbable masters. At the paper heron fair, a clerk counts visitors separately. The highest local rank is held by one resident. A visitor who sees three people demonstrating it has good grounds to ask what brought them together.

```python
from living_wuxia.heron_register import heron_register

c = heron_register()
people = c.standards.current("dykes")
counts = [people.at(rank).low for rank in range(1, 7)]
assert counts == [900, 228, 54, 14, 3, 1]
assert sum(counts) == people.at_least(1).low == 1200
assert people.others.low == 10800
assert "row home" not in c.scenes.inspect(topic="pupils")
```

These are the assumptions of one register. Let the proportions change with the age and the neighbourhood. An old school with cheap food and a hundred years of safety should look different from a frontier that loses its best teachers to the capital every spring. The world need never arrange a peer for the player.

## XVII.13–14 · A borrowed staff, a dry seal and a small debt of time

### What has already happened

In this example the south landing is Willowwake on the Phase II map. The ink shop is ten minutes away. The school uses a yard five minutes above White Ox Landing. The yard and shop are local additions for this visit. The boat leaves every half hour during the day. Rui and the courier Lu Yan from Phase XVI are two separate people.

Yesterday at the ink shop Aunt Yuan lent Rui a practice staff. Mr Gan entrusted a wrapped block to the apprentice. Rui took both to the south landing. The pair of commitments has different owners, physical conditions and deadlines. One is due before noon. The other can stay out until sundown. The family has no particular reason to know what the ink seller plans to print.

| Where the apprentice is | Local time | Cash | Relevant change |
|---|---|---:|---|
| South landing | 08:00 | 32 | Free until the agreed errand |
| Noodle stall | 08:10 | 29 | One ordinary bowl eaten |
| Outbound boat | 08:30 | 27 | First fare paid at departure |
| White Ox | 08:45 | 27 | Both articles arrive on the north bank |
| North yard | 08:50 | 27 | Ten minutes to spare |
| North yard | 09:00 | 27 | Fang demonstrates the turn |
| North yard | 09:20 | 27 | A decision about the second demonstration |
| White Ox, if Rui declines | 09:25 | 27 | Five minutes before the boat |
| Returning boat | 09:30 | 25 | Second fare paid once |
| South landing | 09:45 | 25 | Both items remain in Rui's care |
| Ink shop, if Rui continues | 09:55 | 25 | Gan signs the wrapper. The staff is still borrowed |

The morning after midnight is day two of this little journal. Subtract `DAY` only when displaying yesterday's agreement against today's hour. The game keeps the full time on each clock.

```python
from living_wuxia.willow_day import DAY, willow_day

c = willow_day()
assert [(e.when - DAY, e.amount) for e in c.markets.entries("pupil")] == [
    (480, 32), (480, 3), (510, 2)]
assert c.atlas.position("pupil") == "yard"
assert c.keeping.current("parcel").before == DAY + 720
assert c.keeping.current("staff").before == DAY + 1080
assert c.markets.ware("blade").holder == "cousin"
assert c.directions.pending("morning")[0].text == "Come back in time for the errand."
assert c.scenes.inspect(purse=True) == "09:20  ◇  27 coppers"
```

### Why the demonstration does not teach itself

Teacher Fang can bear a person across the turn. Rui can describe the heel and a double fold of the hands. Sweet Pea remembers a message passed down from the old ferry crews. Neither teenager has access to everything in the teacher's mind. If Rui asks how Fang can tell what went wrong, look first at the evidence the teacher acquired in the yard.

```python
from living_wuxia.willow_day import willow_day

c = willow_day()
assert c.martial.lineage("heel") == ("flag", "heel")
assert c.martial.mastery("teacher", "heel") == "Expert"
assert c.martial.mastery("pupil", "heel") is None
assert "Two folds" in c.scenes.ground("cousin", "heel").accounts[0].statement
assert "Two folds" not in c.scenes.inspect(topic="heel")
assert not c.scenes.recall("seller", "second")
```

Suppose Rui quietly counts the time between the heel and the folding fingers. Fang sees a pupil staring at her feet. She may suspect that someone is trying to imitate her. If a later attempt fails, she can correct a dragging heel and ask what the pupil was counting. She cannot quote an unspoken count unless a demonstrated means of reading it was actually in use.

### One offer, several lives

On the ordinary return the player declines. The line about eyebrows is one possible reply in this example. If the player provides different words or gives a silent refusal, preserve that choice in the live conversation. Nine wants another turn. His interest can be real whether Rui watches him or goes straight home.

```python
from living_wuxia import Chronicle
from living_wuxia.willow_day import willow_day, decline, cross_back, deliver

c = willow_day()
decline(c)
assert c.scenes.inspect(purse=True) == "09:25  ◇  27 coppers"
cross_back(c)
home = Chronicle.loads(c.dumps())
assert home.scenes.inspect(purse=True) == "09:45  ◇  25 coppers"
assert home.keeping.current("parcel") is not None
receipt = deliver(home)
assert receipt.on_time and receipt.received_condition == "Black seal intact"
assert home.markets.ware("staff").holder == "pupil"
assert home.markets.ware("parcel").holder == "seller"
assert c.markets.ware("parcel").holder == "pupil"
```

A willing pupil can still hear a refusal. Nine worked for this chance. Fang might give the turn to him and invite both cousins back tomorrow. An earlier order to head home remains useful if the circumstances still allow it.

```python
from living_wuxia.willow_day import willow_day, stay, after_refusal, cross_back

c = willow_day()
stay(c, teacher_agrees=False)
assert not c.social.agreed("second")
assert not c.keeping.history("blade")
after_refusal(c)
cross_back(c)
assert c.scenes.resume().clock == "09:45"
```

In another run Fang agrees. Sweet Pea hands over the practice weapon. With both feet free to move, Rui decides to try a single walking pass along the painted line. The extra weight is light enough for this to be plausible. The test is fixed before the draw. A controlled return requires a full success. Its evidence goes into the same practice history as a failed attempt. The earlier three-return training goal also calls for a different rhythm.

```python
from living_wuxia.willow_day import second_flag, one_pass

c = second_flag()
assert c.social.agreed("second")
assert c.markets.ware("blade").owner == "cousin"
assert c.markets.ware("blade").holder == "pupil"
r = one_pass(c, face=11)
assert r.margin == -1
report = c.standards.report("line")
assert (report.attempts, report.held, report.tested) == (1, 0, ("slow",))
assert c.reserves.get("pupil", "legs").amount == 3
assert c.martial.mastery("pupil", "heel") is None
assert c.markets.ware("blade").holder == "cousin"
assert c.scenes.inspect(purse=True) == "09:30  ◇  27 coppers"
assert not c.known("seller", "heel")
```

Fang asks what the pupil felt. Wait for Rui's answer. A roll of twenty could have earned a beautiful pass. It could not have answered that question for the player. If the player asks about catching the next boat, there is a timetable and a five-minute walk. The answer can change while the two are talking.

### When the crossing shuts

```python
from living_wuxia.willow_day import closed_ferry

c = closed_ferry()
assert all(c.atlas.conditions(key).closed for key in ("ferry", "ferry-return"))
assert c.markets.balance("crew") == 2
assert c.atlas.position("pupil") == "white-ox"
assert not c.known("seller", "flood")
assert c.keeping.current("parcel") is not None
```

A rope across a river, a long route through the pass, a signal from the school, a capable spirit or a message on a merchant's craft might help. The next question depends on what exists locally. A flag can explain a missed appointment. It cannot supply the printer with her block. An unopened package can still be delivered late. Gan may already have paid someone to cut another block. Discover what he actually did.

The south road has its own day. At nine thirty a porter may still set out for the other bank in ignorance of the flood. By ten a hawker at the head of the queue can be earning extra money. At eleven a teacher may discover that half the children cannot get home. At noon, ask what the printer can still use. None of those consequences follows merely from closing an edge on the map. Schedule any event that matters and settle it when due.

```python
from living_wuxia.willow_day import DAY, closed_ferry

c = closed_ferry()
assert c.intervals.intersections(180) == (155, ("print",))
c.advance(155)  # In this branch the player chose to wait with the crew until noon.
assert c.reading("sky") == DAY + 720
c.intervals.resolve("print", "Gan takes the order next door and waits outside the cutting room.")
c.tell("seller", "printer", "The cutter", "I can do three impressions before the paper dries.")
assert c.markets.ware("parcel").holder == "pupil"
assert not c.known("pupil", "printer")
```

### Carry a different object in another campaign

Use `keeping.entrust` for a specific object in the ordinary market register. The owner's person, the borrower's person and the carrying body can matter independently. `keeping.restore` records actual condition on receipt and uses the original local clock for a deadline. A return exactly at the named hour is late under a “before” agreement. A torn wrapper or dispute over damage survives the handover. A fresh loan starts a new history entry.

```python
from living_wuxia import Body, Chronicle, Person, Place, Route, Ware

c = Chronicle()
c.add_world("shore", rate=2, reading=30)
for site in ("house", "stairs"):
    c.atlas.add_place(site, Place("shore", site.title()))
c.atlas.add_route("walk", Route("house", "stairs", duration=4, capacity=1))
for actor in ("singer", "tailor"):
    c.people.add_person(actor, Person(actor.title()), Body("Human"), place="house")
c.markets.register("hat", Ware("Rain hat", "Worn", "house", "tailor", "tailor"), "Made here")
c.keeping.entrust("hat", "tailor", "singer", terms="Wear it in the procession.", before=60)
leg = c.atlas.plan("house", "stairs", actor="singer").legs[0]
trip, due = c.keeping.preview("singer", leg, ("hat",))
assert trip.arrival == 34 and not due and c.now == 0
c.keeping.travel("singer", leg, ("hat",), reason="Follow the first drummer.")
assert c.now == 2
assert c.markets.ware("hat").place == "stairs"
assert c.markets.ware("hat").owner == "tailor"
```

A declared load uses one space per item. It is closed at arrival. A traveller cannot add a forgotten item to a full boat afterwards. A fare is charged at boarding, once, even if the passenger waits on the steps. A changed route, insufficient money or an earlier scheduled event stops this helper before committing the leg. A question exactly at arrival is returned for the GM to settle there. For an expedition with different vehicles and people travelling simultaneously use [Phase XV](expedition-guide.md). For freight already on an escort manifest, keep using that manifest. Register the same object in one place.

## XVII.13 and 15 · What can change without changing the past?

### A river in a rice basin

Ah Man has washed rice in the same basin for as long as she can remember. Sister Zhu sees the reflection of an old waterwheel and remembers a kiln mark. She suspects a river mirror. She might be wrong about its age, makers and workings. Only the two old chips under the rim are beyond dispute.

```python
from living_wuxia.rice_basin import rice_basin

c = rice_basin()
item = c.markets.ware("basin")
assert (item.owner, item.holder) == ("gran", "cook")
assert item.condition == c.keeping.current("basin").condition
theory = c.scenes.ground("potter", "basin").opinions[0]
assert len(theory.evidence) == 2
assert "river mirror" not in c.scenes.inspect(topic="basin")
```

**A possible experiment.** Sister Zhu asks to pour in water from a covered flask. Ah Man could insist on finishing the rice first. With the owner's permission the women can empty the basin, turn away from the wheel and pour in clear water. What would each expect? If the reflection stays the same, a simple reflection of the view behind them has become less persuasive. If a flash of red appears only as the starch settles, removing the rice might have removed a necessary condition. Let the keeper's established fact govern the result. Let each witness draw her own conclusions.

Suppose a later visitor identifies a treasure sought by three kingdoms. The family can ask what the marks mean and still refuse to sell it. The two chips matter. An old repairer may be the only person who knows which portion of the rim came loose. The cook might be the only one who ever watched the red wheel stop. Give those people room to disagree about the use of an heirloom before introducing anyone who wants to steal it.

### A title and a threshold

An envoy can call the potter “Immortal of the Drowned Wheel” because the palace wants her name on a bridge. Record the grant and its duties with the institution that issued it. Establish who has heard. Look for independent evidence of a changed body, an attained realm or a relationship with Heaven. If all she received was the right to collect tolls, the granting authority may still have transformed the local economy. A title can matter enormously in its own way.

```python
from living_wuxia import realm
from living_wuxia.rice_basin import rice_basin

c = rice_basin()
c.districts.assign("well", "read the flood marks", "potter",
                   evidence="Households voted for a season's service.")
c.tell("potter", "office", "The well keeper", "We will pay one bowl per reading.")
assert c.districts.succession("well", "read the flood marks")[-1].keeper == "potter"
assert not c.known("cook", "office")
assert realm(19).name == "Immortal Realm"
```

### The first street, several visits later

The map came back in Phase XIV under an agreement that protected living families. Phase XV found a game inside its sleeve. Phase XVI preserved the exact moment before a child's first move. This continuation uses the same map, original assessment, child and listening porter. The player chooses the cooked bean, then writes a house rule on a slip. An copies a slightly different version onto a tin lid. When Teacher Red reads it aloud, who has grounds to object?

```python
from living_wuxia import Chronicle
from living_wuxia.bean_lantern import bean_lantern, move
from living_wuxia.bread_rule import two_copies

before = bean_lantern().dumps()
c = Chronicle.loads(before)
old_finding = c.forces.history("return")
move(c, choice="Wake the baker with the cooked bean.")
two_copies(c)
assert len(c.leads.meetings("play")) == 1
assert c.forces.history("return") == old_finding
assert c.letters.lineage("lid") == ("slip", "lid")
assert c.letters.recipients("slip") == {"porter"}
assert c.letters.recipients("lid") == {"librarian"}
assert not Chronicle.loads(before).leads.meetings("play")
```

An may have misunderstood the child. He may prefer the version he played in his youth. Leave his motive open until it matters. If everyone likes the lid better, the children can agree to use it tomorrow without rewriting what happened today. If the game eventually spreads far enough that nobody recognises its origin, the two documents still offer a way of rediscovering the difference. Allow a favourite game to remain a favourite game.

### Three generations in a school

For a school inside a living world, keep authority over the ground, the local calendar and the staff list with their existing owners. The host can move a mountain. Who has been teaching the youngest pupils since the head teacher died? Does the next person speak the language of a visiting court? Can the school open the passage? A host may discover an entirely unfamiliar curriculum on returning.

```python
from living_wuxia import Chronicle, Place, Turning

year = 365 * 1440       # Assumed only for this school.
c = Chronicle()
c.add_world("shore")
c.add_world("school", rate=60, parent="shore")
c.atlas.add_place("porch", Place("school", "Rain porch"))
c.districts.assign("porch", "morning bell", "Ma", evidence="First appointment")
c.intervals.schedule("next", Turning("school", 30 * year, "Retirement", "Who still attends?"))
delay, due = c.intervals.intersections(year)
assert delay == year // 2 and due == ("next",)
c.advance(delay)
c.districts.assign("porch", "morning bell", "Lan", evidence="The teachers chose their steward.")
c.intervals.resolve("next", "Lan takes the bell rope. Ma keeps teaching.")
c.advance(year - delay)
assert c.reading("school") == 60 * year
assert len(c.districts.succession("porch", "morning bell")) == 2
assert not c.known("host", "morning bell")
```

This calculation establishes elapsed time and one decision. It says nothing about the number of graduations that happened in those sixty years. For an actual living world, follow the existing [interior and passage rules](phase-08.md) for its support, rights and communication.

## XVII.16 and 19 · After the roof falls

Ma Long knows where the hooks are. Peach can carry the cover up the slope. Stone Aunt can turn the weight of an entire roof onto its shadow. A competent carpenter can keep rain off the grain. An extraordinary visitor can let everyone walk out alive. Price both offers again for a district that needs a granary for eighty winters.

```python
from living_wuxia.eighty_winters import eighty_winters

c = eighty_winters()
assert c.rulings.result("collapse").success
assert c.rulings.result("collapse").face is None
assert c.arts.get("save").costs == (("bearing", 2),)
assert c.reserves.get("visitor", "bearing").amount == 1
assert not c.arts.active("save")
assert not c.districts.history("timber") and not c.districts.history("stone")
```

The rescue is over. The roof did fall. The maintenance question is still open. The keeper has recorded two proposals. Neither has been built. A clerk who wants to compare them has to ask who controls the quarry, how to bring in larch over winter and how many students could learn the visitor's art.

Give each proposal a serious hearing. Suppose a timber frame costs 180 strings to raise and two for each of eighty annual inspections, with a replacement beam of ten strings every tenth winter. Suppose the shelf costs 260 to cut and a visiting porter asks eight strings at each four-year renewal. With those assumptions the prices coincide.

```python
def expense(winters):
    timber = 180 + 2 * winters + 10 * (winters // 10)
    shelf = 260 + 8 * (winters // 4)
    return timber, shelf

assert expense(80) == (420, 420)
assert expense(12) == (214, 284)
```

These figures are an illustrative quotation in local strings. They ignore financing and changes in prices. At year twelve the timber plan still has room in its budget. If a flood prevents the visiting porter from reaching the shelf, the apparent equality may mean little. If the visitor trains a local successor or can lay a permanent foundation, revisit the cost. If a district treasurer wants to fund both, check what the district can actually spend. Ask who benefits from a more expensive opening contract and who will answer when the next beam fails.

At the end of that review, go back to the threshold. Ma Long has been asked who taught him to check the joints. His answer might be a missing name in a register. It might be “My younger sister. Why?” Follow the answer he gives.

## XVII.20 · A rule changes on the river

On a new measuring reed a waterline at six eighths reads nine twelfths. On a longer list of distinct routes, six routes remain six. A pupil can live with both rulings. When a player has already specified that the fraction is to be retained for an abstract measure, preserve that agreement and record its scope.

```python
from living_wuxia.forked_reed import forked_reed

c = forked_reed()
boats = c.standards.report("boats")
wake = c.standards.report("steadiness")
assert (boats.progress, boats.standard.target) == (6, 12)
assert (wake.progress, wake.standard.target) == (9, 12)
assert len(c.training.get("tide").completed) == 6
assert c.standards.assessments("boats")[0][0].standard.target == 8
```

For an actual prior mistake, use the [correction procedure](archive-guide.md). Restore the decision that relied on a wrong fact. For a change in school policy, date the new rule and keep the older finding. A school can honour old certificates and apply a harder test to new entrants. Former pupils may have strong opinions about the difference.

### Close a turn once and resume it exactly

A working copy lets a late failure leave the last accepted decision undisturbed. Use a fresh request key for a new instruction. On a retry, use the same key, wording and handover. The archive recognises an existing receipt. The return journey and handover can also be saved as separate revisions if the player wants to stop at the south landing.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from living_wuxia import Archive, open_book
from living_wuxia.willow_day import willow_day, decline, cross_back, stay

with TemporaryDirectory() as root:
    book = Archive(Path(root) / "boat", "Ink on the water", rules="XVII")
    offer = book.start(willow_day(), handover="A blade is offered. Wait for Rui.")
    yard = book.fork(offer, "second turn")
    def go_home(c):
        decline(c)
        cross_back(c)
    args = (offer, "answer", "Catch the half-past boat.", go_home)
    home = book.apply(*args, handover="South bank. The block is still wrapped.")
    assert book.apply(*args, handover=home.handover) == home
    other = yard.apply(yard.load(), "ask", "Ask Fang about taking part.",
                       lambda c: stay(c, teacher_agrees=True))
    assert other.session().markets.balance("pupil") == 27
    assert home.session().markets.balance("pupil") == 25
    target = Path(root) / "next"
    book.transfer_book(home, target, rules_dir="rules")
    restored = open_book(target, rules_dir="rules")
    assert restored.session().scenes.inspect() == home.session().scenes.inspect()
```

The branches above are explicit alternatives used for testing. A running campaign follows the choice the player actually made. A private archive contains hidden causes, minds and accounts. A transferred folder needs the matching rule edition. For a Phase XVI folder use `python3 -m living_wuxia --resume saves/earlier --through 16`. This checks the original prompt and all sixteen chapters against their local files and rejects later journal events. Without that explicit selection the reader requires the current complete set. Ordinary JSON journals retain the oldest format that covers their recorded events. Adding a new event does not require rewriting the character's earlier life.

The engine can preserve a comparison, an observation and a consequence. It cannot tell whether two different descriptions of the same feat are an attempt to collect credit twice. It cannot tell whether everyone at a real table understood a risk. Read the circumstances. Record only the work that happened. Stop at the next consequential decision.

> Mr Gan sets the block on a square of felt without breaking the seal.
>
> **Mr Gan** — Good. Would you hold the paper for me?
