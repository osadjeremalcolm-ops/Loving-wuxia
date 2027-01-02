# Weapons, armour and active preparations

A spear can make a parry possible across a gap. A heavy breastplate can keep the point out of the chest while leaving the armpit open. The same breastplate does little against a curse aimed at the mind. Ask what the characters are trying to do, where the threat travels and which part of the body or spirit is actually exposed. Use the recorded equipment IDs for both participants.

## Inspect a real object

The ordinary [workshop](living-crafts.md) accepts `Recipe("weapon", ...)` and `Recipe("armour", ...)` at a forge. Each consumes actual inputs and workshop time. A new weapon defaults to `strike`. Specify `action="parry"` for a dedicated parrying blade, or a different action matching the method that the GM is resolving. A teaching can name `functions=("gather and retain qi",)` or other demonstrated cultivation functions so that the published art can use measured reach.

An unsurveyed forged weapon defaults to 150 cm reach and 1,000 g. Ordinary forged armour defaults to 5,000 g and covers the torso against blunt, slash and pierce. A first survey can record specific construction before a contest. A legacy market item or an heirloom requires a survey. A survey never creates a new weapon, restores consumed charges or moves the item to the wearer.

```python
from living_wuxia import Ware, start_world
from living_wuxia.armaments import GearProfile

c = start_world(seed=42, blueprint={"people": "human", "site": "home"})
c.markets.register("pike", Ware("Heron pike", "Sound", "home", "player", "player"),
                   reason="The keeper confirms the family inheritance.")
c.armaments.survey(
    "pike", GearProfile("weapon", "Tempered reed", quality=4, hardness=5,
                        toughness=2, mass_g=1800, reach_cm=245),
    evidence="The spear maker tested its point and measured the haft.")
c.markets.register("coat", Ware("River coat", "Worn", "home", "player", "player"),
                   reason="Issued for the crossing.")
c.armaments.survey(
    "coat", GearProfile("armour", "Waxed silk", mass_g=2400,
                        covers=("torso", "left arm"), resists=("slash", "pierce")),
    evidence="Inspect the double weave and missing right sleeve.")

defence = c.armaments.ready("player", "guard", armour="coat", zone="left arm", kind="slash")
assert defence.protection == 2
gap = c.armaments.ready("player", "guard", armour="coat", zone="right arm", kind="slash")
assert gap.protection == 0
assert c.armaments.charges("coat") == 9
```

Keep the survey factual. The keeper sets the material, dimensions, protective properties and any anatomical fit restrictions. The forge remains authoritative for its quality, grade, activation, release pool and release cost. A sold weapon follows its current holder. Consignment, absence, severed links and injury can remove a combat option.

## Resolve the exchange once

Use `Move.weapon` and `Move.pill` on a chosen action and `Fighter.armour` on the wearer. The combat service handles the equipment operation inside the exchange. A separate manual activation would charge the same action twice. For isolated gear tests a keeper can call `ready` to inspect and `commit` to settle a single use. Only the latter spends anything.

In an isolated test, `contact` indicates whether the weapon touched something. Set `armour_contact` independently if the wearer also faces a threat. For instance, a spear that misses while a counter strikes the wielder's coat has `contact=False, armour_contact=True`. The spear spends its activation and retains its condition. The coat receives the wear. Omitting `armour_contact` applies the same contact to both items.

| Property | Consequence |
| --- | --- |
| Effective quality | Round quality × remaining condition up to the next whole quality. Weapon equipment contribution runs from −2 at Q1 to +2 at Q5. |
| Grade | Each grade above Common adds one point of penetration or resistance. Every two extra weapon grades add one point of force. |
| Reach and mass | Reach is in centimetres on a profile and metres in the assessment. Each 50 g of weapon mass or 200 g of distributed armour mass adds one millisecond to equipment delay. |
| Hardness and toughness | Hardness affects penetration or protection. An unmeasured contact or historical exchange costs 6 minus toughness in condition points, ranging from 1 to 5. [New encounters](enduring-combat.md) adjust this by effective quality, reinforcement and the force of the collision relative to the material's grade and hardness. A weapon bears its own force and the resistance it meets. Armour bears the incoming strike and penetration. A real collision costs at least one remaining point. |
| Coverage | Both the zone and incoming damage family must match. The keeper can name a tail, wing, meridian or other nonhuman zone. |
| Charges | Fresh gear has 3 × quality × grade uses. Forged gear shares the existing durable function's charges. A committed strike spends a use and its release even on a miss. |
| Armour | An ordinary piece spends a use only on covered contact. An activated ward spends one use and its release against a covered threat even on a miss. Neither loses physical condition without contact. With `zone="no incoming strike"` the wearer carries the mass without triggering a defence. |
| Exhaustion | Broken, absent or exhausted armour leaves the wearer vulnerable. If the chosen weapon and ward together exceed a reserve or outlet, the weapon takes priority and the ward cannot protect. |
| Preparations | Dose the real batch first. A matching live dose can support the named action. An expired dose cannot. A matching toxic penalty still applies when the dose is omitted from the declaration. |

The quality and hardness contributions to physical strength use whole steps of two around the middle rating of three, rounded down. A Q5 Common weapon with ordinary hardness supplies +2 equipment, 3 force and 2 penetration. Its Q5 Primordial counterpart supplies +2 equipment, 8 force and 12 penetration. A high grade can pierce a defence without making the wielder more skilled.

Use `c.armaments.damage(key, amount, reason=...)` only for separately established physical damage. A sale preserves condition and uses. A fresh estimate for a damaged forged item reflects effective quality. Agree a salvage price before selling an exhausted piece. A descriptive change in the market ledger cannot restore a spent activation.

## Keep private evidence private

`c.armaments.brief(body)` reports the holder's local equipment IDs, effects, fit, charges, delay and release costs, plus the relevant active preparations and remaining local minutes. The keeper can describe visible dents, awkward movements, smoke and failed wards. Keep hidden functions, secret doses and an adversary's remaining reserves private unless there is evidence for the observer.
