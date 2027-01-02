# Package XXXII · Qi in play

A ferryman at Domain Formation has a trillion qi. A spring that could sustain an entire mortal school may scarcely slow his expenditure. When an enemy cracks the meridian in his sword arm, he may still have enough qi to defend the ferry for days and be unable to deliver the one cut that would end the battle.

## Ten decisions for the contextual GM

1. **Establish the reserve.** Use `energy_scale(rank)` for a healthy middle-stage reference. The same units travel through people, estates, artefacts and workings. Body Tempering uses vital effort, Meridian Opening circulates a small charge and Qi Gathering establishes lasting refined storage.
2. **Describe the practitioner.** Dantian volume and density multiply capacity. Output and circulation independently limit delivery. Purity and control affect expenditure. Density, purity and quality affect a graded technique's force. An unusually large reservoir can belong to a poor swordsman.
3. **Trace the route.** The available amount is bounded by the remaining balance, outlet, live circulation and any narrower required meridian. Seals, damage, blocked functions, opening conditions and lost traits can prevent a release. Charge each current once even if it traverses several branches.
4. **Choose the art and its grade.** A fixed-grade school form retains its cost, reach and force comparison. An ungraded release follows the user's attainment. A wider radius raises cost with the square of excess radius above that grade's lower broad-impact reference. Extension beyond the top of the normal directed range adds a distance factor. A focused strike can protect bystanders.
5. **Account for time.** Pay separately for releases and sustained work. A domain prepays a finite interval. A large technique can draw on several earlier circulation cycles. A fighter may use movement and reinforcement together and pay for both. Injury, a failed objective or surrender can finish a fight with ample qi remaining.
6. **Establish recovery.** Connect a demonstrated [internal cycle, lot or inner source](renewal-flow.md). The engine settles actual draw and replenishment on local clocks. Intake depends on living roots, health, the conversion rate and the supply still available. A hidden gift can modify recovery without identifying itself to an observer.
7. **Follow the inner world.** Survey its source, verify the keeper, account for storage and continuing output, and apply its own clock. Crop production, inhabitants, damage and changes of control have consequences. Check dependence on the host before promising uninterrupted support.
8. **Follow external resources.** [Assay a stone, survey a vein, use a chamber, refine a pill or recharge an artefact](spiritual-resources.md). Track grade, ownership, contents, suitability and market terms. A costly heirloom can be empty. A cheap stone can be the only compatible source at hand.
9. **Resolve growth and higher workings.** A normal graded breakthrough costs 2.5% of the current realm's reference reserve before personal modifiers. An explicit GM settlement can replace that price. New room starts empty. A regression dissipates the excess. Use `transform` for paid structural changes through a retained function. [Higher workings](beyond-transcendence.md) have their own authority, anchors, duration and costs.
10. **Return to the scene.** Use the [physical comparisons and lifespan bands](physical-scale.md) with the actual body, age, terrain, purpose and opposition. The keeper sees the ledger. Tell the player what their character can sense or infer. Record the result in the same campaign, including the unresolved choice.

## Run a release

The ferryman has one second to gather the first half of a cut. Someone watching him may use that second. In play, resolve the response and advance the clock once through the scene. This example assumes an uncontested pause.

```python
from fractions import Fraction
from living_wuxia import Ability, Chronicle, CombatMethod, energy_scale, start_world

c = start_world(seed=82, blueprint={"age": 600, "people": "human", "rank": 11})
b = "player"
assert c.longevity.forecast(b).remaining == 1900
assert c.energy.profile(b).usable == 50_000_000_000
assert c.energy.endurance(b) == 500_000
c.arts.define("bell", Ability("Split the Drowned Bell", "Ferry school", "strike",
                             "Bell", "Crack the rim", "Two breaths", "One cut",
                             "Break the rhythm", "Learn to spare the clapper"))
c.arts.learn(b, "bell", evidence="A winter in the sunken tower")
c.methods.define("bell", CombatMethod(kind="slash"), evidence="The bell keeper saw the cut")
c.energy.method("bell", "ultimate", evidence="Two pulses, one edge")
assert c.energy.price(b, "bell").total == 100_000_000_000
assert not c.arts.assess("bell", b).possible
c.energy.gather(b, "bell", 50_000_000_000, evidence="The water rises around the edge")
c.advance(Fraction(1, 60))  # the campaign clock uses minutes
assert c.arts.assess("bell", b).possible
c.arts.invoke("stroke", "bell", b, target="Bell", result="The rim splits", duration=0)
assert c.energy.profile(b).amount == 900_000_000_000
assert Chronicle.loads(c.dumps()).dumps() == c.dumps()
```

