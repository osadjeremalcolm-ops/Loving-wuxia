# Phase XI · Sects, ancient families, organisations and institutional life

Ten minutes before breakfast the Master of the Gate comes to the kitchen window. Nobody can see the bridge. He wants the mountain closed. The cook looks at the rice, the guest list and the ladle in her hand. She can get everybody through this morning. Who will be bringing rice up the mountain tomorrow?

Start with `python3 -m living_wuxia --sect eaves`. The [twelve openings](../README.md) each give one person's view. Read [all eighteen sections of the chapter](../rules/phase-11.txt) alongside [original sections 18–20](../rules/core.txt). **Keeper information follows.** The Python examples are independent. Several begin at Nine Tails in different possible histories. In a running game, continue from the actual journal and keep earlier appointments, disputes and discoveries in force.

## Review of depth, originality and balance

| Test | Where to look | What would convince us in play |
|---|---|---|
| Depth of an institution | Red Eaves | Remove the strongest instructor. The kitchen still has a duty, the dyers a customer and the porter an order to interpret. |
| Depth of progression | Lantern Court | A pupil can name the unfinished part of the examination, who can hear it, what a place pays and which decision comes later. |
| Originality of a teaching | The Western Room | A musician, an accountant and a fox can each correct part of an old crossing verse. None has to know the whole answer. |
| Ordinary life | The night market | A family repair can change who studies after dark. A leaky cup from a daughter can be the news a friend cares about most. |
| Balance of influence | The Duan orchards | Possessing the deed leaves the heir dependent on a singer, a distant bridge owner and workers with a choice. |
| Balance of advancement | The Moving Pier | A better test can correct a misreading. A qualified applicant can prefer a wage to a sash. |
| Balance over time | The winter roads | A fourth guide can save tonight. The timetable must also survive rest days, absences and the walk home. |
| Continuity | The breeders' yard | Removing a pupil leaves their real skill, obligations and independent relationships intact. |

Try each question from a second perspective. The applicant who lost a bed might meet the new resident next year as a well-paid tutor. The old teacher who gets a procedure overturned might have rejected a hundred good pupils under the same rule. Who would pay to find them? Once there is a reason to act, let people do so without waiting for the player to arrive.

## XI.1–3 · A promise worth coming back for

Start with an undertaking someone will miss. Give it a seat on the atlas, people who benefit, a source of support, an outside dependency and a custom members share for pleasure. Record the actual holder of each important permission. Keep the founding story in its own words. A teller of epics, a stable keeper and a book of wages can preserve different parts of a single morning.

For a small school, a teacher, a pupil and borrowed ground are enough. Most arrangements need only a few named powers. Give the ground owner an actual say in the use of the yard if the agreement says so. A cultivator with twenty realms of experience still has to find out who holds the key.

```python
from living_wuxia import Body, Chronicle, Institution, Person, Place

c = Chronicle()
c.add_world("delta")
c.atlas.add_place("roof", Place("delta", "The roof above a sail loft"))
for who, name in (("teacher", "Pine"), ("pupil", "Spray"), ("owner", "Madam Wen")):
    c.people.add_person(who, Person(name), Body("Human", senses=("sight",)), place="roof")
i = c.institutions
i.found("kites", Institution(
    "Roof of a Hundred Knots", "Neighbourhood school", "roof",
    "Teach falling safely from a rigging line.", "Wen lends the roof before the first boats.",
    "The ferry apprentices", "The first safe fall earns the right to fly Wen's carp kite.",
    teaching="Let go of a rope without stiffening the knees.",
    constraints="Clear the roof before the sailmakers spread the canvas.",
), founder="teacher", powers=("appoint", "teach", "reform"), reason="A broken mast last spring.")
i.grant("kites", "owner", "keeper of the roof", by="teacher",
        powers=("close the yard",), reason="Wen keeps control of her work space.")
c.social.propose("dawn", "teacher", ("pupil",), "Practise at dawn and help fold the nets.")
c.social.answer("dawn", "pupil", "accept")
i.grant("kites", "pupil", "day pupil", by="teacher", duties=("fold nets",),
        agreement="dawn", reason="Spray accepts a place.")
assert i.has("kites", "owner", "close the yard")
assert not i.has("kites", "teacher", "close the yard")
```

Here the teacher can appoint and reform because the founding arrangement grants those powers. A title is a name people use. Authority comes from the particular powers in a current role. A sleeping holder can still occupy a post. A dead holder's name can remain on the historical roll. Neither can issue a fresh order. Where an ancestor actually continues, establish the person who can act and the means by which a message reaches the yard under [Phase X](phase-10.md).

### Different shapes of belonging

| Association | Who can say yes? | What happens when people stay home? | A way to enter a scene |
|---|---|---|---|
| A courtyard school | A teacher for a lesson, neighbours for use of a common stair | The roof leaks, but a kitchen can still fit three beginners. | A child arrives with a length of dry rope and asks to be taught indoors. |
| A mountain alliance | The common gate for visitors, private teachers for their methods | A cloud bridge closes. A master above it can still advise by letter if a courier can land. | A visitor is inside when the order to shut the gate arrives. |
| A travelling congregation | The households that actually carry the painted litter | Settled descendants pay for repairs and begin asking for a vote. | Count the verses the bearers sing on a steep road. Someone has omitted a family's name. |
| An academy | Examiners for the public certificate, a lineage head for private instruction | Students can take the paper home while a laboratory loses its keeper. | A visiting theorist offers to examine the failed samples for a share of any discovery. |
| A sanctuary | The guest keeper for protection, a physician for safe discharge | A patient is too ill to walk when the closing bell rings. | A pursuer arrives asking for the same protection as the fugitive. |
| A workshop league | Each shop for hiring, the mark holders for the shared guarantee | A retiring founder's old inspection stamp remains on a hundred stoves. | A clinic brings back a failed stove on the day the workshops divide. |

