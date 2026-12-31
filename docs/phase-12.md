# Phase XII · Economy, professions, industry and Free Creation

Iron Shen turns the old sword over. She puts a thumb to the mouth of its sheath, works it once and sets the blade down on the counter between you.

“Four hundred and eighty. I can count it out before the boat goes.”

Behind her a little girl is carefully painting a price on a strip of wood. Seven hundred. The girl gives you a startled look and puts the strip behind her back.

Start with `python3 -m living_wuxia --trade sword`. The [sixteen openings](../README.md) each show one person's information. Read [the complete nineteen sections](../rules/phase-12.txt) alongside [original sections 24–28 and 35](../rules/core.txt). **Keeper information follows.** Each Python example starts independently. When actually playing, continue from the group's current journal. The opening above adds the girl and her price tag as an optional complication. What Xu overhears beyond the printed offer is yours to establish.

## Review of depth, originality and balance

| Question | What to try | Evidence that the world held together |
|---|---|---|
| Can one person make a living here? | Lose five days to rain. | The porter can meet part of an obligation, seek a smaller job, borrow or ask for time. His child still has a suggestion of her own. |
| Is the market local? | Find a buyer for yesterday’s sword before the ferry leaves. | The replacement price, the price on the wall and the money Shen can count out today differ for reasons Xu can discover. |
| What does training change? | Ask a buckle smith to work with an antler from a beast that still answers its keeper. | A practised hand can fasten the strap. The herder has something to teach about the hole. |
| Can a maker learn from a failure? | Let the geese linger for an hour. | Three people gain distinct evidence. The bathhouse still needs a screen. Someone across town buys effects by the hour. |
| Where is the cultivation in the economy? | Buy four nights of light, one cold breath or one more dawn of song. | The value follows an effect somebody can actually use. An empty shell, a warm pear and a silent cup each have another possible use. |
| Can a discovery change an industry? | Pay a singer to work on cold clay. | Cup manufacture and singing can now be scheduled apart. Credit, bargaining power and competition change with them. |
| Does superior execution copy authority? | Make ten perfect pairs for a theatre. | They can win ten contracts for sound. The single old oath still has a particular listener, even if she agrees to extend it. |

The most revealing question in testing was **what can change hands this afternoon?** It exposes an uncollected wage, a missing delivery, a promise made on another calendar or a skilled collaborator whose contribution the buyer cannot see. Resolve that question promptly for normal purchases. Spend table time where a decision changes somebody’s future.

## XII.1–2 · A day’s pay, the kitchen and a debt

At White Ox Landing the crossing costs two copper each way. Yi can carry a parcel up the hill for three. If he must cross and return at his own expense, the customer’s urgent errand costs him a coin. Put the boatman in the conversation. Perhaps the parcel is for his mother. A favour on the return journey can matter more than a higher wage. If Yi is already going home across the water, the calculation changes again.

Keep the full Willowwake price list in the chapter. It belongs to **this reach in a settled season**. Take a minute at the start of a new town to give it a different shape. At the charcoal terraces, for example, a worker keeps a measure of fuel on payday. A cheap room there might cost more in walking time than the one over the landing. At a monastery on a windless lake the mat can be free, the evening in the boat compulsory, and the only spare oar in the hands of a visiting enemy. Establish which of those facts is common knowledge.

The opening `wages` begins at month end. Twenty paid days at forty produce eight hundred. The ninety daily portions cost 180, the room another 180, vegetables and fuel another 180 and small expenses fifty. Six hundred and fifty covers all of that and a debt of sixty. Fifteen paid days bring in six hundred. Lou may accept ten today and wait for the rest.

```python
from living_wuxia.rain_wages import rain_wages

c = rain_wages()
assert c.markets.balance("pot") - c.households.claim("roof").remaining == -50
assert c.markets.pay_claim("roof", 10, "Lou gives Yi a signed tally.") == 50
assert c.markets.balance("pot") == 0

good = rain_wages(days=20)
assert good.markets.pay_claim("roof", 60, "Paid after the last boat.") == 0
assert good.markets.balance("pot") == 150
```

The minus fifty measures the gap. The purse still contains ten spendable coins at the decision. Do not automatically use them to settle the roof. Little Plum may need shoes before a long errand. If Lou accepts two mornings of help in satisfaction, let her name the work, settle the agreed value on the household claim with evidence and leave the purse alone. If a daughter lodges with her teacher for half a season, count the actual bowls eaten at home. An empty bed can still be under lease.

**A question for a long retreat.** Who can open the chest? A retreat can leave a house solvent and its members unable to buy supper. Decide before the doors close whether the pot is in Tan's keeping, whether Yi signed an instruction for Lou and how long it will take an urgent message to reach him. Run quiet months by totals. Stop at the first change that someone could reasonably have noticed and acted upon.

### Price, purchase and change

Use `services.quote` when a character asks. Use `markets.buy` once a local sale is agreed. It checks the offer, hours, provider, quantity and copper actually on hand. The following errand is a single purchase. Routine goods can remain in the narration. A limited stock can be tied to an actual lot as in the silk example.

```python
from living_wuxia.rain_wages import rain_wages

c = rain_wages()
c.markets.pay("pot", "plum", 3, "Tan sends Plum for breakfast.")
assert c.services.quote("bread", 3).total == 3
assert c.markets.buy("bread", "plum", "aunt", 3) == 3
assert c.markets.balance("plum") == 0
```

Use whole coppers as the local bookkeeping unit. A cord groups one hundred coins. A stamped bar covers a thousand here when a counter accepts its weight. Someone carrying one bar can be rich and still have no way to pay for a cake. Keep an exceptional coin, bar or voucher as a `Ware` while its physical identity matters. A broker with the ready money can give 990 for the bar. The ten is already in the difference. Avoid entering another thousand when the same bar moves.

