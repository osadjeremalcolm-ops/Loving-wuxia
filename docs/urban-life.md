# Package XIX · Urban life and settlement development

At White Wren Pilgrim Ford, a pile master has marked the waterline in chalk. The merchants want an arcade here so porters can take grain straight up to the teaching terrace. The city will inspect the work, but the pile crew still needs a patron. There are lanterns moving towards the river and the innkeeper has a room over the kitchens. Across the bazaar, a night scribe is looking for someone who knows how to keep moon ink from beading on fresh paper.

## Find your way

Start at any [Long Meridian landing](large-civilisations.md). If you have a save from an earlier district, follow an [upper or lower road](persistent-exploration.md) first. Inspecting the board is read-only. The first walk from the station creates the streets in that city. Each visit thereafter uses the same residents, prices, claims, licences and remaining stock.

```sh
python3 -m living_wuxia --new --origin crown --form eel --standing merchant --choose training adept --choose coins 100 --seed 4 --save home.json
python3 -m living_wuxia --journey home.json --way low --world-seed kelp --save crofts.json
python3 -m living_wuxia --journey crofts.json --way city --save landing.json
python3 -m living_wuxia --journey landing.json --way streets --save quay.json
python3 -m living_wuxia --resume quay.json --paths
python3 -m living_wuxia --journey quay.json --way stage --save square.json
python3 -m living_wuxia --journey square.json --way festival --option lantern --save feast.json
python3 -m living_wuxia --journey feast.json --way beans --option boat1 --save game.json
```

The examples below branch from these files. Each `--journey` authorises one action. A choice after `--option` belongs to the current activity. Use `--resume FILE --paths` to see the board, `--resume FILE --recall street` to revisit actions and `--resume FILE --recall wayside` for descriptions you saw on arrival. Saves contain private keeper records.

| From | Walking choices | What is here |
| --- | --- | --- |
| City, capital or cultivation metropolis | `streets` | Go down to the quay |
| Quay | `inn`, `homes`, `stage`, `bazaar`, `station` | Meals, lodging, property, performances and public works |
| Bazaar | `auction`, `alley`, `watch`, `terrace`, `quay` | Spirit stones, the night counter and the guard precinct |
| Teaching terrace | `guild`, `compound`, `hall`, `bazaar` | Trades, sect preparation and supervised exercises |
| Quay or terrace after opening the arcade | `bank` | A shorter crossing and a grain landing |

Leave a venue using the name of its street. For instance, walk from the inn to `quay` and from the guild to `terrace`. Use `--way station` from the quay to catch a barge, return home or cross a border. The city centre retains its existing court, academy and market choices.

Walking spends the traveller's usual stamina and walking allowance. A street has a load limit of eight including the traveller. `--within` and `--carry` use the ordinary journey rules. `rest` recovers stamina over half an hour. `wait --option 90` lets ninety minutes pass in place without a recovery bonus. Waiting accepts 1–1,440 whole minutes. Either choice gives people with their own plans time to act.

## Stage, kitchen and courtyard

A public procession starts at 17:00 on the day these streets first enter play and every fifth day afterwards. Join once per procession with `--option drum` or `--option lantern` while at least half an hour remains before 23:00. The rite records the participant's contribution and the custom they learned. Returning Oars commemorates ferries lost in the fog. Elsewhere, a family might leave a place for the unnamed dead or honour the roofers who stayed through a flood.

The Six Beans table is open 08:00–22:00. Choose a sign and a stake of one or two beans. Boat beats market, market beats rain and rain beats boat. A match lasts three rounds of ten minutes. The other player keeps their own hand. The day, the people and the street identify the match. Coming back after a round keeps both scores. A fresh local day permits a new match.

