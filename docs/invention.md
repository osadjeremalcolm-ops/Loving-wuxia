# XXXVIII · Invention trials

A practitioner has an idea for a second circulation. Ask which current can afford to lose power, what the new route should preserve and how an observer could tell if it slipped. Let those answers shape the method and the next experiment. The keeper sets the grade, quality, complexity and fictional stakes. The engine calculates the trade, effort, payment and uncertain result.

## One live trial

This example uses a fresh world with a single clock. In a running campaign, advance through the usual watches, conversations and interruptions instead of skipping to the end. Recheck the plan when the circumstances change.

```python
from living_wuxia import Chapter, start_world

c = start_world(seed=814, blueprint={"name": "Yan", "rank": 11, "age": 620})
p = c.pathcraft
p.method("hinge", "player", "Bronze Hinge", grade=20, complexity=3,
         tags=("return",), route="Close the return before taking another blow",
         chapters=(Chapter(11, "Listen to the post", "Catch a second knock", "Echo"),),
         weights={"control": 2, "circulation": 1}, drawbacks={"output": -15},
         evidence="A gatepost transmits the return of a palm strike.")
p.course("post", "player", "hinge", chapter=11)
plan = c.invention.plan("player", "hinge", chapter=11)
print(*c.invention.brief("player", "hinge", chapter=11), sep="\n")
```

For a normal watch, begin the course before the passage of time. When sufficient active time has elapsed and nearby events are settled, the following call commits one attempt.

```python
result = c.invention.attempt("first-knock", "player", "hinge", chapter=11,
                             course="post", evidence="Follow the return through the wrist.")
```

The caller supplies no success flag. The journal keeps the die and the actual trial. Ask for another plan after each attempt. A successful prototype opens a functional test. A usable result still requires a separate demonstration through `p.practice`. A method changes the body through `p.switch`. A technique enters the existing repertoire. For a pupil, first record direct teaching or study of a traceable manuscript. The pupil can test the functional exercise directly but must still be compatible.

## Read the keeper's projection

- `plan.originality` distinguishes independent work, adaptation, synthesis, an equivalent demonstrated design and a transmission. A new title alone cannot make a familiar design original. Comparison uses the stated mechanics and the practitioner’s own accessible sources. It cannot detect every paraphrase or establish who invented a principle first in the wider world.
- `plan.balance` compares the combined strengths with one allowance. At Peak Earth the base allowance is 70 percentage points. Giving up 15% release adds five. A 2-to-1 split therefore gives +50% control and +25% circulation. Drawbacks add at most a quarter of the base. Choose explicit modifiers for a more modest result. Quality and personal fit take effect through the existing owners.
- Technique estimates use combat force, defence, breadth, reach, domain work, ward coverage and applicable Dao effects. The keeper still decides whether a described effect is plausible and how a real target responds. A rehearsal supplies evidence. It never heals a patient, spends a prepared cast or damages an opponent.
- `plan.minutes` is the active work for this experiment. New designs take more iterations than one reading. Grade, complexity, realm gap, quality, fit, prior mastery, manuscript accuracy and previous setbacks affect the estimate. The course accounts for active time across all undertakings. A reference minute can have a different local duration.
- `plan.costs` includes the rehearsal effort and at least the measured application cost. Realm I uses stamina for physical forms. Test impulses for wards cost effort once. Keeping a ward ready between hits still costs nothing.
- `plan.blockers` identifies obstacles such as missing ground conditions, occupied limbs, inaccessible requirements, excessive power or inadequate reserves. Resolve incompatible foundations before planning. The attempt checks the course, reserves and current circumstances again.
- `plan.chance` is a private projection of full success. Ordinary uncertainty uses the campaign d20 ruling. Certain success needs no roll. A partial result costs the same time and reserves and retains more insight for a correction than a complete failure. Neither result proves functionality. Describe a concrete correction in `changed=` for a retry, using a fresh event ID. Keep changes to the actual design in a new version with its own evidence.

## Context and continuity

Use the same context on the plan and attempt. Pass real scene requirements through `conditions=`. A situational advantage or hindrance of −4 to +4 needs a `reason=`. Documenting an exceptional insight can bring a creator directly to a functional test at one quarter of that stage's ordinary work and add three preparation points. An over-budget original proposal needs a separate `justification=` and retains its excess difficulty. Neither exception creates a missing Dao, an absent chapter, time, qi or mastery.

For a straightforward first trial, `p.trial` with a course and no supplied success resolves the projected stage. Use `c.invention.attempt` for corrections or specific context. A keeper can still attest historical work or explicitly record a result already resolved in play. Use that route for established facts, never to reroll a failed experiment.

The overview, character, cultivation and arts panels distinguish current practice from the opening record. The first live experiment moves a campaign to `lw-58`. Older histories retain their existing format until they use the new event. The private research brief and exact odds stay out of player panels.
