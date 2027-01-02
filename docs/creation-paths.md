# II · Techniques and cultivation methods

A teacher can know the last verse of a method without ever having crossed its last threshold.
`c.pathcraft` keeps the written claim, the demonstrated chapters and the pupil's results separate.
Its records are private. The GM decides who sees a demonstration, which apparent result is
real and what each observer can infer from it.

For new work during play, use [live invention trials](invention.md). The compact example below
attests earlier achievements with the original history API. A live course now calculates its
next experiment when no outcome is supplied.

## A playable example

Yu is a measured Domain Formation practitioner at the pier. On a winter morning she catches
a drifting bell in the current that normally returns to her own field. The next question is
whether it will still float when she steps ashore.

```python
from living_wuxia.pathcraft import Chapter
from living_wuxia.arts import Ability
from living_wuxia.combat_methods import CombatMethod

p = c.pathcraft
p.method("tide", "yu", "Returning Tide", grade=25, tags=("water", "storage"),
         evidence="The return current made a second loop", route="lower field",
         chapters=(Chapter(11, "Feed one loop from the other", "Keep the tide through ebb",
                           "The loops empty together"),),
         reach=14, modifiers={"dantian": 100, "output": -20})
p.trial("yu", "tide", "functional", chapter=11, evidence="Held the loop on dry land")
p.practice("yu", "tide", chapter=11, level="Skilled", evidence="Repeated in winter")
p.switch("yu", "tide", evidence="Routed the return through both loops")

p.technique("bell", "yu", Ability(
    "Raise the Bell", "Winter tide", "strike", "An off-balance opponent",
    "Lift from below the leading foot", "A return current", "One beat",
    "Withdraw the leading foot", "Catch the landing as well",
    requires=("wet ground",)),
    grade=23, tags=("movement", "control"), method="tide", tier="advanced",
    combat=CombatMethod(reach=3, force=2, activation=80, kind="blunt"),
    evidence="Her assistant's leading foot rose with the bell")
p.trial("yu", "bell", "functional", evidence="Lifted a post in the shallows")
p.practice("yu", "bell", evidence="Lifted a rolling barrel without breaking it")
preview = c.methods.ready("yu", "strike", art="bell", conditions=("wet ground",))
```

Yu's reference capacity at XI grows from one trillion to two trillion, with forty billion
available through the outlet. The extra trillion starts empty. Replacing the method costs qi
and can spill excess. A dry courtyard defeats this particular application even if her
reserves are full. For a live exchange use the existing `Move(..., art="bell")` and the
encounter's real ground conditions. A readiness preview never spends the price.

## Twenty-four connected decisions

| # | Decision | Engine consequence |
|---|---|---|
| 1 | Classify the application | `technique` accepts multiple open tags. The action and subject identify what the practitioner actually does. |
| 2 | Set grade | All 44 grades share the creation scale. A practitioner below the usual band takes longer to prepare a timed release. Explicit rank requirements still apply. |
| 3 | Establish quality | Eligible output uses 60, 80, 100, 115 or 130 percent. Energy expense uses 150, 120, 100, 90 or 80 percent. An explicit offering remains a floor. |
| 4 | Describe complexity | Eight levels from simple to origin change study estimates and activation delay. Mastery reduces the preparation penalty. |
| 5 | Build the effect | `Ability` supplies conditions, focus, occupied parts, supporting laws, established laws, gifts, targets and resistance. `CombatMethod` supplies reach, area, timing, counters and delivered force. |
| 6 | Choose scaling | Fixed releases specify a qi rank. Cultivation follows current attainment. Mastery adjusts eligible output. Dao applications use live comprehension. Evolution compares the strongest parent grade and caps improvement at 15 percent. |
| 7 | Price each use | Scaled tiers include negligible, ordinary, advanced, defence, major, domain, signature, supreme, ultimate and forbidden. A vital form at I spends stamina. A fixed refined release needs qi. `tier=None` requires a measured reserve price. Innate sacrifices need a consequence. |
| 8 | Define activation | `ProtectiveArt` charges on interception after attunement. `Release` builds or spends preparations. Activation delay, occupied parts and finite duration govern timing. Use `energy.gather` and `sustained` for staged charges and continuing encounter work. |
| 9 | Establish mastery | A successful functional trial precedes `practice`. A technique uses the existing eight levels of martial evidence and real learned repertoire. |
| 10 | Evolve a branch | Register a fresh key and `parents`. `branches` retains every contributing parent. The first is the direct martial lineage. Earlier versions remain playable. |
| 11 | Establish provenance | Describe invention, recovered text, inspiration or awakening in `origin` and `evidence`. Fusion requires at least two versions. |
| 12 | Check repertoire | `guidance(body)` reports unanswered roles and the current realm's question. Specialists may deliberately leave gaps. |
| 13 | Classify methods | Method tags also participate in incompatibilities between active schools. |
| 14 | Separate theory and proof | `proof(key)` returns claimed reach, demonstrated chapters and chapters reproduced by someone else. A rehearsal one rank ahead cannot prove a crossing. |
| 15 | Set method properties | Percentage changes affect dantian, density, purity, control, output, circulation, absorption or renewal. Purity stops at one. Existing injuries, routes and supply still constrain actual use. |
| 16 | Balance specialisation | `specialisation(grade)` suggests one principal gain from +5 to +1,500 percent. Use explicit modifiers for asymmetric schools such as the example. Quality improves benefits without erasing costs. |
| 17 | Check fit | `fit` compares traits, root responses, gifts, conditions, seals and Dao support. Seven bands range from incompatible to perfect resonance. |
| 18 | Combine methods | `switch` takes one primary, half-strength auxiliaries, three-quarter parallel practices or integrated practices. Shared routes need integration. Only the strongest gain and worst loss on each property apply. |
| 19 | Convert or suspend | A later switch needs a described bridge. Releasing the primary removes its extra space. A temporary seal suspends live benefits while the physical space remains. Permanent work through `energy.transform` stays in the underlying constitution. |
| 20 | Attempt a breakthrough | Rehearse the next chapter, call `offer`, then use `progression.answer` and `progression.resolve`. The successful crossing rechecks living support, pays the normal crossing price and retains its named functions. Failure and partial progress remain possible. |
| 21 | Extend a scripture | Every `Chapter` from I to XXX exposes its canonical achievement, its own exercise, test, risk, dependencies and functions. `extend` carries the intact leaves into a new edition. Missing instructions remain missing. |
| 22 | Experiment | `trial` records ten research stages from inspiration to evolving. A failed experiment can spend reserves and actual study time. Use `course`, advance play, then use `invention.attempt` to allocate the quoted active minutes. The GM can separately attest historical work. |
| 23 | Transmit | Skilled teachers can `teach` or `copy` one demonstrated chapter. `study` records access. Accuracy affects study time and incomplete copies can limit demonstrated mastery. Pupils need their own proof. |
| 24 | Run the scene | `brief(body)` supplies current fit, latest evidence, counters, known deficiencies and next tests. Use the world's testimony system to reveal only observed details. |

The estimate from `study_minutes` is planning guidance. Evidence, elapsed work and
success are separate judgments. A copy here records the instructional content of one
identified leaf. For a purchased or fabricated physical object keep its custody,
material costs and sale in the existing workshop and market records.
