# XXXVII IV · Alchemy and consumable creations

The ferryman's daughter has already eaten. The keeper asks which injury she wants treated. A bell left a ringing in her ear, but the knife in her arm also carried a sliver of hostile intent. A spirit wash without the **untwine** function can ease the ringing. It cannot extract the sliver. These are two different incidents in the same body.

Use the actual harvest lot, the finished batch, the body and the incident as separate identifiers. Here a keeper has already established the workshop, maker, patient and ingredients.

```python
from living_wuxia import Formula, Ingredient, Portion

a = c.alchemy
a.appraise("cut", Ingredient(16, ("light",), years=20), evidence="Twenty growth rings")
a.appraise("pearl", Ingredient(13, ("dew",)), evidence="Ferry guild assay")
wash = Formula("Unwinding the Bell", "spirit wash", 13, 11,
               (Portion("heart", "light", 2, years=10), Portion("binder", "dew")),
               "repair", "spirit", amount=6, counter="untwine")
a.define("wash", wash, evidence="The knife maker explained the knot")
job = a.brew("blue", "wash", "hall", "yu", lots={"heart": "cut", "binder": "pearl"},
             skill=5, evidence="The guild opened the kiln")
c.advance(job.duration)  # At clock rate 1, with no intervening scene.
c.fabrication.finish("blue")
warnings = a.concerns("blue", "mei")
if not warnings:
    dose = a.use("blue", "mei", incident="blade", evidence="The knot came loose")
```

## The 32 working parts

| Part | Engine behaviour |
|---|---|
| 1. Carrier | `Formula.kind` accepts local preparations from pellets to perfumed baths. `operation` selects the actual outcome. |
| 2. Grade | `grade` spans 1–44. The major grade governs containment. Division matters for ingredient eligibility and market value. |
| 3. Assay | `firing`, `fabrication.inspect` and `creation.batch` separate purity, workmanship, strength, successful portions and remaining stock. |
| 4. Finish | The established Q1–Q5 furnace applies strength once, at one through five thirds of baseline, and yields 60%, 80%, 100%, 100%, 100% with one minimum on success. A failed firing loses stock. |
| 5. Purity | The formula ceiling limits a quantity-weighted assay. A value of 9760 means 97.60%. Thresholds for flawless, crystalline, clear, clean, clouded, impure and corrupt are 10000, 9800, 9500, 9000, 8000, 6000 and 0. |
| 6. Veins and signs | One to nine timed releases divide one budget. The keeper can record a cloud and require evidence of surviving a tribulation. Signs alone add no power. |
| 7. Stored qi | `restore` on `qi` takes basis points from 10 to 10000. A typical 100 asks for 1% of the specified realm's reference capacity. Each attempted portion draws twice the base payload from a sufficiently graded surveyed spring. |
| 8. Recipient | Realm I uses stamina. Realms II–XXX use the recipient's actual outlet, circulation, ability to refine and free capacity. Innate essence stays closed. |
| 9. Ingredients | `appraise` fixes properties to the real crop. Splitting and moving a lot preserves its identity. |
| 10. Maturity | Each role can require particular years, maturity, property and grade. Mature substitutes must still satisfy the recipe. |
| 11. Custody | The stock ledger checks freshness, locks, quantities, supplier presence and location before work starts. |
| 12. Contamination | An ingredient's named taint follows the batch and requires a risk decision. |
| 13. Station | Choose a furnace, kitchen, clinic or workshop. The work holds a specific bank and slot. Only that bank's quality, grade and wear count. |
| 14. Flame | A named flame must match. Heat and control change the workshop score. |
| 15. Craft | The station uses the actual artisan, qualification, tool, material quality, Dao, time, supplier and authorized wage. |
| 16. Research | Record a discovery or inherited recipe with evidence. `parent` points to an existing formula. Test the batch with `creation.test` against its sign and check `creation.proven` before relying on a claim. |
| 17. Ratios | Twelve stems and four pearls at two to one make four attempts and leave four stems. `portions` can reserve fewer. Role order has no bearing on yield. |
| 18. Repair | `repair` addresses one measured layer of one injury. Vitality, physical, meridians, spirit, foundation, inner_world and anchor follow Integrity. Missing counters and Dao scars still block repair. |
| 19. Cultivation | `cultivation` loans one function through Progression. `aid` instead supplies a bounded action modifier via `fabrication.factor`. |
| 20. Breakthrough | `breakthrough` lends a temporary function. The character still needs a demonstration to cross a realm. |
| 21. Enhancement | `enhancement` establishes one retained adaptation. The same benefit cannot be repeated. |
| 22. Longevity | `longevity` extends a finite prognosis by the effective years up to 10% of its prior total, once per body and benefit. Age, existing loss and conditions stay intact. |
| 23. Compatibility | Traits, conflicts, repeated families and mutually incompatible groups are tested. Unrelated preparations can coexist. |
| 24. Residue | Each serving leaves the missing purity in basis points until its duration plus residue time. A combined burden above 5000, Q1, corrupt stock or an incompatible dose requires explicit acceptance and can injure the channels. |
| 25. Spiritual poison | A fictional agent attacks spirit integrity and seals one function. A matching established resistance trait prevents that exposure. The seal expires but measured harm requires care. |
| 26. Antidote | Match the affected body, exposure key, agent and at least the original grade. Clearing the last spirit loss lifts the associated seal. |
| 27. Meals | A spiritual meal can restore stamina from actual portions. Ordinary food can remain ordinary Harvest stock. |
| 28. Wine and tea | `mature_after` gates readiness. Shelf expiry stays with the original batch when a buyer takes custody. |
| 29. Natural goods | Prepared fruits and similar goods can impart one retained function or a renewal benefit, subject to the same stock and eligibility checks. |
| 30. Consumable treasures | `treasure` spends one charge from a finite serving count for a borrowed function that expires on the original world clock. |
| 31. Commerce | `fabrication.sell` values remaining stock with local pressure, paid qi replacement, grade division and purity. It clears the payment and transfers custody. |
| 32. Contextual GM | `brief(key, body)` is private. Narrate an observed sign. Consult `pending(body)` at meaningful instants and `settle(dose.key, evidence=...)` for a due release. |

## Timing and adverse events

Use a nine-vein returning pill with `operation="restore"`, `target="qi"`, `amount=100`, `threshold=40`, `veins=9`, `interval=2` and `duration=30`. Once swallowed, the first eligible pulse resolves immediately if onset permits. The rest need an actual review at or below 40% of current capacity. Every release observes elapsed time since the last one. Passing three intervals at once cannot bank three attacks' worth of recovery. The keeper controls the scene and calls settlement. Advancing the clock alone grants no delayed effect.

Each named workshop bank keeps its own occupied slots. The best available quality wins among banks meeting the grade, with the lower sufficient grade preferred on a tie. A damaged or closed bank cannot hand unfinished work to another kiln. Restore it or abandon the job. A failed finish check leaves existing inputs committed to the original job.

Run `python3 -B -m unittest tests.test_alchemy tests.test_wing_fabrication`. The matrix actually fires and consumes a preparation at every division, covering all thirty realms and replaying the resulting chronicles.
