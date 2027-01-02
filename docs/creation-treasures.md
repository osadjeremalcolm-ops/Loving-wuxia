# III · Equipment, spiritual treasures and artifacts

The bell-blade rang twice in the hands of a Realm X escort. At the third crossing, the escort could still parry with its bronze spine. The missing sound told the pursuers exactly when to close.

This encounter is reproducible. A Realm XI signature costs 15 billion refined qi. A core holding 30 billion, rated for 15 billion per release, can drive two such strokes. The escort's own reference outlet is only 5 billion. Selection persists until changed. After depletion, select the empty name to fight with the ordinary blade. A failed declaration spends nothing. A released stroke that misses still spends its power.

```python
from living_wuxia import GearProfile, Ware
from living_wuxia.treasures import Artifice, Relic

def bell_blade(c, body):
    site = c.atlas.position(body)
    owner = c.people.owner(body)
    c.markets.register("bell", Ware("Second Crossing", "Sound", site, body, owner),
                       "Found under the ferry landing")
    c.armaments.survey("bell", GearProfile("weapon", "Bell bronze", grade=6),
                       evidence="The spine supports the two reeds")
    wave = Artifice("Second toll", "force", 11, parts=("resonator",))
    blade = Relic("weapon", 24, "The lost ferry bell", capacity=2*wave.cost,
                  throughput=wave.cost, powers=(wave,), vulnerability="elemental")
    c.treasures.appraise("bell", blade, charge=2*wave.cost, evidence="Two full tests on a twin")
    c.treasures.select("bell", body, "Second toll", reason="Intercept the skiff")
    return c.armaments.ready(body, "strike", weapon="bell")
```

Pass the key as the weapon of a normal combat move. Preview again when a support fails. Use the keeper's private brief to decide which cues someone can perceive. Let the player infer why a bell has gone silent, unless their examination established the cause.

## Thirty connected rules

| # | Engine entry | Effect in play |
|---|---|---|
| 1 | Relic.kind | Weapons and armour use physical surveys. Rings, lamps, batteries and other named instruments can use utility circuits. |
| 2 | grade | Four divisions per material family, numbered 1–44. Survey and forge family must match. |
| 3 | GearProfile | Reach, mass, coverage, toughness, hardness, fit, and physical condition stay independent. |
| 4 | amplification | A continuous output modifier affects reach and the steps of force or penetration. Opposed rolls keep the physical quality term. |
| 5 | finish_factors | Q1–5 multiply the amplification increment by 60, 80, 100, 115 or 130 percent. |
| 6 | Artifice.rank | A measured output from I to XXX may be below a grade's usual working band. Its upper limit follows the conduit family. |
| 7 | capacity and throughput | Test total storage separately from the largest permitted single release. |
| 8 | preview | A stronger core bridges force gaps for one specific action. No borrowed speed, Dao attainment, personal outlet or cultivation rank. |
| 9 | origin, vulnerability and affinity | Track provenance, a specific material weakness on collision, and extra amplification from compatible Dao knowledge. |
| 10 | parts | Break a resonator to disable the corresponding circuits. Other independent parts remain usable. |
| 11 | fabrication.begin and finish | Real components, time, maker, workshop, grade, finish and interrupted work remain with the original project. |
| 12 | refit | Local estate authority, rated forge, material stock, forge wear and current workmanship constrain further refinement. |
| 13 | select | Activate force, piercing, reach, Dao scarring, interception, storage or supply. An ordinary edge remains available after deselection. |
| 14 | support | Seat an inscription on a real creation link. Check all parts, location, assent, traits and charges again at use. |
| 15 | scar | A matching Dao and enough comprehension are required. The existing attrition system records foreign intent only on a real wound. |
| 16 | damage | Integrity, physical condition, broken parts and stored energy are separate. Total spiritual collapse vents the remaining charge. |
| 17 | collision | Excess clash force, vulnerabilities and drawing above a damaged conduit’s safe limit cause independent fractures. |
| 18 | handling | Check supported mass. Beyond III, embodied reaction and lifting ability scale movement cost in exact fractions of a millisecond. |
| 19 | INTELLIGENCE | Nine levels range from inert to independent existence. Emergent self-awareness requires a real person. |
| 20 | social.answer | A spirit can decline or withdraw. Recheck cooperation and the scope of the proposal after transfer. |
| 21 | bind | Recognition, attunement, blood, soul, life, Dao and world anchors allow personal, bodily, trait, path or territorial access. Sale preserves the bond. |
| 22 | sever | A broken life bond causes recorded spirit and vitality losses. |
| 23 | nourish and awaken | Repeated actual uses qualify the item for a paid capacity increase or a new level of awareness. No free refill. |
| 24 | store and retrieve | Both passages consume fuel. Enforce mass and volume separately. Stored originals leave the carrier's hands, retain title and cannot nest storage. |
| 25 | intercept | A covered impact can draw a core charge. A miss or unsupported damage kind cannot. Ordinary material remains after the core empties. |
| 26 | estate and supply | A site-bound reserve requires current spending authority. Transfer into a local non-innate pool within its intake limit. |
| 27 | value | Local demand, grade, division, finish, wear, replacement expense and freight affect an asking price. An agreed sale still requires settlement. |
| 28 | repair and salvage | Real stock restores surface and internal damage. Rebuilding a ruined structure doubles material cost. Dismantling transfers only recoverable energy and retires the old implement. |
| 29 | history | Start with a discovered market original or finished creation. Retain provenance, choices and observed changes through save and replay. |
| 30 | brief | Private equipment notes distinguish remaining charge, overload risk, hidden powers and access failure from what the witnesses actually saw. |

An appraisal is a keeper ruling about an existing object. It does not mint an item or establish proof of its maker. Existing pre-appraisal implements retain the previous finite-use contract for replay. On appraisal, passive edges spend physical condition only on contact. Explicit forged releases keep their contracted activation costs. Storage accepts identifiable wares, leaving people, loose harvest lots and nested interiors to their respective systems.
