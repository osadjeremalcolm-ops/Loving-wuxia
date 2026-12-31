# Phase XIV · Politics, kingdoms, warfare and territorial development

“Have we had a revolution?” the child asks.

Across the lane the innkeeper is turning the royal portrait to face the wall. Next door, a soldier takes off his helmet to let the miller's wife cut his hair. The woman who used to sit outside the magistrate's gate with a bowl for alms is sitting inside it with a brush.

“She always wrote his letters,” says the barber. “Hold still.”

Decide who has actually changed the way they live. The innkeeper might be sweeping cobwebs. The woman with the brush might have been waiting twenty years to write the next sentence.

## How to use this chapter

Read the [complete eighteen sections](../rules/phase-14.txt) with sections 2, 13, 17–20, 31–33 and 39 of the [original prompt](../rules/core.txt). The opening scenes work separately. A keeper can bring a single proceeding, district, force or expedition into a continuing game without introducing any of these countries. Use the existing people, balances, places and accounts of that history. Each Python example below can be run on its own. The guides contain private outcomes.

| If the player is dealing with… | Start here | Try in play |
|---|---|---|
| A palace, succession, a wandering council, three chambers or a popular movement | [Who speaks for the realm?](court-guide.md) · XIV.1–4, 15–16 | `--politics stakes`, `fish`, `sleep`, `plain` |
| A ruler, an envoy, a lawsuit or a dangerous rumour | This guide · XIV.3–5, 8–10, 13–14 | `tiles`, `chests`, `ribbon`, `song`, `fires`, `truce`, `shade` |
| A village, an investment of public money, a road or a displaced household | [The price of a public promise](district-guide.md) · XIV.6–7, 14 | `arch`, `ford`, `causeway`, `kilns` |
| A command, an exceptional practitioner, a contested resource or a missing person | [The cook and the captain](field-guide.md) · XIV.10–14, 17–18 | `wagons`, `roof`, `lake`, `roll`, `shelf` |

Run `python3 -m living_wuxia --politics` to begin at Oxhide Granary. Add the word for another opening after `--politics` to change perspective. Each opening ends before the next consequential choice. The named continuations show particular possible histories. Use the underlying methods directly when events have already gone another way.

## Review of depth, originality and balance

**Depth.** Follow a promise until it reaches someone whose work can keep it. Give that person the means to refuse, misunderstand, improvise or surprise a superior. When the upriver carpenter places an order in his own name, a successor can save his livelihood even while rejecting the previous sovereign's plan. The grain officers can continue buying seed through the whole dispute. Play through the morning of the funeral courier's arrival from each of those positions. The three parties have each done something real by noon.

**Originality.** Let a distinctive property of cultivation change the political question. An immortal's waking interval can give the reader of a nine-minute extract more influence than a prince. A sea serpent who speaks by pressure waves can address the people beneath a council barge even when the people above deck have adjourned. On an inhabited shell, a gift to a bereaved family might take up the entire capacity of an international crossing. Decide how one of these arrangements changed a craft, a joke, a dance or a childhood habit. Show it before anyone gives the player a history lesson.

**Balance.** Resolve the feat at its full demonstrated strength. Then test the remaining promises against the same world. Lady Vine can brace a link above a town. The feat takes her attention and buys real time. Who can read the altered inscription during those hours? Who promised to carry her injured aunt home? Someone who volunteers to take the aunt may matter more at this moment than a second master of the same art. If a genuine second projection can maintain the link while she travels, honour that ability too.

| Question to revisit | Worked result | Consequence worth following |
|---|---|---|
| Can a speaker spend the same vote twice? | A three-chamber motion is attached to one text and one proposal. | The agreement for the brood leaves the separate household fee unresolved. |
| Is there enough money? | 5,000 unrestricted plus a 4,000 bridge gift covers a 7,500 restoration. Beds cost another 2,000. | The final 500 can be deferred. Its due date becomes a future problem. |
| How much food is there? | 720 portions feed 80 for nine days or 90 for eight. Only 62 retainers are immediately available. | A carrier who stays with the wagons still eats. |
| Who can get to the west? | One keeper can arrive ready at minute 300 on a clear ridge or 330 by the hourly lift. Ash begins at 240. | The time to shelter locally is one hour or ninety minutes. |
| How many made it home? | Of 80, fifty arrive, twelve are captive, six dead and twelve missing. Five stragglers bring the first count to 55. | The wounded are already in those counts. A letter identifying a prisoner can change a family’s plans without changing the roll. |

