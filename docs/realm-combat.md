# Package XXXI · Cultivation in combat

A sword cultivator has left two cuts in the rain. The ferryman can keep parrying, tip the mooring stones out of alignment, or stop the rain. The important question for the GM is what keeps those cuts available between exchanges.

## A playable example

Two practitioners at Domain Formation are testing a technique above the river. The player has agreed to two passes. The partner deliberately holds position, trusting the terms of the exercise. The youngest and oldest participants in a later fight can use exactly the same rules.

```python
from living_wuxia import Ability, CombatMethod, Fighter, Move, Release, start_world, verify_campaign
from living_wuxia.combat_moves import response

c = start_world(seed=82, blueprint={
    "age": 600, "people": "human", "site": "home",
    "career": {"pace": "practitioner", "cause": "A ferry school trained me for six centuries."},
    "contacts": [{"name": "Yu", "history": "We built the ferry.", "role": "partner",
                  "site": "home", "view": "Curious", "age": 618, "rank": 11}]
})
for key, name, terms, cost in (
    ("trace", "Catch a Falling Drop", Release(produces="arc", on_hit=True, ranged=True), 5_000_000),
    ("winter", "The Year Without Autumn",
     Release(needs="arc", consume=2, shape="focus", stamina=2, ranged=True), 15_000_000_000),
):
    c.arts.define(key, Ability(name, "Ferry school", "strike", "The opposing sword",
                               "Bend the path of a cut", "A breath of qi", "One pass",
                               "Step out of line", "Change the return angle"), costs={"qi": cost})
    c.arts.learn("player", key, evidence="The ferryman taught both halves.")
    c.methods.define(key, CombatMethod(kind="slash", force=3, activation=8),
                     evidence="A blade carried along a thread of rain.")
    c.expressions.bind(key, terms, evidence="Two returning arcs close the circle.")

c.combat.open("ford", (Fighter("player"), Fighter("contact/0", 20000)),
              purpose="Check whether the arcs meet", sparring=True)
def pass_of_arms(key):
    m = Move(c.arts.ability(key).name, art=key, kind="slash")
    return c.combat.action("ford", "player", "contact/0", m, reply=response("hold"))

cut, finish = pass_of_arms("trace"), pass_of_arms("winter")
assert len(c.combat.sequence("lesson", (cut, cut))) == 2
assert c.expressions.prepared("ford", "player", "arc") == 2
print(c.combat.assess(finish).render())
assert len(c.combat.sequence("circle", (finish,))) == 1
assert c.expressions.prepared("ford", "player", "arc") == 0
assert c.reserves.get("player", "qi").amount == 10**12 - 15_010_000_000
assert c.integrity.assess("contact/0").vitality == 100
c.combat.close("ford", reason="Both cuts met.")
c.scenes.pause("player", "Two drops of rain strike the same plank.",
               location="Ferry landing", company=(("contact/0", "Yu"),),
               awaiting="Yu has offered to try it against a moving target.")
print(verify_campaign(c.dumps()))
```

Calling `c.combat.assess(finish)` before both cuts raises an error. A miss still spends the price of a committed release. `on_hit=True` grants a mark on successful contact, even if armour absorbs it. Omit it for a preparation earned by making the attempt. A failed finisher consumes the marks. No preparation crosses into another encounter or transfers to a different body.

On a new player blueprint, each `arts` entry also accepts a `combat` object with the fields of `CombatMethod` and a `release` object with the fields of `Release`. Its registered key is `origin/art/0` for the first entry. A direct invocation cannot bypass the terms of a bound release. Use a separate art for a noncombat application.

## Match the scale of the action