Build a court within a school or a school belonging to a family when their undertakings differ. Use an existing community for cultural identity, and the institution for posts, powers and decisions. A residence, a vote, the right to draw grain and permission to teach a diagram can each have different holders.

### One order, two bars, thirty guests

At Red Eaves, Wei can decide to close the pass. Chen has the bars. Little Liao controls guest release. Big Liao holds the grain and knows how many bowls go to people still under protection. If the player is the cook, give them a chance to speak before deciding what Wei does. He is worried about a sister on the road.

```python
from living_wuxia.red_eaves import red_eaves, close_gate, lower_bars, breakfast

c = red_eaves()
i = c.institutions
close_gate(c)
assert i.decision("gate").carried_out is None
assert c.atlas.plan("town", "court") is not None
assert not i.has("eaves", "gate", "release")
c.people.perceive("watch", "hearing", "bars", "Wei at the window", "Both bars, Chen.")
lower_bars(c)
assert c.atlas.plan("town", "court") is None
assert i.has("eaves", "host", "release")
c.advance(10)
breakfast(c)
assert c.harvest.available("rice") == 10
```

The order's **question, procedure, result, stated reason, evidence and private motive** are separate. The person carrying it out must hold the power named for implementation. An order entered in the register leaves the road and the grain where they were until someone acts. The example assumes the porter recognises Wei. Where the order crosses a distance, follow the actual letter, bearer, delay, delivery and chance of refusal. A copy held by a rival can explain a bad order without changing the original.

Ten bowls remain. The next identical breakfast is forty short. An injured visitor may need a different meal. The dyers might allow use of their seed rice at a price. The cook might ask for the gate to open briefly for a food cart or persuade a travelling elder to lend a store of compressed grain. Show which means exists and whose cooperation it takes. A master able to fly through cloud still needs a reason to carry fifty bowls of rice.

## XI.4 and XI.18 · How far can a name carry a promise?

When a faction boasts of standing, ask who is speaking, which field they know and when they last looked. Track competing assessments side by side. The ten standings from the core describe institutional reach. Cultivation realms remain on the individual. An ally, a guest, a creditor and a resident combatant may be the same formidable person on four very different terms.

| Standing | Evidence to seek | A pressure that could expose a weakness |
|---|---|---|
| Mortal Sect | Ordinary instruction, identity and a living for the teachers | Can they teach the next class when rent rises? |
| Minor Sect | A reliable foothold, field service and a reproducible method | Can a second person take the first teacher's route? |
| Major Sect | Specialists serving several communities | What happens after a prominent instructor leaves? |
| Great Sect | Concurrent regional work, home defence and succession | Can the home branch carry a winter without the expedition? |
| Peak Sect | A sustained ability to shape decisions at a distance | Will a distant partner still change its plans when a pass shuts? |
| Ancient Sect | Renewal through the fall of political orders | Can the dispersed lines find one another under new names? |
| Sacred Sect | Something a whole tradition depends on, with means to defend it | Can the teaching survive the loss of a single sacred spring? |
| Saint Sect | A sanctuary, work or lineage that holds through a major calamity | Can it shelter those it promised to take while protecting its own means of life? |
| Immortal Sect | Policy and succession that survive mortal eras and separated worlds | How long does it take an order to reach a distant generation? |
| Transcendent Sect | A specific means of maintaining an undertaking through a change in existence | Which promise survives when the old conditions of space or memory fail? |

Read the original eight considerations together. An expert can avert a siege. Resources and territory may determine whether the defenders eat next spring. Infrastructure, allies and military capacity determine who can be reached in time. Inheritances and promising pupils matter when the existing experts can no longer act. Give the evaluator evidence in the relevant field. A proclamation may continue granting tax rights years after the promised service has failed.

```python
from living_wuxia.winter_roads import winter_roads, crossings, CIRCUIT

c = winter_roads()
r = c.rosters
tonight = r.preview("court", crossings(c))
assert len(tonight.allocations) == 1
assert tonight.missing == ("west/1",)
assert not r.preview("court", crossings(c, stagger=CIRCUIT)).missing
assert c.now == 0
assert c.institutions.standings("court")[-1].standing == "Major Sect"
```

Two parties ask to leave at the short moon. Each needs two qualified guides. Six names are on the ordinary roll. Min and He are at the coast, Qin is ill and three people are ready at the gate. One complete party is possible. The example offers the east road first in a tie. The steward can choose the west road instead. With three hours between departures the first guides can return in time. That helps only if darkness, weather, the contract and the guides themselves allow a later departure.

### A fourth hand for tonight

Lan has a qualification and a job at the market. A cousin may take the stall. At the opening this is still an offer. Once the cousin can help, ask Lan and the steward. A name on an application cannot walk twelve minutes up the stairs.

```python
from living_wuxia.winter_roads import winter_roads, crossings, bring_lan

c = winter_roads()
for who in ("lan", "steward"):
    c.social.answer("relief", who, "accept")
bring_lan(c)
assert c.now == 12
tonight = c.rosters.preview("court", crossings(c))
winter = c.rosters.preview("court", crossings(c, nights=90))
assert len(tonight.allocations) == 2
assert (len(winter.allocations), len(winter.missing)) == (91, 89)
for assignment in tonight.allocations:
    c.rosters.book("court", assignment, by="steward", reason="Both parties accept this rota.")
assert c.now == 12
```