One useful test of a political scene is to remove the player for an afternoon. The ferry still has a last departure. A minister might put off a vote. The official waiting for a report could act without it. Establish which one actually happens. On the player's return, let someone who had to live through that afternoon tell part of the story.

## XIV.3–4 · A household comes to court

Take the orchard inheritance from [Phase XI](phase-11.md). The magistrate has read the will. One relative owns the land, a second controls the money, a third owns the crossings and a fourth can sing the two cliff faces quiet for a traveller. Add an old courtesy of the court. The bearer of the peach branch sits at the sovereign's left hand during the first picking. The ancestral patent says nothing about whether the branch passes with the terraces.

```python
from living_wuxia.duan_orchards import duan_orchards

c = duan_orchards()
h = c.households
assert [h.holder("duan", k) for k in ("land", "treasury", "bridges", "rites")] == [
    "heir", "cousin", "aunt", None]
assert h.claim("winter").remaining == 12
assert not c.social.agreed("cross")
```

In this version the lord of ceremonies accepts a foster daughter as bearer of the branch. The person who got her admitted is a bridge builder. He will need the family's endorsement at his next guild examination. Her first morning will be spent sitting beside a sovereign who once tried to teach her mother to sing. She can speak about the debt, the bridge, her mother or the terrible singing.

```python
from living_wuxia import Institution, Polity
from living_wuxia.duan_orchards import duan_orchards

c = duan_orchards()
c.institutions.found("canals", Institution(
    "Canal Court", "Winter palace", "city", "Keep the cliffs open", "Orchard rents",
    "Households on both sides", "A branch bearer may address the sovereign once."),
    founder="builder", reason="He carries the board's patent.", powers=("appoint",))
c.courts.charter("canals", Polity(
    "The crossing survey", "Runners between cliff bells", "Hail on the chain",
    "The three bridge houses elect a steward."))
c.institutions.grant("canals", "sister", "Bearer of the peach branch", by="builder",
                     powers=("address",), reason="The board accepts her name in the family book.")
assert c.institutions.has("canals", "sister", "address")
assert not c.institutions.has("canals", "sister", "appoint")
assert c.households.holder("duan", "land") == "heir"
assert c.atlas.position("sister") == "porch"
```

The appointment above is an entry on a roll in the capital. To use it she must learn of it, reach an audience or find a working way of speaking across the gorge. In a fast campaign send the letter in the same scene as the invitation. In a campaign about the orchard, keep the letter on the far bank for the ten minutes in which the cliffs draw together.

### A high cultivator takes the seat

Suppose an elder catches the moving cliffs in her palms and demands the right to choose every bridge keeper in the gorge. Decide what she actually caught. If her reach extends to every span, the current traffic can move. Let her demonstrate it. If the assembly agrees under pressure, enter the appointment and what it cost. A frightened concession can be both effective today and the subject of a bitter dispute next winter.

Then follow one appointment out to its post. An official can know every household by smell and still be unable to read a river survey. Another can duplicate herself into a thousand bodies but direct only three at a time. A third can send instructions to a waiting clerk through a dream. Use the existing bodies, attention, journeys, gate modes, offices and practiced arts. If a supernatural administration actually sees every crossing and can act on the information, give it the advantages it earns. The next dispute might concern who can demand that it forget.

## XIV.5 · A bell, a wet pillow and a second hearing

In `tiles`, a rented room has begun to leak after a challenge in the yard. The sword school wants to know whether someone drew after the bow. The tenant wants to sleep through the rain. The innkeeper says a blue sleeve hit the beam first. The truth bell was quiet.

Give the player any ordinary way of helping. The tiler is still on the street. A second from the duel has left to feed her horse. The owner of the bell wants to go home because his neighbour has borrowed his only brazier. Going up the ladder now can save every tenant a month of waiting for court. A person determined to vindicate the school can let the tiler leave.

