# Package XXXIV · Choosing when to yield

Give each fighter a reason to continue and a reason to stop. A tired ferryman might yield a tournament bout, flee a pursuer or hold a bridge for the last refugee. The same remaining qi can support all three choices.

## Reading the next exchange

The keeper can inspect the fighter's own circumstances without advancing time, spending resources, inspecting an opponent's hidden stores or declaring defeat. In an open encounter called `ford`, examine the defender `yu` with this call.

```python
o = c.guidance.outlook("ford", "yu")
print(o.pool, o.condition, o.expected, o.usable, o.reason)
```

The condition describes the share of the fighter's actual reserve remaining. `usable` estimates what can pass in one fresh defensive pulse, allowing for the protected reserve, circulation, seals and injury. The live impact still checks the precise release, including other demands in the same burst. Body Tempering uses stamina. If there is no measured supply, seek evidence before calling someone exhausted.

`expected` uses what that guardian spent on their last interception. The actual threat may have changed. The keeper can replace this estimate with `expected_qi` in refined qi units, including zero when the next move threatens an objective rather than a body. A recent costly interception is a reason to reconsider, never proof that the opponent can repeat it.

For example, at Qi Gathering a cultivator with 40 qi remaining cannot meet an expected demand of 48 qi. Compare a school bout and a rescue.

```python
bout = c.guidance.outlook("ford", "yu", expected_qi=48, stakes="duel")
rescue = c.guidance.outlook("ford", "yu", expected_qi=48,
                            stakes="duty", relief=True)
```

- `escape=True` means the keeper has established an exit. A binding or loss of balance can rule out an ordinary retreat.
- `relief=True` describes a timely alternative such as a usable pill, completed repair or a companion covering a withdrawal. Resolve the actual alternative through its owner before spending or restoring anything.
- `stakes` accepts `duel`, `survival`, `duty` and `last stand`. By default, use the goal, personal priorities and whether this is a spar. `willing` can supply an NPC's particular willingness to concede when their motivation requires more judgement.
- An available learned counter or attack merits another look at the opening. Feasibility says nothing about its chance of success. Account separately for weapons, bargains, allies, forbidden sacrifices and concealed resources.

For an NPC, `c.combat.propose("ford", "yu", "bo", expected_qi=48)` applies this assessment to available approaches. The keeper can provide an explicit list of options to constrain that choice. A proposal never resolves the move. The ordinary combat service still owns any withdrawal, surrender or successful attack. The player decides whether to concede. Share observable signs such as a thinning veil, protective petals failing to regrow or an opponent lowering their weapon.

## Developing a repertoire

Use `realm_guidance(15)` or `realm_guidance("Greater World")` for the indicative breadth, one design question and the realm's existing limits. Experienced practitioners might know 25–70 applications at this rank. One inheritance with many variations can serve the same purposes. A narrow specialist might have only a handful. No entry creates techniques, fixes a maximum or changes the combat roll.

```python
from living_wuxia import realm_guidance, technique_prompts

review = c.guidance.review("yu", answers={
    "movement": "The ferry line can draw her back to a marked jetty.",
    "perception": "Echolocation from her awakened marrow.",
    "recovery": "She carries a single red reed pill.",
    "trump card": "Deliberately absent. The school teaches public trials.",
})
print(review.realm, review.learned, review.answers, review.questions)
print(technique_prompts())
```

The review draws on recorded arts, actions, technique grades and prepared protections. Questions identify areas the keeper might explore. An unanswered question can be a deliberate weakness. A descriptive answer is a temporary note for this review. Use the existing gift, equipment, martial, art, protection and recovery records for anything the character can actually do.

For a protective robe, establish the teacher and material, the damage it catches, its response to a volley, its limit against a concentrated strike and what training improves. A novice's robe might damp physical cuts only. A later branch might shelter a nearby companion while still drawing from the same reserve. Show the player which thread snapped and what is at risk. Keep the arithmetic in the private briefing.
