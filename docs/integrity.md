# Wounds, reinforcement and recovery

A guard loses the use of his right hand. He can still step aside, spend qi on an art he can perform with the left hand, or call for help. A second wound can leave him too weak to fight even when each injury on its own looks manageable. Restoring his qi gives him more fuel. Restoring his grip takes work on the hand itself.

## At the table

Use `c.integrity.assess(body)` for a private reading, `c.integrity.losses(body, incident)` for one outstanding injury, and `c.integrity.brief(body)` for keeper notes. Give an opponent only what they can perceive. A witness might see a sword slip, a frightened look toward a broken formation, or a flame that gutters each time the cultivator draws breath. An examination, a reliable report or the right sense can reveal more. Keep the exact state of a hidden inner world private.

Each new damaging exchange measures the injury recorded by `c.endurance`. An absorbed blow, practice contact or a touch leaves no measured wound. Older incident histories retain their original consequences. A keeper can add a measurement once, after an examination, without creating a second injury.

```python
c.integrity.measure("li", "sprain", losses={"physical": 12},
                    evidence="The clinic found two damaged tendons.")
```

For a separate event outside combat, give the cause, location, impairment and actual consequences together.

```python
c.integrity.harm("li", "ford", site="Right wrist",
                 losses={"physical": 14, "meridians": 5}, blocked=("right grip",),
                 evidence="The collapsing bridge caught Li's sword hand.")
```

Keep naming the functions a move or ability actually needs. A blocked `right grip` affects a sword held in that hand. A different grip requires a plausible change of stance and an available limb. A missing limb can be represented by loss of its named uses until a fitting reconstruction is established. A fracture, amputation and poisoned scar can have very different recovery requirements. When a loss requires a specialised function, name it on the incident. An ordinary closure art cannot then restore a severed limb, even if it repairs physical condition. The chosen art must require the named function and the practitioner must be able to sustain it.

```python
c.integrity.harm("li", "severed-arm", site="Left arm", losses={"physical": 30},
                 blocked=("left grip",), evidence="The gate took Li's arm.")
c.integrity.prescribe("li", "severed-arm", function="regrow limb",
                       evidence="The bones, nerves and flesh of the arm are missing.")
```

## How accumulating damage changes play

Each applicable aspect starts at 100. A graze, wound, serious injury or critical injury contributes 3, 12, 26 or 55 points to its primary aspect. Secondary damage takes half, rounded up. The reading bottoms out at zero. Losses beyond zero remain attached to their incidents, so clearing one incident always removes exactly its own contribution.

| Harm | Primary effect | Secondary effect |
| --- | --- | --- |
| Ordinary bodily impact | Physical condition | Vitality |
| Poison | Vitality | Physical condition |
| Internal disruption with open channels | Vitality | Physical condition and meridians |
| Meridian attack | Meridians where present | Vitality |
| Mental, spiritual, Dao or causal attack | Spirit | None by default |
| Spatial damage | Physical condition | Spirit |
| Suitable attack reaching a named cultivated structure | Targeted structure | Spirit |

Meridians become available with Meridian Opening or a recorded channel. Foundation, inner world and anchor ordinarily appear at realms 4, 6 and 17. A spiritual attack explicitly reaching the world core can therefore injure the inner world. A cut to the skin leaves the world core alone. The keeper establishes whether the move can reach the named structure. A surviving wound remains on the body after a regression. The loss of an actual world, population, cultivation rank or projection must follow that system's own rules.

| Remaining integrity | Consequence |
| --- | --- |
| Vitality or physical condition at 40 or less | Exertion unavailable |
| Vitality at 15 or less, spirit at 10 or less, or physical condition at zero | Combat unavailable |
| Physical condition at zero | Also lose step, grip and balance |
| Spirit at 20 or less | Invocation and concentration unavailable |
| Meridians or foundation at 15 or less | Invocation and refinement unavailable |
| Inner world or anchor at 25 or less | Domain and authority unavailable |

Any stricter limitation on an individual injury still applies. Combat ending, capture, survival and death remain separate decisions. A healer can reach an incapacitated patient. The patient needs control and the requisite functions to perform self-treatment.