```python
from living_wuxia import Ware
from living_wuxia.rain_wages import rain_wages

c = rain_wages()
m = c.markets
m.fund("aunt", 990, "Lou opens the exchange chest.")
m.register("bar", Ware("South stamp", "Full weight", "landing", "ama", "ama"),
           "Tan brings the bar from the dyers’ pension box.")
m.sell("bar", "ama", "aunt", 990, "Lou accepts the stamp and supplies change.")
assert m.ware("bar").owner == "aunt"
assert m.balance("ama") == 990
```

`fund` establishes a starting balance or a genuine arrival from outside the accounts. Use `pay` to move existing funds. In `entries` a deposit temporarily takes money out of a bidder's hands. A released deposit returns the same amount. Account names may stand for a household, an individual or a shop. Record who was allowed to draw and by what means. A distant exchange of drafts needs a working route for settlement. A balance alone gives a courier no such authority.

## XII.16 · The sword and the last boat

Keep four figures straight. Nine hundred buys a dependable new sword with a sheath. Seven hundred is Shen's hope for this one after restoration. Six hundred and twenty is a purchase price that would leave nothing for taking the risk. Four hundred and eighty is her cash offer. The strip in the girl's hands can be genuine without proving that Shen has a customer.

| Choice | When the traveller gets paid | Who has the blade | What Shen has at stake |
|---|---|---|---|
| Take cash | 480 now | Shen owns it | 480 plus 80 for work. At 700 her margin is 140 before overhead. |
| Consign | 560 on a 700 sale | Shen holds it for Xu | 80 paid out in advance, recovered on sale with a fee of 60. She bears the loss if it hangs unsold under these terms. |
| Take the road | No sale | Xu | No outlay. Tomorrow's escort may have another customer. |

**The cash problem.** Shen has 520 available today. The purchase leaves forty. She needs another forty to pay the finisher in full. The following continuation gives her a willing lender. Waiting for another customer, doing some of the work herself or arranging supplier credit are equally possible. The margin measures a successful sale. It gives her no extra spending money at the counter.

```python
from living_wuxia import TradeNote
from living_wuxia.swollen_sheath import swollen_sheath

c = swollen_sheath()
m = c.markets
m.sell("reed", "traveller", "smith", 480, "Xu catches the boat.")
assert m.balance("smith") == 40
m.fund("uncle", 40, "The stencil cutter's spare cash.")
m.advance("bridge", TradeNote("uncle", "smith", 40, 40, "reach", 2880,
                              "Return the coins on the second day.", loan=True))
m.pay("smith", "finisher", 80, "Sheath and finishing")
c.advance(120)
m.mend("reed", "smith", "Sound sheath and clean edge", "The finisher returns.")
m.sell("reed", "smith", "guard", 700, "Yan takes the blade after inspection.")
m.settle("bridge", 40, "Shen returns her uncle's coins.")
assert m.balance("smith") - 520 == 140
```

The other route puts the sword on the wall. Shen can finish it today, since Xu has taken no cash from her. If Xu leaves town, settle in the agreed way. A traveller who cannot collect might need a courier, a trusted relative or a new agreement. The example assumes an immediate credit available at this bench on sale. Whether Xu has heard that it sold remains a separate question.

```python
from living_wuxia.swollen_sheath import swollen_sheath, display

c = swollen_sheath()
display(c)
m = c.markets
assert m.balance("traveller") == 0 and m.ware("reed").holder == "smith"
assert m.ware("reed").owner == "traveller" and m.balance("smith") == 440
assert m.sell("reed", "smith", "guard", 700, "Yan accepts the new sheath.") == 560
assert m.balance("smith") == 580
```

If nobody comes, `unsold` requires the actual owner to collect. A lower floor would require fresh instructions. Close the old listing and agree the new one, accounting for any costs already spent. If the shop recovers its costs only from a successful sale, include an earlier expense just once. Changing a figure on a tag can provoke an argument over whether Shen was authorised to do it. Let the shop assistant be wrong.

For an item that travels, resolve its weight and permission with the journey. Immediately after each `atlas.travel` leg or explicit `atlas.locate`, use `markets.carry` for each declared item in the owner's load. Its previous location must match the start. Goods left behind stay at the old shop. An item on the wall cannot serve as the traveller's weapon on the road.

## XII.3 · How much light is left?

In `lamp`, Gu can turn three full pale stones into 720 after inspection. At three hundred apiece, that purse buys back two with 120 left. A pilot returning after dark may consider that a poor exchange. Let a player ask how many lamps the house standard actually lit. A stone might work beautifully under a hood, spit in a rapid discharge array or be valuable to a carver for the pattern left in its shell.

```python
from living_wuxia.river_lamps import river_lamps

c = river_lamps()
c.advance(4 * 1440)
m = c.markets
assert m.drain("bow", "boat", 4, "One tested lamp through four nights") == 6
m.sell("bow", "boat", "tester", 135, "Lu retests the partially spent stone.")
assert m.ware("bow").stone.charge == 6
assert m.balance("boat") == 135 and m.balance("tester") == 585
```

The partial offer follows Lu's inspection. A ten-night stone with six nights left need not fetch six tenths of the full price. A crack may force Lu to supply a different cradle and honour a warranty. Conversely an old river stone with a dead lamp core might hold a beautiful image of a vanished bridge. Price the use the buyer can verify. Decide whether showing it in public would tell the wrong people where Gu has been fishing.

**Above the yard.** A sect offers a heat pearl for the right to occupy a cool cave twice each winter. The cave family has promised one winter to the keeper of an injured thunderbird. The sect has somewhere to store the pearl, but the family has no cradle. A potter offers cradle time in exchange for firing funeral tiles. Ask which promises have to survive a change of abbot. Link an actual proposal, cave booking, household claim or oath to each consequential promise. Leave a party free to value a winter with the bird more than every workshop's offer combined.


## XII.4 · Silk that took the rain

The factor's first problem is deciding what to show Deng. Two lengths have the same faint brown line across the fold. At the inn that looks like dirt. On a paper emperor's robe the line might pass for the bank of a river. Deng would prefer nobody to know what he is making. Play the conversation if Lin cares about the reason. Otherwise let an ordinary sale proceed.