```python
from living_wuxia.blue_tiles import blue_tiles, hear_bell

c = blue_tiles()
assert c.justice.related("last bow") == ("rain", "insult")
item = hear_bell(c)
assert item.admitted and item.recipient == "judge"
assert not c.known("elder", "bell")
assert c.justice.due("rain") is None
```

The keeper knows that an iron fitting hit first. The witness saw a blue object wrap itself around the scabbard. A silent bell is consistent with sincere error, poor light, an interrupted view and a question that left out the fitting. Before hearing the claim, decide whether the bell actually worked, what was said within its reach and which questions the forum permits. Write just the observation into the recipient's account. The exhibit points to that specific statement, even if an equally convincing contrary report arrives later.

```python
from living_wuxia.blue_tiles import blue_tiles

c = blue_tiles()
c.tell("elder", "blade", "The western second", "The blue scabbard never left his belt.")
c.tell("elder", "blade", "The eastern second", "My view ended at the umbrella.")
for index, name in enumerate(("west", "east")):
    c.justice.enter("insult", name, recipient="elder", subject="blade", index=index,
                    question="Was the sword drawn after the bow?",
                    limits="One side of the yard.", admitted=True)
c.justice.decide("insult", by="elder", finding="No order for a public bow.",
                 reason="Only one second could see the belt.", based_on=("west", "east"))
assert c.justice.due("insult") == 0
assert c.justice.due("rain") is None
assert c.justice.exhibit("insult", "east").source == "The eastern second"
```

The hearing fixes the position of the school for now. A senior may still volunteer an apology or offer to spar somewhere dry. The seconds can remain friends. A famous performance by the second with the umbrella might be remembered long after the finding has been forgotten.

### What can be collected

Let the tenant win thirty copper and temporary protection for the bed. The guest has forty copper. A first attempt can find an empty doorstep. A second can collect twenty. Someone still needs to tie the oilcloth.

```python
from living_wuxia.blue_tiles import blue_tiles, first_award, hear_bell

c = blue_tiles()
hear_bell(c)
first_award(c)
assert c.markets.balance("tenant") == 0
c.justice.execute("rain", by="judge", result="The guest is at the stables.")
c.justice.execute("rain", by="judge", amount=20, result="Twenty from the travelling purse.")
assert c.justice.due("rain") == 10
assert c.justice.outstanding("rain") == "Stretch an oilcloth over the bed."
c.justice.execute("rain", by="judge", performed=True, result="The stable hands tie both corners.")
assert c.justice.outstanding("rain") is None
assert c.justice.due("rain") == 10
```

The guest applies for review because someone found tar in the old split. The review shown here suspends enforcement. Let the hearing take its actual time. A traveller may choose to accept a modest award instead of missing the last ship. If both parties settle over dinner, give their agreement whatever force the local bench recognises.

```python
from living_wuxia.blue_tiles import blue_tiles, first_award, hear_bell, hear_tiler

c = blue_tiles()
hear_bell(c)
first_award(c)
c.justice.execute("rain", by="judge", amount=20, result="Deposit received.")
c.advance(2 * 1440)
hear_tiler(c)
assert [v.award for v in c.justice.decisions("rain")] == [30, 12]
assert c.justice.due("rain") == -8
c.justice.execute("rain", by="clerk", amount=8, result="The tenant returns the excess.")
assert c.markets.balance("tenant") == 12
assert c.markets.balance("disciple") == 28
assert c.justice.due("rain") == 0
```

The negative balance shows the money now travelling in the other direction. If the tenant has already paid the tiler, the refund can remain unpaid. The existing purse must cover a transfer. The award records the total after review. Put only the outstanding work in the new order. A dry bed stays dry even if the judge changes her mind.

The built-in review covers one appeal with a stay per suit. Use a fresh proceeding under the same incident for a new jurisdiction, an inquiry into the bell keeper or a separate claim by the landlord. Carry forward any earlier payments that the new forum recognises when setting a fresh award. A recorded apology, eviction or restoration of land describes a resolved action. Update actual occupancy, title claims and access where those things changed.


