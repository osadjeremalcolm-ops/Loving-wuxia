# Package XXX · Combat at the table

“I pull my little brother out of the guard's grip while his spear is caught in the ferry rail.”

The question is whether the brother gets clear. First establish who can reach whom and whether the rail actually holds the weapon. If the guard has already let go, narrate the rescue. If the guard can resist, name the brother as the third participant and choose `Move("Pull him aboard", tactic="rescue", rescue="brother")` against the guard. The GM chooses a plausible reply or asks for a suggestion. A clean success releases the brother and records him as rescued. The guard can still fight. The engine has no reason to injure either man just because they struggled.

## Play an exchange

This example starts an agreed exercise at the player's home. For a student who has yet to accept an invitation, use the [teacher and journey path](combat-world.md) instead. For hostile play, establish the immediate threat and the player's choice before submitting the step.

```python
from living_wuxia import Chronicle, Fighter, Ground, Move, start_world

c = start_world(seed=42, blueprint=dict(
    age=18, people="human", rank=3, qi=5, qi_capacity=15,
    site="home", family={"kind": "none"},
    sect={"kind": "disciple", "members": 50, "rank": 3}))

c.combat.open("sash", (
    Fighter("player"),
    Fighter("sect/teacher", at_mm=800, facing="player", goal="Defend the sash"),
), purpose="First touch", ground=Ground("Reed mat"), sparring=True, first_touch=True)

brief = c.continuity.keeper()
move = Move("Touch the sash", tactic="touch", zone="waist", signal="dropped elbow")
reply = Move("Close the guard", tactic="guard", action="guard")
args = ("sash", "player", "sect/teacher", move)
forecast = c.combat.preview(*args, reply=reply)
print(forecast.render())  # GM only
step = c.combat.step(*args, reply=reply)
c.continuity.play(brief, key="sash-one", words="I go low for the sash.",
                  steps=(step,), limits="One touch, then break away.")
print(c.continuity.player().render())
restored = Chronicle.loads(c.dumps(compact=True))
assert restored.combat.get("sash") == c.combat.get("sash")
```

The GM can narrate the teacher catching the student's elbow or looking down at the print of a dusty fingertip on the sash. Reveal only what the viewpoint could perceive. `brief.render()`, the forecast, encounter history, assessments and tactical suggestions are private. The player sees an ordinary scene and the public consequence. Keep the original words in `continuity.play`. A changed scene needs a fresh briefing.

For simulation and tests, `c.combat.resolve(turn_key, encounter, actor, target, move, reply=...)` plans and runs one exchange. It returns a turn stop. Use `turns.play` or the continuity path when a new player-facing scene is wanted. The same step can travel through the existing serialized turn-plan interface. A supplied `face=` is for agreed dice and reproducible tests. Omit it in normal play.

## What the GM decides and what the game checks

| Component | Establish in the fiction | Verified or changed by the game |
| --- | --- | --- |
| I · Capability | Which body, actual training and any measured exceptional capability apply | [Live form, attainment, gifts, training, experience, reserves and typed resistance](combat-methods.md) |
| II · Harm | The exposed anatomy, damage family and whether the exercise is safe | Penetration, severity, restricted functions, active injuries and subsequent reassessments |
| III · Equipment | What is drawn or worn, which dose is being used | [Possession, purpose, quality, grade, mass, coverage, charge, material and wear](combat-gear.md) |
| IV · Methods | The named art, application and observed counter | [Learning, working conditions, channels, costs, occupation, activation, recovery and interruption](combat-methods.md) |
| V · Position and time | The line of movement, visibility, warning, footing and elapsed time | Reach, relative altitude, readiness, late responses, exertion, escape and interruptions |
| VI · Opposition | Temperament, goal, nerve, offered responses and the limits of what an NPC knows | Legal replies, remembered cues, costs and private suggestions. Player decisions stay explicit |
| VII · Wider conflict | Who is involved, the objective and the relevant connection or command | [Pledged aid, beasts, mounts, formations, installations, domains, troops and field consequences](combat-world.md) |

## From words to a move

An encounter uses body IDs. Its site follows the first body. Everyone must be present, individually directed and free of another engagement. A team name distinguishes allies. `Fighter.armour` is one fitted protective set. Name the particular implement, art, formation, mount, hunt, pill or consenting helpers on the move. The action is the registered use such as `strike`. The tactic says what a successful use accomplishes.

| Tactic | What to establish |
| --- | --- |
| `attack`, `touch` | A real avenue to the chosen zone. A touch scores contact without injury. |
| `feint` | A readable invitation. Drawing a parry or counter can leave a larger opening. |
| `advance`, `withdraw` | Positive `advance_mm`. Withdrawal that clears the escape threshold ends that participant's engagement. |
| `bind`, `escape` | A binding restricts deliberate action until an escape against the actual holder, a rescue or the holder's departure. |
| `disarm` | The opponent must actually present the weapon. Recovery needs `combat.position(..., recover=key, evidence=...)`. Ownership stays in the market ledger. |
| `interrupt` | Supply `working` with the live working ID. A successful interruption ends that working. |
| `break` | Supply `estate` and `facility`. Grade and current effective quality resist the blow. Damage reduces actual working capacity. |
| `rescue` | Supply `rescue` with a third participant in the contested area. |
| `surrender` | A voluntary end before release. A defender can `yield`. Neither action fires a weapon. |