| Assumption | Complete departures | Still to arrange |
|---|---|---|
| Three guides, both parties leave together | 1 of 2 | 1 |
| Three guides, second party can leave after the full circuit | 2 of 2 | 0 |
| Four guides, both parties leave tonight | 2 of 2 | 0 |
| Four guides for ninety nights with the recorded rest days | 91 of 180 | 89 |
| All six ordinary guides back and fit for that winter | 180 of 180 | 0 |

Tonight is exceptional. Each of the next eighty-nine nights has enough people for one party and too few for two under the four-guide arrangement. The six returning guides can sustain both routes with their normal days off. These previews hold the named conditions constant. They forecast staffing and spend no time. They cannot tell the steward which families will wait, who might fall ill next week or whether Lan will want a permanent post.

```python
from dataclasses import replace
from living_wuxia.winter_roads import winter_roads, crossings, SKILL

c = winter_roads()
for person in ("min", "he"):
    c.atlas.locate(person, "gate", reason="The escort came home before this winter's rota.")
p = c.people
p.set_practice("qin", SKILL, replace(p.practice("qin", SKILL), available=True),
               reason="Qin has recovered and volunteered.")
plan = c.rosters.preview("court", crossings(c, nights=90))
assert len(plan.allocations) == 180
c.institutions.assess("court", "Major Sect", evaluator="Passholders at the autumn meeting",
                      field="Maintaining the forest roads",
                      evidence=("Six fit guides present.", "Both routes fit the normal rest rota."),
                      effects=("Village subscriptions renewed for one winter.",))
assert len(c.institutions.standings("court")) == 2
```

A roster checks the actual skill record, availability, physical requirements, current authority, a directed body at the place, existing commitments and the willingness supplied by the keeper or a live accepted offer. Name the people genuinely willing to work. Put the walk back and any recovery inside the shift. The end of one interval can meet the start of the next. A required rest extending beyond a shift belongs in the calendar. One preview uses one local clock. Compare existing bookings on different clocks at their current rates and revisit them after a change of rate.

The planner looks for the largest number of **complete** requests, preserving a specialist for a later job if that covers more work. Rank the human consequences yourself. A shipment of medicine can be worth more than three profitable parties. Book only the assignments actually made. A booking reserves people or facilities. It never completes a journey, earns a wage or forces a person to work. Recheck when an injury, recall, dismissal or closed pass changes the situation. For a large region, start with the actual local candidates and group the competing requests around the scarce shifts. Exact searches become expensive when many interchangeable hands and rooms compete at once.

If a new art makes solo guidance possible, ask who has demonstrated it with an actual party and in which weather. Give the revised shift one hand and the new qualification where justified. Preserve the pair method on routes where a lone guide still cannot do the work. This is the point at which a discovery can change a region's balance.


## XI.5, XI.6 and XI.15 · From applicant to teacher

### The bed above the Moving Pier

Luo Fan earns money as a tally writer. The keeper wants a pilot for the spring tide. The provincial examiner wants one procedure across every lake court. A basket porter has travelled on village money that will soon run out. Before asking anyone to accept a sash, give them the local terms. The residential pupil sleeps on the pier and gets tuition and injury care. The day tutor eats there, sleeps at home and can send two coppers home each morning.

Fan's first mirror test required both feet to stay still. The method draws qi at each change of direction. A quiet surface is a valid observation. Use the actual instrument's limit when explaining what it can tell the applicant. The next test needs agreement. The keeper's private knowledge of a concealed root belongs out of the report.

```python
from living_wuxia.moving_pier import moving_pier, take_oar

c = moving_pier()
a = c.admissions
c.roots.answer("swing", "accept")
take_oar(c)
assert a.qualified("intake", "applicant")
c.social.answer(a.offer("berth").proposal, "applicant", "decline")
c.social.answer(a.offer("work").proposal, "applicant", "accept")
a.decide("work", "appoint", by="keeper", reason="Fan will teach the dawn tally.")
assert a.vacancies("bed") == 1
assert a.vacancies("sums") == 0
assert "applicant" in c.institutions.members("lake", "day tutor")
```

In another history Ku refuses to accept a result obtained in motion. Try `take_oar(c, recognised=False)` after Fan accepts the second test. The evidence remains in the examination record. The examiner's fear of reviewing earlier rejections stays private. Perhaps a pilot will bring a witness to the next board. Perhaps Fan will take the money and never come back. Give the porter a chance to apply for the bed if the school still has a teacher and a place.

### What must I do to become an inner disciple?

Give the player the answer a well-informed local person can provide. At the Lantern Court the unpaid shrine place, two paid watches and one invitation to the inner line all have different terms. The keeper appoints. Shi examines the crossing. The next paid sitting is at noon. The lineage meets after the autumn gathering. A teacher's private invitation elsewhere might take one conversation.

A good response from Shi could be as short as this.

> “You brought six home. I counted them twice because the smallest was asleep in his sister's basket. You needn't do that part again. Show Reed which shadow to cover when she comes to the fork on foot. If she can find it with a cup and a pinch of ash, that will do for me. It's Mao you want for the silver. She's at the bench at noon.”

