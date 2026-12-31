# The cook and the captain

A field guide to [Phase XIV](../rules/phase-14.txt), especially XIV.10–14 and XIV.17–18. Each example starts a separate history. The text contains keeper information. In a running game preserve the particular people, injuries, promises and route conditions already established.

A captain on a stone stair wants to know whether the estate can still put a hundred retainers in the field. The cook asks the boy at the foot of the stair to count the spoons. Then she asks him to count the spoons with rice on them.

Play the difference between the two questions. A household owes service. Its eldest daughter has actually come. The youngest can walk but cannot carry anything heavy. A visiting sword cultivator has undertaken to stay until the last stretcher gets down. A displaced family promises to bring spoons of their own. Each answer can change an order.

## XIV.10 · Two banners going the same way

Give each command an aim it could recognise as achieved. Start with something a person might say. “Get us past the mountain before my son forgets how to walk on the ground.” “Take the old inscription down while there is still somebody alive who can read it.” “Bring me a settlement I can announce to the salt workers.” A command may cross a border in company with another force whose leaders find that aim incomprehensible.

Give a friend one thing they have actually promised. A court of storm herons might let refugees follow the wake of its migrating young. The water stays still long enough for the next boat in line. The court may have promised the leading boat safe passage, or every boat, or every boat carrying a child. Ask what the last family has heard. If a soldier boards to see his daughter, the answer could depend on a promise made before he was born.

```python
from living_wuxia.forces import Command, Objective
from living_wuxia.hanging_lake import hanging_lake

c = hanging_lake()
c.forces.commission("herons", Command(
    "The eldest fledgling", "Take the families along the wake.",
    "One boat for each young bird.", "The moment the first chick tires.",
    "Nine strong swimmers and an adult who cannot land.",
    "The ferrymen have agreed to leave the reed beds alone.",
    "One boat carries an egg the court would like to see again."), promised=10)
c.forces.muster("herons", ["left wing", "right wing"], "terrace",
                reason="Two scouts step out of the rain.")
c.forces.ask("wake", Objective("terrace", "Will the lower escort get a boat?",
                                  ("lower", "herons"), "The leading boat is already full."))
assert c.forces.tally("herons").joined == 2
assert not c.forces.history("wake")
assert not c.known("carrier", "wake")
```

Leave the other eight wherever the campaign last put them. A promise does not move them. The captain might believe all ten birds have arrived because ten young voices sing from the reeds. An adult with a talent for mimicry can matter here. Give the person waiting at the water's edge some means of testing the claim if the circumstances allow.

When a reason for war falls away, return to each purpose individually. If the lower king gets a reliable reading, he might also have to admit his favourite accusation was false. The merchants can welcome an end to the feud and resist a peace that grants the monastery a ferry monopoly. The herons may depart on schedule even if the barges are still waiting. None of this needs an automatic hostility score.

## XIV.11 · Rations at the black steps

Play `python3 -m living_wuxia --politics wagons`. The first camp sits above a churning ferry. The retainers have carried enough millet up the steps to last nine days. Their neighbours have arrived carrying onions. Ask who supplied the first sacks before deciding whether the captain has the right to refuse a bowl.

```python
from living_wuxia.night_wagons import night_wagons

c = night_wagons()
f = c.forces
t = f.tally("pines")
assert (t.promised, t.joined, t.present, t.ready) == (100, 80, 80, 62)
assert len(f.present("pines", "steps", ready=True)) == 62
assert f.portions("pines", "cakes") == (80, 9)
assert f.portions("pines", "cakes", others=10) == (90, 8)
assert c.harvest.balance("cakes").fresh == 720
```

Twelve mind the wagons. Six are too sick to climb farther. Tell the captain how many can go up. Give the cook the whole count. If an escort of thirty actually leaves before dinner, account for their new whereabouts. Food left behind stays at the original store. For a divided column, issue travel food before it departs, split the cargo through the existing harvest records or establish which hands can actually reach the goods at the destination.