## XIV.8 · Who can promise what at Willowwake?

A man with two iron seals steps onto the ferry plank and lifts his sleeves very carefully. The porter sets down a chest. Somebody sneezes. The man blesses the porter. The porter looks offended.

In `chests` there are twelve ordinary pilgrims and two chests with a military household's mark. Before a player takes a position, the keeper should know what is in each chest, which way the current runs, the terms of passage and why the envoy is in such a hurry. The first chest contains robes. In this version the second carries a government in exile. An entire city of lamp spirits lives in the seal. The last regent has been holding an audience inside it since dawn.

```python
from living_wuxia.open_ferries import open_ferries

c = open_ferries()
d = c.diplomacy
assert d.state("pilgrims") == "in force"
assert d.get("pilgrims").text.proof == "Compare the two fare boards."
party = ["pilgrim"] * 12 + ["chest"] * 2
answers = [d.covers("pilgrims", "slip", member, conditions=("safe",)) for member in party]
assert sum(answers) == 12
assert answers[-2:] == [False, False]
assert not d.covers("pilgrims", "slip", "pilgrim", conditions=("safe", "armed escort"))
assert not c.known("pilot", "contents")
```

The keeper supplies the facts used for classification. A person can be a pilgrim and employed as a guard. The painted mark might be the only wrapping available at a temple that also makes uniforms. A missing right under the treaty leaves open the possibility of ordinary passage by consent. A local ferrier might take a bribe, waive a fare, promise to come back or be under another obligation entirely.

One pilgrim has had enough. The envoy may make a very good speech about solidarity. Give Bei a moment to answer it. If the boat is safe, Bei still wants to go and the pilot takes the money, play his departure.

```python
from living_wuxia.open_ferries import one_fare, open_ferries

c = open_ferries()
one_fare(c)
assert c.markets.balance("pilot") == 4
assert c.atlas.position("monk") == "steps"
assert c.atlas.position("envoy") == "slip"
assert c.diplomacy.record("pilgrims")[0].when == 16
assert c.diplomacy.between("banks", "high") == ("pilgrims",)
```

The keeper can bring the second chest into play through the smallest of details. A clerk asks to see the regent's personal mark. The wax lifts its own face and asks for a chair. There is a disagreement over whether the city is presently on the boat. A junior lamp maker, hearing everyone argue above him, climbs up to speak for the quarter whose windows will go out when the lid goes down.

### Writing an agreement that can be used in play

Use a separate compact for each promise that can start, end or be broken independently. A marriage, a winter supply arrangement and a ban on a particular spiritual metal can all exist between the same two houses. Keep a single multi-party compact when the conditions really are indivisible. A mandate describes one seat at the negotiations. Record what the party asks for, what it values privately and where it has room to move. A seat belongs to the represented institution. The person acting for it must have the required power at the time of signature.

```python
from living_wuxia import Compact, Mandate
from living_wuxia.open_ferries import open_ferries

c = open_ferries()
d = c.diplomacy
d.draft("robes", Compact(
    "Until the evening drum, carry inspected robes at one copper per bundle.",
    ("slip",), ("festival robe",), "Both examiners stitch a white loop.",
    "Take an overcharge to the dock bench.", requires=("white loop",)),
    (Mandate("high", "passage", "Release the costumes", "Open the fair", "Accept inspection"),
     Mandate("banks", "passage", "Separate baggage", "Protect the rope", "Reduce the fee")),
    opens=30, closes=240)
d.sign("robes", "high", by="envoy", basis="The inspector shows how the loop is sewn.")
assert d.pending("robes") == ("banks",)
d.sign("robes", "banks", by="pilot", basis="Each boat may stop loading at its own limit.")
assert d.state("robes") == "waiting"
c.advance(30)
assert d.between("high", "banks") == ("pilgrims", "robes")
assert d.covers("robes", "slip", "festival robe", conditions=("white loop",))
c.advance(210)
assert d.between("high", "banks") == ("pilgrims",)
assert d.state("robes") == "expired"
```