The escort manifest follows twenty bolts out of Mulberry Steps. A wet landing changes two entries. The delivered goods enter the stall as two counted lots matching the receipt. Once counted in, the spent manifest remains evidence of transport. It cannot supply another twenty bolts. The price of the cargo was 1,600. Carriage added sixty, wrapping and handling forty and the stall another twenty.

```python
from living_wuxia.wet_silk import wet_silk

c = wet_silk()
m = c.markets
m.buy("dry", "buyer", "factor", 18, stock="dry", share="inn")
assert m.balance("factor") - 1720 == 80 and c.harvest.available("stained") == 2
m.buy("stained", "liner", "factor", 2, stock="stained", share="lining")
assert m.balance("factor") - 1720 == 170
assert c.harvest.available("lining") == 2
```

Dry weather and twenty real buyers at one hundred would leave 280. If Lin keeps the wet pair for a lining, eighty is the change in cash. The new clothing and any subsequent receipts belong to the next undertaking. Use `bind_stock` when a shop quote names a finite lot. Subsequent purchases require a new share for the purchaser. Changing the local quote can signal scarcity to anyone who asks the shop. It does not carry news upstream.

**A second season.** Lin hires a maker of rain-thread bronze to set a fine rim along each tarpaulin. It draws the mist into beads when the metal cools. On the outward deck the rim empties over the gunwale. In the inn's storeroom the same rim hangs over a stack of letters. Decide where the water actually falls. Let the crew notice the droplets and improvise. If this solves rain damage regularly, reward the gain. A wrapping guild might hire the inventor, start a repair trade, refuse bronze at the common warehouse or bid to buy a drawing. Check what the inn still needs before repeating the first sale.

## XII.5 · A promise, a bid and a claim to a name

A merchant ordering six lamps for 900 can advance 600. Half a shipment later, a missing lamp, a failed seal and a broken handle might call for three different responses. Decide which losses the maker accepted. A count of accepted lamps matters only to the extent the actual terms make it matter. The following ending assumes all six meet the brief.

```python
from living_wuxia import Chronicle, TradeNote

c = Chronicle()
c.add_world("coast")
m = c.markets
m.fund("merchant", 900, "Lamp fund")
m.advance("lamps", TradeNote("merchant", "refiner", 600, 900, "coast", 4320,
                             "Six working lamps. Repair rejects before payment."))
assert m.outstanding("lamps") == 300
m.settle("lamps", 300, "Six accepted.")
assert m.balance("refiner") == 900 and m.outstanding("lamps") == 0
```

For credit, `loan=True` makes the recipient of the advance the debtor for the promised return. Enter the agreed total once. Security, recourse, a guarantor and circumstances for extension belong to the note. `due_now` uses the named calendar. The creditor can assign an outstanding obligation after the keeper establishes recognition by the debtor. A person may deny the new seal, pay a portion in copper, contest a date or ask a court to decide. Describe the authority and reach of anyone trying to seize a pledged furnace. A deadline never walks into a shop and carries it off.

At Dry Moon, a clerk accepts folded slips and lifted paddles. The visible offer is for an intact jar whose lid must stay shut during inspection. Lord Chai values the glaze. Wen would break the seal before the lamps are lit. Only Hua has compared the four crescents to her grandmother's drawing. Play her as a person with choices. She can stop the sale, buy in secret, ask to copy the inscription or decide that the sick need the contents more.

```python
from living_wuxia.mourning_jar import mourning_jar

c = mourning_jar()
m = c.markets
m.bid("moon", "healer", 280, 290, "Wen lifts the white paddle.")
assert m.balance("healer") == 290
m.sell("moon", "clerk", "healer", 280, "The family recognises Luo’s warrant.")
assert (m.balance("healer"), m.balance("collector"), m.balance("owner")) == (50, 400, 260)
assert m.balance("clerk") == 20
```

The deposit comes out once. Raising a bid replaces the bidder's previous slip. A winning bidder must still be present and able to settle. A tie needs a decision under the announced terms. If a claim interrupts the sale, leave it open while the clerk investigates or return the jar and release the deposits. The clerk cannot replace a lid under active bids. Keep private ceilings out of the opening. A rival can infer confidence from the steadiness of a hand and still be wrong.

**Behind the public room.** A widow takes Wen to a man who will open a sealed jar in a room without a reflection. His price is a written name. Establish whose name, what a copy would reveal, how he intends to prevent an echo and whether he can actually do it. Information brokers can deliver an introduction through testimony or a letter. They may know nothing of the person behind the screen. Cultivators who can reach the room by other means still face the question of what evidence they leave behind.

## XII.6–7 · What can this worker do alone?

Song has delivered iron buckles to three caravans. At the neighbouring anvil the herder Tian can say a name into a cast antler and hear it come back in the thinner branch. A customer wants a harness that carries the call. Song knows which part of the iron will take the strain. Tian knows what will happen if the drill goes through the black seam. Ask who holds the piece and whether the player wants to risk the only spare tine.

```python
from living_wuxia.cast_antler import cast_antler, make_contact

c = cast_antler()
scope = make_contact(c)
assert (scope.mode, scope.mastery) == ("assisted", "Novice")
assert c.training.get("harness").spent == 15
assert not scope.practice().qualified
assert "apprentice" in c.people.specialists("iron buckles")
```

A useful `CraftLesson` names the skill, what the worker did, conditions, a result someone could recognise and the next uncertainty. The mode distinguishes `observed`, `assisted` and `independent`. Anyone can start in a trade the local guild has never heard of. Link a demonstration to a mentor or source. A worker who discovers the answer by breaking a practice piece should be able to say what the break revealed. A person who only watched cannot claim independent mastery from that observation.

`record` can refer to the latest time actually spent on a training course, a maker's finished project and a live commission involving that worker. If one afternoon teaches three things, charge the afternoon once. Several people can contribute to the same job. Distinct bodies belonging to one person cannot provide independent references for one another. Preserve the distinction between a reliable ability, the teacher's evaluation, a customer's word and permission to operate in a district.

