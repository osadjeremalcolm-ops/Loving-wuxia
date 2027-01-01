# Package XXXII · How much can a cultivated body sustain?

A ferryman is 600 when he forms his first domain. He watches a chain snap 40 metres away. At the reference burst speed he could travel that distance in 240 microseconds. Perceiving the break and beginning a response takes another five. He still needs a direction, room to turn, enough reinforcement to keep hold of the chain and a way to save the passengers when the hull stops.

Check the same case from three angles.

```sh
python3 -m living_wuxia --power 11
python3 -m living_wuxia --history 11
python3 -m living_wuxia --realm 11
```

## The physical comparison

The first four realms retain their familiar scale for town and sect play. The Inner Seed and a functioning Inner World support larger loads. A manifested law can carry force far beyond the body. The reference below measures one body moving through ordinary space on its local clock. From Dao Lord onward, mobility through a law, cycle, thread or other connection still depends on separate support. A fixed speed cannot supply a missing route.

| Realm | Sustained km/h | Burst km/h | Response µs | Broad impact radius in metres |
| --- | ---: | ---: | ---: | ---: |
| 1 · Body Tempering | 12 | 55 | 90000 | 1–2 |
| 2 · Meridian Opening | 22 | 100 | 50000 | 1–5 |
| 3 · Qi Gathering | 36 | 180 | 25000 | 5–15 |
| 4 · Foundation Establishment | 80 | 400 | 12000 | 15–50 |
| 5 · Inner Seed | 200 | 1,000 | 4000 | 50–200 |
| 6 · Inner World Formation | 600 | 3,000 | 1200 | 200–500 |
| 7 · Inner World Expansion | 1,800 | 9,000 | 400 | 500–2,000 |
| 8 · World Core Formation | 5,000 | 25,000 | 150 | 2,000–10,000 |
| 9 · World Spirit Awakening | 15,000 | 75,000 | 50 | 10,000–50,000 |
| 10 · Law Formation | 45,000 | 225,000 | 15 | 50,000–200,000 |
| 11 · Domain Formation | 120,000 | 600,000 | 5 | 200,000–500,000 |
| 12 · World Manifestation | 400,000 | 2,000,000 | 2 | 500,000–2,000,000 |
| 13 · Heavenly Domain | 1,200,000 | 6,000,000 | 1/2 | 2,000,000–10,000,000 |
| 14 · Lesser World | 4,000,000 | 20,000,000 | 1/5 | 10,000,000–50,000,000 |
| 15 · Greater World | 12,000,000 | 60,000,000 | 1/20 | 50,000,000–200,000,000 |
| 16 · World Lord | 40,000,000 | 200,000,000 | 1/50 | 200,000,000–2,000,000,000 |
| 17 · Dao Lord | 60,000,000 | 300,000,000 | 1/100 | 2,000,000,000–2 × 10^10 |
| 18 · Dao Sovereign | 84,000,000 | 420,000,000 | 1/200 | 2 × 10^10–2 × 10^11 |
| 19 · Immortal Realm | 108,000,000 | 540,000,000 | 1/400 | 2 × 10^11–2 × 10^12 |
| 20 · Transcendent Realm | 130,000,000 | 650,000,000 | 1/800 | 2 × 10^12–2 × 10^13 |
| 21 · Heaven Thread | 148,000,000 | 740,000,000 | 1/1600 | 2 × 10^13–2 × 10^14 |
| 22 · Constellation Weaving | 162,000,000 | 810,000,000 | 1/3200 | 2 × 10^14–2 × 10^15 |
| 23 · Star Sea Regent | 172,000,000 | 860,000,000 | 1/6400 | 2 × 10^15–2 × 10^16 |
| 24 · Heaven Axis | 180,000,000 | 900,000,000 | 1/12800 | 2 × 10^16–2 × 10^17 |
| 25 · Universe Sovereign | 186,000,000 | 930,000,000 | 1/25600 | 2 × 10^17–2 × 10^18 |
| 26 · Myriad Heavens | 190,000,000 | 950,000,000 | 1/51200 | 2 × 10^18–2 × 10^19 |
| 27 · Samsara Weaver | 194,000,000 | 970,000,000 | 1/102400 | 2 × 10^19–2 × 10^20 |
| 28 · Lord of Many Shores | 197,000,000 | 985,000,000 | 1/204800 | 2 × 10^20–2 × 10^21 |
| 29 · Primordial Embryo | 199,000,000 | 995,000,000 | 1/409600 | 2 × 10^21–2 × 10^22 |
| 30 · Origin Ancestor | 200,000,000 | 1,000,000,000 | 1/819200 | 2 × 10^22–2 × 10^23 |

At Domain Formation an unassisted body can support a comparison load of 1.5–5 million metric tonnes. A reinforced method can support 200 million–1 billion tonnes under favourable conditions. The spread of a broad physical release at that realm is 200–500 km in radius. An attack carried 20,000 km might leave a cut on a single oar. Each distance answers a different question.

