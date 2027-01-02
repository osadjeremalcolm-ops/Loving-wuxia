# Package XXXIII · How long can the line hold?

Pei has lost his sword hand. Yan still has nine furnaces, but two of them are struggling to follow the turn of his wrist. The fight can end in the next heartbeat. It can also last until the fleet gets home. The GM decides what the fighters are trying to do and when a fresh decision is needed. Resolve a dangerous action with `c.combat.resolve`. Use `c.combat.sustain` while both sides are committed to an established contest with no new decisive action to adjudicate.

## A playable example

The eastern ferry is bringing a village across the water. Two masters have already tested each other's reach and neither wants to abandon the bank. The player has agreed to keep the opposing master occupied for two days if conditions hold. Use this from the repository root.

```python
from living_wuxia import Body, Chronicle, Fighter, Move, Person, Place, Reserve
from living_wuxia.combat_moves import response

# Isolate the crossing from outside deadlines for this two-day comparison.
c = Chronicle()
c.add_world("sky")
c.atlas.add_place("bank", Place("sky", "Eastern ferry"))
a, b = "fei", "yun"
for body in (a, b):
    c.people.add_person(body, Person(body.title()), Body("Human"), place="bank")
    c.progression.establish(body, 11, basis="Established masters of the ferry schools")
    c.energy.adopt(body, evidence="Rested before the defence")
    c.reserves.set(body, "stamina", Reserve(120, 120, 12), reason="Rested")
c.combat.open("bank", (Fighter(a, goal="Protect the ferry"), Fighter(b, 800, goal="Hold the pier")),
              purpose="Keep the crossing open")
for body in (a, b):
    c.renewal_flow.connect(body, evidence="An established internal cycle")
plan = dict(activity="Maintain the contest along the banks as each boat crosses")
estimate = c.combat.sustain("tides", "bank", 2880, preview=True, **plan)
paid = c.combat.sustain("tides", "bank", 2880, **plan)
assert estimate == paid and paid.elapsed == 2880
assert c.energy.profile(a).amount == 740_800_000_000
assert not c.combat.get("bank").closed

# A new commitment. The rival chooses to receive a physical blow behind a mantle.
protection = c.defences.raise_ward("bank", b, "mantle", evidence="Yun armours the ribs")
c.combat.resolve("opening", "bank", a, b, Move("Drive the palm into the ribs"),
                 reply=response("hold"))
hit = c.combat.get("bank").history[-1].impact
assert hit.warded == 2 and hit.severity == "absorbed"
assert c.defences.active("bank", b).remaining == protection.remaining - 2
assert Chronicle.loads(c.dumps()).dumps() == c.dumps()
```

An unchanged two-day contest consumes 259.2 billion qi per master under these assumptions. A reference XI practitioner has a 2 million per second intense draw and a connected half-million per second recovery. The same contest without a cycle costs 345.6 billion. The ferry's arrival, an enemy reinforcement, a threat to the gate or a change of intent may require a much earlier decision.

## What the keeper should do

1. Establish visible stakes, the permitted duration, each fighter's purpose, and any means for a remote authority to reach the scene. A participant's `benchmark` supplies a measured stamina duration in local minutes. For higher ranks lacking a numerical calendar comparison the engine uses the cost of supporting one embodied manifestation. A larger cosmological claim needs its own supporting connection.
2. Review `c.combat.brief(body)` privately. It includes active defences, available basic defences, repair estimates, wounds and their restrictions, active techniques, domain support and sacrifices. Communicate observable details. An enemy seeing a tremor in a sleeve need not know the exact amount of qi committed.
3. Use the existing `Move`, equipment, technique and reply records. A missed or intercepted technique can still cost qi. Focus, reach, preparation, counter timing, domain strength and the intended part of the body matter. A real release, surprise, attack on an anchor or attempt to escape deserves an exchange of its own.
4. At an actual stalemate, describe what each side continues doing. Supply only the stretch the player has authorised. The engine bills every engaged participant simultaneously, including sustained stances. It makes no attack rolls, invents no injuries and awards no victory during a stretch. Record separate activations, equipment contacts and other particular outcomes through the existing exchange service.
5. Read `elapsed`, `stops` and `effort.flows`. Expiring wards, workings, borrowed anchor support, preparations, medication, exhaustion, scheduled events and recovery pulses can shorten a stretch. The result can be retrieved again with `c.combat.stretch(key)`. If `effort.boundary.due` is nonempty, resolve those questions on the current watch. Finish or interrupt a due pulse through `c.regeneration`. Use `c.intervals.end("Return to individual exchanges")` once all simultaneous questions are settled. A partly completed individual exchange instead resumes through `c.turns.run`.
6. Reassess the next move. Resolve collateral before advancing again. If the defender loses the ability to fight, return to the purpose and terms of the conflict. A retreat, surrender, rescue, bargain or incapacitation creates different consequences. Give life-changing sacrifices and a change of body to the player as explicit choices.

## Protection that can fail

Use `c.defences.quote(encounter, body, layer, evidence=...)` before `raise_ward`. Only one ward can stand on a body in the encounter. It is prepaid and local to that body and place. A second preparation must wait at least one second and the old ward must be gone. A miss, an irrelevant attack family and a practice touch leave its remaining protection intact. Loss of the supporting domain or function can disable an otherwise intact ward.

| First realm | Layer | Incoming effects | Support |
| --- | --- | --- | --- |
| I | `brace` | Blunt, slash, pierce | Balance and 5% of stamina capacity |
| II | `mantle` | Physical, internal, elemental and meridian | Measured qi and circulation |
| III | `spirit` | Mental, spiritual, meridian and Dao | Measured qi and circulation |
| XI | `domain` | Elemental, spatial, Dao and spiritual | Supply `working=` with a live anchored domain |
| XVII | `anchor` | Causal, Dao, spatial, spiritual and mental | Supply `function=` with a retained function |

At XI a normal mantle or spirit ward costs one billion reference qi. It absorbs at most four points of penetrating force per hit and nine in total over 110 seconds. A domain ward costs twice as much and lasts at most as long as the anchored working. Paid reinforcement also mitigates penetration. A stronger opponent can overwhelm both in one attack. A torso plate cannot protect an exposed forearm. A damaged weapon loses effective quality, and a fragile low-grade blade takes more wear when used to channel overwhelming force. See [equipment](combat-gear.md).

From Foundation Establishment, a critical injury confined to a limb can leave other means of fighting. An overwhelming breach, an injury to a vital site or cumulative trauma can still disable combat. A Dao strike to the sword arm can take away that grip and invocation together. A pulse of ordinary physical repair cannot restore a damaged spirit or replace a severed limb.

## Consequences beyond the exchange

- [Recovery under pressure](combat-recovery.md) covers natural healing, paid techniques, awakened gifts, prescriptions and limb reconstruction.
- [Opposing domains and collateral](battlefield-damage.md) covers anchor strain, directing a rupture, bracing a failing domain, exposed infrastructure and lasting ecological effects.
- [Sacrifices and second incarnations](last-resort.md) covers the years, world or anchor a person can give up and what follows a withdrawal into a linked vessel.
- [Qi in play](energy.md) covers the reserve, throughput, prepaid duration and staged preparation that these choices draw on.

## Campaign compatibility

New encounters use `lw-53`. Loading an earlier encounter keeps its original resolution, equipment wear and recorded results. Finish it under those rules and open a new encounter to use the revised combat mechanics. The earlier journals remain playable. A new ward or recovery decision must be recorded in its own right. The engine never reconstructs them in old events.