A scoped assessment can use the existing martial mastery vocabulary for a particular technique. Record local progression in words that people here use. An apprentice who wins the use of a whole bellows at the Heron's Foot may be called a Second Fire. Elsewhere the same title may identify the person responsible for catching the shop's first sparks. Record who granted the title, its local duties and what a hiring master can ask its holder to show. `scope.practice()` supplies an entry for the specialist list. Publish it when the character actually undertakes that practice. A good worker can be unavailable, unwilling to travel or a dreadful teacher.

### The reef that moved

Foam's tide diary is a series of knots. Kuo's pole shows seven feet of water today. The grain boats draw eight. The funeral banner shows two stone mouths where the crew expected one. Treat the blind pilot, the merchant and the dyer as experts with different questions. Someone can be perfectly right about the old tide and perfectly wrong about today's safe channel.

```python
from living_wuxia.missing_reef import missing_reef, compare_depths

c = missing_reef()
entry = compare_depths(c)
assert len(c.known("pilot", "depth")) == 2
assert c.commissions.get("channel").work[-1].event == entry.lesson.result
assert not c.commissions.get("channel").outcome
```

A player might float marked gourds, walk out at low tide, borrow a beast's ears or suggest unloading part of the grain into small craft. Follow the means and their limits. A gourd follows surface water. A creature that senses the bottom may not measure clearance in boatmen's feet. Splitting the freight creates a second handling bill. An unusual solution that genuinely works should leave the pilot house with a method it can try in the next harbour.

### Work that can open its own story

| Occupation or partnership | Start where a choice matters | What could survive the job |
|---|---|---|
| A physician, poison master and stage carpenter | A touring troupe can judge height outdoors. Inside its new pavilion even the tightrope walker ducks on a level floor. | An account of where the effect starts, a safe way to rehearse, a dispute over who pays to alter the stage. |
| A spirit farmer and a keeper of ancestral statues | Seedlings thrive under the cracked foot of a statue. Moving the statue would expose a name chiselled out of the plinth. | A transplant trial, a new companion crop or a family that wants the foot left where it stands. |
| A sect administrator and an interpreter | A guest sword teacher will give one lesson for a hundred students. The shade holds fifty and the interpreter needs to see her hands. | Two shorter classes, a vocabulary of grip signs, a paid place for a child who knows both dialects. |
| An appraiser and a hunter of lost courts | The only clean impression of a court seal is on the back of a door still holding up a burial arch. | A rubbing, evidence of an heir, a salvage agreement or a promise to leave the door in place. |
| A funeral cook and an array maker | Everyone at a winter wake should taste a different remembered supper. A seat has been laid for someone who never came home. | A recipe that can travel, a household secret, an empty bowl that stays warm after the others go cold. |

## XII.18 · Three wild geese and the first independent order

Qiu saw Cheng's folding fans. She is willing to pay forty for a trial. Jia supplies paper and advice for twelve, Hu keeps three strokes dry for eight. The remaining twenty are Cheng's. At the first steaming a flock appears in a wedge. The smallest bird turns back. An hour later its tail is still visible. Half an hour is all the bath can spare.

```python
from living_wuxia.winter_geese import winter_geese

c = winter_geese()
assert c.creation.get("sample").finish.quality == 4
assert not c.creation.proven("sample")
assert c.markets.balance("painter") == 20
assert c.markets.outstanding("screen") == 60
assert c.harvest.lot("pith").quantity == 2
scope = c.professions.assess("painter", "steam composition", "independent",
    evidence=("flight",), reliable="Three birds at swatch scale.",
    limits="No trial yet across a fold.", mastery="Skilled")
c.people.set_practice("painter", scope.skill, scope.practice(available=True),
                      reason="Lady Tu watched the wet trial.")
c.professions.refer("flight", "client", "actor", via="Qiu at the bath door",
                    statement="I could count the geese from the doorway.")
assert len(c.known("actor", "flight")) == 1
```

If the player wants to save the trial, Jia has noticed how long the edges stay dark. Hu wants to interrupt the binding round a wing. A theatre buyer wants an image that lasts exactly one act. These are possibilities the keeper can bring into reach through questions, visits or a reference. Cheng does not learn the buyer's interests from the private record. An offer from the theatre would still leave Qiu's order to settle.

Suppose the bath has an old silk screen. Cheng suggests leaving the margin unbound. Qiu agrees to risk it. The keeper judges that the bare silk drains well, waits for a genuine wet trial and establishes a twenty-five minute disappearance. The following continuation includes the time, the test, both decisions and the final payment. If Qiu refuses, keep the screen and the contested balance in play.

```python
from living_wuxia.winter_geese import BRIEF, offer_screen, winter_geese
from living_wuxia import Design, Finish

c = winter_geese()
goals = (*BRIEF, "full size")
c.creation.plan("wings", "painter", Design(
    "A full screen with a damp margin left unbound", "client", goals,
    "The bare edge wicks water to the frame.", "The bath's old silk screen."))
c.advance(100)
c.creation.finish("wings", Finish("A silk flock", "Unbroken lines over the fold.", 3, "Uncommon"))
c.advance(25)
c.creation.test("wings", "Installed at the bath", met=goals,
                evidence="The last bird clears at the twenty-fifth minute.", witnesses=("client",))
offer_screen(c, "wings")
assert not c.social.agreed("delivery")
for who in ("painter", "client"):
    c.social.answer("delivery", who, "accept")
if c.social.agreed("delivery"):
    c.creation.give("wings", "client", "Accepted installation.")
    c.markets.settle("screen", 60, "Qiu paid for the finished screen.")
assert c.markets.balance("painter") == 80
assert c.markets.outstanding("screen") == 0
```

Cheng has eighty before any further costs. Jia has grounds for a different experiment with paper sizing. Hu might still have the best method for a theatrical curtain. Do not give Cheng their skills by association. When a later patron asks who found the cure for the fold, answer from the particular attempt and its witnesses.


## XII.8–11 · Free Creation at the bench

Start with the player's own words. If the idea is “a lamp that goes dark when someone forgets me”, keep that sentence. The maker may intend one person, every person or the last living witness. The difference only has to be resolved when somebody makes a design choice that depends on it. A talented inventor can know exactly what they want while being wrong about how to make it happen.