```python
from living_wuxia.night_wagons import night_wagons, share_supper

c = night_wagons()
share_supper(c)
assert c.harvest.balance("cakes").used == 90
assert c.forces.portions("pines", "cakes", others=10) == (90, 7)
assert c.now == 0
```

This issue accounts for ninety portions handed out now. The keeper sets the time taken to prepare the food and the journey that follows. An eight-day issue can be consumed, carried off or spoiled once in play. Keep a separate travelling lot through `harvest` if the fate of unconsumed stock matters. Food counted as used has already left the recorded supply. Avoid entering it again as a new harvest.

The store must hold ordinary individual daily portions. Supply an alternative unit name only when the quantity carries that meaning. Establish the yield of a sack of grain, appetite of a spirit ox or value of a cook's preserving art in the fiction first. A locked store, spoiled batch or missing custodian can reduce available food to zero. Recheck the estimate when a shipment arrives or a house loses access. A single nourishing pill with a working that might fail belongs to the creation records.

A second choice might come at dawn. The lantern boy has cut the rind into the shape of a grinning face. If a dozen guards hang it on the wagon, an outsider might remember a procession of festival carts instead of the retinue of a great house. The same event can leave a family well fed and the estate's movements less certain.

## XIV.17 · A roof between storms

At the west pit the master has reserved the dry floor for those who cannot walk. The pavilion's keeper is across the ridge. Her feat is extraordinary in scale and very particular in use. While the roof is open she can keep spirit ash off an entire assembly. Nobody in either camp can replace her. Her attention has a location.

```python
from living_wuxia.folded_pavilion import folded_pavilion, western_cover

c = folded_pavilion()
before = c.dumps()
walk = western_cover(c, shoes=True)
lift = western_cover(c)
assert (walk.packed, walk.departure, walk.arrival, walk.ready, walk.gap) == (210, 210, 270, 300, 60)
assert (lift.packed, lift.departure, lift.arrival, lift.ready, lift.gap) == (210, 240, 300, 330, 90)
assert western_cover(c, request=211).ready == 390
assert c.dumps() == before
```

All the times above use minutes from sunrise. The eastern duty ends at 180. The request can arrive earlier, but the keeper still spends thirty minutes folding the roof. With a loan of snow shoes and an open ridge, an hour of walking and thirty minutes of work at the other end give a start at 300. The lift admits one traveller on the hour. It leaves at 240 and the roof opens at 330. With a late request at 211, packing ends one minute after the basket has left. The keeper has to wait until 300 to board.

This is an estimate. A porter who has seen only the fan knows a schedule. Even the exact answer does not put the estimate in his hands. If a runner carries a reply down the stair and a priest carries another through an inner gate, check which version each can know. The altar boy has borrowed the bell rope. The basket can arrive before anyone who needs the news hears a bell.

```python
from living_wuxia.folded_pavilion import folded_pavilion, western_cover, cross

c = folded_pavilion()
c.advance(120)
c.forces.release("keeper", by="East watch", reason="The potters invite everyone into the kilns.")
assert western_cover(c).gap == 30
duty = cross(c, willing=True)
assert (c.now, duty.place, duty.until, duty.recovery) == (270, "west", 420, 60)
assert c.forces.busy("keeper", "mountain", 420, 480)
assert not c.forces.busy("keeper", "mountain", 480, 510)
```

An early release has a cost. Check who fits in the kilns, which goods must come out and who has the authority to make that bargain. If the keeper refuses the crossing, let her say why. If she abandons a promised duty, adjudicate what gives way and record the broken undertaking. A booking records an obligation and the time it consumes. It cannot compel a mind or keep a damaged roof working. An explicitly independent second protector could give a second performance.

