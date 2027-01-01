# Package XVII · Procedural world generation and persistent exploration

A steward in Long Nacre Crofts asks which way the water was moving when you left home. The answer might be useful to a loaded trader. Above the brine pools, a row of pale shells breaks the tide line. It might mark a route home. A creature moves beside the spring.

The road, the market, the feeding ground and the people have separate histories. A discovery can survive the disappearance of the sign that first revealed it. Goods left behind stay at their recorded location. An empty stall can cost someone else a journey.

## Try the first outing

Start at the Eel Crown. This example sets two independent seeds. The first controls the life drawn at home. The second fixes the roads beyond the starting district. Keep each save private. It contains the keeper's evidence and the character's hidden aptitudes.

```sh
python3 -m living_wuxia --new --origin crown --form eel --standing merchant --choose training adept --choose coins 12 --seed 4 --save start.json
python3 -m living_wuxia --resume start.json --paths
python3 -m living_wuxia --journey start.json --way low --world-seed kelp --within 10 --save shore.json
python3 -m living_wuxia --speak shore.json --say "It was running out. Why do you ask?" --save answer.json
python3 -m living_wuxia --journey answer.json --way buy --save twine.json
python3 -m living_wuxia --resume twine.json --paths
python3 -m living_wuxia --journey twine.json --way wild --save spring.json
python3 -m living_wuxia --journey spring.json --way survey --save signs.json
python3 -m living_wuxia --journey signs.json --way gather --save crop.json
python3 -m living_wuxia --resume crop.json --paths
python3 -m living_wuxia --journey crop.json --way cut --carry 1 1 --save return.json
python3 -m living_wuxia --resume return.json --recall journey
python3 -m living_wuxia --resume return.json --recall markers
python3 -m living_wuxia --resume return.json --paths
```

The eel leaves at 06:20, reaches the crofts at 06:30 and pays two copper for a coil of kelp twine. The coil stays there when the player sets out without cargo. The pools lie six minutes from town. Examining the shells takes another six minutes and gathering one ripe portion takes four. At 06:46 the traveller can take the five-minute messenger steps back to Half-Tide Court. Only the harvested portion comes along. Return to the crofts later to pick up the twine.

The commands also accept an existing [Tern Harbour](campaign-creation.md) or [regional](starting-worlds.md) campaign. Keep `--explore` for the earlier standalone exploration examples. `--journey FILE` continues a resident's own Chronicle. Use a new file for every `--save`. The engine leaves the source save intact.

## Read the paths

`--resume FILE --paths` reads the current stop without rolling the next location, advancing time or spending anything. Numbers next to cargo refer to the pack at this stop. Check them again after each move, purchase or transfer.

| Choice for `--way` | Where it applies | Consequence |
| --- | --- | --- |
| `high` | A district gate or generated settlement | Follow the upper road. A new crossing normally takes 13–22 minutes. |
| `low` | Same departure points | Follow the drainage channel. A new crossing normally takes 8–17 minutes. |
| `back` | A generated settlement | Travel the established road to its point of origin. |
| `wild` | A generated settlement | Follow the local path 4–9 minutes to the gathering ground. |
| `town` | The gathering ground | Return to the local settlement. |
| `survey` | The gathering ground | Spend six minutes studying nearby traces. |
| `cut` | A known messenger path | Return directly to the previous settlement or starting gate, subject to load and closures. |
| `gather` | A feeding ground with a spare ripe portion | Spend four minutes collecting one unit while leaving at least one for renewal. |
| `rest` | A supported stop | Spend thirty minutes recovering up to six stamina and the corresponding walking allowance. |
| `buy` | A stocked local counter | Purchase one unit at the displayed copper price. |
| `import` | A counter with an actual delivery | Purchase one imported unit at its current price. |

Use `--within MINUTES` to limit the time authorised for a crossing. Repeat `--carry NUMBER UNITS` for different lots. Each new journey checks physical custody of the load, access to the lot, route restrictions, existing walking allowance and elapsed time. Carrying a borrowed item leaves its ownership intact. A messenger path has a total capacity of two, including one for the traveller. Use the [free-form turn system](free-form-turns.md) when the party needs a different pace, a change of form, an escort, a more specific action or a negotiated purchase.

First-time visitors who can hear and understand the local steward can answer a question with `--speak`. No gesture of support, promise to join a school or choice of witness is made for them. The existing turn watch can interrupt travel. Resolve pending business before starting a second journey. The GM can resume a stopped instruction through the usual turn controls.

## How the map grows

The engine creates one territory on the first authorised departure along an unexplored upper or lower road. A territory contains one inhabited settlement and a neighbouring wilderness site. Each settlement offers two more roads. Some wilderness sites have a third connection, a one-way path to the preceding stop. The first journey establishes the world seed. Leave `--world-seed` out on subsequent journeys. A different seed is rejected.

| Local terrain | A feature worth investigating | Work that supports the settlement |
| --- | --- | --- |
| Orchard | Blue glaze caught in a line of roots | Grafts, household orchards and the fruit trade |
| Steppe | Horsehair tied to a line of pegs | Herding, tack and riding routes |
| Tidal flats | Shells across the tide line | Net making, diving and navigation |
| Kiln country | Iron rings embedded in clinker | Lamps, flue repairs and fired wares |
| Heights | Knotted cord hanging from iron eyes | Kites, wind instruments and flight routes |
| Forest | Parallel cuts in fallen trunks | Paper making, resin and bow work |
| River | Mooring stones in the reeds | Fishing and boat repair |
| Karst | Cups carved into pale stone | Stonework and cave surveying |

