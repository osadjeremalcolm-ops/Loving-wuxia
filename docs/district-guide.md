# Phase XIV · The price of a public promise

Read [the chapter](../rules/phase-14.txt) alongside [the guide to trade and production](phase-12.md). These four openings explore sections XIV.6, XIV.7 and XIV.14. The examples are separate histories. Each Python block starts from its own opening. The text below gives away private causes.

At Inkstone Arch a child has taken up a new game. She counts the carts that stop at the river and draws one wheel on the toll house for each. When she gets to twelve she puts a roof over them. Her father cleans the wall at sunset. This morning he left one house standing.

## Inkstone Arch

Run `python3 -m living_wuxia --politics arch`. Give the player one position at the river. The ferryman knows what a family pays at the inns. The scribe can put an estimate beside a list of names. A stone dresser knows how much the crew can wait for without losing anyone to the quarry upriver. A patron might like to see her name on the new arch and object to anyone using her gift for beds.

The dressers have a good reason to care whether the ferry keeps running. Their children cross it every morning. Making a short loan to the district may mean the children can stay on their own bank until the new crossing opens. One dresser has already paid for winter rice on the far side. His neighbours can afford to wait longer than he can.

### What the first count means

At the beginning of the month the public chest contains 8,000 copper. An independent gift of 4,000 can pay for bridge work. The opening begins after the collector has brought in market dues of 6,000 and rents of 5,000. The staff and public services have been promised 7,000, the standing watch 4,000 and the provincial court 3,000. The promised money still lies in the chest.

```python
from living_wuxia.toll_district import toll_district

c = toll_district()
d = c.districts
assert c.markets.balance("tolls") == 19000
assert [d.bill(k).outstanding for k in d.owing("tolls")] == [7000, 4000, 3000]
assert c.markets.spendable("tolls") == 5000
assert d.free("gift") == 4000
assert c.markets.spendable("gift") == 0
```

Every fund uses the market account of the same name. Opening a fund puts terms on the money already there. A project gift has uncommitted cash within its own purpose. Ordinary buyers cannot use that balance. A direct payment from an unrestricted chest can use only its free portion. Commissioning work requires a decision by someone with authority. Establish who actually made that decision through the court, the families or a local hearing. Preserve the evidence in `authority`. The district service checks the amount and purpose. A later legal challenge to a seal still belongs before a judge.

### Full payment and a hard choice

```python
from living_wuxia.toll_district import toll_district, restore

c = toll_district()
restore(c)
assert c.districts.free("tolls") == 1500
assert c.markets.balance("gift") == 0
assert c.markets.balance("masons") == 7500
assert c.districts.history("bridge")[-1].uses == ("heavy carts",)
short = max(0, 2000 - c.districts.free("tolls"))
assert short == 500
```

At the third sunset every stone dresser has been paid. The quarry oxen have crossed. Who has stayed dry during the work? The ferryman may be asking for another week of beds, including three nights already promised on his own credit. Determine whether he actually guaranteed those nights. If so, the innkeeper may come to him for payment even when the council refuses.

The fifth cart carries dry straw. A player who notices it has a chance to ask the carter what can be spared. A farmer might allow the straw to go into a barn if the bedding comes back for manure. A friendly answer still needs a dry barn and someone willing to open it. The value of this favour is the number of people who can sleep there. Do not add 500 to the chest when they agree.

### The debt that returns on market day

In this possible history the dressers accept 7,000 now. They agree the district can use their outstanding 500 until the next market. Paying the shelter exhausts the unrestricted balance available today.

```python
from living_wuxia.toll_district import toll_district, restore, shelter

c = toll_district()
restore(c, defer=True)
d = c.districts
assert d.free("tolls") == 2000
assert d.free("tolls", include_deferred=True) == 1500
shelter(c)
assert d.free("tolls") == 0
assert d.bill("stone").outstanding == 500
for key in ("staff", "watch", "tribute"):
    d.pay(key, d.bill(key).outstanding, receipt="The receiver's monthly roll.")
assert c.markets.balance("tolls") == 0
c.advance(7 * 1440)
assert d.owing("tolls", due_only=True) == ("stone",)
assert d.free("tolls") == -500
assert c.markets.spendable("tolls") == 0
```