Dates in a compact are absolute reference minutes. Convert local deadlines before drafting. The opening instant is included and the closing instant is excluded. A late signature confers no backdated movement, income or knowledge. The inspector can still record a finding about something that happened while the agreement was live. For a genuine early end, establish what made the exit effective and have an authorised representative record it with `diplomacy.end`. A loud threat to tear up the document may belong in an account while the crossing continues to operate as usual.

Preserve the physical text where a forgery matters. Put the original into `letters`, circulate signed copies through people who can actually carry them and let a different writer change a word. If the seal carries a supernatural working, give that working its own demonstrated trigger, participants and cost through [Phase X](phase-10.md). Any consequences outside the promise must have some independent cause.

### The petition of the Ninth River

The people of Three Waterlines have a favourite stage routine. One clown, wearing the magistrate's hat, announces that storms have no legal standing. His partner holds an umbrella upside down and asks the audience to vote on whether the water inside it is wet. Some evenings the magistrate comes to watch.

When a sea serpent blocks the harbour, the emergency rules permit a short order during a storm. Her position is that she is an ambassador and has been waiting for a chair. Give the ordinary sitting and the emergency claim different sources of authority. If a magistrate uses emergency powers to open the small dock, decide whether the watch obeys, who pays the workers and when the order runs out. The ambassador can go on waiting.

```python
from living_wuxia.serpent_dock import serpent_dock

c = serpent_dock()
assert c.courts.motion("cap").needed == 1
assert c.courts.motion("lane").needed == 3
assert c.diplomacy.pending("song") == ("republic",)
assert c.diplomacy.get("song").seats[1].interest == "Save the young"
assert not c.known("boat", "ear")
```

The harbour clerk can table a proposal and hold the stamp. She still needs the speakers for land, surface and depths. Place the treaty and its scope before the chamber using a fresh open motion with the same wording. Bind the motion to that draft before the sitting closes. Another draft with different beneficiaries, exceptions, signatories or dates needs its own assent. The power to stamp remains separately revocable.

```python
from living_wuxia.serpent_dock import serpent_dock, three_seals

c = serpent_dock()
three_seals(c)
assert c.diplomacy.covers("song", "barge", "brood")
assert c.courts.motion("cap").needed == 1
assert c.courts.movement("shoal").participants == {"pilot", "dock"}
assert not c.diplomacy.covers("song", "barge", "brood", conditions=("armed escort",))
```

A more difficult outcome is a treaty everyone honours. The young orient themselves by the very sound their elders want abolished. In the quiet water they begin to turn in circles. A musician might reproduce the sound in a narrow register, a mason might cut channels in the riverbed or the older serpents could change the hours at which they sleep. Let a player discover the children's behaviour through a pilot, a curious hatchling or a morning spent in the water. The treaty remains something the parties can meet to discuss. Record the observed harm and the response separately.

```python
from living_wuxia.serpent_dock import serpent_dock, three_seals

c = serpent_dock()
three_seals(c)
c.advance(60)
c.diplomacy.inspect("song", "choir", witness="boat",
                    evidence="The first three young return to the same piling.",
                    finding="The eastern lane is clear. The brood is still here.",
                    response="The pilot asks a chain maker to come out in a skiff.")
assert c.diplomacy.state("song") == "in force"
assert len(c.diplomacy.record("song")) == 1
assert not c.known("clerk", "ear")
```

## XIV.3 and XIV.8 · The border that swims

In [the funeral embassy](phase-08.md), twelve crews kept a world alive after its founder died. His heir has a will naming the pier. The crews have their building accounts. A tortoise wants to swim for the last time before winter. Listen to her as a person with a journey of her own.

`ribbon` begins after the heir and the tortoise agree about transport. They can bring bells to the border. The twelve ports have yet to accept a new harbour master. Each of the three clear scales on the shell can admit one piece of cargo. The two directions have separate physical histories.

```python
from living_wuxia.ribbon_border import ribbon_border

c = ribbon_border()
d = c.diplomacy
assert d.between("house", "bearer") == ("bells",)
assert d.between("boats") == ()
assert not c.social.agreed("pier")
assert d.freight("bells", "mourning bell", 3)
assert d.freight("bells", "mourning bell", 12) is None
assert len(c.gates.history("seaward")) == 1
assert not c.gates.history("inland")
```