1. **Specify success in use.** Choose the audience or bearer, the smallest set of essentials that matter and any preferences. Phrase the tests precisely enough to distinguish a winter crossing from a summer demonstration. A simple carrying pole may need no record at all.
2. **Locate the cause.** Name the pattern, property, law, skill or relationship that does the work. A lake drawn from memory may teach a traveller the way. A lake that reflects the reader needs a means of seeing them. Ask what happens when the page gets wet.
3. **Find the means.** Check real tools, collaborators, time, rights, money and risks. A teacher may allow an experiment on a fallen twig and forbid it on the living tree. A pupil can bring wax, sketch the grain, practise on something cheaper or seek a different teacher.
4. **Play the uncertain decision.** Let the player respond to a vibration, a change in the glaze or a witness's warning. `apply` consumes the chosen units from a local harvest lot held by a participant. If the plan names a risk, `risked=True` records the decision to commit that stock. It does not decide the outcome. Use `abandon` for a ruined attempt and identify what can actually be salvaged.
5. **Judge what exists.** Give the finished result specific evidence. Record testing conditions, limitations, a mark and who was there. A test before finishing is useful model evidence. `proven` requires success on each essential on the current finished revision. A later failure reopens that part of the brief. If both wet and dry use are essential, name them separately. One general success can hide the wrong question.
6. **Follow the work.** Deliver, keep, publish, lend or sell it. A durable object normally follows its recorded carrier. `give` transfers physical custody at a meeting. `offer` enters a durable work in the market under the same key when the holder is entitled to sell. From then on its physical record follows the market. A listing takes it out of ordinary use. Decide the rights to the drawing, the name, the secret and any promised repairs separately.

### How the grade earns its name

| Quality | Evidence, illustrated with a beast keeper's gate latch |
|---|---|
| 1 · Rough | The gate stays shut if a keeper binds the handle after every use. A child can see where the metal buckled. |
| 2 · Serviceable | It holds through the night on a straight post. A keeper has to lift the gate after rain. |
| 3 · Sound | The ordinary keeper opens it in a glove, and it closes reliably against the animals' weight with normal care. |
| 4 · Excellent | A narrow slip lets grit fall through. The latch still closes quietly in the middle of the sand season. |
| 5 · Masterwork | Two opposing surfaces keep their balance as the post swells and settles. A keeper with one working finger can release it without waking the listening herd. |

A new condition may expose a design flaw in any row. If the herd learns to imitate a keeper's finger, all five designers have a new problem. Record inherent power independently. The regional vocabulary in `POWER` runs from Common through Primordial. It is optional. An ordinary gate made for an extinct species can be rarer than a shelf of spiritual locks. A lock that answers a god's true name might have terrible workmanship and a celestial buyer. A limping keeper who cannot reach the handle may quite reasonably prefer a wooden pin.

The result is a keeper's appraisal. Let a buyer inspect it, commission a demonstration, take a rival's word or notice the maker's signature. Send each observation through a personal account. Hidden capabilities remain private until something discloses them. A high grade carries no universal combat bonus, teaching permission or price multiplier.

### Aunt Wu and the third landing

Bind both palms in thick hush reed and Wu may lose the warning that the basket has clipped a stair. Bind the wrong part of the grip and the lower wrist catches at the turn. In `reed` a trial with straw leaves two stems intact. Wu knows exactly where she changes hands. The following choice uses her advice, leaves bare wood beneath two fingers and spends forty-five minutes on the fitting.

```python
from living_wuxia.hush_reed import hush_reed, fit

c = hush_reed()
assert c.harvest.available("reed") == 2
fit(c)
f = c.creation
assert f.proven("yoke") and c.harvest.balance("reed").used == 2
assert f.get("yoke").finish.quality == 3
f.offer("yoke", "A wren beside the thumb", "Dry and fitted", reason="Wu asks for a bill.")
c.markets.sell("yoke", "maker", "porter", 30, "Wu pays at the landing.")
assert f.get("yoke").holder == "porter"
assert c.markets.balance("porter") == 6
```

A second trip in the rain is worth playing if the first warning changes a decision. Show the damp grip turning beneath the thumb. Give Wu time to stop on the landing. Her whole livelihood depends on that shoulder. The maker can take responsibility, suggest a cover, negotiate a refund or ask whether Wu tied it differently.

```python
from dataclasses import replace
from living_wuxia.hush_reed import hush_reed, fit

c = hush_reed()
work = fit(c)
f = c.creation
f.test("yoke", "Wet descent", failed=("quiet the swing",),
       evidence="Cord turns on the left grip.", witnesses=("porter",))
assert not f.proven("yoke")
c.advance(35)
f.refit("yoke", "maker", replace(work.finish, result="Braided cover over the old reed"),
        reason="Fresh cord keeps the bare strip open.")
assert len(f.get("yoke").finishes) == 2 and not f.proven("yoke")
f.test("yoke", "Three loaded descents in rain", met=work.design.essentials,
       evidence="The grip stays put and Wu stops at the chipped stair.", witnesses=("porter",))
assert f.proven("yoke")
```

The yoke changes fatigue and feedback in the situations it was made for. It leaves the baskets heavy. A wide hand may miss the strip. A second maker can understand the principle without knowing the right spacing for a different porter. The next dry season may leave no intact reed for sale. Let the maker strip the cover, salvage the wood and choose an ordinary binding.

### Materials beyond the stockroom

Reuse the same process for a named crystal and a bale of ordinary cloth. A `Crop` can represent a counted recovery, delivery or gathering. Keep the real origin and the parties with claims in its fields. `Material` records what the particular portion does, its telltale signs, a way to ruin it, its position in this assembly, what remains and any other relevant qualities. A buckled bronze strip might still be suitable for melting. Only bring recovered stock back onto the books once, in its actual quantity and condition. A record describing an offcut does not itself make fresh stock.

