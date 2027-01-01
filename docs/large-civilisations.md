# Package XVIII · Procedural civilisations and large-scale world generation

At Pilgrim Ford, the ferry households have a problem. Clerks on both banks have called up the same boat for winter service. The road warden has sealed the two registers together. A keeper in the capital will read them if someone can catch the barge in time.

Across the water the Night Reed Academy has put out three strips of a torn teaching chart. The examining room is open now. You can attempt the reconstruction, take the packet, earn some copper sorting bags, or leave on the next relay. No one has made a promise on your behalf.

## Play the courier

Start from a [district](starting-worlds.md) and take one [road](persistent-exploration.md). The second seed fixes this particular world. The academy charts, institutions, goods, terrain, names and crossings can differ in another campaign. Keep private saves separate from player-facing text.

```sh
python3 -m living_wuxia --new --origin crown --form eel --standing merchant --choose training adept --seed 4 --save home.json
python3 -m living_wuxia --journey home.json --way low --world-seed kelp --save coast.json
python3 -m living_wuxia --journey coast.json --way city --save city.json
python3 -m living_wuxia --resume city.json --paths
python3 -m living_wuxia --journey city.json --way audit --save packet.json
python3 -m living_wuxia --journey packet.json --way capital --save capital.json
python3 -m living_wuxia --journey capital.json --way deliver --save receipt.json
python3 -m living_wuxia --journey receipt.json --way east --save dynasty.json
python3 -m living_wuxia --resume dynasty.json --paths
```

The clock in this example starts at 06:20. The lower road takes ten minutes. The relay leaves at 07:00 and reaches the province at 19:00. Collecting the packet takes half an hour. The last provincial barge has gone, so the next one leaves at 06:00 the following day. Arrival at the record hall is at 11:00.

The audit has physical custody. The player learns the destination, sees the seal broken on delivery and gets a receipt. Only the receiving officer reads the sheets. The regent considers the latest corroborated return at the first reading, two local days after that court enters play. A later delivery can add evidence to the file. It cannot change a vote already cast. The timetable on the board tells you how long remains.

Leaving the register with the warden, losing the clerk's authority, returning with a different country's packet and reaching the correct official in time have different consequences. A favourable vote still leaves other seals to collect.

## Travel farther or come home

Each command here continues from `dynasty.json` above.

```sh
python3 -m living_wuxia --journey dynasty.json --way east --save empire.json
python3 -m living_wuxia --journey empire.json --way metropolis --save summit.json
python3 -m living_wuxia --journey summit.json --way work --save wage.json
python3 -m living_wuxia --journey wage.json --way capital --save imperial-seat.json
python3 -m living_wuxia --journey imperial-seat.json --way west --save return.json
python3 -m living_wuxia --resume return.json --paths
python3 -m living_wuxia --journey return.json --way import --save cargo.json
python3 -m living_wuxia --journey cargo.json --way west --carry 1 1 --save landing.json
python3 -m living_wuxia --journey landing.json --way city --carry 1 1 --save province.json
python3 -m living_wuxia --journey province.json --way local --line 1 --carry 1 1 --save shore.json
python3 -m living_wuxia --resume shore.json --paths
```

These times are local to the Reed Sky. Capacity is a weight allowance of six per departure, including one for the traveller. Confirm the numbered goods in `--paths` before using `--carry NUMBER QUANTITY`. A parcel left at a landing stays there. Passengers on the public services pay no fare and spend no walking stamina. Waiting, the crossing itself, other commitments, spoilage, timetable changes, closures and occupied capacity all matter. `--within MINUTES` limits the entire leg including the wait. An impossible first outing leaves no country or market behind in the live game.

| At the start of the leg | Choice | Service | Departures | Duration |
| --- | --- | --- | --- | --- |
| Explored settlement or first provincial city | `city` or `local` | District relay | 07:00, 19:00 | 12 hours |
| Provincial city or its capital | `capital` or `city` | Sky barge | 06:00, 12:00, 18:00 | 5 hours |
| Capital | `east` or `west` | Continental cloud ferry | 08:00 | 24–46 hours |
| Great empire's capital or cultivation metropolis | `metropolis` or `capital` | Sect sword convoy | 05:00, 17:00 | 11 hours |

