# Package XXXIV · When the bell can no longer hold

At the first toll, the scales turn white and the spear glances off. At the twentieth, the same thing happens. The bearer lowers his weapon. He knows what the next impact would cost.

The keeper chooses what the art can do, what the practitioner knows, what the opponent can observe and whether a concession would be accepted. The campaign settles each contact and keeps the cost, the wound and the consequences of the decision. The player need only give their standing preference once.

## A complete example

Run this from the repository root with Python. Here the pressure test is deliberate. Two Greater World practitioners have agreed to measure a new defence in the salt basin. Bo lets the blows land. The test involves genuine risk, so this is a live encounter. A first-touch practice bout would never injure Bo or trigger the art.

```python
from living_wuxia import Ability, Body, Chronicle, CombatMethod, Fighter, Move
from living_wuxia import Person, Place, ProtectiveArt, Reserve
from living_wuxia.combat_moves import response

c = Chronicle()
c.add_world("sky")
c.atlas.add_place("basin", Place("sky", "The salt basin"))
for body in ("yu", "bo"):
    c.people.add_person(body, Person(body.title()), Body("Human"), place="basin")
    c.progression.establish(body, 15, basis="A settled Greater World")
    c.energy.adopt(body, evidence="Full store, no recovery source connected")
    c.reserves.set(body, "stamina", Reserve(120, 120, 12), reason="Rested")

c.arts.define("bell", Ability("Hollow Bell", "Temple", "protect", "Bearer",
    "Catch the shock", "On impact", "Standing", "Sound inside the bell", "Tune the rim"))
c.arts.learn("bo", "bell", evidence="Bo forged and tested the bell")
c.protection.define("bell", ProtectiveArt(("blunt", "slash")), evidence="Trial at the temple")
c.protection.attune("bo", "bell", evidence="Stop every compatible hit")

c.arts.define("hammer", Ability("Sky Hammer", "Quarry", "strike", "One point",
    "Drive a shock through stone", "Qi", "One blow", "Step away", "Refine control"))
c.arts.learn("yu", "hammer", evidence="A decade working the quarry")
c.methods.define("hammer", CombatMethod(force=3, kind="blunt", reach=2), evidence="Trial")
c.energy.method("hammer", "signature", evidence="Measured release")
c.combat.open("trial", (Fighter("yu"), Fighter("bo", 800)), purpose="Measure the bell")
hit = Move("Drive the hammer into the bell", art="hammer")
plan = c.combat.action("trial", "yu", "bo", hit, reply=response("hold"))
print(c.protection.preview(plan))
for i in range(20):
    c.combat.resolve(f"blow-{i}", "trial", "yu", "bo", hit, reply=response("hold"),
                     elapsed_ms=1000)
    impact = c.combat.get("trial").history[-1].impact
    assert impact.interception.spent == 480 * 10**15 and not impact.injury

assert c.integrity.assess("bo").physical == 100
assert c.energy.profile("bo").amount == 4 * 10**17
advice = c.guidance.outlook("trial", "bo")
print(advice.reason)
move = c.combat.propose("trial", "bo", "yu")
assert move.tactic == "surrender" and not c.combat.get("trial").closed
# Bo is an NPC. The keeper accepts his proposal and Yu accepts the concession.
c.combat.resolve("bow", "trial", "bo", "yu", move, reply=response("hold"))
assert Chronicle.loads(c.dumps()).dumps() == c.dumps()
```

Bo spent 96% of a standard reserve with no injury. A larger store would buy more interceptions at the same price. A second blow before the first second had passed would have found very little output available even with most of the reserve intact. Ask what the next opponent can actually do before treating that difference as decisive.

## I–III · Protection, costs and counters

Define an application with the action `protect` in the ordinary repertoire. It can inherit an existing school, require a gift expression, a function, a compact or a law, or depend on a particular suit of armour. A protective application has no separate activation fee or occupied slot. Keep a maintained barrier that needs concentration as a separate working. Attach the passive terms once with `c.protection.define`, teach it through `c.arts.learn`, then choose a standing order. A constitution or treasure needs its actual source present. No art is granted by rank alone.

| Approach | Terms and behaviour |
| --- | --- |
| Full interception | `ProtectiveArt(("blunt", "slash"))` attempts all covered pressure up to its limit. |
| Dampening | `ProtectiveArt(("elemental",), mode="dampen", percent=75)` catches up to three quarters, rounded down to whole pressure. |
| Deflection | `ProtectiveArt(("pierce",), mode="deflect")` pays half price while alert, unbound and facing the source of a directed strike. It cannot turn aside a whole area. |
| Conversion | `ProtectiveArt(("elemental",), mode="convert", conversion=40)` returns up to 40% of the smaller of the paid interception and the incoming method's fresh qi. An area, continuing hold or unpaid impact provides no refund. Excess cannot overfill storage. |