| GM decision | Engine consequence |
| --- | --- |
| What can reach the target? | A measured method keeps its range. With `Release(ranged=True)` and no fixed range, use the realm's attack band. At XI the early and peak references are 5,000 and 20,000 km. These are targeting distances. The radius comes from `CombatMethod.area`. A punch retains its own reach. |
| What can be perceived? | `c.expressions.attune(body, stage="late", evidence=...)` establishes cultivated senses for the present body and attainment. Optional `detail_m` and `detection_m` represent actual tests. Detection gives warning. Detail supports targeting and reading patterns beyond ordinary sight. Concealment, attention and orientation still matter. |
| How strong is this practitioner? | An attunement opts into the minor stage comparison. Newly advanced and early use the starting profile. Middle, late and peak add 1, 1 and 2 to force, guard and spirit, with 10%, 20% and 30% faster bursts and correspondingly shorter responses. The major step is three base points. Reassess after a change of body or breakthrough. For a single specialist capability, use a measurement instead. |
| Was a reach already measured? | `c.expressions.measure(art, key)` links an existing `c.power.calibrate` attack to a bound release on the same body. Match the function and qi cost. The whole disk must fit. Losing the supporting world, function or form makes the measurement unusable. The art pays that price once. |
| How long does it take? | `velocity_kmh` adds flight time over the actual gap. Omit it for contact or an established direct link. Activation, movement, warning, recovery and reaction remain separate. Use `Fighter(…, benchmark=...)` in local minutes when endurance depends on support. Above World Lord state the authority placing both participants in reach. |
| Is the force contained? | `shape="focus"` concentrates the release into a point for one more force. `shape="spread"` costs one force and requires a measured radius. The default `measured` uses the registered terms. Extra `qi` and `stamina` must fit alongside the technique, channel, implement, support and elapsed effort. |

A direct guard or parry nine points below the incoming force after protection, without technique or supporting guard, can be overwhelmed even before a roll. A method seven points below the target's resistance cannot force that effect through. A contest over an anchor, rescue, withdrawal or interruption can have very different odds. Inspect the private forecast before narrating certainty.

## What holds the domain together?

1. Activate an actual area ability. Register its use with `c.battlefields.domain`. Each supported action has a role, a cost and its own legal purpose.
2. Call `c.expressions.anchor(formation, ("north", "south"), radius_m=80000, backlash=25, evidence=...)`. The working owns these anchors across every formation that uses it. Omitting the radius uses the recorded reach or a numeric realm domain comparison. Provide a measured radius for authority with no kilometre reference.
3. Two opposed anchored fields compare spirit plus up to four surviving anchors. The weaker side loses up to two circumstance points. Losing one of two anchors halves the radius. Support drops as anchors fail. Inner geography, gate access and local laws still have to hold.
4. After an established loss, call `c.expressions.sever(working, "north", evidence=...)`. The last severance ends the working and applies any declared inner-world backlash. An ordinary interrupt can also end the projection without breaking its physical anchors.
5. Give matching builder and finisher releases a `working` equal to the supporting **ability** key. The engine finds its unique live activation. A recast starts empty. A timed transformation can also use `c.methods.adapt` with the `working` source. For paid, non-stacking combat reinforcement and recovery see [integrity](integrity.md).

## Consequences and pace of play

- `c.expressions.landmark(estate, facility, at_mm, evidence=...)` places an installation on the site's line. A successful damaging physical area release can wear through its grade and quality. Bystanders in range get a separate exposure decision. Resolve shelter before the next exchange.
- `c.expressions.scars(site)` returns standing areas of damaged ground. Movement there loses one point even in a new encounter. Reuse the same site origin and line. `c.expressions.repair(event, evidence=...)` clears that ground after a justified repair. Estate repairs and patient care remain separate. The GM identifies consequences beyond the mapped participants and structures.
- `c.combat.propose` can compare straightforward attacks from an NPC's learned repertoire. `decide` can draw defensive arts when no specific responses were supplied. Explicit options still govern complex tactics. The engine checks readiness, accumulated preparations and the NPC's goals. It leaves protected choices with the player.
- `c.combat.sequence` takes explicit exchanges in order, rechecking each against the live state. It stops for changed legality, an interruption, a wound, exposure, a failed or partial result, a changed objective or closure. Compare the returned count with the agreed sequence. Inspect the final stop and re-preview the next action if needed. Each completed choice is a regular journalled turn.
- Old `lw-50`, `lw-51` and `lw-52` encounters retain their historical resolution. New encounters select `lw-53` and [the revised defences and injury rules](enduring-combat.md) automatically. The example uses measured prices. See [qi in play](energy.md) for graded costs and continuous exertion. Earlier wounds can receive a GM assessment through `c.integrity.measure` without replaying a historical strike.

The GM describes the flash, sound, size and consequences that people could actually perceive. Keep the numerical forecast, hidden histories and undiscovered counters out of the player scene.