A neighbouring area draws from terrains that adjoin the present one. The world seed, starting district, departure site and sequence of upper and lower roads determine each address. Visiting the other fork first leaves the geography intact. The new population belongs to one local census, independent of the starting household sample. The current generator draws hamlets of 105–199 people, villages of 201–2,900 and towns of 3,001–45,000. These ranges are a subset of the [settlement scale](../living_wuxia/demography.py). Most residents are counted in aggregate. People who need to act have individual identities and records.

The atlas stores actual route conditions. A signpost or completed crossing supplies a dated report. A keeper can later close a road, move an institution or exhaust a batch of goods. A traveller away from the scene keeps their last observation until new evidence reaches them. Use `--recall wayside` for earlier reports and `--recall gathering` for collections. Observers can miss a genuine path if a flood erases the marker. Elsewhere the same investigation can reveal the remains of earlier local work. Finding an old path never guarantees safe passage today.

This is local expansion on the existing Reed Sky. It does not allocate another continent or build every settlement on the planet in advance. Only generated territories have individual simulated histories in this system. Long-distance voyages, city-scale development, map connections between distant branches and exceptional forms remain available through the wider GM tools.

## A neighbouring economy

The next example visits two settlements. The local customer in each can buy materials after work. A pack trader may buy from the earlier settlement, travel the intervening road, pay a fee and open a counter. A closure, shortage or missing seller can prevent the delivery. The pack's price can change after arrival.

```python
from living_wuxia import explore, new_campaign

home = new_campaign(origin="crown", choices=dict(people="eel", coins=12,
                    training="adept", standing="merchant"), seed=4)
first = explore(home, "low", seed="kelp")
second = explore(first, "high")
assert "import  ·" not in second.exploration.guide()
later = explore(second, "rest")
assert "import  ·" in later.exploration.guide()
bought = explore(later, "import")
assert bought.markets.balance("player") == 9
assert bought.exploration.pack()[0][1] == "Coil of kelp twine"
assert home.now == 0
```

`explore(c, way, ...)` returns a new Chronicle. `c.exploration.go(way, ...)` advances a live campaign in place and can run inside `Archive.apply`. In Python, `carry` takes actual lot keys with counts. The tuples from `c.exploration.pack()` contain the key, name and quantity. The keeper can inspect `c.exploration.history()` and `c.exploration.land(place)`. Founding records describe first contact. Consult the ordinary ledgers for current balances, people and rights.

## A living territory

The [local council, clan and school](../living_wuxia/wayfarer_society.py) have distinct offices and powers. A clerk, elder and teacher can hold different seals on a common decision. Kinship can overlap with teaching or civil work. Each local school offers one to three supported places depending on settlement size. Its trial and the applicant's consent remain real steps. A public witness shelter requires a summons. Two private accounts of a boundary dispute can disagree. On a deeper road the new council proposes a reciprocal agreement. Its neighbour can accept, refuse or later withdraw through the diplomacy system.

The [feeding ground](../living_wuxia/wayfarer_wilds.py) has a resident spirit beast, a living source, shelter and a vein. The initial three to seven ripe portions are shared. A beast can feed, consume its portion or look elsewhere when competition leaves too little. A gathered portion spoils after one local day. Two further fruiting opportunities are scheduled, separated by two to twelve days according to habitat. The spring's delivered qi also supports growth. A cultivator who diverts the flow can reduce the next yield. Removing the final portion through a deliberate keeper action can block renewal and disturb nearby shelter. Subsequent seasons can be scheduled through the existing ecology system.

The keeper can combine an established route with a local investigation in one instruction. The travel step pays for movement. The survey makes its observation at the end of the six-minute watch, so the search spends the time once.

```python
from living_wuxia import Chronicle, Clause, Fieldwork, Pace, Step, Travel, explore, new_campaign

c = explore(new_campaign(origin="crown", choices=dict(people="eel", training="adept"),
                         seed=4), "low", seed="kelp")
land = c.exploration.land(c.atlas.position("player"))
walk = Step(Clause("act", "Follow the trail."), Travel(land.prefix + "/out"),
            location=land.wild_name, paces=(Pace("player", "stamina", 3, draw=1),))
look = Step(Clause("act", "Check the shells."), Fieldwork("survey", land.wild))
c.turns.submit(key="shells", words="Follow the trail and check the shells.",
               steps=(walk.record(), look.record()), limits="Look only.")
assert c.now == 22
assert c.atlas.reports("player", land.prefix + "/cut")
assert Chronicle.loads(c.dumps()).dumps() == c.dumps()
```

## Saves and continuation

Exploration registrations and fieldwork plans use `lw-41`. Existing residents can continue from older journals. The [expedition service](../living_wuxia/exploration.py) records the generated address and cross-checks the founding sites and census on load. Reloading rebuilds the recorded events without rolling the land again. The same archive and handover tools preserve the full Scale IX rulebook. The character's knowledge remains separate from the keeper's register.