The resolved order is resistance and armour after penetration, any applicable reinforcement buffer, prepaid ward, automatic response, injury. For covered damage types, the ordered art takes over the stance's ordinary impact buffer. Physical reinforcement still affects force and guard. A prepaid ward retains its original finite protection. The engine never charges the same intercepted point twice. A missed blow, harmless impact, touch, bind, disarm or lost objective costs no passive qi. A damaging counter can trigger protection as usual.

For standard efficiency the price is **0.075% of reference capacity × absorbed pressure²**. At pressure eight, full protection costs 4.8%, three quarters costs 2.7%, half costs 1.2% and a quarter costs 0.3%. Circulation, current output, simultaneous commitments, injuries, available reserves and the art's own limit cap the actual payment. Uncaught pressure reaches the existing wound calculation. One guardian shares one burst across dependants and rapid hits within the local second beginning with the first payment. A lower-realm guardian cannot discount an ally's higher-realm pressure to their own scale.

An art's `efficiency` defaults to 100. An efficiency of 125 divides the price by 1.25. Mastery of a named martial teaching, control and purity also improve efficiency. A listed `affinity` reduces cost by a quarter and `weakness` doubles it. Choose a measured `limit` in pressure points, a `minimum_rank` and, for dependants, a `reach_m`. The defaults cover up to eight points on the bearer alone. A specialist's larger limit still requires the output to deliver it.

Use `c.protection.pierce("needle", 2, against=("bell",), evidence="Slip under the rim")` on an established method to let two points through that specific art. Omit `against` only if the method has demonstrated broader penetration. Bypass cannot invent pressure. A seal on the relevant function, broken armour, loss of a required expression or interruption of circulation can also defeat protection.

### Standing orders and the keeper's view

```python
c.protection.attune("bo", "bell", keep=20, conserve=35, minimum=2,
                    zones=("head", "torso"), evidence="Keep a fifth for retreat")
```

Here Bo ignores pressure below two, limits protection to the selected target zones, dampens to at most half at 35% remaining and preserves 20% of the personal pool. This floor constrains automatic protection. Bo may still deliberately spend those funds. Supply several learned keys in preference order for alternatives. One art answers each impact. Supply `allies=("li",)` to cover a named participant if the art has the reach. Call `c.protection.attune("bo", evidence="Dismiss the bell")` to stand down.

Use `c.protection.preview(action, margin=0)` for a private estimate if an attack landed now. For a counter, supply `counter=True` and the original negative exchange margin. Neither draws a die. Current costs and support can change before impact. Check `impact.interception` and `c.combat.brief(body)` afterwards. Tell the player what their character can actually see. The enemy's exact reserves and technique weaknesses are private.

### Starting characters

Both the player and individual contacts accept an `arts` list. Each entry uses the ordinary `ability` fields and `evidence`, plus optional `combat`, `energy`, `release`, `protection`, `pierce` and `disruptive` terms. A protection entry opts into standing protection in list order. Put optional `keep`, `conserve`, `minimum`, `zones` and `allies` under that character's `defence`. A player's `items` can carry measured `gear` fields. If an art names `origin/item/0` as its armour, equip that same item on the fighter when opening the encounter. The contact's first technique is `contact/0/art/0`. Defences are established before any counters that refer to them.

## IV–X · Running the rest of the battle

- [Maintenance and escalating output](sustained-arts.md) connect real working time, output choices, contested pressure, charging and multiple active techniques. An unchanged contest can run in one step up to the next decision.
- [Accumulated injuries and recovery](trauma.md) explain how another wound, forcing an injured limb, interrupted regeneration and persistent hostile intent affect the next move.
- [Exhaustion, voluntary surrender and repertoire guidance](combat-guidance.md) give the keeper a private review of the fighter's options. The player keeps their consequential decisions. Accept unusual builds and unexplained gaps when their history supports them.
- [The thirty realms](thirty-realms.md) remain the source of advancement and limits. Realm I braces against physical harm with stamina. II uses the current that can actually circulate. III onward uses established qi stores. Later abilities can depend on living worlds, domains, named functions or anchors. Above XVI the route or governing law must support the encounter. Use `realm_guidance(rank)` for a distinct design question at every attainment.

New encounters record version `lw-54`. Earlier encounters retain their original resolution rules, including when resumed. New fights in an older campaign use the new rules. Replaying a saved exchange does not reroll it or grant protection retroactively.
