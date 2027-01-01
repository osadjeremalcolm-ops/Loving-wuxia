# Battlefields and first-touch lessons

## A willing instructor

A GM can offer a friendly practice bout from an existing teacher at a generated clan or sect home. The player gets a visible invitation and chooses whether to accept. Each `spar` choice makes one bare-handed attempt. Both bodies spend stamina and the campaign clock advances. A miss leaves the same opponent, observations and opening in play. First touch ends the lesson. Another lesson needs a fresh invitation.

```python
from living_wuxia import start_world

c = start_world(seed=4, blueprint=dict(
    age=15, people="human", site="home", clan={"kind": "cultivation"}))
invitation = c.exploration.offer_spar("birth-clan")  # GM as the instructor
print(c.scenes.resume().moment)
print(c.exploration.guide())
# Only once the player chooses to spar
print(c.exploration.go("spar", option="birth-clan").moment)
```

The corresponding journey command is `--way spar --option birth-clan`. Use `sect` for a disciple's branch instructor. Offers depend on the teacher's current appointment, qualification, availability, local presence, current bodily control and freedom from conflicting duties. A founder with empty grounds has no instructor to offer a lesson. A participant can withdraw through `c.social.answer(invitation, person, "withdraw")`. Close a discontinued encounter through `c.combat.close` and pause the scene with the visible change.

## What contributes to one exchange

The GM identifies each actual source of support and its scope. Use `purpose=` to match `Move.action`. An ordinary exchange activates no helpers. Costs use the bodies' own reserve names and `until` is an absolute campaign minute. Give whole metres of demonstrated `reach`, allowing the exchange to use the longest applicable reach. The engine compares this with positions measured in millimetres.

| Source | Conditions checked again at release | Consequences |
| --- | --- | --- |
| Pledged allies | Current social agreement, same people, site, available time, control and injuries | Each helper spends the agreed reserve. A screen improves guard, pressing adds force and flanking affects circumstances. |
| Field formation | Named ready marks, actual field duties, attainment, available function, time, site and reserves | Every station pays on every exchange. The objective receives an assessment. Three and ten occupied stations increase strength. |
| Anchored formation | Same checks plus an intact local array, spending permission and delivered qi | Draws from the formation allocation. Quality four or higher adds one step. |
| Area working | Existing area effect on this site, current caster, inner connection, local needs and laws | Costs a fresh draw. Losing the habitat, connection or active working prevents further use. |
| Mount | Current mutual cue, reliable lesson, actual senses, conditions and willingness | A single manoeuvre adds one situational step and spends the animal's reserves. A new cue is needed to repeat it. |
| Hunting attack | Recorded motive, hunt range, senses, traits, habitat, cue count and target | A release costs the hunting method's draw even on a miss. Secondary cues never guarantee a hit. |

Combined support is capped at four steps per category. A helper cannot also be the other combatant or serve twice. `c.battlefields.support` is a private preview. A combat exchange uses it and pays automatically, so the GM should never issue a second debit. Read `c.battlefields.use(event + "/a")` or `c.battlefields.use(event + "/d")` for an activated side.

### Cover the crossing

Assume Du and He are at the ford with qi, and both have explicitly accepted the existing social agreement `cover`. After the agreement, the GM can register the following support.

```python
from living_wuxia.combat_moves import Move

c.battlefields.pledge(
    "du", "he", agreement="cover", purpose="strike", until=c.now + 10,
    role="flank", costs={"qi": 1}, reason="He circles behind the boats.")
move = Move("Push Jin off the landing.", allies=("he",))
```

For a defending line, suppose the GM has mustered the marks `a`, `b` and `c` for the objective `rescue` at the ford. Each practitioner has consented to service and actually knows `braid`. The local fort has a working formation installation with qi allocated and delivered to it. Resolve the reply in an existing encounter with both principals in reach.

```python
for name in ("du", "he", "nan"):
    c.forces.engage(name, "braid", authority="du", until=c.now + 30, willing=True)
c.battlefields.formation(
    "ring", "du", purpose="guard", objective="rescue",
    duties={"a": "du", "b": "he", "c": "nan"}, function="braid",
    until=c.now + 20, costs={"qi": 1}, estate="fort", draw=2,
    reason="Braided wires catch the oncoming blades.")
guard = Move("Hold the bridge.", tactic="guard", action="guard", formation="ring")
push = Move("Shove the line.")
print(c.combat.preview("duel", "jin", "du", push, reply=guard).render())
c.combat.resolve("rush", "duel", "jin", "du", push, reply=guard)
```

For a projected domain, use the same slot with `c.battlefields.domain("dew", "xu", purpose="guard", working="cast", costs={"qi": 1}, laws=("rain",), reason="Willow screen")` and `formation="dew"`. The working must already be active. `Move.working` identifies a specific effect being interrupted.

### Hunt through the water

```python
from living_wuxia.bright_parasols import bright_parasols, PARASOLS
from living_wuxia.combat_moves import Fighter, Move, response

c = bright_parasols()
c.battlefields.hunt(
    "sweep", "hook", method="draw", lures=PARASOLS, purpose="strike", reach=4,
    reason="Two moving patches of colour on the smooth water.")
c.combat.open("ford", (Fighter("hook"), Fighter("weaver", at_mm=2800),
                        Fighter("bride", at_mm=1800)), purpose="A pull from below")
attack = Move("Draw the two reflections sideways.", hunt="sweep")
print(c.combat.preview("ford", "hook", "weaver", attack, reply=response("hold")).render())
```

The keeper chooses a response from the actual situation. A rough surface can invalidate the hunt. The animal's method reserve is paid once for the release. Resolve any remaining named exposures through `c.combat.exposure` with evidence for cover. For a riding manoeuvre, first record the companion's current response and an appropriate reliable lesson. Register `c.battlefields.mount("ride", "pilot", purpose="withdraw", contact="cue", lesson="dive", costs={"pull": 1}, reason="The pilot answers the nod.", until=c.now + 1)` and use `Move("Pull away.", tactic="withdraw", action="withdraw", mount="ride")`.

## An army at the ford

Use the existing field rolls and one actual objective at the battlefield. Frontage limits how many can fight abreast. Each doubling of engaged numbers adds one point. Holding a full front, flanking an open edge, screening a flank or pressing a withdrawal or screen changes the balance. The result also uses issued rations in their live local window, wounds, and any evidenced training or morale between −2 and +2. The promised population and named fighters contribute no anonymous strength.

```python
from living_wuxia.combat_world import Wing

east = Wing("east", "hold", training=1, evidence="The watch drilled here all winter.")
west = Wing("west", "flank")
field = c.battlefields.field("rescue", east, west, frontage=3)
print(field.first.factors, field.second.factors, field.advantage)
# After settling what happened to the crossing and one anonymous mark
c.battlefields.clash(
    "ferry-landing", "rescue", east, west, frontage=3,
    finding="The last ferry crossed.", reason="The watch held the narrow landing.",
    consequence="The west bank loses a runner.", losses=[("west", "w", "captive")])
```

The advantage guides the GM's finding. A successful evacuation can still cost lives. Apply `hurt`, `dead`, `dispersed`, `captive` or `missing` once per affected unnamed ready mark. These changes persist in `c.forces`. Resolve named injuries and deaths through personal play. The GM controls elapsed campaign time, reporting and subsequent objectives. A command cannot resolve another field action at the same instant. A sect sortie uses the surveyed yard's remaining capacity, so a destroyed training yard ceases to reinforce its gate.
