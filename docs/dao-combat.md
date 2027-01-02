# Package XXXVI · The sword beside the ferry

A gatekeeper can stop a hammer with the flat of her sword. If she spends too much qi returning the first blow, the second can reach her fingers before the channels clear. Years of refining her riposte can decide whether she keeps her grip.

## Try one exchange

This is a keeper's rehearsal. In a running campaign use the actual combatants, their own actions and a consequence appropriate to the injury. The example fixes an ordinary success to compare two prices.

```python
from living_wuxia import Ability, Body, Chronicle, CombatMethod, Fighter, Move, Person, Place, ProtectiveArt, Reserve
from living_wuxia.paths import Dao

c = Chronicle()
c.add_world("sky")
c.atlas.add_place("ford", Place("sky", "East ferry"))
for b in ("yu", "bo"):
    c.people.add_person(b, Person(b.title()), Body("Human"), place="ford")
    c.progression.establish(b, 11, basis="Domain Formation")
    c.energy.adopt(b, evidence="Measured at rest")
    c.reserves.set(b, "stamina", Reserve(120, 120, 12), reason="Rested")

c.paths.define("part", Dao("Dividing sword", "Separate joined currents", "Split wet cords",
                          "The weir", "Needs a visible joint"))
c.dao.establish("bo", "part", 6, degree=4, intent=6, evidence="Twelve winters at the weir")
for body, key, action in (("yu", "hammer", "strike"), ("bo", "reply", "strike"),
                          ("bo", "shell", "protect")):
    c.arts.define(key, Ability(key, "Weir school", action, "The gate", "Hold the crossing",
                               "Qi", "One beat", "Attack from above", "Refine timing"))
    c.arts.learn(body, key, evidence="School training")
    if action == "strike":
        c.methods.define(key, CombatMethod(force=2 if body == "yu" else 0, reach=2),
                         evidence="Measured contact")
        c.energy.method(key, "signature", evidence="School record")
c.protection.define("shell", ProtectiveArt(("blunt",)), evidence="Bend on impact")
c.protection.attune("bo", "shell", reserve_flow=40, evidence="Keep room for a blow")
c.combat.open("bank", (Fighter("yu"), Fighter("bo", 800)), purpose="Defend the ferry")

args = "bank", "yu", "bo", Move("Hammer the gate", art="hammer")
reply = Move("Split the cord", tactic="counter", art="reply")
action = c.combat.action(*args, reply=reply)
assert c.protection.preview(action, margin=0).absorbed == 6
c.dao.bind("reply", "part", stage=6, intent=5, evidence="Separate just one strand")
assert c.energy.price("bo", "reply").total == 12_300_000_000
assert c.protection.preview(action, margin=0).absorbed == 7
row = c.combat.assess(action)
c.combat.resolve("pass", *args, reply=reply, face=row.threshold)
hit = c.combat.get("bank").history[-1].impact
assert hit.interception.spent == 36_750_000_000 and not hit.injury
assert Chronicle.loads(c.dumps()).dumps() == c.dumps()
```

At XI the standard outlet is 50 billion qi. The full attack normally costs 15 billion. At 18% refinement it costs 12.3 billion. The available flow rises from 35 billion to 37.7 billion. Seven points of pressure cost 36.75 billion to intercept at standard efficiency. The shell has no idle draw. A burst reservation is a limit on active expenditure, and the shell may draw more if the flow remains clear. [Defensive orders](flow-reserve.md) still apply.

## When an expression should matter

- Bind the specific application. A specialised attack can require an Intent grade, a body property, Unity, a partner path or an established law. Learning the technique alone leaves those requirements in force. A narrow sword cut can still deal physical damage. Reserve spiritual or Dao damage for a method that actually reaches those layers.
- Only variable [graded qi expenditure](energy.md) admits refinement. A stated minimum remains due. Set `refine=False` for an indivisible offering. Staged preparation keeps its paid balance and its deadline. A scaled [manifestation](sustained-arts.md) inherits the price ratio once. Its independent units, supporting workings, normal domain prepayment and permitted orders continue to apply.
- Use `unity=1` or higher on an application when coordination can improve its activation. The attained state shortens only this wind-up. Gear delays, flight, response, recovery and qi gathering keep their usual times. Use a separate timed preparation for non-compressible steps.
- Strike and guard modify actual delivery by up to two points each. Several sources for one function use the highest applicable effect. Innate guard already reduced incoming pressure. A reactive ward uses the stronger of qi refinement and ten percent per additional guard point on that ward.
- Relevant opposing interpretations contribute up to three points to normal circumstances. Mental and spiritual contests use the better of defensive comprehension and Dao Heart. Keep the comparison private. A refusal to draw one's sword is a player decision.
- An opposing working can disturb technique control by one point. Hindrance also increases the adjusted activation time by a quarter. Restriction further reduces force and guard by two. Each step adds a tenth to the load of a sustained expression or the base price of a passive interception. Severance and domination deny the application while supported. Review the live situation before continuing an interrupted working.
- Set `scar=True` when the released property can lodge foreign Intent in an actual injury. A graze or wound carries severity one, a serious wound two, a critical wound three. A spar, missed attack or fully covered hit leaves no mark. The original release determines what reaches exposed bystanders even if the attacker later loses that ability.
- Stabilisation can buy time. After a successful cleansing, use `c.dao.heal(person, incident, evidence=...)` for that obstruction. The wound, missing limb, other healing restrictions and prior [repair load](repair-load.md) remain. A repair property shortens a recovery pulse by ten percent per point, subject to the remedy's minimum duration. Interrupted repair spends the original payment.
