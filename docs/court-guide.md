# Who speaks for the realm?

A young man comes to a village school with a bolt of mourning silk. The schoolmistress shortens his sleeves, lends him her mirror and asks the children to sing for him. The last line runs, “And the king shall ride among us in his hundredth year.”

He bows three times. Only the eldest pupil notices that he has bitten through his lip.

Give the young man a job. If he came to deliver the news, a child may have seen the end of a dynasty before the magistrate did. If he came to sell silk, the magistrate may be the first person to tell him why the whole village wants white. The difference will matter to a carpenter who spent his savings that morning.

Read this alongside [the full political chapter](../rules/phase-14.txt), especially XIV.1–4 and XIV.15–16. These are private continuations for the keeper. Each example starts independently.

## Where power lives

An institution already keeps the seat, purpose, means of support, appointments, powers, duties, departures and surviving claims of a governing body. Give it a political charter when the reason people acknowledge it, its physical reach, a vulnerability or a succession custom begins to matter. A palace and a council in exile can have separate rolls, claim the same valley and share an officer. Decide which of their orders a particular village will honour. No world map changes hands just because one of the courts says so.

Start with one obligation and the person who will actually perform it. In the Second Harvest a clerk needs a village measure and a palace key to open a store. A judge can take personal responsibility for overriding the custom. The king's sister has ridden in two grain processions. People may greet her as a familiar face. She still needs recognition to take up the king's unfinished business.

```python
from living_wuxia.upland_stakes import day_one

c = day_one()
assert c.institutions.has("valleys", "officer", "purchase")
assert not c.institutions.has("valleys", "sister", "purchase")
assert c.courts.reigns("valleys")[-1].holder == "king"
assert c.courts.status("move") == "current"
assert not c.letters.recipients("move")
```

It can take a day to gather the village assembly. A cultivator who can pass through the store wall can deliver food earlier. Give the villagers the food if the cultivator actually brings it out. Save the question of what the missing stores mean for planting. The keeper may be grateful and still required to report the loss. He might colour the wall with soot to find where a person passed through solid clay. Someone might make a rubbing of the handprint and hang it at the gate as a household blessing.

### The first hammer mark

Open `python3 -m living_wuxia --politics stakes`. Breakfast on the first day of the harvest month is minute zero. The warrant sets out that morning. The king dies at breakfast on the second day. The funeral courier uses a road where someone must lower a rope ferry at every crossing. The warrant reaches the carpenter at breakfast on the fourth day.

```python
from living_wuxia.upland_stakes import upland_stakes

c = upland_stakes()
assert c.letters.edition("move").author == "king"
assert c.courts.status("move") == "suspended"
assert c.known("carpenter", "work")[0].received == 4320
assert not c.known("carpenter", "court")
assert c.letters.carrier("mourning") == "courier"
```

The tutor recognises the king's handwriting. A spirit seal might even preserve the warmth of his thumb. Decide whether the art proves that this hand made this mark or tells the reader anything about its maker now. If it senses a living pulse, the opening changes. The carpenter can seek a witness before he lays out a single stake.

In this continuation he chooses to spend twelve coppers. The officer pays for grain from an existing appropriation. The first transaction puts the carpenter's name in a private book. The second leaves the granary with twenty coppers. Neither transaction settles whether to move the building.

```python
from living_wuxia.chronicle import Chronicle
from living_wuxia.upland_stakes import upland_stakes, morning, noon

c = upland_stakes()
morning(c)
assert c.courts.warrant("move").reliance[0].when == 5760
assert c.markets.balance("granary") == 20
assert c.markets.balance("seller") == 12
assert c.markets.outstanding("beams") == 18
c = Chronicle.loads(c.dumps())
noon(c)
assert c.known("officer", "court")[0].received == 6000
assert not c.known("seller", "court")
```

At noon, let the children sing if they have already begun. The funeral rider can wait at the edge of the crowd or interrupt. One official might quietly put the stakes back in the wagon. Another might summon every householder to witness the first hammer mark. Losing that mark changes the evidence in a later dispute.

The recognised successor could confirm the work. The warrant records what can lawfully begin. Deliver any further instruction by a means available in play. Here the queen sends a second rider. In another history she may be present herself.

```python
from living_wuxia.upland_stakes import upland_stakes, morning, noon, succeed

c = upland_stakes()
morning(c)
noon(c)
succeed(c)
assert c.courts.status("move") == "suspended"
c.courts.review("move", "confirm", by="sister", reason="The high site is above both floods.")
assert len(c.known("officer", "court")) == 1
c.letters.write("answer", "sister", "court", "Proceed at the high site.",
                source="Yu's seal", carrier="keeper")
c.advance(3 * 1440)
c.atlas.locate("keeper", "high", reason="Mu follows the open summer road.")
c.letters.deliver("answer", ("officer",))
c.courts.rely("move", "officer", "Set the first dressed foundation stone.", begin=True)
assert c.courts.status("move") == "begun"
assert c.markets.outstanding("beams") == 18
```