Try **dusk tax receipts**. The hill office paints a stripe of sunset lacquer on each receipt. Hold the paper to the western sky at dusk and the previous evening's outline of the gate returns. The gate has been rebuilt twice. A collector recognises a missing tower in the colour on an old receipt. A restorer can fix the paper beautifully and overwrite that evidence in the last minute of daylight. A smuggler wants the blank part where the tower should be. Decide what the stripe actually remembered, who can reproduce that skyline and whether the date was painted before or after the repair.

The `receipt` opening puts Ru on the treasury porch five minutes before its eight minutes of direct evening light. Each lacquer dot keeps the last colour that fell on it. Together the dots preserve the profile of the skyline on the day the receipt was issued. The collector has offered to waive a second levy if Pei can establish that she paid before the third tower was built.

```python
from living_wuxia.sunset_receipt import mend_in_place, read_shadow, sunset_receipt

c = sunset_receipt()
c.advance(5)
mend_in_place(c, shaded=True)
read_shadow(c)
assert c.creation.proven("receipt")
assert c.known("mender", "skyline") and not c.known("collector", "skyline")
```

Try it again with the light falling directly on the paper. The seam can be equally fine and the old evidence irrecoverable. A mender who reads it first could still testify to the missing silhouette. Lei may insist on an independent witness. If Ru simply waits for the light to move on, the repair is safe and the next chance to see the shadow comes tomorrow. Ask where Pei can sleep tonight and who closes the treasury.

## XII.12 · The cold part of a meal

Let dinner be dinner. Three copper for noodles, a neighbour's invitation or somebody quietly giving up the last dumpling can be enough. The fire students' broth deserves a record because they want to distinguish two currents at the turn of the breath. Six pears arrived. Two are sweet and warm. The chef has four cold fruit and must decide how long to wait for an ice boat.

```python
from living_wuxia.frost_broth import frost_broth, cook

c = frost_broth()
batch = cook(c)
f = c.creation
assert batch.yield_count == 4 and c.harvest.available("dessert") == 2
assert f.concerns("broth", "chef") == ("missing fire breath",)
f.serve("broth", "wen", outcome="A sharp distraction at every turn.")
f.serve("broth", "xia", outcome="Xia hears the beat before it comes and keeps the currents apart.")
assert f.concerns("broth", "wen")
assert not f.servings("wen", active=True)
c.advance(c.reference_duration("terrace", 2))
assert len(f.servings("wen", active=True)) == 1
assert f.batch("broth").remaining == 2
```

On the terrace two local minutes pass per reference minute. The batch goes into effect after two local minutes and lasts sixteen for each diner. A concern includes missing traits, conflicts or earlier servings that have yet to run their course, including during onset. Decide what they mean for this particular body. If the player knowingly proceeds, `risked=True` records that the concern was addressed. Record the consequence through the appropriate body, channel, reserve or training service if it changes those facts. A useful interval to practise in gives the student no automatic advancement.

`prepare` fixes one yield against a limiting lot already committed to the project. Choose the number of portions one unit can support from the process, count losses and set shelf life in the finishing world's minutes. The clock starts at finishing, even if the keeper enters the yield later. This convention models a preparation that remains tied to its origin. For a cargo whose life changes with its shelf, use workshop freight instead. The two represent different goods. Avoid issuing the same four bowls through both.

```python
from living_wuxia.frost_broth import frost_broth, cook

c = frost_broth()
c.markets.fund("xia", 16, "Four students sent Xia with the meal purse.")
cook(c, chilled=True)
f = c.creation
expiry = f.batch("broth").expires
f.sell_batch("broth", "xia", 16, "Xia takes the whole pot.")
assert f.get("broth").holder == "xia" and f.batch("broth").expires == expiry
c.advance(c.reference_duration("terrace", 240))
assert c.reading("terrace") == expiry
```

At expiry the preparation has lost its intended effect. Decide whether the soup can be eaten for pleasure, used to flavour a plain pot, or must be discarded. An expired batch cannot be sold as an effective preparation. A failed pill might instead be an excellent indicator for a cracked furnace if the colour always appears at the point where a foreign flame enters. Ask what evidence would distinguish that discovery from a coincidence. A second batch made with another furnace is a different experiment.

## XII.13 and XII.19 · Which part holds the power?

Before dismantling an old work, inspect `supports` privately. Which line of writing, knot, living intelligence, active relationship or tension between parts sustains each function? Decide what the artisan can recognise. Offer a chance to stop at the first visible warning. In `clappers` a black stroke curls out of the splitting handle. Mistress Mei wants ten identical pairs. Jin has heard that an earlier carver could call a mountain with these boards. The root beneath the writing is keeper information.

```python
from living_wuxia.wooden_voices import wooden_voices, cut_copy

c = wooden_voices()
f = c.creation
for n in range(10):
    cut_copy(c, f"theatre {n}")
assert f.proven("theatre 9") and f.get("theatre 9").finish.quality == 5
assert f.supports("theatre 9") == ()
assert f.supports("left") == ("oath",)
f.activate("oath", "carver", ("left", "right"), target="listener",
           result="The mountain asks which bank the ferry will use.")
assert len(f.uses("oath")) == 1
```

One answer can itself be an adventure. The mountain may remember the channel that existed before there were ferries. Its promise is to listen. If the player proposes a new course, let the listener weigh the loss of her plum grove, the safety of the low fields and the interest of a carp spirit who has been very good company. If others cannot hear the mountain, convey the sound only to the appropriate bodies. Jin might simply say that a decision is still pending.

An informed carpenter can bind the handle and leave the inscription intact. If the mountain later accepts a graft, move the existing seat. The replacement now shares a dependency with the surviving right board. The old left board has provenance and the sound of fine timber. Its old appraisal remains a piece of history.

