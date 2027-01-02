# VII · Architecture, infrastructure and large works

A ruined school may have a surveyed library, one sound building and a yard full of empty stone sockets. Holding the deed establishes who can commission repairs. It supplies neither builders nor working capacity. The procedures below also cover farms, civic works, shrines, companies, ships at berth, cavern settlements and estates inside a made world.

## The founder's decision

Yan has advertised thirty places. The school has one resident, twenty-four beds behind a half-collapsed roof, a kitchen for fourteen and a training court with eighteen places. Its visiting teachers can take fifteen. The founder eats and sleeps here. At every step the intake is limited by the smallest live provision.

| Situation | Beds for disciples | Meals for disciples | Teaching | Supported |
|---|---:|---:|---:|---:|
| On arrival | 11 | 13 | 15 | 11 |
| During the west repair | 0 | 13 | 15 | 0 |
| After inspection | 23 | 13 | 15 | 13 |
| After kitchen expansion | 23 | 17 | 15 | 15 |
| Alternative with four commuters, original beds and enlarged kitchen | 15 | 17 | 15 | 15 |

The temporary closure matters. If pupils have already arrived, the shortfall is a problem to solve in play. The ledger keeps them on the roll. The founder can arrange temporary beds, repair one separate wing first or postpone recruitment.

```python
from dataclasses import replace
from living_wuxia.reed_workshop import abandoned_sect, build

c = abandoned_sect()
a = c.architecture
beds = a.get("west").plan
kitchen = replace(a.get("pots").plan, slots=18)
assert a.project("spring", {"west": beds, "pots": kitchen}).supported == 15
assert a.project("spring", {"pots": kitchen}, commuters=4).supported == 15
assert c.admissions.vacancies("spring") == 11
bid = a.estimate("west", "hill", beds, "village")
assert bid.bundles == 3
build(c, "west", beds)
assert c.admissions.vacancies("spring") == 13
build(c, "pots", kitchen)
assert c.admissions.vacancies("spring") == 15
assert c.markets.balance("school") == 24
assert c.harvest.available("wood") == 6
assert c.harvest.available("metal") == 9
```

Each job commits eight copper to Lan and three hours on the school clock. The first requires two bundles of cedar and one of iron. The second requires four and two. Both use agreed salvaged stock. A market replacement estimate helps the founder decide whether to take the bid. It does not debit a second bill.

## The 38 working decisions

