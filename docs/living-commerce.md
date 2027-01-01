# The silk tide

Each year the families of Willowwake weave their dead into banners. At dawn, a name lifts from the loom and hangs above the water in the handwriting of whoever wrote it last. This year twenty-two households want silk. Weaver He has twenty bolts upriver. Aunt Qiu has enough winter savings to get them here. She expects the money back before breakfast.

You keep the name loom. Run either scene from the repository root.

```sh
python3 -m living_wuxia --silk-tide dry
python3 -m living_wuxia --silk-tide rain
```

The game stops when Lin asks you a question. The person at the loom hears the request. The figures below are for the game master.

## Follow the copper

Su can back twenty-two bolts at 100 copper apiece. Lin reads that order before leaving. On twenty bolts, the 120 copper for porters and 280 hoped-for surplus leave a maximum buying price of 80 per bolt. That matches He's price. Lin spends 1,600 and keeps the last 120 for the crossing. The first offer downstream is 95. At the next review, demand exceeds supply and the price moves up one step to 100.

| What the records show | Dry crossing | Five bolts lost |
| --- | ---: | ---: |
| Loan principal | 1,720 | 1,720 |
| Purchase plus carriage | 1,720 | 1,720 |
| Good bolts sold | 20 | 15 |
| Su pays | 2,000 | 1,500 |
| Su releases from the order | 200 | 700 |
| Cash result on the load | +280 | −220 |
| Repaid to Qiu | 1,720 | 1,500 |
| Still owed | 0 | 220 |

Lin's first aim is to repay Qiu in full. The second option pays as much as possible. Lin remembers which option worked. That memory determines whether Lin asks for a lesson on a second frame or work on the night treadle. The only weather input is the loss on the crossing. The scene has no weather check for dialogue, solvency or price.

Each Python example below runs independently.

```python
from living_wuxia.silk_tide import silk_tide

c = silk_tide(rain=True)
load = c.commerce.account("activity/haul/1")
assert (load.cost, load.sold, load.net_cash) == (1720, 15, -220)
assert c.markets.outstanding("float") == 220
assert c.harvest.balance("silk").lost == 5
assert c.background.run().due == ("review/request/1",)
print(c.scenes.inspect())
```

Leave the answer with the player. If they decline, record their decision through `c.social.answer("activity/request/1", "keeper", "decline")` and resolve `review/request/1` with what they actually did. A loan survives a refusal. An agreement to work still needs a shift, terms and payment.

## Let news go stale

A standing order can change during a journey. In this version Su releases the money eight minutes after Lin reads the board. Nobody brings the correction upriver. Lin still buys the silk, pays the porters and comes back to an empty market.

```python
from living_wuxia.background import Ambition, WithdrawOrder
from living_wuxia.silk_tide import before_market

c = before_market()
c.background.plan("cancel", Ambition("su", "willow", "Cancel the order",
                  (WithdrawOrder("wake"),)), first=370, reason="The festival is postponed.")
c.background.run()
assert c.commerce.heard("wake", "lin").bid == 100
assert c.commerce.board("wake").bid is None
assert c.commerce.board("wake").lowest == 90
assert c.harvest.available("activity/haul/1") == 20
assert c.markets.outstanding("float") == 1720
```

The live board is a keeper lookup. `ReadBoard` gives a present observer a dated receipt under `market/<key>`. A `Relay` can repeat those words. `heard` uses the latest receipt and retains the original observation time. A contradictory message without a matching quotation removes the basis for a calculated resale bid. A new reading is a separate action. Private costs, personal limits and the names of buyers stay off the public board.

## Put a new commodity on a street

```python
from living_wuxia import Body, Chronicle, Crop, Market, Person, Place
from living_wuxia.background import Ambition, Reprice, SeekGoods, Shop, StockStall

c = Chronicle()
c.add_world("reach")
c.atlas.add_place("quay", Place("reach", "Flute Quay"))
for who in ("player", "fenn", "lo"):
    c.people.add_person(who, Person(who.title()), Body("Human"), place="quay")
c.markets.fund("lo", 40, "Lodging and food")
c.harvest.reap("first", Crop("Rice", "sack", "quay", "fenn", 1, 3,
                           "Fenn", "Fenn", "Fenn", "Rent paid", "First cutting"))
c.commerce.open("rice", Market("quay", "Rice", "sack", 10, 6, 14, 2, 3),
                source="Winter prices at the quay")
c.commerce.stall("door", "rice", "fenn", terms="Whole sacks", minimum=8)

for at, key, who, action in (
    (1, "open", "fenn", StockStall("door", "first")),
    (2, "seek", "lo", SeekGoods("rice", 3, 12, 20, keep=16)),
    (4, "review", "fenn", Reprice("door")),
    (5, "fill", "lo", Shop("rice")),
):
    c.background.plan(key, Ambition(who, "quay", key, (action,)),
                      first=at, reason="The evening food market")
c.intervals.begin("net", "player", 8, activity="Mend nets", limits="Stay on the quay",
                  interrupt_for="An offer")
c.background.run()
row = c.commerce.order("activity/seek/1")
assert (row.wanted, row.funded, row.bought, row.spent) == (3, 2, 2, 16)
assert c.harvest.available("first") == 1
assert c.markets.spendable("lo") == 24
```