A reply can `guard`, `parry`, `counter`, `evade`, `retreat`, `hold` or `yield`. Hold is passive acceptance of contact. A moving defence must give its actual distance to get beyond reach. A counter needs time, sufficient force, reach and a decisive failure by the initiator. To defend as the player, give an explicit reply and use `viewpoint="player"`. The move that appears in the player's instruction will be their defence.

`c.combat.decide(key, actor, target, move)` considers an NPC's prepared `Fighter.options` and ordinary replies. Read `.reason` or replace the reply with a better grounded choice. `c.combat.propose(key, actor, target, options)` considers GM-authored approaches for an NPC. These suggestions spend nothing. A wounded fighter seeking escape can value withdrawal more than a damaging blow. Repeating a visible pattern teaches its observer up to two points of preparation. A specific `signal` can carry across completed encounters between the same people. An unseen motion, obstructed view or a different witness gives no such advantage.

## Timing, limits and consequences

Positions use signed millimetres on a local line and a separate altitude. Use `combat.position` with evidence for a new angle, off hand, cover or observed change and `combat.terrain` for a flood, smoke or a changed surface. These edits invalidate a pending comparison. `combat.initiative` orders possible responses by recovery and reaction. The GM selects the consequential exchange. Readiness, movement, equipment delay and activation decide whether a response can arrive.

The default duration covers the commitments in local time. A longer `elapsed_ms` accounts for a stretch of fighting, including minutes or days where endurance permits. Only `warning_ms` backed by evidence gives earlier notice. Intense and prolonged rates use the lower reference for the realm. Use a justified `Fighter.benchmark` in full-store local minutes when a calendar or unusual body requires it. Ranks 17–20 need an established law or connection in `authority`. Their default motion uses the rank 16 reference until calibrated. Spatial, Dao and causal attacks also require an applicable connection.

The shared watch spends both sides' stamina for the elapsed portion. If the drum sounds after one minute of a two-minute struggle, pause there. Continue the authorised instruction through `continuity.continue_turn` or `turns.run`. No fresh attack, duplicate payment or roll is needed. If the available method, identity, ground or effort has changed, reconsider the remaining action. Cancel a blocked instruction before replacing it. Time and stamina already spent remain spent.

A method too weak to overcome a resistance gap of seven points cannot win by rolling a twenty. Unresisted contact or movement that clears reach in time can also be settled directly. For uncertainty, use the existing opposed comparison. One d20 is compared with 11 plus defence terms minus acting terms. A margin from −3 to −1 buys an opening. At −5 or worse a prepared counter can land. At +5 and +9 the force of the impact gains two and four points respectively. All participants pay for committed methods even on a miss. A concession occurs before release.

An impact starts at force plus two, adds the margin bonus and subtracts resistance and remaining protection after penetration. Zero or less is absorbed. One is a graze, two through four a wound, five through eight serious and nine or more critical. A critical injury prevents further deliberate combat. Death, a surviving soul, surrender and rescue remain separate decisions grounded in the campaign.

The twelve damage families are blunt, slash, pierce, internal, elemental, spiritual, meridian, poison, mental, spatial, Dao and causal. Spiritual, meridian, mental, spatial, Dao and causal effects use spirit for attack and resistance. The other six use physical force and guard. Use lowercase IDs. A wrist wound can block a sword hand while leaving a kick possible. A meridian wound can prevent invocation and refinement. Check `c.endurance.active(body)` and use `c.endurance.reassess` with evidence of treatment or clearance. Closing a fight leaves injuries intact.

An area release lists exposed participants, including allies. Review `c.combat.get(key).history[-1].exposed`. Adjudicate each once with `c.combat.exposure(key, body, sheltered=True, evidence=...)` or `sheltered=False`. An unsheltered subject faces the original power against their own resistance and armour. The next exchange waits for those decisions. A linked `bout=` requires the live agreed bout and records moves, concessions and first-touch results there.

## Regression example

In the seed 42 exercise above, a guard by the teacher produces a 40% full-touch chance for an unarmed student. A Q5 Common iron reed spear raises it to 50%. An active matching Q5 preparation raises it to 60%. With a supplied ten, the prepared touch lands, the student's qi falls from eight to seven, and the spear falls from fifteen to fourteen charges and from 100% to 97% condition. The teacher has no injury. These figures describe this one pairing. [The reproducible test](../tests/test_universal_combat.py) also checks what happens when the preparation expires.