| # | Question | What changes in play |
|---|---|---|
| 1 | Who owns this site? | `estates.establish` links an account, an actual atlas place and the spending authority. A custodian may lose authority before inspection. |
| 2 | What stands here today? | `architecture.survey` enters a separately evidenced structure or a ruin at condition zero. Leave out hypothetical buildings and any capacity already in the estate's opening survey. |
| 3 | How much land remains? | `district(area=...)` measures usable square metres after older works. `space` counts both installed and reserved ground. |
| 4 | Can the foundations take it? | The survey and each `Plan` carry load in consistent site units. Reserve enough for a failed replacement to leave the previous building in place. |
| 5 | Is the setting viable? | `terrain` requirements can demand bedrock, dry access, lift, a sealed hull, underwater pressure support or a stable local law. The GM establishes the physical evidence. |
| 6 | What does the building do? | Choose a local `service`. Established industry and school names feed their actual consumers. A new service exposes working slots and a bounded estate factor. |
| 7 | Which systems will it contain? | Each plan has an exact grade from 1 to 44. The family supplies the established containment rating and the division affects material quotations. |
| 8 | Who will work there? | `Plan.realm` identifies intended scale for the keeper. `studio.inspect("wing", key).compare(rank)` compares a candidate at any of the thirty realms. Operators still need skill, power and access. |
| 9 | How well was it made? | Q1–Q5 describes the intact installation. `status` supplies effective quality after damage and closure. |
| 10 | How many can use it? | Slots represent real service units. A sound dormitory has beds, a kiln has simultaneous bays, a pasture has animal places. Condition reduces working numbers. |
| 11 | Can two similar wings coexist? | Each wing owns its installation. `estates.stations` exposes usable banks by service. Two banks can add capacity without lending their superior traits to one another. |
| 12 | Which part goes where? | Every structural role names a crop or material and a whole quantity. `begin` accounts for multiple roles drawing from one physical lot. The same three planks cannot be spent twice. |
| 13 | What can be reused? | `requirements` credits the intact proportion on a like repair. A changed plan needs its stated bill. An existing ruin remains unavailable until inspected. |
| 14 | How difficult is the project? | Complexity 1–8 scales expected worker time and minimum stage length. A foundation, roof and workshop can be separate dependent works completed in sequence. |
| 15 | What would replacement cost? | `estimate` prices actual roles through the chosen market and profession. Pass `prices` to select a basket product per role. Bills include local wages. |
| 16 | Who is qualified? | A plan can require a specific practice. A local quoted crew provides the named contractor. Booking, location and existing commitments matter. |
| 17 | Who authorised the contract? | `estates.can_spend` checks current household, charter, fund or private rights. The actual district stage names the crew, duration and lots. |
| 18 | How is it funded? | Treasury payments or matched appropriations settle the crew once. A shortage rejects the job before stock is committed. |
| 19 | What is unavailable while building? | The individual wing closes while the district owns its work. Other banks remain available. An active builder cannot take a simultaneous incompatible job. |
| 20 | When is it ready? | `architecture.finish` checks elapsed site time and the keeper's finding. An interruption preserves earlier works and leaves spent supplies and fees spent. |
| 21 | What depends on it? | `needs` links named local works. A failed bridge pier can close the deck and the connected road. Cyclic support is rejected. |
| 22 | Which staff are present? | A crew-dependent wing uses one live `rosters` booking at the site, on the owner's roll. A future shift cannot staff the present hour. |
| 23 | Where does power come from? | `operate(duration=...)` spends one actual husbandry branch delivery at the plan's rate per local minute. Competing farms, chambers and formations share available delivery. An unpowered wing stays closed. |
| 24 | Can the administrator close it? | Set the intended `staff` and `closed` state in `operate`. A quarantine, a failed inspection and structural loss can have different remedies. Prepaid time continues to pass. |
| 25 | How are residents counted? | `estates.link` counts other residents, actual beds, meals, commuters and qualified teaching places. An independent pledge requires evidence. |
| 26 | What will change before I pay? | `project` checks the planned footprint and forecasts full service on the changed wings. `forecast` accepts a specific partial-capacity scenario. Neither mutates cash, admissions or works. |
| 27 | Can we staff an industry? | Fabrication reserves one physical station and remembers its grade, effective workmanship and slot. A disabled high-grade kiln cannot borrow the condition of a low-grade one. |
| 28 | Can it raise crops or animals? | Garden and pasture banks flow into `husbandry.plant` and `house`. Bring actual seed, animals, feed, keeper and supply. `pick` and `tend` record produced lots. |
| 29 | Can it support cultivation or creation? | Chambers use local delivery. Forges support fabrication, treasure repair and body assembly. A booked station is unavailable for a second studio project. |
| 30 | What must be maintained? | `estates.due` accrues assessments every thirty local days. Arrears past the first assessment reduce condition by twenty points per period. `upkeep` transfers real funds. |
| 31 | How does a siege change the site? | `damage` applies measured structural wear after working protection. `bypass=True` records a demonstrated way past it. The keeper chooses the struck wing and pressure from the scene. |
| 32 | Can we repair or expand it? | Use an existing key and service with a new stage. Restoring a like wing preserves its previous closure and power deadline. A redesigned installation must be commissioned for its new circumstances. |
| 33 | What happens to local travel? | `connect(key, "road", route, ...)` binds a physical endpoint. Closure affects actual route planning. Someone relying on a stale report may still believe the road open. |
| 34 | What happens to distant passage? | A linked `"gate"` requires a working wing as well as a valid directional opening, capacity, modes and cosmic support. It grants no free return. |
| 35 | What can a mobile installation serve? | Register a carrier body and its berth. Its wing contributes to local capacity only while the carrier is present. Use existing travel and freight records for movement. Occupants and cargo keep independent locations. |
| 36 | Can a workshop contain a world? | [Worldcraft](creation-worlds.md) commits an article, a demonstrated result, a physical seat and opening costs. Each district inside it shares the measured plot with other districts at that place. |
| 37 | Can an inner settlement persist? | `inner_worlds.survey` protects allocated district land on redistribution. Local clocks govern construction and bills. A severed world seat can suspend dependent services. Residents, governments and history remain separate records. |
| 38 | What can run without the player? | A steward with actual spending rights can authorise work. Existing mandates, rosters and production schedules handle recurring duties. `brief` reports pending works, shortages and intake. `history` records decisions. Let the keeper surface material changes and ask for decisions with real stakes. |

## Recovery and follow-through

If the school's yard collapses, `c.architecture.damage("court", 100, evidence="The supporting wall fell", bypass=True)` changes the school immediately. Recheck admissions, work in progress and dependent routes. The old inspection can remain true as a historical observation. A repair requires a new crew, supplies and evidence.

See [estate operations](living-estates.md), [the live school tests](../tests/test_architecture.py) and [independent station allocation](../tests/test_wing_fabrication.py).
