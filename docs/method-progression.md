# XXXIX · Cultivation under a method

A school can give a disciple a complete manual, help them repair a missing turn, supply raw qi and teach them how to recover when their circulation is interrupted. A wandering cultivator with access to those same advantages gets the same result. A prestigious sect name grants no multiplier.

## What the engine measures

Ask `c.development.support(body)` about the active primary method. Only chapters the practitioner can access count. The current chapter and the one needed for the next crossing have separate accuracy and rehearsal records. A claim to contain thirty chapters confers no missing instruction.

All 44 grades use the same realm bands as [free creation](creation.md). Study considers grade, quality, the match with the current realm, chapter lag, demonstrated mastery, personal compatibility, accuracy and direct instruction. A high-grade method can be harder to learn before its usual realm. Study efficiency is bounded between ½ and 2½. Auxiliary and parallel benefits already enter the energy profile through the existing method rules. They do not provide extra study multipliers.

- **Absorption** uses the body's measured absorption per second, limited by circulation. A source and space in the reserve are still required.
- **Refining** spends a measured intake once. For study efficiency E the useful fraction is purity × 3E / (1 + 3E). A practitioner at standard efficiency and full purity retains three quarters. The rest is lost. The measured sitting requires an uninterrupted window, and excludes simultaneous continuous recovery.
- **Foundation practice** records one to three demonstrations. Choose depth 1 for a stable return, 2 to add recovery under strain or 3 for a further independent repetition. Work can be divided across sittings. Finishing without a new durable demonstration leaves a final tenth to repeat. The final independent exercise cannot rely on a borrowed function.
- **Pressure** uses the actual next chapter and its omissions. More complete preparation gives up to three preparation points and reduces the normal crossing expenditure by 0%, 5% or 10%. Control and purity already affected the normal price. Realm I uses stamina. A test spends its cost on any result.
- **Attainment** remains a separate decision. Successful pressure permits a review of lasting evidence. A partial test permits at most a partial gain. The body, current functions, standards and consent are checked again. A complete three-exercise foundation that supported a successful crossing makes the following realm's practice 10% faster. It never compounds across all earlier realms. Crossing leaves the current chapter in use until the practitioner switches to the new one. Realm XXX supports practice without inventing a further rank.

These sessions measure the final exercises a keeper has identified. They do not represent an entire realm's cultivation. Preserve the existing age, lifespan and living-world guidance. A character can spend centuries finding the principle behind a single exercise. The GM can still establish exceptional histories or adjudicate other routes through the existing progression rules.

## A controlled comparison

The [regression test](../tests/test_development.py) starts each Realm XI pupil at Skilled mastery with identical bodily measurements. Each receives six billion raw qi and performs three final exercises. The methods split their allowance equally between control and absorption. The Peak Earth version is Sound. The three Peak Heaven pupils use the same Excellent design. A damaged copy has accuracy 3/5 in both chapters. Everyone faces the same pressure on the same supplied die face of 10.

| Inheritance | Refining minutes | Usable qi, billions | Exercise hours | Full pressure result | Face 10 |
|---|---:|---:|---:|---:|---|
| Peak Earth, damaged | 19 | 4.442 | 37 h 54 min | 45% | Partial |
| Peak Heaven, damaged | 16 | 4.661 | 31 h 04 min | 50% | Partial |
| Peak Heaven, intact | 16 | 4.790 | 27 h 18 min | 65% | Held |
| Peak Heaven, taught directly | 16 | 4.833 | 26 h 06 min | 65% | Held |

Direct instruction saves 72 active minutes here. Its advantage over an intact text is too small to cross the next die threshold. These are exact odds for the pressure in this example, separate from a practitioner's chance of reaching Realm XII over a lifetime.

## Keeper workflow

Use the current chapter's `pathcraft.course` to refine a finite batch. Begin it before the working interval. Resolve local deadlines and interruptions through normal play. A preview never reserves resources or advances the world.

```python
d = c.development
s = d.support(body)
c.pathcraft.course("pool", who, s.key, chapter=s.chapter)
q = d.quote(body, lot, amount)
# After q.minutes of available local work with these supplies
d.refine(body, lot, amount, course="pool", evidence="Salt collected at the rim.")
```

For an actual advancement choose the foundation exercises and the evidence that would establish each one. Use the same interfaces for a player and an NPC.

```python
d.begin("shore", body, goal="Sustain a wave beyond the tide line", depth=3)
q = d.exercise("shore")
# After the observed work, with a Demonstration grounded in the scene
d.practise("shore", q.minutes, evidence="The tide receded.", proof=observed)
```

Repeat for the selected exercises. After a shorter sitting pass its actual duration and omit the proof. Check `d.brief(body)` privately to see remaining effort, limits and pressure. The player cultivation panel shows observed work without the hidden assessment.

Once the next chapter has been practised, inspect `d.pressure("shore")`. Use `d.offer("ebb", "shore")` or the usual `pathcraft.offer` with that course. Obtain every participant's answer through `progression.answer`. Use `d.test("ebb", conditions=...)` for one paid check. A situational modifier needs a reason. A retry needs a fresh offer and a specific change in conditions. For an already settled question use `settled=True` or `False` and give a basis. The test remains subject to support, consent and expenditure.

Finally call `progression.resolve` with the observed outcome, a Demonstration and the actual changes. The recorded price is carried into the result without a second charge. The first development event requires `lw-59`. The die, payment and effects replay from the private journal. Earlier saves retain their original format until a new event is written.
