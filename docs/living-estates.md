# Land, works and operating capacity

Each estate identifies one owner account, a physical place, a custodian and the facilities there. A family with a three-bed cottage, a distant garrison and a branch sect can use the same service. Register only holdings established by the fiction. A ruin, a disputed claim and an intact working hall present different starting opportunities.

## Keeper survey

Use `c.estates.keys()` to find existing holdings. `c.estates.report(key).render()` gives the keeper the roll, working and installed capacity, condition, effective quality, pending construction and maintenance bill. A stranger approaching a gate might see steam above two chimneys. The keeper can reserve exact capacity and finances for a steward, inspection or credible report.

```python
from living_wuxia.estates import Installation

c.estates.establish(
    "west", "hall", "west-ridge", kind="sect",
    buildings=[
        Installation("dormitory", 36, 2, upkeep=4),
        Installation("kitchen", 30, 3, upkeep=5),
        Installation("yard", 24, 3, upkeep=3),
        Installation("furnace", 2, 4, grade=2, condition=65, upkeep=6),
    ],
    reason="The steward counted the beds and tested both firing bays.",
)
```

This survey assumes the place and charter already exist. It neither grants land title nor creates people, operators, fuel, money, herbs, a spirit vein or a teaching licence. For generated holdings, `seed(key, owner, place, members=n, kind=kind, seed=seed)` stores the actual initial survey. The number of records scales with kinds of works, including for million-member rolls. The defaults are playable assumptions for established sites.

| Holding | Starting provision |
| --- | --- |
| Founder or one-person school | Empty. Survey any standing structures separately when establishing the holding. |
| Clan or sect with at least two | Beds, kitchen and yard for the roll plus about a tenth spare, library and plots |
| At 6, 12, 24 and 60 members | Add chambers, then grazing and crafts, then firing and care, then vault and formation |
| Household | Beds, kitchen and small garden |
| Civic holding | Kitchen, clinic, workshop, yard and library |
| Other enterprise | Workshop and vault |
| Teaching terrace | Only the fixtures on valid leased plots, including the field as a garden and kiln as a furnace |

The terrace charter continues to collect its own rent. Default, loss of a plot or dissolution withdraws access. Reopening the same deed retains wear. A newly installed replacement has its own condition.

## What can be done today

Each kind aggregates installations of like capability. Slots count concurrent workstations, planting plots, animals or people depending on use. `capacity` gives working slots before reservations. Fabrication, planting, herding and chamber use account for commitments in their respective services. `grade` limits eligible designs on the existing eleven-grade creation scale. `quality` measures workmanship on a separate five-point scale. A superb common furnace cannot fire a higher-grade design.

Working slots scale down with condition, rounded down with a minimum of one while operable. Effective quality scales down with condition, rounded up. The two firing bays above support one current job at quality three. At zero condition the facility closes. In a keeper ruling where the equipment matters, `c.estates.factor("west", "furnace", required_grade=2)` supplies the equipment modifier from −2 to +2. Apply this once. Fabrication already accounts for its own station. Use the same method for a demonstrated benefit from a clinic, specialist ward formation or a local facility of another kind. It grants no automatic treatment or mastery.

For an existing opening, `c.estates.link("west", "spring-class", teachers=18)` pledges the campus. Count places that qualified teachers can cover. The yard caps that provision. Ordinary residents outside the role consume beds and meals first. Supply `occupied=` for a known local count of other residents at a branch campus. Commuters save beds but still eat. By default, an existing `organisations.support` pledge and this survey count as overlapping. The live site count governs any installed facility, even if a former pledge still lists damaged beds. Where a facility is entirely absent a separate pledge can still cover that need, including a visiting teacher at a new foundation. If a host family guarantees two additional places with its own food and tutor, record their support first and repeat the link with `independent="Two off-campus pupils hosted and taught by the Gao household."` Only that particular pledge then adds to campus capacity. A revised pledge requires fresh evidence to stack. Only one live intake can draw on this campus at once. `c.estates.refresh("west")` previews the affected admissions. A shortage halts new admissions and exposes a shortfall without expelling pupils.

## Build a new firing hall

The following assumes the hall has an authorised spender, a local crew with a copper service quote, and accessible on-site material lots held by the commissioner or builder.

```python
from living_wuxia import Stage

target = Installation("furnace", 4, 4, grade=3, upkeep=12)
bid = c.estates.estimate("west", target, "district")
stage = Stage("Refit the furnaces", "kiln-crew", "Test the flues",
              bid.work_minutes, (("firebrick", bid.bundles),))
c.estates.begin("west", target, stage, by="steward", reason="Approved winter works")
# After the agreed duration on the local clock and a successful inspection
c.estates.finish("west", "furnace", by="steward", finding="All four bays draw independently.")
```

The estimate uses local material prices, grade, quality, reusable capacity and wages. One reference bundle serves ten ordinary accommodation, training or farm slots, or one specialist station. Four hours of labour per common rough bundle increase with grade and workmanship. The default material proxy is a tool and the default wage a smith's. Change `material` and `trade` to value a different local input. The quoted prices and duration are a planning allowance. Construction requires at least the bundle count in actual material units and one local minute per bundle, even with extraordinary workers. The keeper agrees the actual lots, labour, fee and duration appropriate to the site, including any specialist prerequisites. The local service quote charges the agreed labour contract once. Materials already bought are consumed directly. A public appropriation must cover the exact fee and name the crew recipient and project `estate/west/furnace`.

The job reserves the builder and closes the bank until inspection. An interruption with `interrupted=True` leaves the old capacity in place and the expenditure spent. Use `repair(key, kind, stage, by=..., reason=...)` and then `finish` to restore the existing design. A completed ordinary district project can instead be recognised once through `adopt` when its inspected use and location match. A founder can recognise an inspected shelter as a dormitory. The keeper checks documented rights and the actual size of that shelter.

## Costs that continue

Each owned facility accrues its stated copper assessment every thirty local days. The first assessment can be paid on time without loss of service. Each further unpaid assessment takes twenty points off working condition. At six unpaid periods a sound facility stops working. `c.estates.due(key)` reads the current total. An authorised `upkeep(key, by=..., supplier=...)` transfers real funds for all full periods, retains any fractional period and removes the arrears penalty. Settle outstanding maintenance before completing a replacement. Physical damage recorded by `wear` persists until repair. Where a steward holds an active scheduled mandate, the steward can settle the bill. Merely inspecting a report never makes a payment.