The first provincial city is a shared terminus. A second settlement joins it when first used. The line numbers follow the order of connection and survive reopening. A public board shows known schedules, current local notices and choices. Consulting it never creates the next country. A report in someone's memory retains the conditions they originally saw.

## Study at three institutions

Branch from `city.json` above. Listen to the examiner, then look at the chart. Slip 1 ends in a lamp. Slip 3 begins with the lamp and ends in mist. Slip 2 begins in mist. For this chart `132` is a continuous line. Each institution supplies a separate exercise.

```sh
python3 -m living_wuxia --journey city.json --way petition --save offer.json
python3 -m living_wuxia --journey offer.json --way trial --order 132 --save chart.json
python3 -m living_wuxia --journey chart.json --way accept --save disciple.json
python3 -m living_wuxia --journey disciple.json --way read --save primer.json
python3 -m living_wuxia --journey primer.json --way capital --save archive.json
python3 -m living_wuxia --journey archive.json --way petition --save invitation.json
python3 -m living_wuxia --journey invitation.json --way trial --order 3421 --save copy.json
python3 -m living_wuxia --journey copy.json --way accept --save copyist.json
python3 -m living_wuxia --journey copyist.json --way read --save register.json
python3 -m living_wuxia --journey register.json --way petition --save senior.json
python3 -m living_wuxia --journey senior.json --way trial --order 45321 --save restored.json
python3 -m living_wuxia --journey restored.json --way accept --save inner.json
python3 -m living_wuxia --journey inner.json --way read --save commentary.json
python3 -m living_wuxia --resume commentary.json --recall city
```

The district teacher can hold an examiner's commission in the first provincial academy. The academy opens three to nine outer places. An ancient family keeps one guest copyist's post. One branch controls the archive key and another receives the estate rents. A successor needs both authority and the actual study copy to supervise readers. The family custodian also holds a voice at court.

The senior sect has one inner place in this intake. Great and Peak sects share the capital with the family archive. A guest copyist there can petition again for the senior school. An Ancient Sect in a great empire examines at its own metropolis. Every senior appointment also requires the provincial and archive trials in that country.

- `petition` requests the terms. `decline` ends this application, including withdrawal after a deferred acceptance.
- `trial --order DIGITS` takes thirty minutes and one stamina. Use every numbered slip once. A malformed order is rejected before play. A complete but incorrect sequence uses time, leaves an assessment and permits a fresh attempt.
- `accept` records consent. An unqualified candidate receives the outstanding requirements. No place is reserved. Once qualified, accept again to take the post if still open. A correct answer by itself never enrols anyone.
- `read` takes thirty minutes and one stamina. The reader must be present with sight, hold a role and a valid licence, and have a supervisor with the surviving leaf. At a shared desk the least studied eligible page comes first. The observation enters the character's record. The sealed corrections stay private. Interpretation, practice, mastery and breakthroughs remain separate.
- `--speak FILE --say "..." --save NEXT` can answer a first greeting in the ordinary conversation system. Answering in character is independent of the formal application.

## Livelihoods and continental trade

A provincial office offers four copper for sorting relay bags. A capital offers five to match customs tallies. A metropolis pays six to wash teaching slates. Each `work` shift takes 90 minutes and three stamina. A public office starts with 120 copper. It pays from its own balance and records attendance once per person, site and local start day. `rest` uses the ordinary half-hour recovery rules.

Each active city draws a craft from sixteen lines. A supplier holds a finite batch. A maker buys material, runs the workshop and delivers a commission to a funded customer for inspection. A player can `buy` from the same stock. An empty counter can cost a worker a contract or a trader a load.

Where the nearer capital still has supplies, a bonded carrier checks the board, buys a consignment, travels for 52–96 hours, pays duty on arrival and unpacks before `import` becomes available. The opening duty is one copper plus a copper for each day or fraction of a day under way. The carrier reviews the asking price against landed cost. Two exporting journeys compete for the same source. Each initial commission and consignment is finite. Further contracts, replenishment and recovery of stranded goods use the existing workshop and merchant systems.