The negative figure is the gap between obligations and cash. It buys nothing. Passing the date changes what is due, without settling the debt. A petition about the unpaid fee could reach the court on the same day the public celebrates the bridge. Give the dressers the argument they actually have. They may be furious that someone charged them toll to come and collect.

A second case follows a consignment of copper from a mine. The collector counted 650 at the mine. The village keeps 120 under its charter. A pouch containing 30 fell through the floor of a river boat. The 500 that arrives clears the remaining bill.

```python
from living_wuxia.toll_district import toll_district, restore, shelter

c = toll_district()
restore(c, defer=True)
shelter(c)
c.advance(7 * 1440)
c.markets.fund("mine", 650, "Mine receipts entering the district books")
net = c.districts.collect("tolls", "mine", 650, basis="Autumn mine share",
                          share=120, local="village", loss=30)
assert net == 500
assert c.markets.balance("mine") == 0
assert c.markets.balance("village") == 120
assert c.districts.pay("stone", net, receipt="The dressers sign again.") == 0
assert c.markets.balance("masons") == 7500
assert c.districts.free("tolls") == 0
```

Use `collect` once the remittance reaches the receiving chest. If play follows the journey, keep the cash in a separate collection account until it arrives. The share is credited to a real purse. Loss removes cash from circulation in these accounts. Money taken by an identified thief can go to that person's account instead if the campaign follows it. For grain or timber use a harvest lot. A locked warehouse, an absent keeper and the journey between two valleys have consequences that a valuation in copper cannot express.

## Pearskin Ford

Run `python3 -m living_wuxia --politics ford`. The autumn wool market lasts three days. On the fourth morning the children return to the strand with their brushes. The high tide takes the last half of every line they write in the sand.

Rao's twelve roof beams are straight enough for either proposal. A teacher has the assembly's word. A merchant offers winter storage money in advance. The first surprise may be that the two sides have always liked one another. The merchant sends her own children to these lessons. What she fears is a lamp dropped into the wool.

### A proposal, a start and a finding

```python
from living_wuxia.pearskin_ford import pearskin_ford, frame

c = pearskin_ford()
assert c.harvest.available("roof") == 12
assert c.districts.history("loft") == ()
frame(c, "room")
assert c.harvest.available("roof") == 0
assert c.districts.history("room")[-1].finished is None
c.advance(6 * 1440)
c.districts.finish("room", "A lesson runs through high tide.",
                   uses=("school",), review=c.reading("banks") + 90 * 1440)
assert c.harvest.balance("roof").used == 12
assert c.districts.history("loft") == ()
```

A proposal describes a site, rights, neighbours and upkeep. Give each distinct project a stable key. Use that key as the purpose of any appropriation that backs a stage. A project can name several bills from different sources. A bill can back one stage. An advance already paid still has a history and can support the work it purchased.

Start a stage when the crew actually takes up the job. The crew is a local service. Give the same crew the same service key wherever it works. The engine checks attendance at the start, keeps that crew from starting another district job simultaneously, and consumes only the named lots. Agree on the suitability of the materials, rights to use them and skills before beginning. Use shorter stages if there is a reason to follow each delivery.

Time is local to the site. At the end ask what was demonstrated. A school can survive high tide and still be too cold for winter. A crew that leaves early can have possessions, unfinished walls and a claim for wages. If an interruption leaves no useful space, leave the uses empty.

```python
from living_wuxia.pearskin_ford import pearskin_ford, frame
from living_wuxia.districts import Stage

c = pearskin_ford()
frame(c)
c.advance(180)
c.districts.finish("loft", "A crack opens under the eastern post.", interrupted=True)
assert c.harvest.available("roof") == 0
assert c.districts.history("loft")[-1].uses == ()
c.districts.begin("loft", Stage("Shore the frame", "mill",
                               "Rehang the shortened beam on the western pair", 90))
c.advance(90)
c.districts.finish("loft", "Only the west bay holds.", uses=("covered unloading",))
assert len(c.districts.history("loft")) == 2
```

An interrupted stage leaves the beams in the work. Salvage requires deciding exactly what can be recovered. A beam shortened to fit the west bay cannot return to the mill as a full straight timber.

