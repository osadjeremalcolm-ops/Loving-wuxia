# Living estates and local economies

A player can say “I offer to unload the boats and spend a few coins on rice.” At the market the GM checks the local notice, describes the work, settles the shift and offers the new price. If no maximum was agreed and the price changed, ask before spending. A separate purchase transfers an actual portion. Waiting through an empty morning earns nothing on its own.

Start with [land and buildings](living-estates.md), [veins, fields and herds](living-husbandry.md) or [furnaces, tools and teaching](living-crafts.md) for the individual operations. This guide connects them to one another, the existing markets and the campaign clock.

## Run it from a new game

```sh
python3 -m living_wuxia --new --origin world --choose site market --choose coins 0 --seed 42 --save market.json.gz
python3 -m living_wuxia --resume market.json.gz --paths
python3 -m living_wuxia --journey market.json.gz --way labour --save shift.json.gz
python3 -m living_wuxia --journey shift.json.gz --way provisions --save shop.json.gz
python3 -m living_wuxia --resume shop.json.gz --panel inventory
```

This character starts at the Vermilion Flint Exchange. The shift takes 240 local minutes and 4 stamina. The merchant pays 25 copper. Hulled rice costs 4, leaving 21. A portion has weight and expiry. Neither a meal nor travel is implied. In another district the same work can pay less and feed more people.

The path list advertises `labour` and `provisions` where a provision merchant has stock and can offer them. At a local school gate, `herb` and `greens` buy one available unit at the lowest posted total of that type. The player may also deal with a particular steward or negotiate by speaking to the GM. Only scene information and public offers belong in the player presentation.

## What the money buys

The reference basket comes from [Phase XII, sections 2–5](../rules/phase-12.txt). All balances and settled prices are whole copper. Local silver and cord conventions help describe payment. At par a short cord has 100 cash. Breaking a full accepted 1,000-copper bar through a broker charging 10 leaves nine cords and 90 loose cash. `change` calculates that example. It neither mints currency nor establishes that a shop has change. Record any agreed broker payment through `c.markets.pay`. The ledger does not individually track coins or the weight of every bar.

| Ordinary term at par | Copper |
| --- | ---: |
| One person's grain for one day | 2 |
| Hot meal, common loft for a night | 3, 5 |
| Month's rent excluding meals and fuel | 180 |
| Half or full day of carrying | 20, 40 |
| Apprentice, road guard, smith per day | 8, 55, 80 |
| Shared lesson, individual correction | 6, 60 |
| Practice staff, fitted spear, plain sword | 22, 240, 900 |
| Full lamp stone retail, tested buyback, intact shell | 300, 240, 20 |

A household of three budgets 180 for grain, 180 for other food and fuel, 180 for lodging, 50 for sundries and 60 for debt over 30 days. Twenty paid porter days bring in 800 against 650 in costs. Five lost days move the margin from +150 to −50. Use `fed=True` or `housed=True` when board is already supplied. The ledger changes when a real agreement is settled. This planning example never charges a player for imaginary dependants, rent, obligations or lost work.

```python
from living_wuxia import start_world

c = start_world(seed=42, blueprint={
    "site": "market",
    "economy": {"price_level": 100, "wage_level": 100, "freight": 0,
                "portions": 30, "capital": 100, "public_fund": 240, "relief": 2}
})
e = c.economy
assert e.budget("district").margin == 150
assert e.budget("district", workdays=15).margin == -50
assert e.change("district") == (9, 90)
print(e.statement("vendor"))
print(e.quote("district", "grain"))
```

`statement(account, since=...)` uses an inclusive chronicle time and separates opening funds, external injections, receipts, payments, closing balance and spendable cash. A loan receipt improves cash today and still carries a liability. Use the existing notes, claims, pledged bids and appropriations for debts and restrictions. `c.commerce.account(lot)` traces an individual shipment, including previous purchase cost, freight, seller receipts and spoilage. Cash flow alone cannot establish a merchant's profit.

## A market changes during play

| Settlement | Price level | Wage level | Counter's opening portions |
| --- | ---: | ---: | ---: |
| Isolated | 90 | 80 | 16 |
| Village | 95 | 90 | 28 |
| Town | 100 | 100 | 40 |
| City | 110 | 115 | 52 |
| Metropolis | 125 | 125 | 64 |
| Capital | 120 | 135 | 76 |