## A keeper's view

The Long Meridian occupies one of 108 greater continents. Its 510 billion square kilometres and 2.5 trillion usual residents come from the existing continental budgets. The relay connects districts across the Reed Sky without moving the original settlement or assigning it a second home.

| Government | Opening residents | Area in km² | Capital residents | Question before the court |
| --- | ---: | ---: | ---: | --- |
| Hereditary kingdom | 80–270 million | 1.5–9.5 million | 6–19 million | Two banks requisition one boat |
| Imperial dynasty | 480 million–2.65 billion | 9–92 million | 24–94 million | A weaver appears on two household rolls |
| Great empire | 4.8–27 billion | 85–900 million | 120–460 million | Two garrisons demand the same remounts |

Every country includes a provincial city of 260,000–990,000. A great empire also has a cultivation metropolis of 540 million–1.68 billion. These are active sites. The other residents occupy the unassigned part of the national roll. Every city is included in its country, every country in the continent. The engine checks area and resident headroom when adding a country. It assigns a local distribution of forms and classifies all twenty cultivation realms, reserving space for the actual teachers and officials. Lasting changes to a tracked resident propagate through classified rolls. The posted opening figures stay dated.

The starting kingdom is at position zero. Its eastern neighbour is a dynasty, followed by an empire. To the west the order is reversed. More distant positions draw from the world seed. A country enters play when its connection is first made. The clock then governs its traffic, institutions and residents even while the traveller is away. Settlements are represented by their active public sites and population rolls. The engine does not enumerate every street or simulate trillions of individual turns.

```python
from living_wuxia import Chronicle, new_campaign

c = new_campaign(origin="crown", choices={"people": "eel", "training": "adept"}, seed=4)
c.exploration.go("low", seed="kelp")
for choice in ("city", "audit", "capital", "deliver", "east"):
    c.exploration.go(choice)
    assert not c.turns.current()

kingdom, dynasty = c.civilisations.history()
assert c.civilisations.at(c.atlas.position("player")) == dynasty
roll = dynasty.seat + "/residents"
assert c.population.path(roll)[1:4] == (dynasty.prefix + "/residents", "long-meridian", "greater")
assert len(c.practitioners.current(roll).cumulative) == 20
assert c.courts.motion(kingdom.prefix + "/succession").assents == {"records seal"}

c.diplomacy.end(dynasty.prefix + "/border", kingdom.prefix + "/court",
                by=kingdom.prefix + "/ruler", basis="The two customs houses dispute the duty.")
for leg in ("/outward", "/inward", "/freight"):
    assert c.atlas.conditions(dynasty.prefix + leg).closed
assert not c.atlas.conditions(dynasty.prefix + "/province").closed
c.scenes.pause("player", "The ferry office has posted a notice.", location=dynasty.seat_name)
assert "closed" in c.exploration.guide()
assert Chronicle.loads(c.dumps()).dumps() == c.dumps()
```

Each state has territorial jurisdiction plus local appeal, customs and, where applicable, tribute rights. The two courts must maintain their jurisdictions and capital customs rights for the bilateral compact to work. Either can end it. Both passenger directions and bonded freight honour the same border. Physical closures still apply. A change of sovereign can leave the compact in force while suspending an unbegun personal warrant.

A kingdom requires two assenting seals. A dynasty or empire requires three. The keeper resolves the other participants' choices with `c.courts.vote`, closes the sitting with `c.courts.close` and can use `living_wuxia.sovereign_courts.succeed` after a passing vote with the claimant and keeper present. Only the regent has a scheduled ballot. The player has no implied vote or authority over succession.

The journal records each country's founding survey and relay connections. Reloads use recorded places, offices, contracts, clocks and reports. New country records and city work use `lw-42` and travel with the existing Scale IX portable book. Earlier saves keep their previous format until they use the new features.
