# XXXVII VII · Founding an interior with a crafted core

The reed weaver does not need to possess an innate Inner World. She has a pearl whose knot has already held back a tide, enough stamina to open the first boundary and a way to support that boundary afterwards. The pearl can become the seat of a world. A lane into that world is a separate undertaking.

## Opening a first shore

Use a mapped exterior, a living maker with a real reserve, and one finished article with actual material components. The article can come from the studio or an established Free Creation. Commissioned work must have reached its owner. A marked-up sketch, a displayed article, a borrowed ware, a consumable or a worked piece already pledged to another function cannot supply the opening. The keeper establishes the relevant trial and evidence. The engine checks the completed revision through `creation.proven`.

```python
from fractions import Fraction
from living_wuxia.creation import Design, Material
from living_wuxia.studio import Blueprint, Requirement

design = Design("A portable sea", "yu", ("contain a tide",), "Inversion", "Reed knot")
plan = Blueprint(16, 11, (Requirement("cord", 1),))
c.studio.draft("pearl", "yu", design, plan, evidence="Sketch by the knot maker")
c.creation.apply("pearl", "reed", 1, Material("Stiff", "Rings", "Snap", "cord", "Ash"))
c.studio.finish("pearl", quality=3, result="Woven pearl", evidence="The joint closed")
c.creation.test("pearl", "Salt tide", met=("contain a tide",), evidence="No leakage")

receipt = c.worldcraft.found(
    "lake", "yu", "pearl",
    name="Third Reflection", boundary="A ring of grey reeds",
    support="The knot draws on the tide at the pier",
    area_km2=1, plots={"haven": Fraction(1, 2), "well": Fraction(1, 3)},
    rate=Fraction(3, 2), costs={"stamina": Fraction(3, 2)},
    evidence="The tide turned inside the pearl",
)
```

The keys in `plots` become new atlas places. The first one is the arrival unless explicitly chosen with `arrival`. One sixth of a square kilometre remains unassigned. The founder stays at the pier. Four exterior minutes give six local minutes. The new shore has no assumed residents, roads, government, breathable air, personal knowledge or access privileges.

The payment checks the founder's balance and outlet. Using innate essence also requires its consequence. The engine validates the sites, supporting world, clock, ownership, finished grade and full bill before taking anything. It records an actual one-charge activation and keeps the seat in `creation.supports("pearl")` after the charge is spent. An additional interior requires its own core, payment and `branch` evidence.

## Guidance and custody

`receipt.guide` compares the achieved grade and the founder's demonstrated peak against the shared grade and realm tables. The grade comes from the studio. An older major-grade assessment establishes only its lowest division. The keeper explains how an unusual founder obtained and sustains this work. No new rank, years of age or innate territory are assigned. The existing threshold for surveying an unaided personal world still applies outside this funded route.

| Scene | Engine operation |
|---|---|
| Review the current holder, support, local rate and free land | `c.inner_worlds.report("lake", exterior="sky")` and `c.worldcraft.brief("lake")` |
| Make a new landing viable | Establish local conditions with `interiors.habitat` and a separately justified route and gate. |
| Gain farmland | Supply a replacement `inner_worlds.survey` and register the actual farm with `inner_worlds.plant`. |
| Speed up the seasons | `inner_worlds.retime` requires its own live function, price and ongoing support. |
| Change the physical seat | `creation.move(receipt.seat, "pearl", "larger", reason=...)` checks the new core's custody, proof and grade. Neither core can found another world. |
| Lose the seat | `creation.refit` must preserve or sever every link. A severed seat interrupts support for the world and dependent descendants without erasing their histories. |
| Establish independent support | `interiors.release` retains the existing dependencies by default. Pass the actual replacement dependencies explicitly when the world can survive independently. |
| Entrust, divide or join histories | Use `interiors.entrust`, `interiors.divide` or `interiors.union` on registered worlds. Ownership and movement of inhabitants remain separate decisions. |

Run `python3 -B -m unittest tests.test_worldcraft tests.test_inner_worlds`. Tests open and replay real worlds across all 44 grades and 30 founder ranks, including a founder at Realm I.