`Market` takes place, product, unit, reference price, floor, ceiling, maximum step and review interval in local minutes. The keeper sets the range for that community. A sack and a bowl use different markets. A stall starts empty and respects service hours, closures, the named proprietor and physical stock. It can replace the lot on display. Replacing it leaves the old goods in their owner's custody.

`SeekGoods` earmarks what the person can actually back, after setting aside `keep` for the order decision. Only the funded bid is locked. It stays in the purse and reduces spendable copper across ordinary purchases, debt payments, investments and auctions. Each fill releases the matching commitment and charges the quoted price. An unfilled order can lapse on its own market clock or be withdrawn. A buyer away from the street keeps the commitment but stops contributing to local demand.

`Shop` fills one order from one eligible seller per decision. It respects a minimum lot and optional maximum. Cheapest comes first, then explicit preferences for ties, then posting time. Schedule a repeat visit for another seller. An existing `Purchase` or manual trade can take the same goods first. Tracked sellers remember the customer who actually bought. Shared claims at the same instant stop the interval for an explicit priority ruling with `c.background.act(key, reason=...)`. Remaining attempts check the changed stock and purses.

### Decide how a proprietor prices goods

| Decision | Effect at a scheduled review |
| --- | --- |
| `Reprice(stall)` | Compare fresh offers with funded units at or above this ask. Exclude the seller's own orders. Excess demand can lift the price toward a supported bid. Excess stock can lower it. |
| `Reprice(stall, "match")` | Meet a cheaper live rival within the permitted step. An absent competitor supplies no price. |
| `Reprice(stall, "clear")` | Move down by one step toward the proprietor's minimum. |
| `Reprice(stall, "cover")` | Use the balance decision with an upward adjustment toward the rounded cost per remaining fresh unit. Missing costs or a cost above the market ceiling block this review. |

No review can jump the step, bypass the review interval or cross the local range. `StockStall(stall, lot, cover=True)` requires a viable opening price high enough to recover the remaining cost. Use this when the merchant would rather keep a cargo than offer it below cost. A later policy is a separate decision. A merchant who needs cash immediately can choose to realise a loss, as Lin does.

### Carry a purchase to another town

Pass `outlet`, `expenses`, `profit` and optionally `within` to `SeekGoods`. The report must cover the entire proposed load in the same product and unit. The ceiling is the lesser of the merchant's own limit and the recorded bid minus expenses and intended surplus per unit, rounded conservatively. `within` uses elapsed campaign minutes so that crossing clocks cannot refresh old news. The actual purchase still requires `Shop`. Set its minimum to the load size when the journey only works at that size.

`Haul` uses a directed local route and the traveller's time, allowance, cargo weight, route restrictions and optional expedition provisions. Schedule it at the origin for the arrival time. The traveller must have had the load available for the whole leg. A blocked route leaves the original load and fee untouched. A completed trip charges the fee even if every bolt is lost. Freshness continues to run. Keep cross-world consignments in the existing gate shipment system.

`c.commerce.account(lot)` follows cash for a physical purchase and its subsequent hauls. A partial leg moves the corresponding fraction of acquisition and carriage cost to the new lot. The lost portion still cost money. A home-grown lot has unknown acquisition cost. Its receipts remain available. Net cash on a lot excludes unrelated wages, financing and overhead. Unsold stock can still produce later receipts.

## Put Su's purchased silk through a workshop

Qiu commissions four banners. One splits during cutting. Su can deliver three and get paid only after Qiu inspects them. In this example Lin stays at the stall, so the clock runs past the usual visit.

