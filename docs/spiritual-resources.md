# Spiritual resources and the local economy

At Salt Ferry a cracked, partly charged stone might be the family's winter food budget. An elder can buy it and recover only a few tens of qi. The elder may still need that stone for its particular affinity. A seller's need, the buyer's reserve, the local quotation and the stone's measured contents are separate facts.

## Buy a stone and absorb six drops

Run this example at the repository root. The stone belongs to its seller, changes hands for copper, and loses the six actual drops that its buyer absorbs. A Domain Formation elder absorbs a small dose quickly. The exercise leaves the remaining four drops intact.

```python
from living_wuxia import Body, Chronicle, Person, Place, SpiritStone, Ware, Installation
from living_wuxia.cosmology import LOCAL_CLUSTER, WorldProfile

c = Chronicle()
c.add_world("sky")
c.cosmos.chart("sky", WorldProfile("Sky", "Mist", "Rain"),
               cluster=LOCAL_CLUSTER, reason="Survey")
c.atlas.add_place("pier", Place("sky", "Salt Ferry"))
for name, rank in (("Yu", 3), ("Mei", 11)):
    c.people.add_person(name, Person(name), Body("Human"), place="pier")
    c.progression.establish(name, rank, basis="School register")
    c.energy.adopt(name, full=name == "Yu", evidence="Morning examination")
c.economy.open("quay", "pier", reason="Spring auction")
c.markets.fund("Mei", 1000, "Journey funds")
c.estates.establish("hall", "Yu", "pier", buildings=(Installation("workshop", 1, 5),))
s = c.spiritual_resources
s.survey("hall", 3, affinity="water", evidence="Followed the spring to the source")
c.husbandry.allocate("hall", {"workshop": 20}, reason="Stone cutter's turn")
c.advance(5)
shell = SpiritStone("Quarry", "Water", "White", "Sound", "drop", 10, 0)
c.markets.register("pearl", Ware("Pearl", "Intact", "pier", "Yu", "Yu", shell),
                   "Recovered from the old hall")
s.assay("pearl", 3, purity=90, evidence="Nine parts in ten survived distillation")
assert s.charge("pearl", "Yu", 10, estate="hall", evidence="Polished in the hall") == 100
assert c.husbandry.available("hall", "workshop") == 0
assert s.quote("quay", "pearl", character="Water") == 273
s.buy("quay", "pearl", "Mei", character="Water", limit=300, evidence="Both accept")
assert c.markets.balance("Mei") == 727 and c.markets.balance("Yu") == 273
s.intake("pearl", "Mei", 6, "school", evidence="Unsealed six drops")
assert c.energy.profile("Mei").amount == 0
c.renewal_flow.connect("Mei", lot="school", evidence="Refine the current")
c.advance(1)
c.renewal_flow.disconnect("Mei", reason="The six drops are spent")
assert c.energy.profile("Mei").amount == 54
assert s.remaining("pearl") == 36
assert Chronicle.loads(c.dumps(compact=True)).dumps() == c.dumps()
```

## What an assay means

`standard(rank)` in `living_wuxia.spiritual_resources` gives the base qi in one tested unit, the required creation grade, and the ordinary renewal of a surveyed spring in local minutes. The smallest storage unit holds at least one qi. Rank I describes externally stored energy. A practitioner who has only tempered the body still uses vital effort. Above I a full ten-unit stone stores a tenth of the reference capacity before purity losses.

| Resource comparison | Qi per unit | Raw qi at ten units | Required grade |
| --- | ---: | ---: | --- |
| I | 1 | 10 | Common |
| III | 10 | 100 | Common |
| VI | 100,000 | 1,000,000 | Uncommon |
| XI | 10,000,000,000 | 100,000,000,000 | Exceptional |
| XVI | 10¹⁹ | 10²⁰ | Heaven |
| XX | 10³¹ | 10³² | Saint |
| XXX | 10⁶¹ | 10⁶² | Primordial |

Use an empty existing `SpiritStone`, or a historical stone explicitly measured one-to-one in `base qi`. A night of lamp light has no automatic high-realm conversion. Each assay is recorded once. The market ware retains custody and charge. `c.markets.drain` still reduces the same quantity. Every percentage lost to impurity is spent on release. An unrefined intake lot must then pass through actual personal absorption or another established refinement method. A full body takes no further automatic intake.

A personal charge costs the exact gross amount and needs enough energy quality and usable output. A school charge debits the unspent `workshop` branch and needs authority, a local working station of the right grade and a tested source. The full workshop costs five shares divided by effective quality, rounded up. A worn quality-two workshop spends two and a half times as much as a quality-five workshop. Charging never creates a fresh title or changes the clock of custody.

## Price, permission and power

The local stone quotation supplies a reusable shell comparison worth a twelfth of the standard market value, adjusted by grade. The remaining eleven twelfths price the actually recoverable qi against ten units of the local reference. An incompatible or unsound item has no assessed bid for that use. The default benchmark is III. Use `local_rank` to describe the stones ordinarily sold in a higher market, `freight` for extra transport cost and `price` for agreed terms. No universal conversion from spiritual energy to civic currency applies. Direct purchases debit real accounts, move the original market ware and record the sale for local demand. Consignments and auctions continue through the broker.

`s.provision("hall", "formation", 11, kind="upkeep", seconds=600)` counts complete ten-minute intervals the unspent branch could supply at the reference rate. This is a forecast. A working formation still consumes its stated draw through the ordinary battle or estate service. Another tenant, a ward, a cultivation chamber, a farm and a workshop can compete for the same deliveries. Broken spring conditions, lowered grade and physical deterioration reduce what remains usable. A newly surveyed spring starts with no stored deliveries. Its base renewal matches a reference practitioner absorbing continuously. Its storage ceiling is one hour of that flow and its outlet is twice the normal rate.

If an estate already has a spring, `s.certify("hall", 11, evidence="Surveyor's return")` can establish a grade supported by its existing renewal, outlet and physical properties. The certification applies to that same vein across every tenant. It adds no stock or deliveries. Its rate stays unchanged.

A completed `c.husbandry.chamber` sitting at a measured spring checks calendar time, the actual seat, competing absorption, personal throughput, source rate and delivered power. The weaker of the chamber's and the spring's grades limits throughput. Personal affinity and chamber quality affect losses. Historical low-output chambers keep their recorded limits.

## Pills and rechargeable artefacts

Pass `s.pill(11, "Moon Dew", "Restore qi", shares=1)` to `c.fabrication.begin` as a regular recipe. Each input serving requires two units of assayed power at the original furnace, including losses and spoilage. Potency and yield still follow materials, skill, tools and station quality. The shop's proposed replacement cost accounts for the full batch's energy divided over the successful doses. Explicit trade terms remain available. Expiry, overlapping medication, adverse conditions and the recipient's current circulation and outlet can prevent or complicate a dose. An ordinary historical recipe retains its existing terms.

A working sword, ward or flying vessel can have a finite `c.creation` function. Use `s.tune("lift", 11, kind="movement", seconds=600, evidence="Ten minutes aloft")` once to price one activation. For an instantaneous sword art, use `kind="signature"` and omit `seconds`. The equipment keeps its current charge and original limit. Check `s.refill_cost("pearl", "lift", 1)` for the number of whole stone units required, energy committed and loss to purity or unused residue. A stone must meet the concentration grade. `s.refill("pearl", "Mei", "lift", 1, evidence="At the landing")` drains it and restores one use on that original function. An exhausted stone, missing part, revoked agreement or wrong seat can prevent recharging. Physical wear and personal activation costs remain. A charged engine still needs its flight route and a pilot.