### Counting winter guests

```python
from living_wuxia.pearskin_ford import pearskin_ford, share, winter

c = pearskin_ford()
share(c)
winter(c)
homes = c.censuses.history("hearths")[-1].totals
people = c.censuses.history("bowls")[-1].totals
assert (homes.residents.low, homes.overnight.low) == (17, 18)
assert (people.residents.low, people.overnight.low) == (64, 66)
assert c.services.quote("storage", 24).possible
assert not c.services.quote("storage", 25).possible
```

Sixteen households become seventeen when two settle and one leaves. One visiting household takes the winter count to eighteen. For this particular version, fifty-seven people live at the ford before the change. The incoming families number eight and three. Four leave for grazing land elsewhere. The two winter guests need two bowls. All sixty-six people can use the same path, though the teacher may have to wait for a porter to lift a bale from the stairs.

Count the winter guests again at the next census. The projection takes the new number visiting on that date. Someone returning each winter may become the best person to tell the teacher what happened to an old pupil who left for the coast.

### A later visit

```python
from living_wuxia.pearskin_ford import pearskin_ford, share, winter, bypass

c = pearskin_ford()
share(c)
winter(c)
c.advance(299 * 1440)
assert c.districts.due("loft")
assert c.services.quote("storage").possible
bypass(c)
before, after = c.districts.history("loft")
assert "wool storage" in before.uses
assert "evening staff practice" in after.uses
assert not c.services.quote("storage").possible
```

An inspection date means somebody expected to look at the lime. Missing the date leaves a question. The building can outlive its maintainers or fail before they return. When storage ends, change the public offering explicitly. The old service may have contracts to finish and the staff school may want to keep the merchant's name over the door.

If the dye trade thrives instead, bring the question back to the strand. A household that fences the pale mud has discovered a profitable treatment. Rao's old grant covers drying wool on the high bank. Ask who can speak for the people who have always dug mud at low water. The village may get a schoolroom, a new industry and a dispute over a boundary that changes twice a day.

## Copper Ridge

Run `python3 -m living_wuxia --politics causeway`. Mao has made a road this way before. The ridge has a buried seam that answers when she pulls on a vein of warm stone. She can raise it in three hours. Let a carter watch the far end reach the island before the near end lifts from the silt.

```python
from living_wuxia.stepping_hill import stepping_hill, lift

c = stepping_hill()
boat = lambda: c.atlas.plan("bank", "isle", modes=("boat",))
assert boat().arrival == 18
lift(c)
assert c.now == 180
assert c.reserves.get("mao", "earth").amount == 2
assert c.atlas.plan("bank", "isle").arrival == c.now + 30
assert c.atlas.plan("bank", "isle", modes=("cart",)) is None
assert boat().arrival == c.now + 33
```

Mao can draw seven measures through an outlet that can carry eight. The work costs seven of her nine remaining measures. The next problem might be easiest for a porter who understands the weight of a full mill cart. Ask Mao what she wants to stay for. The buried egg can hear her. A person who sleeps in the cart yard might be the first to notice the night when something begins to answer.

The skiff takes fifteen minutes longer because a new current has formed along the shelf. A priest on foot can now cross faster than a boat. A family with a laden skiff still has work it can do. Someone who counts crossings at the landing might conclude the island market is shrinking while the opposite is happening.

```python
from living_wuxia.stepping_hill import stepping_hill, lift, ramp

c = stepping_hill()
lift(c)
ramp(c)
journey = c.atlas.plan("bank", "isle", modes=("cart",))
assert journey.arrival == c.now + 45
assert c.atlas.plan("isle", "bank", modes=("cart",)) is None
assert c.atlas.conditions("skiff").delay == 15
assert len(c.districts.history("road")) == 2
```

Only the outward crossing has been tested. Establish the return when there is evidence for it. The mill may have its own loading terrace, a different outgoing route or a prohibition on loaded carts descending the bank. Give the islanders the chance to solve the problem. They have spent years getting flour back across the water.

A second expedition might change the causeway again. One of the pilots wants an arch under the shelf to release the current. A priest is delighted that the new path crosses dry land all the way. A dredger has found a vein of warm stone in the silt. Decide where the vein goes before promising that a second opening will be as easy as the first.