```python
from living_wuxia.lantern_court import lantern_court, explain_on_map

c = lantern_court()
a = c.admissions
assert a.missing("crossing", "xiong") == ("teach a false turn",)
explain_on_map(c)
assert a.qualified("crossing", "xiong")
assert a.vacancies("pay") == 2
offer = a.invite("cash", "pay", "xiong", by="keeper")
c.social.answer(offer.proposal, "xiong", "accept")
c.advance(415)
a.decide("cash", "appoint", by="keeper", reason="Xiong takes the cold watch.")
assert a.vacancies("pay") == 1
assert c.institutions.has("court", "xiong", "guide")
assert "xiong" in c.institutions.members("court", "outer disciple")
assert "xiong" not in c.institutions.members("court", "inner disciple")
```

The map lesson takes five minutes. The remaining 415 minutes bring this opening from 5:05 to noon. Play those hours if they matter. The keeper resolves whether the stated occasion has arrived and who can attend. A standard names each piece of evidence still needed. The deciding examiner can accept a correction or reopen a particular item for a recorded reason. A refused or deferred appointment preserves the examination. Keep any demonstrated practice with the person. Reopening a certificate alone cannot take their knowledge away.

```python
from living_wuxia.lantern_court import lantern_court, explain_on_map

c = lantern_court()
miss = explain_on_map(c, accepted=False)
assert miss.missing == ("teach a false turn",)
assert len(c.admissions.findings("crossing", "xiong")) == 2
assert "where to stand" in c.known("xiong", "lesson")[-1].statement
assert c.admissions.vacancies("pay") == 2
```

When four people have already passed, find out what each wants. Yue needs an income until her daughter finishes an apprenticeship. Sui wants to write directions humans can follow. Mei wants the mark over her stall and intends to keep the stall. Ren is interested in a distant shrine. Ask each candidate separately. An accepted offer can wait for its decision. Appointing one person uses a real place. If all places fill, the keeper can defer, decline, arrange a different offer or find the means to support a new post.

For new admissions, publish a standard through someone with `examine`. Open a named role through someone with `appoint` and specify the capacity, duties, powers, occasion and requirements. An invitation fixes its terms for the applicant and any sponsors. Collect every required answer through Social. Use `admissions.decide` for that post. The roll cannot bypass an open recruitment. When the school changes its policy, close recruitment and reopen under a fresh key. Existing appointments occupy their seats until explicitly released, including the seat of an absent holder whose return is still disputed.

### A teacher's family

An outer pupil can also be a direct disciple. A core disciple may have heavy responsibilities and very little authority over food. A martial aunt can be younger than the porter who orders her off an unsafe roof. Give each relationship a concrete consequence. Keep a teacher's line in the relevant personal relationships and teaching history. Record the actual standing and duties that a teaching family grants here. Resolve age, generation, office, date of entry and demonstrated capability in the context of the question being asked.

At Red Eaves, Ran hangs a wet robe from a branch. Her senior can blow the whole coat backward. She asks Qiu to turn one sleeve while water falls straight down. The coat tells her when a wrist locks. She is poor at spotting a pupil who has learnt to compensate with one shoulder. Her brother likes exchanging cups on a pitching boat and notices the shoulder immediately. The same pupil might learn more by being asked to show a junior where to stand.

```python
from living_wuxia.red_eaves import red_eaves, wet_sleeve

c = red_eaves()
c.advance(70)
wet_sleeve(c, straight=False)
assert "wrist locked" in c.known("pupil", "wrist")[-1].statement
c.advance(4)
wet_sleeve(c, straight=True)
assert len(c.martial.evidence("pupil", "palm")) == 2
assert c.martial.mastery("pupil", "palm") is None
c.institutions.leave("eaves", "pupil", "outer", by="pupil",
                     reason="The indigo contract requires every morning.",
                     surviving=("Mend the torn robe.",))
assert [r.role for r in c.institutions.roles("eaves", "pupil")] == ["direct pupil of Ran"]
```

The correction is evidence. A reproducible technique, mastery under pressure, a teacher's permission to pass it on and the school recognising a new instructor can require different encounters. Use [martial evidence](phase-05.md) for the attempt, [training](phase-07.md) for sustained practice and the roll for the job.

## XI.7 and XI.16 · A season with the same people

At Red Eaves the night watch eats first. Dyers spread cloth over the west stair. At noon anyone may bring a problem to the question bench. At dusk a feathered coin goes through a hole in the ruined wall. Someone has already promised the soup will be sweet if a seventh throw lands. Give the player a chance to care about something that will never be examined.

One way to open a familiar day is to change a detail from yesterday. A room-mate has rehearsed an apology, but the pupil she means to apologise to has taken a paid job down the hill. A promised portrait of the yard now has to be finished before the old trees come down. The loudest elder has learnt to play quietly because the new cook sleeps after the morning service. Each detail has someone behind it and a consequence if nobody responds.

### The bun seller's map

Start this independent history as Sui. Yue has accepted one of the paid watches. Xiong still owes the teaching part of his test. The brothers have one working pair of night glasses. Jian wears them on his evening courier route. Fen has brought a broken frame. Ping can take the money if he finishes the baking early. There is a customer tracing Sui's tail in flour.

```python
from living_wuxia.night_market import night_market, market_season

c = night_market()
c.social.answer("flour", "sui", "accept")
market_season(c, glass=True, relief=True)
assert c.training.get("landing").spent == 720
assert c.training.get("ink").completed == ("write a key", "a stranger reads it")
assert c.training.get("knocks").spent == 540
assert c.admissions.vacancies("pay") == 1
assert not c.admissions.qualified("crossing", "xiong")
assert "cup" in c.known("sui", "pottery")[-1].statement
```