The seller may by now have delivered the beams. Resolve the outstanding eighteen and any reimbursement on their own facts. Suppose instead the queen cancels the warrant. The carpenter could still recover the twelve from a village fund for good faith expenses, sell the beams to the school, offer an apprenticeship in lieu of payment with the seller's agreement or take a case to the royal circuit. A finding about the stakes might become the only reason future contracts mention foundations.

```python
from living_wuxia.upland_stakes import upland_stakes, morning, noon, succeed

c = upland_stakes()
morning(c)
noon(c)
succeed(c)
c.courts.review("move", "cancel", by="sister", reason="Repair the banks first.")
assert c.courts.status("move") == "cancelled"
assert c.markets.outstanding("beams") == 18
assert c.markets.balance("miller") == 60
```

Use this personal warrant procedure for a polity where unbegun works lapse at a change of reign. Record the vacancy even if the ruler is expected to return. A restored ruler can confirm a suspended order. An uninterrupted sleep leaves the reign intact. An ordinary grain purchase, a sect oath, a judge's emergency ruling and a building already begun can all outlive an issuing ruler under their own terms. Give other kinds of government their own procedures.

What if a second flood is already taking the lower yard? Judge Yin has a separate power. She is in the village for the autumn circuit. In years when the circuit goes the other way, somebody must ride out and find her. Here she sees a wet line creeping up the clerk's trousers while he is still explaining why the key is in the capital.

```python
from living_wuxia.upland_stakes import upland_stakes, morning

c = upland_stakes()
morning(c)
c.institutions.decide("wet", "valleys", by="judge", power="emergency",
                      question="May the west store open before the second seal arrives?",
                      procedure="The flood exception", result="Open it and weigh the dry sacks.",
                      reason="Water has reached the lower door.", evidence=("Water on Wu's coat",),
                      private="Yin must answer at the next audit.", implementation="unseal")
assert c.institutions.decision("wet").carried_out is None
c.advance(6)
c.institutions.implement("wet", by="officer", outcome="Wu cuts the lock in two.")
assert c.courts.status("move") == "suspended"
assert c.districts.fund("granary").purpose == "seed grain"
assert c.districts.free("granary") == 20
```

The broken lock is a fact. Decide how many sacks the people on the spot can reach and move, accounting for the grain through the harvest records if it matters. The remaining twenty coppers are reserved for seed. The carpenter can help keep sacks dry, earn the judge's gratitude and still have a timber bill. If she promises him a hearing, set the date and remember who has to miss a day of work to attend.

## How long is a year?

Open `python3 -m living_wuxia --politics fish`. A string of painted fish tied to a barge is an excellent petition and a terrible way to count votes. A boat family may have a little house ashore. A seal walker may be eligible to choose either chamber. Establish where that choice was registered before a disputed sitting. An occupant with two credentials still speaks for one chamber on this motion.

Have a merchant offer to buy the petitioner's carving knife. He wants factory workers to produce a fish for every morning a cargo vessel has to move. The pilot worries that the procession will become a demand to abolish all fees. Stone, who works on the docks, only learned yesterday how much the shoal will cost to tow. Let them talk to the player separately.

```python
from living_wuxia.carved_fish import carved_fish, leave_shoal

c = carved_fish()
p = c.courts
assert p.movement("shoal").participants == {"pilot", "dock"}
assert p.motion("cap").assents == {"land", "surface"}
assert leave_shoal(c).participants == {"dock"}
assert p.motion("cap").needed == 1
assert not p.motion("cap").passed
```

The roll of participation records the last declared stance. Check presence, condition, risk and interest before putting anyone at the next gathering. Stone can keep the receipts. Pear may still want to take the smallest fish home. The pilot's departure leaves the existing chamber votes undisturbed.

One possible settlement takes shape under the barge. The depths speaker asks the pilot to look down. Several egg nets have caught on the anchor chain. In this version a merchant offers to fund repairs directly. The original household licence can pass unchanged if the speaker finds the offer convincing.

```python
from living_wuxia.carved_fish import carved_fish

c = carved_fish()
c.markets.fund("merchant", 32, "A season of dye profits.")
c.markets.pay("merchant", "netters", 12, "Pay for the torn nursery nets.")
p = c.courts
p.vote("cap", "depths", "yes", by="diver", reason="The netters accept the contribution.")
assert p.motion("cap").needed == 0
assert not p.motion("cap").passed
assert p.close("cap", by="clerk", reason="All three seals are visible.").passed
assert c.markets.balance("netters") == 12
assert c.markets.balance("dock") == 0
```

Tomorrow Stone's crew still needs wages. Who hires the crew and what can it afford after the tariff changes? If the fee was collected by the household controlling the western dock, it may refuse to hand over the books. A formal measure can leave the old fee in place for a week while people argue over collection.

A second path changes the legal text. The depths chamber wants a fee assessed on the weight of deep anchors. A cargo dealer who supported the first motion can now have an excellent reason to oppose the second. Every chamber has to hear it again.