```python
from living_wuxia import Design, Finish
from living_wuxia.wooden_voices import wooden_voices

c = wooden_voices()
f = c.creation
f.refit("left", "carver", Finish("Silk-bound board", "Silk clear of the script", 4),
        preserve=("oath",), reason="Jin follows the grain around the root.")
f.plan("graft", "carver", Design("A fresh handle", "The ridge households",
       ("ring against the right board",), "Reverse the grain", "A windfallen branch"))
c.advance(90)
f.finish("graft", Finish("A white handle", "Even tone beside the old one", 3))
f.move("oath", "left", "graft", reason="Under the Plum takes root in the new wood.")
assert f.supports("left") == ()
assert f.link("oath").parts == ("graft", "right")
c.social.answer("hear", "listener", "withdraw")
assert not c.social.agreed("hear")
```

A refit must account for every affected link. Preserving one and severing another is possible. A transfer carries the existing expenditure forward. If the maker truly discovers how to duplicate a power, establish the new source, capacities, terms and costs. Ten petitions to the same listener still compete for her attention. Ten mountains that can each choose their own course for a river are a far more disruptive discovery. Let a real breakthrough change the world.

### A signal with a finite life

A formation can use the position of four lamps to direct light inward. Keep the individual lights distinct from the effect of their arrangement. On a shifted stair, decide whether the west lamp is missing, facing the wrong way or illuminating something new. A formation that cannot form its old square might become a useful line along a rescue path. A child who knows the stair by heart may recognise the false edge first.

The example below adds a one-use paper signal to the right clapper. Jin can release it without using the oath. The leaf needs a dry fold, a stroke of the thumb and one stored flash. The buyer can see the signal without knowing who inscribed it.

```python
from living_wuxia import Function
from living_wuxia.wooden_voices import wooden_voices

c = wooden_voices()
f = c.creation
f.bind("flare", Function("A flash caught by the shrine at noon", "Press the folded corner",
       "A pale line points to the ferry", "The boat crew", "One bend of the valley",
       "A single breath", "Cover with the palm", "Keep the paper dry", "Wet paper darkens"),
       ("right",), charges=1)
f.activate("flare", "carver", ("right",), target="ferry", result="The pilot changes banks.")
assert f.link("flare").charges == 0 and not f.uses("oath")
```

For an awakened instrument give the intelligence its own person, senses and means of refusal when the fiction warrants them. A shuttle can remember a weaver's rhythm and have no concept of her family crest. A new pattern might grow through months of practice. A living agreement can support a link only while the named parties assent. When another hand holds a necessary part, establish the actual access in play and record how it was obtained. The keeper resolves handling, geometry, permission, wear, countermeasures and any sustained effects. Call `activate` for the adjudicated application. Omit a charge count for genuinely continuing sources. Other costs still belong to their appropriate owner.


## XII.14 · A child wins in one move

Old Qiao retired from spear instruction with a courtyard full of chipped clay fish. One player places a line of fish. Another moves a wooden heron. The printed rule says to pass the last fish. Tuan lifts the bird over all five. Qiao may feel cheated, but which word on the page rules that out?

There are at least three good games here. A sliding heron teaches a beginner to see a gap. Allowing one fish to move after each slide makes a lesson in recovery. Letting the heron jump at a cost can make a race in which defenders judge what the opponent has left. Have the player try one with people who have never seen Qiao teach. Let those people argue, laugh or put the pieces away after one turn. A board that nobody chooses a second time gives the designer evidence too.

```python
from living_wuxia.clay_fish import clay_fish, draw

c = clay_fish()
draw(c)
assert not c.known("cutter", "game")
c.letters.deliver("two feet", ("cutter",))
assert c.letters.lineage("two feet") == ("leaf", "two feet")
assert "footprints" in c.known("cutter", "game")[0].statement
assert not c.creation.proven("game")
```

The drawing can reach the block cutter before Qiao sees it. The old rule still has readers. To make a new edition, settle who owns the blocks, who paid for the two drawings and whether a child's signature belongs beside the teacher's. Assess clarity, originality, accuracy and the physical copy separately. A beautiful sheet can carry a bad rule. The diagram above has yet to face an unfamiliar group. Even an excellent revision can leave the players poor at recognising a genuine gap in a moving spear line.

**Follow a downstream copy.** A porter brings the jumping rule to a cavalry household. The tutor pays for twelve wooden herons with weighted tails. Qiao receives a challenge addressed to the Flying Heron School, a school he has never heard of. Follow the particular edition and the people who carried it. A player can trace the nickname, sell an improved set, visit to learn the new game or ignore the letter. If the player chooses seclusion, the tutor can keep teaching it. Resolve whether it is still popular when the mountain doors reopen.

## XII.15 · The silent partner's week

A shop with enough hands for twelve lamp bodies, ten glazes and six tunings can complete six lamps in a week if the parts move between those stages in time. An extra tuner brings the ceiling to ten. Eight desks need lamps. The partner sells woven mats on an adjacent drying floor. A faster firing could spoil more in mats than the two extra sales are worth.

```python
from living_wuxia.lamp_yard import lamp_yard, lamp_week

c = lamp_yard()
w = c.workshops
assert w.get("lamps").capacity == 6
assert lamp_week(c, second=True).paid == 400
assert w.get("lamps").capacity == 10
assert w.stock("lamps") == 2 and w.blanks("lamps") == 2
assert c.markets.balance("yard") == 460
assert lamp_week(lamp_yard(), bad_firing=True).accepted == 5
```

The yard holds 460 because Mo Dan put in 120, the crew drew forty, Ru earned twenty and Ji Bi paid four hundred. The 120 buys a fifth of the summer surplus on stated terms. Calling the entire 460 profit would give the partners a share of their own investment. Two unsold lamps take shelf space. The historical cost of the old bronze and the consequences of the smoke still matter at settlement.

A production line records the place, purse, product, unit, local interval, stage capacities, storage, means and rights. Give genuinely independent lines their own workers and tools. A shared master cannot use the same afternoon at two furnaces. For contested labour, book the person and room through `rosters` first. A `ProductionRun` records what was actually committed when it started. Add supply from a local counted lot using `supply(..., lot=...)` or identify an outside source of blanks once. A blank represents a prepared set of inputs. Account for preparing those sets if one of the materials is scarce.