An hour with the glass grinder precedes ninety days. Eighteen market nights are possible in the undisturbed schedule. Xiong can spend forty minutes on the rail each time he has working glasses, cover at the stall and no competing engagement. A cancelled market can remove a lesson. If a different commitment changes the shared arrangement, stop and settle that conflict before compressing the season.

| What changes for Xiong | What he can do | What he still needs |
|---|---|---|
| Fen can show the crack, no sound glass available | Identify a fault with a moving flame | A sound blank and someone to take the money |
| The spare pair is repaired, the stall still needs him | Inspect and fit the lens | Cover during the lesson |
| Ping covers the stall, the spare pair still fails | Learn to inspect a lens and have a free evening | Working night sight |
| Spare glasses and cover both hold | Practise at the rail on available nights | Demonstrate an explanation Reed can use |

```python
from living_wuxia.night_market import night_market, market_season

c = night_market()
c.social.answer("flour", "sui", "decline")
market_season(c, glass=True, relief=False)
assert c.training.get("landing").spent == 0
assert c.training.blockers("landing") == ("stall",)
assert c.training.get("ink").completed == ("write a key",)
assert c.social.standing("yue", "sui")["friendship"]
assert c.known("sui", "pottery")
```

Sui can study alone. Yue can try paired knocks on a board without a customer present. Neither gets the evidence a new listener could have given them. A daughter still sends a first cup from the pottery. It leaks. Yue thinks it would make a good candle holder. Let that be good news without attaching a new obligation.

## XI.8 · Two keys on the hook

The House of the Lime Tree has six chambers. Two elders occupy rooms, a joiner has lifted a floor and a visitor has a written promise. The bursar can see the two remaining keys. One opens a dark room. The other belongs to a warm room. Both bolt from the inside. Sen needs darkness, Lu needs warmth and Pei only says he wants a bolt.

```python
from living_wuxia.quiet_chambers import quiet_chambers, requests, borrow_shop

c = quiet_chambers()
r = c.rosters
assert r.preview("house", requests()).missing == ("bolt",)
for who in ("aunt", "bursar"):
    c.social.answer("loan", who, "accept")
borrow_shop(c)
plan = r.preview("house", requests())
assert [x.facility for x in plan.allocations] == ["well", "stove", "shop"]
assert not plan.missing
r.book("house", plan.allocations[-1], by="bursar", reason="Kou lends a key until dawn.")
assert r.get("bolt").allocation.shift.recipient == "pei"
assert not c.known("bursar", "screen")
```

Aunt Kou's offer costs a morning of packing. Its hours cover tonight alone. The bursar can honour Pei's need for privacy without demanding the name of his family's art. A cold cellar might suit Sen if it is safe. A curtain on a busy stair may be useless to Pei. If either pupil can tolerate interruption, ask about splitting the night before entering shorter bookings. Ordinary hours, repairs, exclusive features and current commitments determine what a real room can provide.

Where a hall awards contribution credit, name the service, witness, issuer, benefit and quantity. Use the existing record of deeds and finite benefits where the recognition has that character. Check actual stock or an actual booking before spending the right. A shortage can leave an obligation open for next week.

```python
from living_wuxia.red_eaves import red_eaves, breakfast

c = red_eaves()
k = c.karma
k.record("cart", "watch", "Carry the cracked rice bin inside.", place="court",
         intention="Save the grain from the rain.")
k.award("meals", "cart", "watch", by="The kitchen steward who saw the move",
        benefit="One extra bowl for a guest", uses=2)
c.advance(10)
breakfast(c)
if c.harvest.available("rice") and k.merit("meals").remaining:
    c.harvest.use("rice", 1, reason="Chen brings a late traveller to the kitchen.")
    k.draw("meals", "watch", 1, reason="The cook hands over a bowl.")
assert c.harvest.available("rice") == 9
assert k.merit("meals").remaining == 1
```

For a more complex provision, follow the water in a spirit bath. A gardener diverts a spring to young trees. An artisan must maintain a screen upstream of four pools. A physician changes the required temperature for a particular person. A household farther up the slope has older rights to the channel. Start with the actual flow and claims in [geography](../rules/phase-02.txt), then identify which pools still do what the patient needs. Give the investigator distinguishable signs of a cold treatment, an empty channel, a blocked screen and a stolen draw.


## XI.9 · The chime still rings

The Hall of Small Bells keeps the mist routes audible. Fang thinks a brass fitting is broken. Ash has two replacements and a mule. The annual agreement covers inspection and replacement. The shepherd does something more useful than arguing with the village steward. She asks Ash to walk downhill with the goats.

Before an assignment, write down who asked, their understanding of the fault, those affected, provisions, expected conduct, risk, custody of discoveries and the test of fulfilment. For a standing duty name the obligation already attached to every participant's role. For voluntary work use the client's and party's assent to the exact brief. Give people a chance to ask about expenses, injury, whether they can bring a local guide and who pays for time beyond the old agreement.