```sh
python3 -m living_wuxia --journey game.json --way beans --option market2 --save second.json
python3 -m living_wuxia --journey second.json --way beans --option rain1 --save result.json
python3 -m living_wuxia --journey result.json --way quay --save evening.json
python3 -m living_wuxia --journey evening.json --way inn --save inn.json
python3 -m living_wuxia --journey inn.json --way meal --save supper.json
python3 -m living_wuxia --journey supper.json --way lodge --save dawn.json
python3 -m living_wuxia --journey dawn.json --way quay --save morning.json
python3 -m living_wuxia --journey morning.json --way homes --save lane.json
python3 -m living_wuxia --journey lane.json --way deed --save keys.json
python3 -m living_wuxia --journey keys.json --way sleep --save rested.json
python3 -m living_wuxia --journey rested.json --way resell --save sold.json
```

A meal takes fifteen minutes, costs two copper and restores up to four stamina. The kitchen starts with 32 portions and closes at 22:00. A bed costs five copper and allows eight uninterrupted hours of sleep. Buying a courtyard costs 48 copper in a provincial city, 64 in a capital and 80 in a cultivation metropolis. Title appears in both the estate register and the public claim. The owner can sleep there for free or sell back at three quarters of the listed price if the steward has the cash. Buying property leaves the player's usual residence unchanged.

## Stone auction and the night market

```sh
python3 -m living_wuxia --journey quay.json --way bazaar --save market.json
python3 -m living_wuxia --journey market.json --way auction --save stone.json
python3 -m living_wuxia --resume stone.json --paths
python3 -m living_wuxia --journey stone.json --way bid --option 9 --save bid.json
python3 -m living_wuxia --journey bid.json --way hammer --save bench.json
python3 -m living_wuxia --journey bench.json --way infuse --save pulse.json
python3 -m living_wuxia --journey pulse.json --way bazaar --save return.json
python3 -m living_wuxia --journey return.json --way alley --save lane-night.json
python3 -m living_wuxia --journey lane-night.json --way shadow --save purchase.json
python3 -m living_wuxia --journey purchase.json --way witness --save evidence.json
python3 -m living_wuxia --journey evidence.json --way bazaar --save crossing.json
python3 -m living_wuxia --journey crossing.json --way watch --save guard.json
python3 -m living_wuxia --journey guard.json --way report --save verdict.json
```

The auctioneer opens 05:00–23:00 with one consigned stone and a funded rival. A bid commits a two-copper deposit. `retract` returns the deposit before settlement. Calling `hammer` settles the leading bid even when another person wins. The stone stays at the purchase hall's recovery bench. Its owner can spend one of two to four pulses to recover up to four missing stamina each time.

The alley guild sells finite incense packets from 18:00 to midnight. A direct comparison of the certificates takes thirty minutes and requires no purchase. At the precinct, the inspector can admit the evidence and order the counter shut. Only a documented buyer has a financial claim. The inspector collects what the dealer can pay and leaves any balance outstanding. A conviction concerning the marks settles no question about the contents of the incense.

## Learn a trade or test a sect reading

```sh
python3 -m living_wuxia --journey market.json --way terrace --save rise.json
python3 -m living_wuxia --journey rise.json --way guild --save guild.json
python3 -m living_wuxia --journey guild.json --way apprentice --save apprentice.json
python3 -m living_wuxia --journey apprentice.json --way observe --save lesson.json
python3 -m living_wuxia --journey lesson.json --way assist --save sample.json
python3 -m living_wuxia --resume sample.json --paths
python3 -m living_wuxia --journey sample.json --way prove --option wait --save passed.json
python3 -m living_wuxia --journey passed.json --way commission --save paid.json
```

The guild and hall teach between 06:00 and 22:00. Leave enough time to finish. Each apprenticeship covers a specific task in rain cape stitching, lyre bridge fitting, moon paper sizing or incense seal packing. In this example the scribe needs a sheet that will hold luminous ink. The apprentice sees a demonstration, assists on a second piece and submits an independent sample. Here `wait` is the choice to let the sizing dry. Different trades ask different questions.

The portfolio keeps failed attempts and corrections. Passing earns recognition for that task and a journeyman's authority to take orders. One funded hour earns eight copper. The bench starts with five orders. Grain deliveries can bring more. Skill in a practice piece gives no claim to mastery of the whole profession.

A different branch uses the Night Reed Academy's torn chart. The three slips in this particular campaign join in the order `132`. Admission, a current licence and reading the page precede model practice.