A name cut into the rim tells a boat crew which bell is theirs. Which three names are read out in the first tide? The order can be a kindness, a practical decision about failing wheels or an attempt to claim precedence over the whole harbour. The keeper decides who volunteers to receive the bells. An inspection at the landing could lead to a further agreement with the crews.

```python
from living_wuxia.ribbon_border import ribbon_border

c = ribbon_border()
c.gates.transfer("inland", 2, cargo="Two bells with short ribbons",
                 reason="The crews nearest the failing wheels send word.")
assert c.diplomacy.freight("bells", "mourning bell", 1)
assert not c.diplomacy.freight("bells", "mourning bell", 2)
c.gates.close("inland", reason="Old Apricot sinks beneath a warm wave.")
assert not c.diplomacy.freight("bells", "mourning bell", 1)
assert c.diplomacy.covers("bells", "beach", "mourning bell")
```

Use `freight` to preview an already effective cargo agreement at its named gate. The next possible entry must come before the compact closes. An agreement requiring arrival by a deadline should also be checked against the arrival time. A preview spends nothing. Use actual transport for the cargo. Here the bells are story objects. Use `harvest.ship` for counted lots. Never add an extra copy on the other shore.


## XIV.9 · Six sheets and a single witness

At the fair of returning lamps, a merchant recognises a signal that once meant invasion. Give him a memory worth trusting. During the last raid, his mother walked across the bridge in her slippers and carried him home on her shoulders. Every time a new pair of slippers comes out of the dye he thinks of the smell of scorched hemp. He has very good reason to speak.

The printer has six districts to serve and a runner who can only climb the hill once before the watch changes. On all six sheets he turns a recollection into a prediction. The governor has seen a different masthead on each sheet. The keeper can trace every sheet back to Third Xu.

```python
from living_wuxia.summit_fires import summit_fires

c = summit_fires()
first, = c.diplomacy.briefings("governor")
assert first.when == 45
assert len(first.editions) == 6 and first.origins == ("alarm",)
assert len({c.letters.edition(p).source for p in first.editions}) == 6
assert [a.statement for a in c.known("guest", "summit")] == []
assert c.letters.preview("list", "hall").arrival == 105
```

The clerk carrying the correction must get through the men the governor sent down the stair. What would have been a forty-five-minute climb now takes an hour. A player might be looking for a missing stallholder, selling onions, travelling with a circus or hoping the watch will pay a debt on market day. Let the pressure of the governor’s decision reach those people through practical obstacles.

```python
from living_wuxia.summit_fires import bring_list, summit_fires

c = summit_fires()
second = bring_list(c)
first, latest = c.diplomacy.briefings("governor")
assert second == latest
assert latest.when - first.when == 60
assert latest.origins == ("alarm", "list")
assert c.letters.lineage("list") == ("alarm", "list")
assert c.letters.recipients("list") == {"governor"}
assert not c.known("guest", "summit")
```

A briefing records a decision maker's assessment of papers actually delivered. Origins are private information about the recorded chains of copying. A correction starts a new reading of a chain. Two independent editions can still come from the same dishonest source. A correction can be fraudulent. Never turn the number of origins into an automatic truth score. If the governor chooses to reopen the market, find somebody who can get the message downstairs. A closed stall may already be empty by then.

### Someone who knew and said nothing

A player is employed to learn why the abbot ordered the fires. The player might offer to help wash the pilgrims' feet, speak to an old monk or give a copper to the boy carrying the torches. Each person has different access. A cook can know how many strangers arrived and have no idea who ordered the welcome. The boy can remember that the torches burned a different colour last year. An old monk who knows exactly why it happened may decline to speak while a guard stands in the doorway.

A defector has a sister among the torch bearers. One possible price for his information is a public apology to her. Another is leave to visit an unmarked grave. Let him choose what to disclose. If he gives the player a document, follow custody, who can read its language, where it has been and who has heard a copy. Keep his private motive out of the account unless he actually discloses it. Discovery that a report was wrong settles very little about whether its source betrayed anyone.

## XIV.10–13 · An inspection can end a war for two of three parties