The `world` origin creates a district counter at `market`, neighbourhood at `home` and outskirts at `beyond`. These are separate price contexts. Only the counter starts with rice. The default premium on grain is one copper for cartage in the heights and steppe. The merchant begins with two to seven ordinary day wages. District funds represent five to fifteen day wages carried forward. One counter samples a neighbourhood. It cannot supply every inhabitant of a capital. New roadside and city markets use their own merchants and workshops. Older saves retain their existing books. To start a local economy in one, open the first exchange and survey the actual holdings. Newly reached roads, landings and city schools then join the system. Previously visited places keep their history.

Prices combine several observable factors.

1. Apply the local price level, item quality and grade to the reference unit. The five quality factors are 50, 75, 100, 135 and 180 percent. Each higher creation grade doubles the guide value. For unique treasures choose a credible buyer, terms and evidence. A computed sum guarantees no buyer.
2. Compare that unit to its replacement cost. Add freight to the larger value and divide by the fraction expected to arrive. A 10-copper basket with 2 cartage and 20 percent expected loss costs 15 per surviving unit. For a landed lot the commerce book already spreads real carriage and loss over survivors. Use only additional costs for the next leg.
3. With a normal stock level, each full stock shortfall raises pressure by 50 percentage points. A glut lowers it. Visible fresh stock, funded local orders from a linked order book and half the recent weighted sales volume all count. Sales lose one seventh of their weight per local day. Pressure stays within 60 to 200 percent. Zero normal stock disables this adjustment. A separate GM demand setting can represent an observed rush or embargo.
4. Round the final quote to the nearest whole copper, minimum one. The indicative bid uses four fifths rounded down. An unavailable lot can still have a replacement estimate. It cannot be sold. A price ceiling on a purchase protects the buyer when a delivery fails or another party gets there first.

```python
e.revise("district", "grain", freight=1, loss=20, reason="The mill bridge washed away.")
print(e.quote("district", "grain"))
e.revise("district", "grain", freight=0, loss=0, reason="Grain carts are crossing again.")
e.reprice("district", wage_level=120, reason="A second quay is hiring porters.")
e.revise("district", "cloud silk per bolt", reference=90, normal=20,
         reason="A local weaver's account of the last three fairs.")
```

Link a local `c.commerce` market with `board=` on `revise` only when its product and unit are comparable. Asking prices on an existing service stay contractual. Held bids use spendable cash and expire on the local clock. The GM can change market terms for a documented cause. Previously settled debts, wages and transfers retain their amounts.

Use `e.assay("district", ware, character="Warm", sound=True)` after testing the actual stone's character, purity, condition and stability for the intended use. At the reference yard a six-night remainder on a ten-night lamp standard can bring 135. An unsafe or incompatible stone draws no bid for that purpose. `c.markets.drain` spends actual charge and `c.markets.sell` requires an actual transfer. Larger denominations of qi are never obtained by exchanging an arbitrary number of stones.

## A developing school

```python
from living_wuxia import Chronicle, start_world

c = start_world(seed=42, blueprint={
    "people": "human", "rank": 3, "site": "home", "family": {"kind": "none"},
    "coins": 1000, "qi": 0, "qi_capacity": 15,
    "sect": {"kind": "disciple", "members": 50, "treasury": 800},
    "estates": {"sect": {"vein": True}}
})
print(c.estates.report("sect").render())
print(c.organisations.intake("sect/intake"))
print(c.continuity.keeper().render())  # Private
c.intervals.begin("stay", "player", c.reading("sky") + 10 * 1440,
                  activity="Read in the library", limits="Remain here", interrupt_for="Danger")
result = c.background.run()
assert result.reason == "endpoint"  # In play, stop and resolve any interruption.
c.intervals.end("Visit the dispensary.")
print(c.husbandry.yields("sect"))
print(c.economy.statement("sect"))
batch = "dispensary/sect/sect/teacher/7"  # First firing in this fixture
assert c.fabrication.inspect(batch).state == "finished"
price = c.fabrication.sell(batch, "player", "neighbourhood", reason="Agreed tonic purchase")
c.fabrication.dose(batch, "player")
assert price == 300 and c.reserves.get("player", "qi").amount == 2
assert c.markets.balance("sect") == 1048 and c.markets.balance("sect/teacher") == 52
c.scenes.pause("player", "The bowl is empty.", location="The dispensary")
assert Chronicle.loads(c.dumps(compact=True)).dumps() == c.dumps()
```