For other situations, `forecast` tests one directed route with its current openings, conditions, local time, capacity, travel tags and available endurance. Give `request` the earliest time the person can actually hear the order. Set `through` to include the proposed duty and recovery when checking the longer commitment. A blocked road or conflict with an existing institutional booking or local routine can leave the journey unavailable. Try a changed order, a later request or another route after establishing the opportunity. For journeys through several places or worlds, resolve each leg separately. Reconsider the onward route when a clock rate, permission, burden or injury changes.

```python
from living_wuxia.folded_pavilion import folded_pavilion, western_cover

c = folded_pavilion()
c.change_rate("mountain", 2, "The mountain drifts loose from the plain.")
assert western_cover(c).ready == 270
c.atlas.set_route_conditions("lift", closed=True, reason="Ice locks the basket.")
assert western_cover(c) is None
```

Here the lift takes an hour on the mountain, which has become half an hour of the campaign clock. The original commitment, packing and spreading remain measured in campaign minutes. If the change also speeds the keeper's work, convert those durations explicitly. Her obligation to stay until an agreed hour outside the mountain and her ability to fold a roof inside it can follow different clocks.

An old school may already have promised its only guide to the winter crossing. Agreeing to duties at the gate can require another pupil to volunteer or an accountable officer to release the guide. The same restriction applies in the other direction when a school tries to schedule someone away on service.

```python
from dataclasses import replace
from living_wuxia.winter_roads import winter_roads, crossings

c = winter_roads()
first = crossings(c)[0]
who = c.rosters.options("court", first)[0][0]
c.forces.engage(who, "Keep the lantern gate upright.", authority="Steward",
                until=80, willing=True, recovery=20)
assert who not in c.rosters.options("court", first)[0]
later = replace(first, start=c.reading("wood") + 100)
assert who in c.rosters.options("court", later)[0]
```

## XIV.12–13 · The inspection

Ask who can get into the chamber, who can read a changed mark and who can persuade two courts to believe the reading. Taking the terrace could materially change the first answer. A cultivator who can still the whole lake might buy a morning of safety for everyone below. Decide whether that intervention also changes the gauge. An impeccably accurate reading taken during the feat could be useless for predicting next summer.

```python
from living_wuxia.hanging_lake import hanging_lake, take_terrace

c = hanging_lake()
take_terrace(c)
assert c.forces.history("access")[-1].answer == "Upper watch."
assert "keys" in c.atlas.claims("chamber", "entry")
assert c.forces.history("proof")[-1].answer == "Disputed."
assert not c.forces.history("draw")
assert not c.known("carrier", "proof")
```

This outcome assumes a negotiated retreat below the stair. In other histories the lower escort might admit the apprentice and bar the visitors, a monastery reader could arrive alive, or the ground could collapse under both escorts. Record each new answer through `assess`. A question can remain open for years. Advance time only through the events that bring the answer. Move the patrol on the roll and update local authority when either actually changes.

Use a capability test only where there is meaningful uncertainty. A force that cannot touch a visiting cultivator's projection may still win its own purpose by refusing to certify a result. If the cultivator can both open the chamber and prove the reading publicly, let that resolve both questions. Give the cook a loose bowl on the parapet, neighbours fetching their children and a stair full of boots. The visitor's full reasoning may remain private.

```python
from living_wuxia.chronicle import Chronicle
from living_wuxia.hanging_lake import DAY, hanging_lake, extra_draw

c = hanging_lake()
assert c.atlas.preview_flow("chain", 90 * DAY).shortage_at is None
proposal = Chronicle.loads(c.dumps())
assert extra_draw(proposal).shortage_at == 60 * DAY
assert c.atlas.preview_flow("chain", 90 * DAY).shortage_at is None
```

The chain has a reserve of 86,400 units. Two come in each minute and the old draw takes two. The proposed draw takes three. One unit of reserve each minute lasts sixty days. The first shortage says something about the supply to the inscriptions. The keeper decides which effects the shortage actually causes. A lower link might release water slowly, the lake might begin to descend, or the river might close to traffic until the crown provides another supply. A novice who documents the altered mark has made a useful discovery even if nobody has yet agreed on that consequence.