The first view of Hanging Lake belongs to a person carrying lunch. The cook has packed one more bowl than expected. The upper town wants a second draw. The lower kingdom wants to keep its tiles above the water. A monastery controls the inspection chamber. The old gauge no longer reads the same way, and someone who can recognise a replacement stroke may be too junior to certify it.

The [field guide](field-guide.md) follows the inspection itself. To add the crisis over the grain road, use `truce`. The third valley supplied the people who drove the mules. They will accept animals of the same age and strength. They have been sent the original halters and a receipt for their signature. At a peace dinner the bowl reserved for their representative remains upside down.

```python
from living_wuxia.third_bowl import third_bowl

c = third_bowl()
assert c.diplomacy.engaged("lake") == ("upper", "lower", "road")
convoy = c.diplomacy.history("lake", "road")[-1]
assert convoy.aim.contribution == "Grain for both camps, no riders"
assert c.diplomacy.pending("pause") == ("lower",)
assert not c.forces.history("access")
```

The holder of a sword can clear the inspection terrace. Resolve what the weapon can reach, which defence can interfere and whether the other escort yields. Give the keeper room to resolve a surrender in a sentence or a duel over several hours. An escort that withdraws in good order keeps the people it brought back. A loss of face can be temporary. Someone who was trusted with the only reliable map of the lake may be far more useful alive than vindicated after death.

An agreement can buy a week. The upper town and lower kingdom stand down, the monastery retains the keys and the transport dispute remains. A captain may stay to watch the chamber with permission. A change of purpose need not make the entire escort vanish.

```python
from living_wuxia.third_bowl import close_sluice, third_bowl

c = third_bowl()
close_sluice(c)
assert c.diplomacy.engaged("lake") == ("road",)
assert c.diplomacy.covers("pause", "chamber", "reader", conditions=("appointed",))
assert c.forces.history("access")[-1].answer == "Watch in common."
assert not c.forces.history("proof")
assert "keys" in c.atlas.claims("chamber", "entry")
assert c.forces.tally("upper").present == 12
```

The fact that a reader has permission to enter settles neither the credibility of a reading nor the physical question of the summer draw. Give a player seeking a mathematical answer the facts their character can actually obtain. A sufficiently capable expert who examines the entire chain might know the answer at once. A person with a single rubbing could find a workshop where a different apprentice kept the earlier inscription on the underside of a workbench.

```python
from living_wuxia import Chronicle
from living_wuxia.hanging_lake import extra_draw
from living_wuxia.third_bowl import DAY, close_sluice, third_bowl

c = third_bowl()
close_sluice(c)
assert c.atlas.preview_flow("chain", 90 * DAY).shortage_at is None
alternative = Chronicle.loads(c.dumps())
projection = extra_draw(alternative)
assert projection.shortage_at == 60 * DAY
assert c.atlas.preview_flow("chain", 90 * DAY).shortage_at is None
c.advance(7 * DAY)
assert c.diplomacy.state("pause") == "expired"
assert c.diplomacy.engaged("lake") == ("road",)
```

Expiry removes the special permission. The old guards still have orders until someone changes them. Reopening hostilities takes an actual decision or an event the participants cannot ignore. Give the third valley an ending of its own. One driver accepts two young animals for a trained old one. Another insists on the old animal because it knows the breathing rhythm of the high pass. A third recognises the leatherwork of a missing relative on a replacement harness.

```python
from living_wuxia.third_bowl import close_sluice, third_bowl

c = third_bowl()
close_sluice(c)
c.diplomacy.withdraw("lake", "road", cause="The drivers retrieve all eleven mules at the mill.")
assert not c.diplomacy.engaged("lake")
assert c.diplomacy.history("lake", "road")[0].aim.sought == "Win back the seized mules."
assert c.diplomacy.history("lake", "road")[-1].settled == "unilateral"
```

Use `commit` again for a changed aim or a later return to a conflict. The earlier motives remain available to the keeper. A compact cited as the basis for withdrawal must currently bind the withdrawing party. The keeper decides whether those terms actually answer the grievance. A private settlement with the drivers may never become part of an official account of the war.

