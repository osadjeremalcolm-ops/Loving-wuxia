# Package XXXII · Renewal through a living world

A keeper stands on a flooded pier. Her inner sky runs four times faster. It can feed her sword while she defends the ferry, but its winter store is shallow and the mist that feeds it is beginning to lift. The GM establishes these facts. The engine follows both clocks, the drying habitat, the remaining supply and the keeper's actual reserves.

## Choose a source

`c.renewal_flow` handles one selected method per body. Start with a body registered through `c.energy.adopt` or the corresponding new opening. A theoretical rate alone gives no regeneration. A connection begins at the present and earns nothing for earlier time.

| Call | What supplies the body |
| --- | --- |
| `connect(body, evidence=...)` | A demonstrated internal circulation. Its ceiling is the body's current regeneration rate. |
| `connect(body, lot=key, evidence=...)` | A measured intake already in that body. The active rate is limited by both absorption and circulation. Only raw qi actually needed is used. |
| `connect(body, spring=key, evidence=...)` | The stock and continuing output of a surveyed inner plot. Its present keeper must have attained Inner World Formation. Another body cannot draw through the same connection. |
| `disconnect(body, reason=...)` | End the method before changing sources or entering a graded cultivation chamber. Unused stock and lots remain accounted for. |

A GM can set an exact conversion efficiency, for example `efficiency=Fraction(3, 4)` for an unsuitable elemental source. It can never exceed one. The physical channels limit all three methods. Loss of control, a seal or a disabling injury suspends the appropriate flow. Reassess the method after regression, possession or a new bodily form. A paid treatment refining qi takes precedence, as does a treatment using the same intake lot. A reserve refill leaves existing injuries intact.

## Play the ferry defence

The starting numbers below describe this one measured spring. The keeper has ten qi remaining when the defence starts. The lake has twenty banked. A controlled release draws twenty-five qi each second. A World Core recirculates an extra quarter of the plot's natural yield, giving ten raw qi per inner second. At two inner seconds per outer second this covers twenty of the twenty-five. The combined thirty stored qi buy exactly six seconds of defence.

```python
from fractions import Fraction
from living_wuxia import Body, Chronicle, Habitat, Interior, Pace, Person, Place

second = Fraction(1, 60)
c = Chronicle()
c.add_world("sky")
c.atlas.add_place("pier", Place("sky", "Ferry pier"))
c.people.add_person("yu", Person("Yu"), Body("Human"), place="pier")
c.progression.establish("yu", 11, basis="The river recognises her domain.")
c.energy.adopt("yu", full=False, evidence="Most of her qi went into the flood wall.")
c.reserves.recover("yu", "qi", 10, reason="She finished a ration.")

c.add_world("lake", 2, parent="sky")
c.atlas.add_place("east", Place("lake", "Eastern pool"))
c.interiors.found("lake", Interior("east", "Reeds", "Tides"),
                  founder="yu", reason="The basin holds.")
c.inner_worlds.survey("lake", 100, plots={"east": 2}, evidence="The wetland survey.")
c.interiors.habitat("east", Habitat(conditions=("mist",)), reason="Autumn.")
w = c.renewal_flow
w.found("rain", "east", per_km2=4, capacity=20, needs=("mist",),
        evidence="Measured surplus after the reed beds took their share.")
c.advance(second)
assert w.spring("rain").stock == 20
w.connect("yu", spring="rain", evidence="The eastern pool supplies the flood wall.")
c.intervals.begin("flood", "yu", c.reading("sky") + 30 * second,
                  activity="Keep the pier open.", limits="Thirty seconds.",
                  interrupt_for="The mist lifts.")
pace = Pace("yu", "qi", second, draw=25)
estimate = c.endurance.preview(pace)
assert estimate.boundary.duration == 6 * second
paid = c.endurance.step("wall", pace, reason="Hold the water.")
assert paid.depleted == (("yu", "qi"),)
assert w.spring("rain").drawn == 140
assert c.reserves.get("yu", "qi").amount == 0
assert Chronicle.loads(c.dumps()).renewal_flow.spring("rain") == w.spring("rain")
```

The GM can now ask what Yu sacrifices to keep the ferry safe. Reducing the demand to twenty allows an exact balance while the mist lasts. Changing the clock or losing the bank alters the next calculation. If the mist might lift before depletion, schedule a turning. The watch stops at that decision so the GM can revise the habitat before continuing.

## Keep the source real

- A spring uses one measured plot. The GM sets the raw yield per square kilometre per inner second and the capacity after local consumption. Survey changes, missing habitat and support loss affect future production. A formed World Core adds one quarter and a conscious resident World Spirit adds another quarter. An assessed wound to the keeper's inner world reduces new production and the keeper's access. The site keeps its previous stock.
- Use `farm=...` to bind a spring to an existing inner planting. Only the measured planted area contributes. Uprooting, missing crop conditions or insufficient land halt production. The surplus can represent energy transferred by the roots. Picking herbs remains a separate action.
- A clock change affects only subsequent production. `spring(key)` reports cumulative production, withdrawals, stock and overflow. Production always equals the sum of the other three. A released world can keep producing for itself. Its former keeper loses access.
- For a physical vein, use `c.reserves.from_vein(body, lot, vein, branch, amount)` on real deliveries first. The resulting lot shares the existing allocation ledger with other consumers. For a graded stone use `c.spiritual_resources.intake(ware, body, units, lot, evidence=...)`. Connect the resulting lot once. An inner plot's indigenous yield must exclude any energy already claimed from a measured vein, crop or stone.

## Adjudicate one interval

`status(body)` gives the live ceiling, usable stock, ongoing production and any interruption. `recovery(body, seconds, drawn=...)` previews the accepted restoration over the body's local seconds. Include only concurrent continuous expenditure in `drawn`. A later strike cannot provide space in advance. The campaign clock handles recovery automatically during actions, combat, watches and time skips. On a connected qi pace, omit `restore` to avoid double counting. For deliberate dry attrition keep the body disconnected.

Use `brief(body)` for private evidence and `history(body)` for actual transfers. A depleted source still requires a valid replacement or a new supply. The GM decides what other people can perceive. A combatant seeing the wall buckle does not automatically know the condition of Yu's inner lake.
