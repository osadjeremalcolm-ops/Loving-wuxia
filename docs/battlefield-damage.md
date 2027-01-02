# Package XXXIII · When two laws collide

The western stele is cracked. The abbot can brace it before the next pass, let it break to conserve qi, or drop the domain and defend the exposed bank by hand. The ferryman knows exactly where the supporting pillar lies. His pupils have only seen the mist recoil.

## Play the clash

This example uses the existing paid domain supports and rolls. Run it in a checkout with the test fixtures. In ordinary play, the engine can draw the die.

```python
from dataclasses import replace
from living_wuxia import Move, Chronicle
from living_wuxia.combat_moves import response
from tests.test_combat_expression import court, field

c = court()
field(c, "sen", "strike", "east", ("north", "south"))
field(c, "su", "guard", "west", ("bridge", "lantern", "pavilion"))
d = c.battlefield_damage
d.aim("ford", "sen", "live/west", "lantern", evidence="I saw a crack in the lantern.")
move = Move("Drive the current under the bridge", formation="east")
guard = replace(response("guard"), formation="west")
c.combat.resolve("first", "ford", "sen", "su", move, reply=guard, face=20)
assert d.strain("live/west") == 2
c.combat.resolve("second", "ford", "sen", "su", move, reply=guard, face=20)
last = c.combat.get("ford").history[-1]
assert d.clash(last.event).severed == "lantern"
assert c.expressions.field("live/west")[0] == 2
assert Chronicle.loads(c.dumps()).dumps() == c.dumps()
```

In a fresh encounter each side can commit an anchored working through the formation slot. Opposed attacks, binds and disarms then put those workings at risk. The live spirit comparison still counts up to four intact anchors. Accumulated pressure reduces this comparison by one per point. Support costs, radius, local laws, injuries, deadlines and any prepared sequences still apply.

| Exchange | Effect on the projection |
| --- | --- |
| Win the attack or repel it completely | The winning field sheds one pressure. The losing field takes one. |
| Margin of five or more in either direction, or a successful counter | The losing field takes two pressure in place of one. |
| Partial result, practice bout or concession | Neither field takes pressure. |
| Pressure reaches three | One anchor breaks. Pressure resets on that projection. The radius contracts. |
| Last anchor breaks | The working ends and its declared backlash reaches the actual inner world. |

Before the second exchange, the abbot could call `d.brace("west", evidence="Bind the fault with the returning current")`. This pays one use of the existing support per point of pressure. For a measured cultivator with circulating qi the minimum qi cost per point is a defensive release. A broken anchor stays broken. A new working starts with its own preparations.

An aim identifies which anchor fails on the next rupture inflicted by that opponent. It grants no additional roll bonus. Without a surviving target, the first remaining anchor in the declared order fails. The keeper decides what anyone could observe. The keeper's combat brief includes current pressure, recent ruptures and collateral.

## Survey the stakes before the release

An area art can leave a persistent scar. To record additional consequences, locate the exposed features on the same line as the fighters. The scar already reaches buildings marked through `c.expressions.landmark`. Add the route at its local endpoint, the actual habitat member or an estate drawing from the local vein. Only one registration applies to a shared spring.

```python
from living_wuxia import Place
from living_wuxia.geography import Route
from tests.test_combat_expression import art

c = court()
c.atlas.add_place("dock", Place("sky", "Sun dock"))
c.atlas.add_route("cross", Route("bank", "dock", duration=5))
d = c.battlefield_damage
d.mark("bank", "route", "cross", 1400, resistance=5, evidence="An old stone causeway")
art(c, "wave", area=4)
move = Move("Lift the riverbed", art="wave")
action = c.combat.action("ford", "sen", "su", move, reply=response("hold"))
assert d.forecast(action)[0].key == "cross"
assert not c.atlas.conditions("cross").closed
c.combat.resolve("wave", "ford", "sen", "su", move, reply=response("hold"))
event = c.combat.get("ford").history[-1].event
assert d.damage(event)[0].force == 28
assert c.atlas.conditions("cross").closed
c.expressions.repair(event, evidence="The mason restores the crossing.")
assert not c.atlas.conditions("cross").closed
```

Coordinates are signed millimetres. Use the declared radius of the actual method in metres. Inside half the radius a marked feature receives full force. The outer half receives half force rounded up. Subtract the established resistance of each feature. An airborne strike can miss the ground entirely. Forecast the responding art separately with `counter=True`. A counter against a rush lands at the point of contact.

* A net force from one through four adds fifteen minutes of delay per point to a route. Five or more closes it. Scar repair removes only the obstruction this particular event created.
* A habitat receives a disturbance on its own clock. Five or more blocks renewal. Use `c.wilds.resolve` when recovery is established.
* An estate spring loses condition, one point per net force down to zero. The underlying vein and all tenants inherit the new renewal and outlet. Earlier deliveries remain theirs. Restore the spring separately through `c.husbandry.revise`.

The same geometry and resistance apply across all thirty realms. A focused release, an immaterial attack, an unsuccessful strike and a practice exchange leave no physical scar. The engine never infers a casualty list from a reference radius. Register nearby participants and resolve their actual exposure using the existing combat procedure. Establish distant consequences and what the witnesses know from the scene.
