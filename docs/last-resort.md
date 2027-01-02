# Package XXXIII · When the price outlasts the duel

A wounded guardian hears the river breach a gate. The next blow may decide the town's fate. Through the borrowed years of a breathing art she can hold her ground. Drawing instead on a world inside her chest may cost its spring a quarter of its yield. The GM should describe what she knows about each price before the player commits.

## One exchange at a time

Use `c.last_resort.quote` to compare prices. A quote spends nothing. Establish why the practitioner can draw on that source and ask which line, if any, the character will cross. Invoke `burn` once the choice is made. The price is paid immediately. The next active exchange in this encounter draws on the sacrifice, including a guard or a failed attack. Merely holding still spends no charge and grants no defence bonus. The effect ends on withdrawal, a change of form or attainment, or the end of the encounter. A seal can suppress it. There are no refunds.

| Steps | Force, guard and spirit | Years given up | Alternative damage to the inner world or anchor |
| --- | ---: | ---: | ---: |
| 1 | +2 | 1% | 6 |
| 2 | +4 | 4% | 24 |
| 3 | +6 | 9% | 54 |

- **Years** use the body's finite assessed span from birth. For an otherwise ageless being in measurable decline the basis is age plus the remaining horizon. A Realm XI elder with a 2,500-year assessment gives up 25, 100 or 225 years. The prognosis retains prior losses and the elapsed part of any decline. For automatic human assessments the years remain spent after a breakthrough. A shift to open-ended renewal suspends ordinary ageing. The debt returns if the practitioner regresses to a finite lifespan. Personal assessments remain under the keeper's control. A healthy open-ended existence gives no infinite currency.
- **A world** requires an actual held interior, a site and a supporting host body with inner-world integrity, ordinarily from Realm VI. Pass `source="world", world="lake", place="east"`. Its history records the event, the body's world integrity falls, and connected springs produce less. At 25 or lower, cumulative trauma impairs domain and authority. Settle effects on named farms, residents and witnesses in their own scenes.
- **An anchor** requires the actual cultivated structure, ordinarily from Realm XVII. Pass `source="anchor"`. This causes a persistent wound to that structure. A new reservoir of qi cannot heal it.

The bonus strengthens the practitioner's next effort. Ordinary checks on usable limbs, demonstrated methods, actual reach, opposition, energy and authority still apply. Both participants can make their own choice.

```python
from living_wuxia import Body, Chronicle, Fighter, Move, Person, Place, Reserve
from living_wuxia.combat_moves import response

c = Chronicle()
c.add_world("sky")
c.atlas.add_place("pier", Place("sky", "River gate"))
for body in ("yu", "bao"):
    c.people.add_person(body, Person(body.title()), Body("Human"), place="pier")
    c.progression.establish(body, 11, basis="Guarded the gate", functions=("reflection",))
    c.longevity.register(body, 600, reason="Gate register")
    c.energy.adopt(body, evidence="Rested")
    c.reserves.set(body, "stamina", Reserve(120, 120, 12), reason="Rested")

c.atlas.add_place("house", Place("sky", "Reed house"))
c.people.attach("yu", "jade", Body("Jade"), place="house", reason="A second incarnation")
bond = c.last_resort.prepare("yu", "jade", function="reflection", evidence="Link both bodies")
assert bond.paid == 15_000_000_000
c.combat.open("rain", (Fighter("yu"), Fighter("bao", 500)), purpose="Hold the river gate")
assert c.last_resort.quote("yu").years == 25
c.last_resort.burn("rain", "yu", evidence="Feed the river ward with twenty-five years")
assert c.longevity.forecast("yu").remaining == 1875
c.combat.resolve("pass", "rain", "bao", "yu", Move("Force the ford"),
                 reply=response("guard"), face=2)
assert c.last_resort.pending("rain", "yu") is None
```

## A second incarnation

The reflection grant in this example represents an established technique. Creating or acquiring a vessel is a separate event. A bond requires an existing linked secondary body of the same person and a live function. Preparation pays one signature release, or 5% of stamina capacity for a practitioner without circulating qi. Preparing a replacement spends its own price. The destination can remain off focus. A severed link, separation into a new person, a changed form, injury, a seal or loss of the destination can frustrate the withdrawal.

Suppose help reaches the river gate. Yu can abandon the front line to warn the next village.

```python
c.last_resort.escape("rain", "yu", evidence="The relief column takes the gate")
assert c.people.mind("yu").focus == ("jade",)
assert c.atlas.position("yu") == "pier"
assert c.integrity.assess("jade").spirit == 88
assert Chronicle.loads(c.dumps()).dumps() == c.dumps()
```

A prepared handoff requires concentration. It can still work after injury prevents fighting or invoking a fresh technique. It ends the user's participation, concedes a formal bout and releases anyone the departing fighter held. The receiving body suffers twelve points of spirit damage and becomes the mind's clock body. The old body remains disconnected at the scene with its wounds, restraints, equipment and reserves. Decide who can secure it, who saw the departure and what the receiving body can actually perceive. Death and rebirth remain separate decisions through the soul record.