### Someone at the other end of the battlefield

The keeper of the Folded Pavilion is serving the eastern camp. If she is also the architect of the town’s storm shelter, check the current works before promising her time. A named provider committed to construction cannot take an overlapping field duty or institutional shift. A shift already on the roll can keep a building crew from starting. Her promise matters to the sect making next week's roster. Her continuous presence matters to the people in the rain. A period of recovery can keep a worker off the roll after the shelter has gone. If something pulls her away, stop relying on the protection and decide what the people underneath can see.

```python
from living_wuxia.folded_pavilion import folded_pavilion, western_cover

c = folded_pavilion()
assert western_cover(c).gap == 90
assert western_cover(c, shoes=True).gap == 60
assert c.forces.attending("keeper").place == "east"
c.people.set_state("keeper", "dormant", reason="A dream takes her at the third chime.")
assert c.forces.attending("keeper") is None
assert c.forces.busy("keeper", "mountain", 0, 10)
```

A forecast uses the route and known obligations at the time of inquiry. It cannot guarantee willingness, a relay of the command or survival of the formation. `attending` checks the acting body, its controller and current position. It cannot tell whether a particular technique has been exhausted or whether protection will outlive an interruption. Follow those questions through the relevant reserves, arts and the keeper's finding about the effect. Give an independently maintained shelter its own support and history.

## XIV.14 · A debt carried out of the previous chapter

Anyone arriving from the [lantern jaw hunt](phase-13.md) may already know the smiling hunter, the five outlines and the offer of eighty copper. Continue that history. If the pilot is dead or the court bought a different jaw, take the receipt the party actually earned and draft the appropriate case. The following example follows one visitor's plate into a hearing.

```python
from living_wuxia import Chronicle
from living_wuxia.five_outlines import five_outlines, take_visitor
from living_wuxia.shade_levy import convene, honour_receipt

c = five_outlines()
take_visitor(c)
c.hunts.pay("levy", "thread", judgement="A lower plate with white beads.")
saved = c.dumps()
c = Chronicle.loads(saved)
assert c.dumps() == saved
convene(c)
honour_receipt(c)
assert c.markets.balance("hunter") == 80
assert c.districts.free("court") == 320
assert c.justice.due("refund") == 0
assert "hook" in c.hunts.living("reach")
```

Run `shade` to begin at the hearing. The reeve has a choice about what to bring before the bench. Someone can read out the old notice. A pilot can bring in a child's painting of the moving reflections. A sailor can explain why she likes to see a red parasol when she returns to the island. Bright colour tells her that someone in her family is waiting. There is a price to making every boat anonymous.

```python
from living_wuxia.shade_levy import honour_receipt, shade_levy

c = shade_levy()
honour_receipt(c)
n = c.districts.free("court") // 40
assert n == 8
c.districts.commit("awnings", "court", "sailmaker", "passage", n * 40,
                   authority="The owners draw eight shells from a rice jar.")
assert c.markets.spendable("court") == 0
assert c.markets.balance("court") == 320
c.districts.pay("awnings", 320, receipt="Eight lengths laid out on the sail loft floor.")
assert c.markets.balance("sailmaker") == 320
assert len(c.hunts.living("reach")) == 4
```

There are nine boats. The cheapest improvisation could be an old robe, the brightest boat could travel under another's shadow or a wealthy owner could offer to take the risk. Investigate whether a plain awning actually changes the reflected movement. Spending money buys cloth. A credible working trial can establish the effect. A refusal to refund one bounty leaves the wording of the next bounty a political choice.

## Returning a season later

Ask after one person who kept working during the crisis, one creature displaced by it and one person who obtained something unexpected. Return to a tangible place where their choices met. On the hill road a driver may still curse the height of the step while a priest leaves a peach on the buried egg. In the bathhouse a newcomer may have signed a long lease and still be keeping a key for someone across the river.

At the library a child has worked out that the loser of a stamping game chooses the next court. The porter thinks she is ready to play the whole route. A minister offers a reward for the last map of his country. An old woman who once lived there wants to know whether the baker's back door is still blue.

Give each of them time to ask a different question. Leave the first move to the player.