```python
from living_wuxia.small_bells import small_bells, inspect, broaden

c = small_bells()
inspect(c)
assert c.now == 12
j = c.commissions
assert j.get("chime").work[0].witnesses == ("junior", "shepherd")
assert not c.known("client", "echo")
a = c.atlas
a.travel("junior", a.plan("ledge", "ridge", actor="junior").legs[0])
j.report("chime", "junior", "client", via="Ash beside the chime",
         account="The pin turns. The loudest note leads to the cliff.")
new = broaden(c)
for who in ("client", "junior"):
    c.social.answer("second", who, "accept")
j.amend("chime", new, by="maker", agreement="second",
        reason="Fang has authority to lend the second bell.")
assert len(j.get("chime").warrants) == 2
assert j.get("chime").warrants[0].duty == "inspect the wind chime"
```

The quarry changed the sound. The old chime still works. The wider job asks for a second bell and a safe test in mist in both directions. Perhaps a landholder will refuse a new post. Perhaps the village would prefer to hang a guide rope until the quarry finishes. The keeper can follow another solution, including a client who refuses additional expense. A junior who takes an unauthorised risk might still save lives.

```python
from living_wuxia.small_bells import small_bells, inspect

c = small_bells()
inspect(c)
j = c.commissions
j.report("chime", "junior", "maker", via="A runner returning from the pass",
         account="The pin turns freely.")
j.close("chime", by="maker", outcome="Inspection paid",
        judgement="Pay the fitting fee. Reserve judgement on the route.",
        verified=("The fitting is intact.",))
j.report("chime", "shepherd", "maker", via="Zhi at the next meeting",
         account="The new echo drew two travellers over the low wall. Ash caught them.")
assert len(j.get("chime").reports) == 2
assert j.get("chime").verified == ("The fitting is intact.",)
assert not c.known("client", "chime")
```

The second example assumes the runner and later meeting have happened in play. Add elapsed time and travel when running those scenes. A report records delivery, the named source and the recipient's account. A later report can contradict the original judgement. Record a new hearing if anyone reopens the question. Do not put the rescue into the keeper's record of actual events solely because Zhi said it happened.

## XI.10 · The Gathering of Spare Hands

Pairs from different schools carry a paper pavilion through Willow Ford. Sun carries out, Heron carries back. The other pair tries to take a ribbon. A tear loses the crossing for the pair responsible even if it got the ribbon. Hands, footwork and the poles are allowed. Direct strikes and weapons are forbidden. The bathhouse tends falls. An open palm offers surrender. Give the players those terms before they enter.

In heavy rain, the lightest bearer can be the best person to detect the roof sagging. A powerful swordswoman may have to decide whether to preserve the paper, trust her partner with the ribbon or reveal a movement her uncle told her to keep private. Play the attempts and opposition first. Use a ruling when the outcome is established.

```python
from living_wuxia.spare_hands import spare_hands, passage, invite

c = spare_hands()
c.bouts.answer("pavilion", "blade", "accept")
c.bouts.start("pavilion", position="Below the willows")
passage(c, ribbon_taken=True, detail="Heron takes the ribbon. The porter cups the roof.",
        scout=True)
c.advance(8)
passage(c, ribbon_taken=True, torn_by="blade", detail="A sleeve tears the return roof.")
assert c.bouts.get("pavilion").winner == "cousin"
assert c.institutions.decision("sashes").result == "Heron"
invite(c, "porter", reason="Kept a hand under the sagging paper.")
assert not c.social.agreed("escort")
```

The example gives both pairs eight local minutes of rest. On the return, Sun took the ribbon but tore the pavilion. Heron earns the sashes. A scout who saw the outward crossing wants the losing porter for a job carrying a glass passenger. The host can still have doubts about a mixed pair representing a single neighbourhood. A crowd can keep arguing over the cousins for months.

To create another meet, begin with the host's purpose. At an alchemy meet a magistrate might furnish one excellent batch of ingredients and one basket of winter sweepings. Ask whether the prize is for the finest single dose or reliable medicine for fifty households. A healer can lose a purity trial and gain the district contract. For a beast contest give the animal a stake, an opportunity to decline and a means of communicating discomfort. Publish the right to reconsider a result, the point at which the next draw becomes final and the treatment owed to entrants who withdraw.

## XI.11 and XI.14 · Who owns the three steps?

The House of Falling Chestnuts sings of a cavalry column routed by wooden poles. The account keeper can show three years of payments to horse breeders. Both can be true. Today the groom Yan stands accused of teaching the reserved turn at a fair. The breeders say they taught Yan three steps long before the school opened its new yard. The school's diagram adds a fourth turn with a pole.

Ask for the disputed movement, the oldest teacher who can show it, the actual promise about teaching and the witness who saw the fair. Give the pupil the accusation as it is delivered. Keep any private pressure on the account keeper out of the pupil's opening. At ten Da can hear the parties. She has forty-five minutes before she leaves the stable.

```python
from living_wuxia.falling_chestnuts import falling_chestnuts, read_book, ruling

c = falling_chestnuts()
assert c.martial.lineage("pole") == ("dance", "pole")
assert c.martial.mastery("pupil", "dance") == "Skilled"
assert c.martial.mastery("pupil", "pole") is None
c.advance(60)
read_book(c)
decision = ruling(c, uphold=False)
assert len(decision.evidence) == 2
assert decision.carried_out is None
assert "Three years of horse hire" not in str(c.known("pupil"))
```

Da can find for Yan, accept a poor allegation under pressure or seek another hearing. She can recommend removal. Xu controls dismissal. A public correction needs someone to change the notice and someone to read it. A notice in the courtyard may never reach the fair. A guard ordered to damage someone's cultivation would need an actual means, opportunity and willingness. Resolve any resistance under the relevant [martial](phase-05.md), [anatomical](phase-06.md) and [supernatural](phase-09.md) rules before changing a body.