```python
from living_wuxia.background import Ambition, Deliver, FinishBatch, InspectDelivery, StartBatch
from living_wuxia.silk_tide import before_market
from living_wuxia.workshops import SupplyOrder, Workshop

c = before_market()
c.background.cancel("request", reason="Lin stays at the stall.")
line = Workshop("willow", "su", "Banner", "piece", 6, (("cut", 3), ("stitch", 2)),
                5, "One needle", "Su owns the frame.")
c.workshops.open("frame", line, reason="Festival work")
c.workshops.order("names", "frame", SupplyOrder("qiu", "qiu", "willow", 4, 5,
                  "delta", 415, "Sewing fee on inspection"))
for at, key, who, action in (
    (393, "start", "su", StartBatch("frame", "activity/sale/1", "silk", 4, order="names")),
    (402, "sew", "su", FinishBatch("frame", "activity/start/1", "One split", 9,
                                  losses=(("cut", 1),))),
    (403, "hand", "su", Deliver("names", "activity/start/1", 3)),
    (404, "check", "qiu", InspectDelivery("names", "activity/hand/1", 3, "Names legible", 15)),
):
    c.background.plan(key, Ambition(who, "willow", key, (action,)), first=at, reason="Banners")
c.background.run()
sale = c.workshops.sale("names")
assert (sale.accepted, sale.paid, sale.unshipped) == (3, 15, 1)
assert c.harvest.balance("silk").used == 4
```

The proprietor uses one accessible crop unit per blank. A failed piece occupies every stage it reached. Existing duties, injury, storage, a busy line, expired effects and a missed deadline can interrupt the order. The autonomous handover supports local pickup with payment on inspection. A rejected piece leaves demand outstanding.

An `Invest` action states consideration, risk, settlement and withdrawal. Use its exact `terms` in a proposal between the investor and proprietor. Both must agree, with no extra consequences, and a single agreement authorises one subscription. The engine records capital and terms. The keeper settles dividends, losses and withdrawal under those terms. `Retool` pays the named local supplier for the agreed improvement, needs an idle line and an available shift, and raises one existing stage. Improving the fastest stage can leave output unchanged.

## Auction one original

A jade tally can have one buyer. Two investors can neither take home a copy nor recover the same deposit twice.

```python
from living_wuxia import Body, Chronicle, Person, Place, Ware
from living_wuxia.background import Ambition, Consign, Hammer, OfferBid, Overture, Respond

c = Chronicle()
c.add_world("river")
c.atlas.add_place("hall", Place("river", "The Empty Scabbard"))
for who in ("player", "owner", "agent", "lu", "yu"):
    c.people.add_person(who, Person(who.title()), Body("Human", senses=("hearing",)), place="hall")
c.markets.register("jade", Ware("Tally", "Whole", "hall", "owner", "owner"), "Estate")
for who in ("lu", "yu"):
    c.markets.fund(who, 60, "Savings")
sale = Consign("jade", "owner", "activity/ask/1", 30, 3, 10)
for at, key, who, action in (
    (1, "ask", "owner", Overture("agent", "sale", sale.terms, "Owner")),
    (2, "agree", "agent", Respond("owner", "sale", "accept", "Agreed.", "Agent", terms=sale.terms)),
    (3, "hand", "agent", sale),
    (4, "one", "lu", OfferBid("jade", "agent", 40, 50, "Sealed slip")),
    (5, "two", "yu", OfferBid("jade", "agent", 37, 50, "Sealed slip")),
    (6, "end", "agent", Hammer("jade", "lu")),
):
    c.background.plan(key, Ambition(who, "hall", key, (action,)), first=at, reason="Estate sale")
c.intervals.begin("watch", "player", 10, activity="Watch", limits="Stay", interrupt_for="A visitor")
c.background.run()
assert c.markets.ware("jade").owner == "lu"
assert [c.markets.balance(who) for who in ("owner", "agent", "lu", "yu")] == [37, 3, 20, 60]
```

`Consign` requires the original, custody and two willing parties. `OfferBid` uses the bidder's own limit. Each bidder pays one refundable deposit. Revising the bid replaces it. `Hammer` requires the named buyer to have the unique highest qualifying bid, authority still in force and enough money at settlement. Ties stay open. A revoked mandate blocks new bids and sale. `RetractBid` releases the bidder's deposit. `ReturnLot` gives the original back to its owner when no bid meets the minimum.

For loans and supplier advances, `Repay` checks the due clock, actual debtor and current creditor. A later assignment can change which creditor must be present. A partial payment requires express permission. Use separate goals if a character cares whether they met the whole obligation.

## Scope and continuity

These nineteen actions run on prepared plans and personal goals during authorised intervals. The keeper establishes the actors, prices, duties, risks and findings such as spoiled cargo or failed work. The engine checks what remains possible, carries out transactions and records the consequences. It does not generate a world population of traders or predict weather. Player commitments and contested priorities remain decisions.

The new records use `lw-33` with the existing Scale IX rules. A save rebuilds orders, histories, accounts and consent on replay. The [silk run](../living_wuxia/silk_tide.py) and [its tests](../tests/test_silk_tide.py) show how to resume across a journey, transfer an archive, compare different choices and leave a question pending.
