# XL · Growing a second ring

A salt horn can persuade the ground that another traveller has already crossed. Blue Lip wants her calf to reach the flower bank before night. A pale line has appeared beside the original ring on her heel. Three other horns have seen the line. One expects a deeper track, another expects flowers and the third remembers a sister who lost the use of her foot.

## One living cultivator

For a new campaign use a [wild origin](beast-openings.md). For a creature already in play use its body, person, species, actual reserve and established attainment. Blue Lip already has those records in this older encounter. Her growth begins when the keeper opts her in.

Run the following examples in order.

```python
from fractions import Fraction
from living_wuxia import Chronicle, ChangePath
from living_wuxia.beast_cultivation import NativeBody
from living_wuxia.pale_hoof import pale_hoof

c = pale_hoof()
b = c.instinct
b.settle("blue", NativeBody("heel", "weight", intake=2, outlet=2,
                           diet=("Living salt",), digestion=10, traits=("weight memory",)),
         evidence="The dull ring passes two measures safely.")
b.use("blue", "step", 2, context=("bare salt",), evidence="The track holds the calf.")
c.advance(4)
meal = b.practise("salt meal", "blue", "feeding", minutes=4, lot="salt", quantity=1,
                  quality=3, evidence="The bright edge of the flake darkens.")
assert meal.yielded == Fraction(3, 4)
assert c.harvest.available("salt") == 0
assert c.reserves.get("blue", "weight").amount == Fraction(15, 4)
assert b.profile("blue").rank == 0
```

The heel still belongs to an unranked individual. A meal supplied a fraction of a measure and some active work. The next question is whether a physical change survives outside the salt flats.

`profile` is private. It separates species maturity, awareness, standing, bloodline, current organ, age in lived minutes, active minutes since registration and current realm. The optional initial `age` supplies only life before registration. `mature` records a witnessed change in maturity and optionally awareness. An optional minimum belongs to that species event alone. A new form, a title and an ascent each need their own basis.

## Twelve native practices

| Mode | What to establish |
|---|---|
| `intake` | Identify a finite raw reserve lot already received by this body. Use `reserves.from_vein` for an allocated vein delivery. Intake, purity, circulation and free room matter. |
| `feeding` | Supply actual whole portions in the beast’s custody. Observe diet, expiry and any remaining digestion time. |
| `sleep` | Use `hibernate` and `wake`. A funded adaptation can open a branch. Sleeping never buys active practice minutes. |
| `movement` | Charge the useful exercise on the local clock, such as holding position below a mill. Resolve a journey through the atlas. |
| `moult` | Record a faculty observed as the skin changes. Check it in the new body. |
| `ancestry` | Use a recorded bloodline or existing gift as the source. A dormant possibility alone gives no active expression. |
| `predation` | Identify the actual edible harvest portion and what survived digestion. Resolve the hunt first, including any independent life still in a core. |
| `stewardship` | Name a local ecology member. A successful repair can lift one specified pressure that existed throughout the exercise. Other disturbances remain. |
| `play` | Test a known response with `lesson` and `context`, or report an exercise such as chasing a shadow. |
| `group` | Use a fresh allowed contact for the action `group` at settlement, with a sensed response and `independent=False`. The practice occupies both participants’ calendars. Credit belongs to the named practitioner. |
| `craft` | Record a practice web, trial groove or similar exercise. Actual workshop jobs have a separate calendar and work event. |
| `invention` | Record an experimental exercise. A named `dao` requires actual comprehension. Prove the art separately before claiming a working invention. |

`minutes` is productive local time already elapsed. The named body, active attention, ledger of training, occupied calendar, existing duties, injuries, seals and any required habitat must allow it. A calendar reservation prevents the same interval from becoming a second exercise. Credit goes through the shared internal progression record with source `beast/<key>`. A companion can assist without gaining the creature’s realm, permanent talent or permission for future acts.

The keeper assesses `quality` from 0 to 5 for the actual work. For ingestion the useful share is quality divided by quality plus one, further limited by applicable qi purity and storage. Each whole feeding portion represents one matched raw unit. Use a measured raw intake lot for a more concentrated source. A poor attempt can consume food without returning anything. Keep the feeding price distinct from any reserve cost paid to perform the exercise. Re-assess the anatomy with `settle` when its capacity changes. With `grows=True` the route follows its live reserve outlet and, for a measured qi body, its absorption and circulation. An explicitly narrow route can remain fixed. A damaged or missing required organ can shut an outlet even in a full body.

## A paid winter and a real choice

```python
c.advance(10)
b.hibernate("winter", "blue", minutes=60, commit=1, evidence="A short salt crust closes.")
c.advance(60)
assert "torpor/winter" in c.intervals.due()
b.wake("winter", retained="A second ring", evidence="Both rings answer separately.")
assert c.training.get("native/blue").spent == 4
b.mature("blue", "Second ring", minimum_lived=60, evidence="Two clean edges.")
choices = {
    "guide": ChangePath("Deep track", "A flood", "Two rings", "Parallel marks", "A split heel"),
    "gardener": ChangePath("Flowers in salt", "Drought", "Two rings", "Green dust", "Hunger"),
}
b.branch("new ring", "blue", choices, "guide", practice="winter")
c.beasts.resolve("new ring", "stable", evidence="A light calf can follow the deep print.",
                 cost="One winter store", limits="Wet salt only", legacy="Test young calves.")
assert c.progression.get("blue").rank == 0
assert Chronicle.loads(c.dumps()).dumps() == c.dumps()
```

The default upkeep is one reserve unit per local hour. This short demonstration banks two measures, one to maintain the cocoon and one for the proposed change. The full amount must fit a safe release when banked. Set an appropriate upkeep for the species. A local turning allows an interruption or the scheduled waking. An interrupted sleep can close without a retained sign. Its banked fuel is already spent. A new sign requires the complete supported interval and a surviving body. Use a new opportunity to attempt a different branch.

A branch also accepts a paid independent exercise with a retained faculty. `beasts.resolve` decides stable, partial, failed, interrupted, declined or reversible outcomes. Use `forms.assume` before a temporary outcome. Check the actual senses, traits, gifts and injuries after any change. For an established transmissible change, use `instinct.inherit(key, evolution, gift, evidence=...)` to register its original immovable gift. Pass the finding to `lineages.record` or a birth through `BloodTransmission`. A child can carry a dormant gift or entirely miss the inheritance. Adoption and teaching can still transmit a lesson.

## Decisions for the contextual GM

- A calf may use a teacher’s direction during practice. An independent test asks what the calf can reproduce when the teacher falls silent. A shared accomplishment needs a named dependency.
- For a lasting feat use `cultivation.demonstrate` with its evidence and then `cultivation.review` when the individual is ready for a minor stage. For a major crossing use the ordinary progression decision. A contested tribulation can involve an actual opponent or a threatened habitat.
- When a mouth of a spring collapses, set a pressure in `wilds`. The beast can leave, negotiate a new claim or repair the mouth. The latter takes time and can cost its own stores. Use harvest custody, local markets, households and agreements for the competing claims.
- When control or life ends, establish what survived before creating any harvest. A surviving self, an empty shell and a shed plate have different consequences. Close an interrupted sleep with no retained change. A successor needs a living claim to the territory. No native practice grants title, ownership or obedience.
