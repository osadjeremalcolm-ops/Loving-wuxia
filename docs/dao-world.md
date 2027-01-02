# Package XXXVI · What remains when the teacher goes home?

At the eel market a seamstress mends a torn net with two colours of twine. Her apprentice can see every place where the strands meet. A surgeon recognises the same trick in the way she closes a wound. The question for the keeper is what the apprentice can carry from one case into the other.

## A shared law and a private ability

The following example gives a weaver authority over the seam at one shuttle. Visitors can use the local law. A particular stitch requires the weaver's personal authority as well.

```python
from living_wuxia import Ability, Body, Chronicle, Dao, Interior, Person, Place

c = Chronicle()
c.add_world("loom")
c.atlas.add_place("shuttle", Place("loom", "White silk"))
c.atlas.add_place("weft", Place("loom", "Blue silk"))
for person in ("sen", "yu"):
    c.people.add_person(person, Person(person), Body("Human"), place="shuttle")
    c.progression.establish(person, 10, basis="Two threads run through the cloth")
c.interiors.found("loom", Interior("shuttle", "Ribbons", "Returning tide"),
                  founder="sen", reason="First cloth")
c.paths.define("seam", Dao("Seam", "Join without losing either edge",
                          "Stitch two colours", "Tension", "Both sides must hold"))
c.dao.establish("sen", "seam", 6, authority=4, evidence="The divided nets held")
c.dao_world.enact("first", "sen", "seam", "bind", scope="inner", place="shuttle",
                  evidence="Water passes through while the two threads stay joined")
assert not c.interiors.assess("shuttle", laws=("bind",)).missing
assert c.interiors.assess("weft", laws=("bind",)).missing == ("bind",)
c.arts.define("close", Ability("Close", "Net school", "practise", "Wound", "Join",
                              "One breath", "A stitch", "Cut", "Tighten", path="seam"))
c.dao.bind("close", "seam", law="bind", evidence="The one who holds the thread")
for person in ("sen", "yu"):
    c.arts.learn(person, "close", evidence="Folding the edge")
assert c.arts.assess("close", "sen").possible
assert not c.arts.assess("close", "yu").possible
c.interiors.release("loom", support="A frame on the far bank", reason="Set free")
assert not Chronicle.loads(c.dumps()).arts.assess("close", "sen").possible
```

Use `Ability(..., laws=("bind",))` when any practitioner can work under that law. Use `c.dao.bind(..., law="bind")` for an art which needs the practitioner's own command at their present site. The keeper establishes the meaning of the named law, the circumstances in which it applies, and the consequences of conflict. Use the existing law ruling for an overlap and the ordinary combat system for an opposed release.

| Scope of an enacted law | Minimum realm, comprehension, authority | What must hold |
| --- | --- | --- |
| `inner` | X, 6, 4 | One named place in the practitioner's held world |
| `domain` | XI, 6, 5 | One paid working at the site with surviving domain anchors |
| `world` | XVI, 7, 6 | All mapped places within the practitioner's held world |
| `essence` | XVII, 8, 7 | Carry the same law from a different world by a paid anchored field |
| `sovereign` | XVIII, 9, 7 | Establish a different law through that relationship |

For an external field supply `working=` with the key of the [anchored domain](battlefield-damage.md). Its opening, upkeep, interruptions, damage and expiry still apply. The anchor network carries one additional law. For the last two scopes supply `source=` with the key of the same practitioner's independent inner or world deed on the same path. Record how the transformation works in the evidence.

Inspect `c.dao_world.deeds(person)` and `c.dao_world.active(key)` privately. A seal or loss of authority can interrupt support. Cutting the last anchor ends its working. A heavenly exception can prevent a supported law from operating at a particular destination. Use `c.dao_world.end(key, reason=...)` to relinquish the deed permanently.

## Carrying a law beyond the world

For the [higher workings](beyond-transcendence.md), insert the path after the body. Use `c.dao_world.project(key, body, path, operation, destination, law, ...)`, `c.dao_world.current(key, body, path, recipient, ...)` or `c.dao_world.originate(key, body, path, world, profile, law=..., ...)`. Each operation keeps its established realm, price, address, source, clock and support rules. The ordinary higher workings remain available to characters whose power has a different origin.

- Thread through Exception use at least Stage 10 understanding and Cosmic authority.
- Translation, Cycle and Relay use at least Stage 11 and Cosmic authority. A paid cycle can outlive its source until expiry or severance.
- A dependent seed uses Stage 11 and Origin authority. Independent birth uses Stage 12 and Origin authority. Identify a founding law included in the new world's profile. Its inhabitants can inherit the law without owing personal allegiance to the founder.

## The furnace at the school

Give a real [recipe](living-crafts.md) a `dao="seam"` when that understanding contributes to the work. Describe the contribution when starting the job. Here the maker separates a medicine's two layers until the husk has been burned away.

The maker contributes one point to the workshop score at Stages 1–4, two at 5–8 and three at 9–12. A surviving school imprint at that exact bench adds one for an admitted practitioner. The total is capped at three. Suppression reduces the benefit, and severance or domination prevents the method. The ordinary material, qualification, fuel, station, fee and attendance checks all remain. The job preserves the starting benefit in `dao_bonus` and rechecks it on completion. A revoked permission may require a new agreement before the work can finish.

At a quality-three furnace, a maker with skill one, material quality three and Stage 3 comprehension can turn five stems into four doses of a difficulty-two medicine. The school's imprint brings the score from eight to nine. That produces five doses and increases the quality from two to three. Losing access before the firing ends puts that batch at risk.

An acquired organ can also supply a specific trait or sense. A surgeon's Needle Fingers can fulfil the fine-touch requirement of a professional qualification, operate a delicate tool, tolerate a specialised pill and feel the tension in a preserved thread. A burn that disables the fingers can close all four options without erasing the surgeon's previous lessons.

To leave a teaching, preserve the actual part through `c.legacies.preserve`. Its giver can use `c.dao_world.inscribe(key, body, path, legacy=..., part=..., evidence=...)` with Grade VI Intent or higher. For a workshop, add `estate=` and `bench=` to identify the standing installation at that site. A travelling copy, living instructor, personal compact or finite set of readings cannot keep a whole workshop running.

Use the ordinary admission decision, then `c.dao_world.study(key, body, observation=..., meaning=..., sense="sight")`. The body, location, permission, remaining exposures and survival of the original part matter. The student's first reading becomes a clue. Losing the original ends its local benefit while previous observations survive.

A finished manual or technique retains the path and its reader receives a clue through the existing fabrication lesson. A craftsperson can also examine an actual professional observation once per path through `c.dao_world.reflect(record, path, meaning=...)`. A ruined batch can raise an excellent question. Award deeper comprehension through a subsequent demonstrated insight.