```python
from living_wuxia.carved_fish import carved_fish, second_reading

c = carved_fish()
p = c.courts
assert second_reading(c).needed == 3
assert p.motion("cap").closed is not None
assert not p.motion("cap").passed
p.vote("nets", "surface", "yes", by="boat", reason="A house pays just once.")
p.vote("nets", "depths", "yes", by="diver", reason="The heaviest anchors pay most.")
p.vote("nets", "land", "abstain", by="farmer", reason="Our grain barges use deep anchors.")
assert p.motion("nets").needed == 1
```

The speaker for the land can reconsider while the measure remains open. Read the vote history back years later if a child asks why every school barge carries a scale. Each seal's last vote counts. The chair can close an unsuccessful sitting. Carry its fallback into the next scene. Charter revisions govern future motions. If a constitutional crisis forces an old proposal to be heard afresh, close the old sitting and put the terms before the new body.

A smaller committee might have quite different rules. Three auditors using a majority may choose a weigh house while the question of imposing the fee still demands the three chambers. Never let a majority on the dock committee rewrite the harbour law.

```python
from living_wuxia.carved_fish import carved_fish

c = carved_fish()
p = c.courts
p.procedure("republic", "inspection", ("surface", "land", "depths"), threshold=2,
            by="clerk", reason="Two inspectors may name a neutral scale.")
p.move("weigh", "republic", "inspection", "Use the monastery balance.",
       by="clerk", fallback="Take every disputed anchor upriver.")
for who, seat in (("boat", "surface"), ("farmer", "land")):
    p.vote("weigh", seat, "yes", by=who, reason="There is a ferry to the monastery.")
assert p.close("weigh", by="clerk", reason="The balance is chosen.").passed
assert p.motion("cap").needed == 1
```

## The last nine minutes

Open `python3 -m living_wuxia --politics sleep`. The old queen's nine tears sit in little hollows in the arm of her chair. One turns to ice each minute. Merchants sell sets of nine glass beads which visitors carry into the gallery. There is a small hard sound whenever a bead falls from a hand into a bowl. The sound tells the extractor exactly how much time remains.

A complete reading of the log takes six minutes. The heir's petition takes three. Read those two and the queen finally hears the private reason a river boat went missing sixty years ago. The minister's request to train a successor goes unheard. Whether the queen can do anything about the last words she hears depends on who is still awake to act.

```python
from living_wuxia.thaw_minutes import thaw_minutes, read_aloud

c = thaw_minutes()
read_aloud(c, "water")
read_aloud(c, "release")
assert c.people.experience("queen").state == "dormant"
assert not c.known("queen", "lesson")
assert c.known("queen", "release")[0].received == 9
assert c.courts.reigns("sleep")[-1].holder == "queen"
```

A different reader begins with the minister. Five local minutes remain to answer. The queen has the power to choose a pupil. She may ask the pupil's opinion first.

```python
from living_wuxia.thaw_minutes import thaw_minutes, read_aloud

c = thaw_minutes()
read_aloud(c, "lesson")
c.institutions.decide("offer", "sleep", by="queen", power="teach",
                      question="Who should learn to hold the lower lake?",
                      procedure="A waking audience", result="Offer a lesson to Che.",
                      reason="He already keeps the winter log.", implementation="read")
c.advance(2)
c.tell("warden", "offer", "Huan", "The queen offers to teach you at the next waking.")
c.institutions.implement("offer", by="reader", outcome="Che asks for a season to think.")
assert c.reading("snow") == 6
assert not c.known("queen", "water")
```

Stop the example when someone interrupts. A player may summarise two petitions in a breath or pass the papers through a memory art. Determine the words or impressions retained and the elapsed time. Record those accounts individually. The helper assumes the stated full readings in one uninterrupted audience. If the nine minutes pass through other actions, enact the return to sleep when it actually happens. A queen who sees the upper spring hold might still be disastrously mistaken about the lower lakes.

## The last house on the road

Open `python3 -m living_wuxia --politics plain`. A foreign envoy comes with a saddle of white jade for the ruler of the plain. Old Feather tries the saddle and offers a blanket in return. How many households has the visitor bound to water the embassy's horses?

```python
from living_wuxia.last_house import last_house, arrive

c = last_house()
c.social.answer("tent", "envoy", "accept")
assert c.institutions.has("camp", "rider", "road")
assert c.courts.motion("cups").needed == 2
assert arrive(c).until == 20
assert c.social.agreed("tent")
assert not c.institutions.has("camp", "rider", "road")
assert c.courts.motion("cups").needed == 2
```

Dawn is a household of one. She pulls her own cart. She might decide to stop at the ford because a horse is struggling in the water. The last wheel then has twenty minutes of travel ahead of it whenever the rescue ends. A rider who rushes to her aid is still in command. A rider who reaches the well after her may find that everyone has already put on dancing shoes.

Carry this forward into the next winter. An embassy with a blanket, a water agreement and a well can still have three very thirsty horses if the herd moves. A captain remembered for crossing back through the flood may be acclaimed again. A child from the other pasture might grow up believing that a white jade saddle is what all foreigners bring to a dance.