Each gathered portion is paid immediately. The next portion or final release must wait at least one local second. Preparation expires one local minute after the latest deposit. A change to the body, site or learning record can invalidate it. Expired qi stays spent. Check `c.energy.price(b, art).due` and `c.arts.assess(art, b)` before committing. A fully prepared technique still needs its actual conditions.

## Realm XI · Domain Formation

| Demand | Reference qi |
| --- | ---: |
| Perception per second | 5,000 |
| Reinforcement per second | 250,000 |
| Movement per second | 1,000,000 |
| Intense exchange per second | 2,000,000 |
| Ordinary release | 5,000,000 |
| Advanced release | 50,000,000 |
| Defence | 250,000,000 |
| Open a domain | 5,000,000,000 |
| Maintain a domain per second | 15,000,000 |
| Signature technique | 15,000,000,000 |
| Ultimate technique | 100,000,000,000 |
| Forbidden technique | 400,000,000,000 |

A sixty-second domain costs 5.9 billion at the reference footprint. Assign `tier="domain", seconds=60` to an area ability. A shorter application still commits the quoted amount. Additional duration requires another paid working. At reference output an ultimate takes two pulses, a forbidden release eight. At constant intense effort, a full reserve lasts 500,000 seconds, about 5.79 days. A connected innate cycle supplies 500,000 qi per second and extends this to about 7.72 days. Both figures exclude discrete attacks, wounds, stamina limits and external supply. The base absorption ceiling is four million qi per second.

## Personal measurements and combat

New universal openings adopt the scale for the protagonist, contacts and generated cultivators. For example, `"energy": {"dantian": "3/2", "density": 2, "purity": "9/10", "quality_shift": 1}` triples capacity while leaving reference output unchanged. Use integer or fraction strings for exact proportions. The actual root grade influences uptake when it has a response. `c.energy.adapt` ties an additional modifier to a named root response, active gift, trait or function. Loss of that support removes its benefit.

An art may include `"energy": {"tier": "signature", "rank": 8}` in a character blueprint. An explicit tier uses the higher of its computed price and any measured minimum. On a tracked cultivator, unpriced spiritual, meridian, elemental, spatial, Dao, causal, area or ranged combat methods default to ordinary expenditure. A measured price, including a deliberate zero, stands on its own when no tier is assigned. A plain physical technique still uses the existing bodily costs.

A graded exchange normally applies intense exertion to the acting body. Use `c.energy.stance(fight, b, "movement", "reinforcement", evidence="Guarding the ferry")` to select a different sustained demand in combat. Repeat without activities to return to the default. Inspect `c.combat.preview` before resolution. The keeper's `c.continuity.keeper().render()` includes the player's live measurements. An opponent's raw reserve stays private until established in the fiction.

For [extended pressure in a fight](enduring-combat.md), the keeper can now advance all engaged combatants on one clock and return to the next decision. Recovery can include [a paid, interruptible response to a specific injury](combat-recovery.md).

## Earlier campaigns

Loading a journal preserves its balances, prices, historical moves and outcomes. For an existing body, record any agreed change of units through `c.reserves.set` with evidence before `c.energy.adopt`. Adoption preserves a measured reserve. Review measured technique costs and supplies in the same units. A bespoke character can use `c.energy.adopt(b, evidence="Physician's measurement", full=False)` to start empty when no reserve has been established. A personal life assessment takes precedence over a generic human estimate. Age never sets a minimum or maximum attainment.