Use `benchmark(rank, "lift")` and `benchmark(rank, "reinforced")` for mass in kilograms. A load that would tear apart under its own weight needs distributed support. A physical footprint assumes unprotected terrain and a compatible method. At cosmic ranks the large figures are useful only where that much coherent space exists and a means of transmitting the release has been established.

### A measured application

```python
from living_wuxia import Body, Chronicle, Person, Place, Reserve, kinetics, transit_minutes

c = Chronicle()
c.add_world("sky")
c.atlas.add_place("pier", Place("sky", "Ferry landing"))
c.people.add_person("yu", Person("Yu"), Body("Human"), place="pier")
c.progression.establish("yu", 11, basis="The two banks share a single law.",
                        functions=("share the load",))
c.longevity.register("yu", 600, reason="The dated ferry rolls")
c.reserves.set("yu", "qi", Reserve(10**12, 10**12, 50 * 10**9), reason="Rested")

motion = kinetics("Domain Formation")
assert transit_minutes(40, motion.burst_kmh) * 60_000_000 + motion.reaction_us == 245
c.power.calibrate("chain", "yu", "reinforced", function="share the load",
                  costs={"qi": 500_000}, uses=("grip",),
                  basis="The chain distributes the load among the mooring stones.")
c.power.exert("catch", "chain", 200_000_000_000, result="The stones held.")
assert c.reserves.get("yu", "qi").amount == 10**12 - 500_000
```

For a wide, separately adjudicated release, use `c.power.calibrate` with kind `impact`, the radius in metres, the enabling function and the actual cost. A subsequent `c.power.exert` checks the radius and pays that cost once. For a [combat exchange](realm-combat.md), let combat handle the payment and resolve exposures. Keep collateral, political repercussions and what distant observers can know tied to the facts of the scene.

## Lifespans and continuing support

The human comparisons count total years from birth. A new crossing can change the estimate for the same life. A breakthrough at 600 with a 2,500-year total leaves 1,900 years at the present rate. Achieving the same rank at ten or at 2,700 remains possible. Species, inherited advantages, injury, exceptional history and the passage of time on separate clocks can all influence a personal forecast.

| Realm | Ordinary attainment age | Healthy human lifespan in years |
| --- | ---: | ---: |
| 1 · Body Tempering | 7 | 90–110 |
| 2 · Meridian Opening | 9 | 105–130 |
| 3 · Qi Gathering | 12 | 120–155 |
| 4 · Foundation Establishment | 16 | 145–190 |
| 5 · Inner Seed | 22 | 180–240 |
| 6 · Inner World Formation | 32 | 230–310 |
| 7 · Inner World Expansion | 48 | 300–440 |
| 8 · World Core Formation | 75 | 420–600 |
| 9 · World Spirit Awakening | 130 | 600–900 |
| 10 · Law Formation | 250 | 950–1,500 |
| 11 · Domain Formation | 600 | 2,000–3,000 |
| 12 · World Manifestation | 1,000 | 3,500–5,000 |
| 13 · Heavenly Domain | 2,500 | 8,000–12,500 |
| 14 · Lesser World | 6,000 | 20,000–30,000 |
| 15 · Greater World | 15,000 | 50,000–75,000 |
| 16 · World Lord | 40,000 | 200,000–300,000 |
| 17 · Dao Lord | 180,000 | 2,200,000–3,600,000 |
| 18 · Dao Sovereign | 2,000,000 | 32,000,000–50,000,000 |

The widening bands at World Lord and the two Dao realms allow a successful practitioner to reach the next comparison while the world bond or Dao sustains them. Beginning at Immortal Realm, a surviving condition of renewal can make ordinary ageing open-ended. For these ranks the keeper receives **support review ages** of roughly 3⅓ to 5 times the ordinary attainment age. At that point, look for changes to the thread, host world, inherited order or other source of continuity. A review sets no expiration date.

New human openings with an age record and a measured cultivation profile start at the midpoint of the comparison. A personal assessment takes precedence. In the manually assembled ferry scene below, the physician has yet to make an assessment.

```python
review = c.lifetime_balance.review("yu")
assert review.life.review_in == (1_400, 2_400)
assert review.life.forecast is None
c.lifetime_balance.adopt("yu", point="middle", reason="The physician checked both banks.")
assert c.longevity.forecast("yu").remaining == 1_900
c.history.begin_years("watch", "yu", 2_000, activity="Protect the ferry",
                      limits="Remain at the landing", interrupt_for="A failing seal")
plan = c.history.review(watch=("yu",))
assert plan.reassess == ("yu",)
assert c.now == 0
```

Use `point="low"`, `"middle"` or `"high"` to adopt a finite estimate after the keeper's assessment. Use `depends_on="..."` with an open-ended rank to record the means of continuity. A personal estimate survives a regression or rise until someone reassesses the body. Existing loss and an active decline carry over. Use `assess_lifetime` for a custom total or decline. An actual restoration goes through `c.longevity.rejuvenate`.

The [historical chapters](../rules/scale-09.txt) and earlier journals retain their earlier measurements. The current historical witness comparison uses the earliest realm whose favourable human span can cover the elapsed time. Establish age at the event, presence, memory and testimony independently.
