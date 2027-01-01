# Package XXXIII · Recovery under pressure

After the lance passes through his sword shoulder, Pei can still direct a pulse of qi into the torn tissue. He cannot grip Autumn Debt while that shoulder is impaired. Yan can keep attacking, force a change of ground, disrupt Pei's circulation or aim at the same wound. The decision to attempt regeneration belongs to the player. The keeper selects the injury, establishes the method and narrates the result.

## One injury and two decisions

Each pulse pays immediately, works on one measured incident and schedules one question on the patient's clock. Existing injuries are available from `c.endurance.active(body)`. The combat report's `impact.injury` is the key to use after a damaging hit. Read `c.integrity.losses(body, incident)` for its outstanding damage. Use `c.regeneration.quote` for a private preview. Only describe details the observer can establish.

In this example the first pulse falls due two seconds into a six-second feint. The fighter can keep the opponent occupied with an injured arm. When the moment arrives, the keeper assesses the repair and decides whether to resume the feint.

```python
from fractions import Fraction
from living_wuxia import Body, Chronicle, Fighter, Move, Person, Place, Reserve
from living_wuxia.combat_moves import response

c = Chronicle()
c.add_world("sky")
c.atlas.add_place("pier", Place("sky", "Stone landing"))
for b in ("Yu", "Bo"):
    c.people.add_person(b, Person(b), Body("Human"), place="pier")
    c.progression.establish(b, 11, basis="Held a domain over the crossing")
    c.energy.adopt(b, evidence="Rested at dawn")
    c.reserves.set(b, "stamina", Reserve(120, 120, 12), reason="Rested")
c.combat.open("ford", (Fighter("Yu"), Fighter("Bo", 900)), purpose="Defend the pier")
c.integrity.harm("Yu", "lance", site="Right arm", losses={"physical": 26, "vitality": 13},
                 blocked=("right grip",), evidence="A deep puncture")
p = c.regeneration.begin("bind", "Yu", "lance", evidence="Draw the muscle together")
assert dict(p.costs) == {"qi": 250_000_000}
stop = c.combat.resolve("slow", "ford", "Yu", "Bo", Move("Show a false opening", tactic="feint"),
                        reply=response("hold"), elapsed_ms=6000, face=14)
assert stop.due == ("bind",) and c.now == Fraction(1, 30)
r = c.regeneration.finish("bind", evidence="The bleeding stops, but the elbow still buckles")
assert r.physical == 87 and "right grip" in r.blocked
assert c.turns.run("slow").reason == "complete"
assert c.now == Fraction(1, 10)
assert Chronicle.loads(c.dumps()).dumps() == c.dumps()
```

At this point Yu can spend another pulse to regain the remaining thirteen physical points. A second open injury can still prevent gripping. A full reserve does not erase either incident.

## Costs and limits

| Realm | Basic pulse in local seconds | Maximum points per targeted aspect |
| --- | ---: | ---: |
| I | 3,600 | 3 |
| II | 1,800 | 4 |
| III | 900 | 5 |
| IV | 300 | 6 |
| V | 120 | 7 |
| VI | 60 | 8 |
| VII | 30 | 9 |
| VIII | 15 | 10 |
| IX | 8 | 11 |
| X | 4 | 12 |
| XI | 2 | 13 |
| XII | 1 | 14 |
| XIII–XXX | 1 divided by (rank − 11) | Rank + 2 |

- Body Tempering draws one stamina. From Meridian Opening, a measured practitioner pays a defensive release for ordinary physical and vitality recovery. Personal control, purity, remaining qi and live circulation matter.
- Deep repairs and rebuilding take three times as long. From Meridian Opening each costs a signature release. The body must possess the affected structure. For an anchor, inner world, foundation, meridians or spirit, name an applicable learned art or active gift and give the affected `layers`, for example `layers=("spirit",)`. A pulse acts on the patient's injury. Separate consequences such as damaged settlements and lost years persist.
- With `art="willow graft"`, the ordinary art checks, occupations and extra costs apply. Supply any required `conditions`. The larger price in a shared pool wins. A registered remedy retains its treatment time and repair limits. A restorative technique can be interrupted through its working key.
- With `gift="new antler"`, the named expression must remain available. An awakened self-repair gift can still work while spell invocation is blocked. It needs the relevant bodily function and the means of paying. An ordinary concentrated pulse requires concentration. The keeper determines whether a particular method can treat the injury and may use `c.integrity.prescribe` to require a specific function.
- One body may sustain one pulse at once. A clinician cannot simultaneously treat the same incident. The [ordinary treatment service](integrity.md) remains available to another practitioner, including when the patient cannot direct their own recovery.

## Missing limbs

A wound to a limb can disable it without removing it. When the fiction establishes actual loss, use `c.regeneration.sever(body, incident, function="regrow limb", evidence="The hand is gone", disabled=("right grip",))` on an existing serious physical injury of at least 26 points. Previously impaired functions remain blocked. Both clinical care and self-repair now require the named reconstruction function. A gift with the matching expression can supply it directly for self-repair.

At XI, repairing 26 physical damage to that severed limb takes two successful six-second pulses, each costing 15 billion reference qi. The intermediate result can be a closed stump or growing fingers. Recheck the grip after the second pulse. A second hit at the same site during either stage interrupts that stage, even if the new injury was separately treated.

## The moment of interruption

A return of control to the GM can mean an earlier question has come due. Resolve only the relevant question. For a due pulse, use `finish` once to confirm uninterrupted support or `interrupt(key, reason=...)` to abandon it. Calling `interrupt` early withdraws its future question. Payment remains spent. Do not settle its timer separately in the interval book.

A revision of the wound, loss of a required expression, a seal over the active function, loss of the technique, departure, a change of vessel or a changed cultivation basis can invalidate completion. On a failed check, call `interrupt` and reassess. An interrupted pulse can leave the fighter worse off if they spent the qi they needed to escape.