## Reference across all thirty realms

Rates and quantities are exact internally. The last column is a comparison for uninterrupted intense qi expenditure. For the higher realms it describes maintaining an embodied manifestation in local time. Authority, a route between worlds and continuing existence require their own evidence.

| Realm | Refined capacity | Outlet | Ordinary release | Dry seconds |
| --- | ---: | ---: | ---: | ---: |
| 1 · Body Tempering | Vital effort | — | — | — |
| 2 · Meridian Opening | 100 | 10 | 1 | 900 |
| 3 · Qi Gathering | 1,000 | 50 | 1 | 2,400 |
| 4 · Foundation Establishment | 10,000 | 500 | 1 | 7,200 |
| 5 · Inner Seed | 100,000 | 5,000 | 1 | 12,600 |
| 6 · Inner World Formation | 10,000,000 | 500,000 | 50 | 21,600 |
| 7 · Inner World Expansion | 100,000,000 | 5,000,000 | 500 | 39,600 |
| 8 · World Core Formation | 1,000,000,000 | 50,000,000 | 5,000 | 86,400 |
| 9 · World Spirit Awakening | 10,000,000,000 | 500,000,000 | 50,000 | 172,800 |
| 10 · Law Formation | 100,000,000,000 | 5,000,000,000 | 500,000 | 302,400 |
| 11 · Domain Formation | 1,000,000,000,000 | 50,000,000,000 | 5,000,000 | 500,000 |
| 12 · World Manifestation | 10^14 | 5,000,000,000,000 | 500,000,000 | 1,209,600 |
| 13 · Heavenly Domain | 10^15 | 5 × 10^13 | 5,000,000,000 | 2,419,200 |
| 14 · Lesser World | 10^17 | 5 × 10^15 | 500,000,000,000 | 7,776,000 |
| 15 · Greater World | 10^19 | 5 × 10^17 | 5 × 10^13 | 15,552,000 |
| 16 · World Lord | 10^21 | 5 × 10^19 | 5 × 10^15 | 63,072,000 |
| 17 · Dao Lord | 10^24 | 5 × 10^22 | 5 × 10^18 | 63,072,000 |
| 18 · Dao Sovereign | 10^27 | 5 × 10^25 | 5 × 10^21 | 63,072,000 |
| 19 · Immortal Realm | 10^30 | 5 × 10^28 | 5 × 10^24 | 63,072,000 |
| 20 · Transcendent Realm | 10^33 | 5 × 10^31 | 5 × 10^27 | 63,072,000 |
| 21 · Heaven Thread | 10^36 | 5 × 10^34 | 5 × 10^30 | 63,072,000 |
| 22 · Constellation Weaving | 10^39 | 5 × 10^37 | 5 × 10^33 | 63,072,000 |
| 23 · Star Sea Regent | 10^42 | 5 × 10^40 | 5 × 10^36 | 63,072,000 |
| 24 · Heaven Axis | 10^45 | 5 × 10^43 | 5 × 10^39 | 63,072,000 |
| 25 · Universe Sovereign | 10^48 | 5 × 10^46 | 5 × 10^42 | 63,072,000 |
| 26 · Myriad Heavens | 10^51 | 5 × 10^49 | 5 × 10^45 | 63,072,000 |
| 27 · Samsara Weaver | 10^54 | 5 × 10^52 | 5 × 10^48 | 63,072,000 |
| 28 · Lord of Many Shores | 10^57 | 5 × 10^55 | 5 × 10^51 | 63,072,000 |
| 29 · Primordial Embryo | 10^60 | 5 × 10^58 | 5 × 10^54 | 63,072,000 |
| 30 · Origin Ancestor | 10^63 | 5 × 10^61 | 5 × 10^57 | 63,072,000 |