**What the duration means.** The line estimates a lower bound assuming overlap. Each stage spends capacity on the pieces reaching it, including pieces it ruins. Ten go to glaze, five fail there and the tuner receives five. The glaze still needed time for ten. If everything must cool for a day between stages, advance that additional day. Round a batch kiln to its actual firing schedule. A seized workshop, absent worker, shortage of oil or funeral may delay completion. Time passing by itself never delivers an order or mints its proceeds.

```python
from living_wuxia.lamp_yard import WEEK, lamp_yard

c = lamp_yard()
line = c.workshops.get("lamps")
assert line.duration(10, losses=(("glaze", 5),)) == WEEK
assert line.duration(10) > WEEK
assert line.duration(6) == WEEK
```

**A decision for the next month.** Repair the flue, install a second drying floor or move the firing to the Inner World of a patron. The third option may send the apprentices away from their families for years of their own lives. Ask what labour is freely offered, what the household expects to receive, what the residents of that world want and who can leave if the patron retreats. A workshop that solves those questions may genuinely put cheap lamps in every home. Follow what that does to teachers, night work, oil prices and the maintenance trade.

## XII.17 · Two dawns at the Red Kiln

Three inner days for one on the coast. Twelve spaces at dawn, three already promised to a shrine. The shrine’s cargo actually goes through the same gate. In the time it takes the tea house to open for a second day the potter can fire twelve cups. The contracted eighteen will need two departures.

| Coastal minute | Kiln minute | Movement | Position of the order |
|---|---|---|---|
| 0 | 0 | The last basket has just gone. | Eighteen blanks inside. |
| 1,440 | 4,320 | Twelve complete. Three shrine spaces and nine tea cups cross. | Nine accepted. Three finished cups and six blanks inside. |
| 2,160 | 6,480 | The other six are finished. | Nine waiting. A day and a half left inside. |
| 2,880 | 8,640 | At the second dawn the nine can cross if the gate admits them. | Eighteen accepted only after the receiving inspection. |

The example uses a one-minute opening on the coastal clock, instant transit and twenty copper per accepted cup, payable through the coastal exchange. The guide treats the prior shrine allocation as firm. A player may ask its keeper to trade places or investigate the hinge. If the keeper agrees, resolve the revised loading explicitly. The capacity is a property of this gate. A ring, an additional passenger or a jar full of folded space needs a decision about the actual passage and the people in charge of it.

```python
from living_wuxia.dawn_basket import dawn_basket, first_load, last_six

c = dawn_basket()
first_load(c)
assert c.workshops.stock("cups") == 3
last_six(c)
assert c.reading("kiln") == 6480 and c.reading("coast") == 2160
c.gates.close("basket", reason="The crane hinge breaks.")
c.advance(721)
assert c.workshops.overdue("tea")
assert c.workshops.stock("cups") == 9
assert c.workshops.sale("tea").owed == 180
```

Bo owes for the nine accepted cups. The other nine remain inside. Shen Li might ask for the first payment to buy a hinge. Bo could send his own fitter or offer to take the remainder at the next moon. An impatient merchant could commission nine local cups and cancel the rest. Ask whose terms covered the failed crossing. The clock cannot answer that question.

### A song after firing

In `song` the keeper establishes that Su stamps the note into each warm batch as it comes out together. Each batch therefore has one expiry. If the note were fixed in each individual cup during firing, separate the runs by the moments they take the note. Early cups could go silent before even the first departure. A better invention might store the note in the kettle, with consequences for how many tea houses can use the same set.

By the end of the final firing the three stored cups have gone silent. The other six still answer. Waiting until dawn will silence those too. Su has discovered how to sing into cold clay. She wants a copper per cup and a name on the box. The following path assumes that Shen Li chooses to meet her terms and that Su is still present when the shelf is ready.

```python
from living_wuxia.borrowed_note import borrowed_note, sing_at_dawn
from living_wuxia.dawn_basket import second_load

c = borrowed_note()
w = c.workshops
assert not w.property_of("first") and w.property_of("last")
sing_at_dawn(c)
assert c.markets.balance("singer") == 9
second_load(c)
assert w.sale("tea").accepted == 18
w.collect("tea", 360, reason="Bo honours the draft at the coastal exchange.")
assert w.sale("tea").owed == 0
```

For cargo with transit, the remaining life at departure loses the actual reference minutes in passage, then runs on the receiving shelf's clock. The buyer must be able to inspect the goods at the destination. Record loss on the way, any rejection on arrival and what happens to the pieces that remain. A cracked cup might become a whistle. A silent cup might satisfy a different customer. Diverting goods requires tracking which pieces left the original order. Reuse the transport receipt when a shipment is counted into a new shop.

Su's name on the box can travel farther than her voice. A coastal kiln could offer her an apprenticeship in glazes in exchange for songs, the shrine could ask whether her signed cups can carry a prayer, and the tea house could find that guests return for the sound of her old, uneven work. Let her decide which of those futures she wants.

## Returning to a campaign

Use the earliest decision that still matters to the player. Keep private balances, untold testimony, workshop defects and sleeping powers out of public narration. A register records that a person actually learned something only when there was a path to it. A counterparty's private ceiling is especially easy to reveal by accident. Speak in that person's voice and give the offer they are prepared to make.

```python
from living_wuxia import Chronicle
from living_wuxia.duan_orchards import duan_orchards

old = duan_orchards().dumps()
c = Chronicle.loads(old)
assert c.dumps() == old
c.markets.fund("duan", 100, "A visitor's wedding gift.")
c.markets.pay("duan", "worker", 40, "One paid day of loading.")
resumed = Chronicle.loads(c.dumps())
assert resumed.markets.balance("duan") == 60
assert resumed.households.claim("winter").remaining == 12
```

The Duan family's earlier obligation is twelve baskets of fruit. A wage for loading leaves that obligation intact. Earlier journals retain their existing format until the first new event needs `lw-12`. Keep the private file outside the repository. The examples exercise transactions and consequences under stated assumptions. For a campaign balance check, return after a season to a family, an apprentice and an employer. Ask what each could afford, which opportunity they missed and who can now do something that used to depend on someone else. Let those answers set the next scene.