## Blue Kiln Street

Run `python3 -m living_wuxia --politics kilns`. Two decades ago a locksmith pressed each household's thumb into a clay key. On the day the watch came the families carried what they could. The returning masters cannot agree whether a key shows who held a door, who made the lock or who once lived behind it.

### Whose decisions still carry

```python
from living_wuxia.porcelain_keys import porcelain_keys

c = porcelain_keys()
duties = c.districts.succession
assert [d.keeper for d in duties("kiln", "hear claims")] == ["guild", None]
assert duties("kiln", "guard the landing")[-1].keeper == "watch"
assert duties("kiln", "draw water")[-1].keeper == "washerwomen"
assert len(c.atlas.claims("kiln")) == 2
assert c.households.can_act("bai", "speak at the hearing", "potter", place="baths")
assert c.households.holder("bai", "sell the kiln") is None
```

The master kiln stands empty on hearing days. The watch has boats. The washerwomen still draw water under the spring charter. The Bai household has trusted its potter to speak while no one has the authority to sell. A military governor who receives her offer to restore the bathhouse cannot infer that her relatives have agreed to surrender their claim across the river.

Record a vacancy when a duty has fallen away. A duty with no history is still an open question. Ask a resident who helped them last time. A young washerwoman may open a spring to everybody while the former master continues to write legal opinions from a boat. The fact that someone can make the water run will matter at a hearing, though the court might recognise another claim entirely.

### The missing guest

```python
from living_wuxia.porcelain_keys import porcelain_keys, roof, settle

c = porcelain_keys()
roof(c)
assert c.services.quote("beds", 20).possible
assert not c.services.quote("beds", 22).possible
settle(c)
home = c.censuses.history("street")[-1].totals
host = c.censuses.history("host")[-1].totals
assert (home.residents.low, home.absent.low) == (68, 19)
assert (host.residents.low, host.overnight_guests.low, host.overnight.low) == (38, 18, 56)
assert home.absent.low - host.overnight_guests.low == 1
assert c.districts.succession("kiln", "hear claims")[-1].keeper == "boat court"
```

The bathhouse has twenty roofed places for twenty-two arrivals. If four become residents, the same twenty-two still need a place to sleep. The change on the register makes a difference to votes and winter fuel, subject to local custom. It puts no additional tiles on the roof.

The old street began with seventy-two residents including twenty-three away. The twenty-two guests are known to be among those absent. Four choose to settle permanently at the baths, leaving sixty-eight residents of the street including nineteen away. The bath precinct now has thirty-eight residents and eighteen guests. One of the original twenty-three is unaccounted for. These records support the arithmetic because the keeper has established who crossed. A difference between two unrelated population estimates would be poor evidence of a missing person.

Try one continuation in which the missing sister is found at home. A letter can reach the baths without moving anyone at the baths. The person who hears the news may care about the question the letter fails to answer.

```python
from living_wuxia.census import Change
from living_wuxia.porcelain_keys import porcelain_keys, roof, settle

c = porcelain_keys()
roof(c)
settle(c)
c.advance(2 * 1440)
found = c.censuses.project("street", Change(returned=1),
                            source="The washerwomen see the missing sister draw water.")
assert found.totals.overnight.low == 50
assert not c.known("potter", "sister")
c.advance(90)
c.tell("potter", "sister", "A spring runner", "She was there at first light.")
assert len(c.known("potter", "sister")) == 1
assert c.censuses.history("host")[-1].totals.overnight.low == 56
```

The water jars smell of warm clay. Beneath the new moon the master kiln becomes a doorway when fired with clay belonging to both families. Decide which two families, how the custom began and whether someone on the other bank remembers it. A doorway through a contested kiln is a way home for one person and an unguarded entrance for another. Establish a real route or gate, who can open it, its capacity and whether the next firing depends on willing cooperation. A clay key may be enough to persuade a relative and wholly insufficient to convince the boat court.

At the next winter hearing let the first question come from a child at the baths. Does the family that stayed have to make a new key? A decision may create a second home for the displaced people and a precedent for the people who will arrive next spring.