The garden yields 48 spirit reed stems. Four daily firings have begun by this stop. Each paid the worker 13 copper, leaving 748 in school funds. The first finished tonic costs 300. The worker retains 52 in wages, the sect has 1,048 after the sale and the buyer has 700. Taking this dose raises qi from 0 to 2. Remaining doses, active effects, material quality and injury are separate records. The same circumstances with an empty treasury, spoiled stems, a damaged furnace or a withdrawn mandate can produce different outcomes.

A mature school can be profitable or run down. Its generated starting reserve is 3–40 copper plus 12 per name on a cultivating roll or 5 on a mundane one. An explicit treasury, including zero, wins. One local class takes at most eight visiting pupils in this setup. The physical bound checks working dormitory, kitchen and yard space against existing residents. The GM can arrange external provision or fund a larger intake with the admissions service. The ruined founder has one name on the roll, no NPC workforce, no functional buildings and no treasury. A buried or damaged spring can be specified privately through `estates.founding.vein` without announcing it to a transmigrated character.

For a specific starting site, `estates` accepts `hearth`, `polity`, `vendor`, `birth-clan`, `sect` or `founding` when those places exist. Override `buildings` with a list of installation fields, `vein` with a boolean or survey such as `{"grade": 2, "condition": 60, "affinity": "Water"}`, `refine` with a work mandate and `reason` with its basis. An empty inventory is a real constraint. A previously surveyed site expands through construction.

## Who acts while the player is away

* The district steward tries a relief service every seven local days with a working kitchen. It consumes actual portions from the merchant. The aim defaults to two meals, capped by working places, the offer, half a day's wages and available district cash after reserving a month's upkeep. Set `economy.relief` to zero to omit that service.
* Household, clan and school stewards tend plots and animals under their own authority. Harvested school greens and spirit reed can be offered locally at their inspected quality. An ordinary output lot pays the owning estate when sold by its authorised custodian. A purchased share goes to the buyer's account. An independent split, consignment or seizure still needs the GM to establish title before resale.
* An authorised NPC dispensary can start one firing per visit, subject to real materials, a free worker, a suitable furnace and cash. The worker has custody. A commissioned batch pays its estate on first sale. Later sales follow the current holder. Ordinary independent makers keep their own receipts.
* Maintenance falls due every 30 local days. Unpaid assessments degrade working condition after the first grace period. The ward's existing leases retain their own rent. Missing stock, staff or funds can leave a project waiting. Paid projects do not complete merely because their estimates look affordable.
* The GM can use `living_wuxia.living_world.appoint` for a custom steward or adapt an existing background plan. Use ordinary turns or authorised intervals with `background.run` for elapsed play. Raw clock advancement alone does not resolve NPC decisions. Never assume a productive month past an unresolved interruption.

## Adjudicating other parts of the world

An estate may belong to a household, guild, shrine, independent workshop, garrison, treasury, village cooperative or other established owner. Name a real local place and use the existing owner account. For an old or custom campaign, `c.economy.open(key, place, reason=...)` attaches local rates, `c.estates.establish(...)` surveys existing facilities, and `c.economy.offer(...)` lists an actual stock lot. Set an explicit authority, local clock, material specification, title and compensation. Ask the keeper to describe how a damaged kiln, a rare wood or an unfamiliar technique matters. Use the facility or tool factor in the relevant ruling once. A description alone never books an advantage.

`c.continuity.keeper()` includes local terms, available funds, operating costs, supported admissions, work and private vein information. Pass only the player's perspective to the player. The keeper owns agreements, quality evidence, curriculum, unusual effects, private discoveries and exceptional changes in demand. The engine checks transactions and persistent consequences. It does not simulate every household on the Reed Sky, independently forecast prices across every province or create an infinite restock. When supplies run out, a new harvest, trade or delivery has to cover them.

## Research and calibration

The [World Bank's International Comparison Program technical note](https://www.worldbank.org/en/brief/2021/05/20/vc-tech-2) explains comparing the price of a common basket across economies. [FAO's agricultural price definitions](https://www.fao.org/prices/en/) separate producer, wholesale and retail stages, including transport and incidental expenses. [FAO's guide to marketing costs and returns](https://www.fao.org/fileadmin/user_upload/ags/publications/cmreturns.pdf) informs the use of saleable quantities after losses. These are design references. Willowwake's currency, the settlement table, operating budgets, grade premiums, production cycles and market response are game calibration. None is a historical exchange rate.