```sh
python3 -m living_wuxia --journey landing.json --way petition --save offer.json
python3 -m living_wuxia --journey offer.json --way trial --order 132 --save chart.json
python3 -m living_wuxia --journey chart.json --way accept --save disciple.json
python3 -m living_wuxia --journey disciple.json --way read --save page.json
python3 -m living_wuxia --journey page.json --way streets --save school-road.json
python3 -m living_wuxia --journey school-road.json --way bazaar --save school-market.json
python3 -m living_wuxia --journey school-market.json --way terrace --save approach.json
python3 -m living_wuxia --journey approach.json --way compound --save school.json
python3 -m living_wuxia --journey school.json --way prepare --option academy --save model.json
python3 -m living_wuxia --journey model.json --way terrace --save steps.json
python3 -m living_wuxia --journey steps.json --way hall --save hall.json
python3 -m living_wuxia --journey hall.json --way drill --option cover --save insight.json
```

At a shared capital the compound can prepare an `archive` or `inner` exercise. A great empire has its senior school in the cultivation metropolis. The attendant tests an interpretation against a model and records the result separately from the preserved leaf. An unsuccessful interpretation permits another attempt. A successful demonstration leaves cultivation rank unchanged.

## Develop the waterfront

```sh
python3 -m living_wuxia --journey quay.json --way sponsor --save works.json
python3 -m living_wuxia --journey works.json --way wait --option 120 --save crew.json
python3 -m living_wuxia --journey crew.json --way inspect --save span.json
python3 -m living_wuxia --journey span.json --way bank --save arcade.json
python3 -m living_wuxia --journey arcade.json --way portage --save shipment.json
python3 -m living_wuxia --journey shipment.json --way terrace --save shortcut.json
```

The opening subscription costs 12 copper. The public fund reserves the whole amount for the crew. The player may spend the next two hours elsewhere. Return to the quay for inspection. A failed inspection still incurs the contracted cost. A sound arcade connects the quay and teaching terrace. Each of six funded shipments pays six copper to the porter and places an eight-copper order with the guild. One shipment can land each local day. This creates a reason to maintain the crossing even after all five opening guild orders are complete.

After seven days the landing needs attention. Commercial work stops until maintenance passes inspection. The footway stays usable. The keeper can record physical damage or destruction after a specific event. The paths out stay open so people already on the bank can leave.

| Condition | Subscription | Crew time |
| --- | ---: | ---: |
| Surveyed plot | 12 copper | 120 min |
| Review overdue | 4 copper | 45 min |
| Damaged | 8 copper | 90 min |
| Destroyed | 16 copper | 180 min |

```python
from living_wuxia import Chronicle, new_campaign

c = new_campaign(origin="crown", seed=4, choices={"people": "eel", "coins": 100})
c.exploration.go("low", seed="kelp")
for move in ("city", "streets", "sponsor"):
    c.exploration.go(move)
c.exploration.go("wait", option="120")
c.exploration.go("inspect")
town, = c.urban.history()
assert c.urban.status(town.hub) == "prosperous"
c.urban.damage(town.hub, destroyed=True, reason="A flood carried off the timber deck.")
assert c.urban.status(town.hub) == "destroyed"
c.scenes.pause("player", "The quay has been roped off.", location=c.atlas.place(town.site("quay")).name)
assert "closed" in c.exploration.guide()
assert Chronicle.loads(c.dumps()).dumps() == c.dumps()
```

## What persists

The three districts cover the area near a landing. The neighbourhood survey assigns residents inside the city's existing count and leaves the rest in other neighbourhoods. The game names the people needed for play. Their lives, custody, working hours, skills and first-hand knowledge stay in the same chronicle as the city. A basket porter has five days of journeys between quay and bazaar. A closed road can prevent a trip. A schedule alone never moves a person.

The current release develops one waterfront project per city. Deeds, auctions, local jobs, meals and classes have finite opening supplies or places. Keepers can use the existing institutions, commerce and public works systems to create further opportunities. The `lw-43` journal includes streets and activities in the same Scale IX portable book. Earlier saves can continue at their previous landing before entering the new streets.