The combat profile incorporates reduced force, guard, spirit, speed and response. The lower of remaining foundation and meridian integrity scales the maximum qi released in a single action or one cycle of sustained work. With an outlet of eight and 75% remaining channel integrity, six can pass. Even six restored immediately cannot support a gross draw of seven. Existing stamina and qi stores supply the exact fractions shown by `assess`. Refilling a store leaves functional injuries intact.

## Prepare a finite defence

The following examples assume a campaign with living practitioners, a co-located patient, measured stores and a safe interval at a one-to-one clock rate. Establish the practitioner’s actual repertoire and evidence. In contested time, allow opposition and interruptions before resolving the preparation.

```python
from living_wuxia import Ability, CombatMethod

c.arts.define("coat", Ability("Kiln Coat", "West Forge", "reinforce", "Self",
              "Harden the skin", "Two qi", "One minute", "Break the stance",
              "Practise at the kiln", occupies=("stance",)), costs={"qi": 2})
c.arts.learn("li", "coat", evidence="Li trained through a winter at the forge.")
c.methods.define("coat", CombatMethod(guard=3, activation=1000, duration=60_000),
                 evidence="An iron rod bent against the coat in a timed test.")
c.integrity.reinforce("brace", "li", art="coat", evidence="Li plants both heels.")
```

A reinforcement uses the combat method's costs, channels, conditions and timings in local milliseconds. Its guard bonus begins after one second in this example. It ends at the one-minute mark measured from commitment. A second reinforcement waits until the first ends. Losing required support can suppress the bonus. Ending the working with `c.arts.end("brace", reason="The stance broke.")` stops it early. Spent qi stays spent.

## Repair a particular injury

```python
c.arts.define("stitch", Ability("Silk Graft", "Huang Clinic", "heal", "Patient",
              "Grow tissue along silk", "Two qi", "While held", "Cut the silk",
              "Study the hand", requires=("clean thread",), occupies=("palm",)),
              costs={"qi": 2})
c.arts.learn("mei", "stitch", evidence="Mei completed a clinical apprenticeship.")
c.integrity.remedy("stitch", repairs={"physical": 10}, duration=5,
                   evidence="A five-minute graft can close part of a tendon tear.")
care = c.integrity.begin("graft", "mei", "li", "ford", art="stitch",
                         conditions=("clean thread",), evidence="Mei sets the silk.")
c.advance(5)  # Five uninterrupted local minutes in this clinic.
c.integrity.finish("graft", evidence="The cut has partly closed.")
```

The due date uses the place's local clock. Pay and occupy the working when treatment starts. A practitioner may work on one treatment at a time. Another practitioner cannot simultaneously repair the same incident. A changed examination, interrupted working, lapsed function, changed form or departure can prevent completion. End an interrupted working and reassess the new situation. For a quiet interval, advance the clock normally. Under threat, let events continue to unfold.

The first graft leaves four physical points and five meridian points outstanding on the wrist. A second successful graft can restore grip while leaving the channel injury in place. Extra capacity on a remedy cannot spill into a different incident or aspect. For natural recovery or a separately adjudicated cure, record the new observation with `c.endurance.reassess`. Clearing the injury there also clears its measured consequences.

## Replenish a reserve

A replenishing art uses the same paid treatment workflow and a real intake lot. A keeper may establish intake from something received in play or allocate a delivery from a finite vein. Use a distinct learned ability with a real cost.

```python
c.arts.define("broth", Ability("Returning Breath", "Huang Clinic", "heal",
              "Patient", "Restore stamina", "One qi", "Three minutes",
              "Interrupt the infusion", "Study preparation"), costs={"qi": 1})
c.arts.learn("mei", "broth", evidence="Mei knows the infusion.")
c.reserves.intake("li", "cup", 4, source="Four measures from the clinic's pot.")
c.integrity.replenishment("broth", "stamina", amount=4, yielded=3, duration=3,
                          evidence="The fourth measure remains in the dregs.")
care = c.integrity.begin("pour", "mei", "li", art="broth", lot="cup",
                         evidence="Mei guides the infusion.")
c.advance(3)  # Three uninterrupted local minutes.
c.integrity.finish("pour", evidence="Li's breathing settles.")
```

The practitioner pays at the start. The patient must have room in a replenishable stamina or qi pool. The lot is checked again and consumed on completion. A diverted supply cannot pay twice. Excess yield beyond capacity is lost. Qi refinement also requires the patient to retain the use of `refine`. Ordinary rest, tonic doses, and sustained supply continue to use their existing rules.