```python
from living_wuxia.falling_chestnuts import falling_chestnuts, ruling

c = falling_chestnuts()
c.advance(60)
ruling(c, uphold=True)
i = c.institutions
assert "pupil" in i.members("house")
i.leave("house", "pupil", "outer", by="head", reason="Xu accepts Da's recommendation.",
        surviving=("Return the stable key.", "Keep the old diagram private."))
i.implement("fair", by="head", outcome="Xu removes Yan from the outer roll.")
assert "pupil" not in i.members("house")
assert c.martial.mastery("pupil", "dance") == "Skilled"
```

Use the same care for a voluntary departure. Which rooms must be vacated, who is owed a tool and whose dependants are still eating at the kitchen? A line in the record about a surviving obligation reminds the keeper to follow it. It does not release a separate oath or transfer a gift. Close those through the service that owns them.

### Dividing the yard

In another history the hearing leads the parties to negotiate an independent school. Su can lend the stable, Hai can teach and Yan can demonstrate the public dance. Before using this continuation, settle whether the existing head accepts the division and whether the sixteen remaining pots cover the old promises.

```python
from living_wuxia.falling_chestnuts import falling_chestnuts, break_away

c = falling_chestnuts()
for person in ("pupil", "teacher"):
    c.social.answer("school", person, "accept")
break_away(c)
i = c.institutions
assert i.history("house")[-1].related == "stable"
assert i.members("stable") == {"teacher", "pupil"}
assert not i.has("house", "teacher", "teach")
assert i.has("stable", "teacher", "teach")
assert c.harvest.available("nuts") == 16
assert c.harvest.available("share") == 4
```

This division has ground, teaching, actual people and twenty pots accounted for. The old school now lacks an instructor for an autumn column. The two yards still share a funeral. On a later visit the player might find two banners hanging on the same beam. Yan could be teaching the stable children how to calm a horse while waiting for an invitation to demonstrate the fourth step.

For reform, union, schism, dispersal or dissolution, record the changed charter and concrete effects. A union or split has a named counterpart. Move the actual people, grain, copies, appointments and claims according to the agreement. Dissolution closes the remaining roles. Previously earned skills, obligations, family property and creditor claims have their own histories. A living branch can earn a new name. A dispersed lineage can survive in a lullaby or a harbour drill long after anyone remembers the original gate.

## XI.12 and XI.13 · One estate, several hands

### The Duan orchards

The cliffs meet at dawn. The peach terraces are on the other side. The heir owns the land. A foster sister can settle the cliff spirits with a song. A distant aunt owns the bridges. A cousin has the treasury. The steward can hand over the fruit. The mourning seat is vacant. Bai lent the family's workers' savings after the fire and has come to collect on their behalf.

| Question | Evidence | What still needs a decision |
|---|---|---|
| Who belongs to the line? | The name book recognises the eldest son and the foster daughter. | Another branch can dispute its own recognition. |
| Who can open the crossing? | The song keeper has demonstrated the method and must be able to sing here. | The spirits must respond and the bridge must be available. |
| Who can receive the fruit? | Bai has the crews' authority and a deed for twelve baskets. | Someone must cross before the fruit spoils. |
| Who owes the carpenters? | The bridge ledger and promised rents survive the matriarch. | Paying the crews leaves a separate timber bill. |
| Who should lead the funeral? | The rite holder has died and the will left the seat open. | The family can choose a caretaker without moving the land. |

```python
from living_wuxia.duan_orchards import duan_orchards, cross_at_dawn, repay

c = duan_orchards()
h = c.households
assert h.holder("duan", "land") == "heir"
assert h.holder("duan", "bridges") == "aunt"
assert h.holder("duan", "rites") is None
for who in ("sister", "worker", "heir"):
    c.social.answer("cross", who, "accept")
cross_at_dawn(c)
assert c.atlas.position("worker") == "terrace"
assert repay(c, 4, receipt="part").remaining == 8
assert repay(c, 8, receipt="last").remaining == 0
assert h.unpaid("duan") == ("repairs",)
```

This example assumes the song is heard, the spirits admit the crossing and the bridge arrangement remains in force. It admits one traveller. Bai actually goes. The workers' loan is older than the picking. A fresh allocation of the agreed crop to the recognised receiver can settle part or all of it. A sale before the pledge, a seizure, an already used receipt or a split from baskets already counted cannot pay it again. Claims for other kinds of goods need actual delivery evidence supplied by the keeper. A declaration of succession moves only the named interests.

```python
from living_wuxia.duan_orchards import duan_orchards

c = duan_orchards()
c.advance(120)
assert c.harvest.balance("first").spoiled == 12
assert c.households.claim("winter").remaining == 12
c.households.divide("duan", {"rites": "sister"}, evidence="Both branches ask Qiao to mourn.")
assert c.households.holder("duan", "land") == "heir"
assert c.households.holder("duan", "rites") == "sister"
```

Ask Bai whether the crews will accept seedlings in place of a failed harvest. The cousin's overseas plan could become a genuine offer or a way to avoid an old debt. Someone must still care for the cliff spirits. Teaching a second singer takes a willing teacher, a learner, a method and a test of what the spirits accept. A court could make the song public without achieving any of those things.

### At the Summer Loom

Gu can wake the shuttle. Wei reads a language from a vanished court. The family needs silk to feed apprentices. A surveyor proposes marriage aboard a boat that returns each summer. Ask Wei what she is willing to offer while the four bolts are still hers. Her cousin's right to teach in the school, the family blood key, personal ownership and the ability to translate are independent.