Living here can acquire a rhythm. A monk reads the chain before dawn. Two rivals check each other's slates. The merchants leave the shutters up until the readings agree, while Zi still has to get three bowls of soup up the long stair. After a quiet year, one person who earns a living from this arrangement might resist a proposal to restore the old stroke.

## XIV.18 · Return to Last Willow

The keeper gives each person a stable roll mark. A name, a place on a boat list or a private key will do. Never add the tally to an existing count of the same inhabitants. If play makes an unnamed captive important, keep the old mark and link it to the person in the story. For a named character use the people, body, soul and travel records for actual changes. A revision to a command's roll records a finding. It does not kill a person, carry them over a bridge or give them their hand back.

```python
from living_wuxia.willow_roll import willow_roll, stragglers, bring_news

c = willow_roll()
t = c.forces.tally("escort")
assert (t.present, t.hurt_here, t.captive, t.hurt_captive, t.dead, t.missing) == (50, 8, 12, 3, 6, 12)
stragglers(c)
t = c.forces.tally("escort")
assert (t.present, t.hurt_here, t.missing) == (55, 9, 7)
trail = c.forces.trail("escort", "willow73")
assert [entry.standing.state for entry in trail] == ["present", "missing", "present"]
assert "linen" in trail[-1].evidence
before = len(c.known("baker", "brother"))
bring_news(c)
assert len(c.known("baker", "brother")) == before + 1
assert c.forces.tally("escort") == t
```

At dusk the cook feeds fifty. The physician at the village has eight people under care. Three other injured people are in captivity. Six deaths are established, twelve people unaccounted for. Keep a rumour of a death among the witness accounts until the keeper establishes what actually happened. A confirmed death closes a roll mark. A living person may be absent for a long time. A person whose status is missing can return with a perfectly good explanation or refuse to give one.

```python
from dataclasses import replace
from living_wuxia.willow_roll import willow_roll

c = willow_roll()
row = c.forces.roll("escort")["willow53"]
c.forces.account("escort", ["willow53"], replace(row, state="present", place="ford"),
                 evidence="Bai escorts him to the ovens under the terms of the truce.")
t = c.forces.tally("escort")
assert (t.present, t.hurt_here, t.captive, t.hurt_captive) == (51, 9, 11, 2)
assert t.ready == 43
```

Here the returning man has agreed to mind the oven. His injury remains. For another task, give `unavailable` the reason he cannot serve. Replacing a standing replaces the entire entry, so carry forward the details that persist. A person discharged from one command can join another. The old roll keeps the discharge. The two historical arrival counts then overlap while the people currently available remain distinct.

A private letter can change the course of the war for one family. A baker might sell half the winter flour to pay for a journey, learn that the door is already open and come home with a friendship that survives the peace. A clerk who helps him may lose a post. If the two meet twenty years later, give the clerk a life since the letter.

## XIV.14 · What came back

```python
from living_wuxia.empty_shelf import empty_shelf, open_sleeve

c = empty_shelf()
open_sleeve(c)
assert set(c.atlas.claims("tower")) == {"court", "door"}
assert c.markets.ware("parcel").condition == "Sleeve open"
assert c.forces.tally("watch").joined == 0
assert c.known("child", "game")
```

The watch has no soldiers here. Its promise still has a beneficiary. A game played by stamping on the right stones once taught courtiers to cross a guardian's dream. The empty shelf belongs to a court that has not stepped into the district for three generations. The library admits any reader.

Let the old porter finish judging the match. A child who does not care about exile may be the first to ask whether the losers can choose to go home. Decide who still knows the rules, what the guardian has been doing in the meantime and whose permission it would take to enter that dream. Return to the library after the first attempt. The little tear in the brass sleeve might already have a story of its own.