```python
from living_wuxia.summer_silk import summer_silk, hear_shuttle, wedding

c = summer_silk()
hear_shuttle(c)
assert "shelter" in c.known("reader", "shuttle")[-1].statement
assert "syllables" in c.known("cousin", "shuttle")[-1].statement
before = c.social.standing("reader", "pilot")
c.social.answer("boat", "reader", "accept")
wedding(c)
assert c.households.holder("mu", "dowry") == "reader"
assert c.institutions.has("school", "cousin", "teach")
assert c.social.standing("reader", "pilot") == before
assert c.atlas.position("reader") == "loft"
```

For another match, name the prospective spouses, residence and succession in `households.marriage_terms`. Put that wording in the proposal's consequences and bind the negotiation to it before collecting answers. The proposal can include family sponsors where their approval matters. Both partners must answer for themselves. A changed answer matters until the ceremony. An accepted employment offer cannot stand in for this question. If relatives exert pressure, give them actual leverage and let the player respond. A ceremony cannot decide private affection, move a boat, transfer the dowry or compel the other bank to recognise a child.

## XI.17 · The Western Room discovers a new interval

Reed has a lamp, a tablet and a problem. Every third step in an old direction verse scuffs twice. Shi thinks the wood moved. A visiting musician is still in the yard. Uncle Ban has the winter pay books out. Sui has found a screen small enough to carry.

Settle the history before the inquiry. In this version the old guides worked in pairs. One dimmed a lamp at a particular interval behind the other. The split mulberry has also grown across the route. Let each approach earn the evidence it can actually provide.

| Route into the question | What can be learned | What remains open |
|---|---|---|
| Listen with the musician | Two people breathe and shift their weight differently. | Why did the second person follow? |
| Read the wage book | One verse fee, two walking wages and two different marks. | What did each person carry? |
| Try an ordinary screen | The false fork moves when the wick is shaded. | Can a party get past the new root? |
| Shade after the root on the bearer’s exhale | A litter can cross the near fork under these conditions. | Will a different pair repeat it? Would a lone guide need another method? |

```python
from living_wuxia.western_room import western_room, consult, walk_interval, offer_copy

c = western_room()
consult(c, "musician")
consult(c, "reader")
c.social.answer("pair", "reed", "accept")
assert not walk_interval(c, follow_breath=False).success
c.advance(15)
assert walk_interval(c, follow_breath=True).success
assert c.discoveries.lineage("breath") == ("screen", "breath")
sheet = offer_copy(c)
assert "Silver Mouth" in sheet.statement and "Uncle Ban" in sheet.statement
assert not c.known("tutor", "interval")
c.letters.deliver("sheet", ("tutor",))
assert c.known("tutor", "interval")
assert not c.known("xiong", "interval")
```

The keeper can allow an independent discovery without consulting either expert. Credit on the first copy follows the evidence Reed actually received. Try delivering the sheet to a different reader. Deciding to publish a written account, understanding the interval, repeating a crossing and receiving permission to teach it are distinct events. A retired guide may point to an old route that still works on level ground and refuse to let anyone call her teacher a fool.

A useful next experiment is to exchange the positions of the partners, change the wind and repeat the near fork with an unfamiliar litter. Keep the old trial. Record a new variation under [discoveries](phase-08.md) with the appropriate materials and compact, then test the actual technique through [Phase IX](phase-09.md) if it changes a law or needs an active working. Keep a successful local demonstration within its tested scope. One better interval for a pair provides no proof of safe solo work on the winter roads.

## Returning after a long absence

Choose one familiar place, one unfinished obligation and one person's changed plans. Check who holds a role now, which powers are usable, what the last witness actually reported and what a visitor can see. Show a physical change before reciting the school's history. The painted litter has wheels now. The person selling buns is wearing a guide's lamp. The old two-person verse is still sung by the children who carry the smallest shrine.

A private save upgrades to `lw-11` when an institution, admission, roster, commission or household event is first recorded. Earlier journals keep their format when simply opened and saved. A continuation from the western terrace can give the retired god a school while the warning remains with the new office holder.

```python
from living_wuxia import Chronicle, Institution
from living_wuxia.western_terrace import western_terrace, retire

raw = western_terrace().dumps()
c = Chronicle.loads(raw)
assert c.dumps() == raw
c.social.answer("watch", "cobbler", "accept")
c.advance(720)
retire(c)
c.institutions.found("shoes", Institution(
    "The Two Soles", "A cobbler's yard", "steps", "Train the post runners to patch a heel.",
    "The family supplies leather.", "Children on the western steps", "Dance in the new shoes.",
), founder="cobbler", reason="Old Ji takes a pupil.", powers=("teach",))
later = Chronicle.loads(c.dumps())
assert later.institutions.has("shoes", "cobbler", "teach")
assert later.heaven.holder("paths") == "deputy"
assert not later.heaven.powers("cobbler", "steps")
```

Keep journals private. Show the player an actual account, the terms someone put in front of them or a judgement they heard. A role, a secret motive, a rival application and the best possible staffing arrangement are different kinds of knowledge.

The tests cover repeatable consequences under named assumptions. For campaign balance, watch how long meaningful vacancies stay closed, whether a poor or unusual applicant can discover another route and whether an improved method changes daily life after the discoverer leaves. Let a recovery, a loyal rival or an unexpectedly happy household last as long as its support does.
