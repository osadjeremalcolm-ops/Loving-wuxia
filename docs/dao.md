# Package XXXVI · What the cut leaves behind

Twice during the winter the northern bridge broke. The first time Ning struck through a rope to save a boat. The second time she left one strand intact, just long enough for a child to reach the post. Her father taught her the first cut. The second is the beginning of her own school.

## Running the engine

Use `python3 -m living_wuxia --dao 11` for the typical depth and Intent of a Domain Formation practitioner. The same reference accepts ranks 0 through 30. A guardian's interpretation develops from noticing a split pole to founding an independent order of protection. These are examples. A child may have immense understanding, an elder may have inherited a form they barely understand, and a damaged body can lose its former reach while retaining the lesson.

- [Set up a player, relative, instructor or rival](dao-origins.md) and separate private evidence from recognised attainment.
- [Play the exchange at the ferry](dao-combat.md) with a measured qi outlet and a passive defence.
- [Establish a law, teach a craft or leave a sacred ground](dao-world.md) using the actual world, estate, working and inheritance.
- [Investigate a teaching](phase-09.md) using the original path, knowledge, witness and transmission records.

## A lesson that changes an action

This keeper example starts with a pupil who already knows the hand movement. Try omitting the observation at the new gate, or disabling the acquired sense.

```python
from living_wuxia import Ability, Body, Chronicle, Dao, Person, Place

c = Chronicle()
c.add_world("sky")
c.atlas.add_place("ford", Place("sky", "North bridge"))
c.people.add_person("ning", Person("Ning"), Body("Human"), place="ford")
c.paths.define("last", Dao("Last Strand", "A cut can leave one support intact",
                          "Take the weight before cutting", "The northern bridge",
                          "A slack rope hides which strand carries the load"))
c.dao.classify("last", ("martial", "physical"), forms=("personal", "original"),
               evidence="Ning's second rescue")
c.dao.establish("ning", "last", 1, affinity=2, sensitivity=3, heart=2,
                conviction="Leave the last person a way home",
                evidence="Two winters on the river")
c.arts.define("cut", Ability("Spare One Thread", "Bridge guard", "strike",
                             "A rope", "Leave a load-bearing strand", "Tension",
                             "One cut", "Release the load", "Try an unfamiliar rope",
                             path="last", senses=("feel tension",)))
c.arts.learn("ning", "cut", evidence="Her father taught the hand movement")
c.dao.bind("cut", "last", stage=2, evidence="Select the strand under load")
assert not c.arts.assess("cut", "ning").possible

c.paths.examine("ning", "last", "A bell rope hums just before the gate falls",
                interpretation="The taut strand carries the load", conditions="A gate in flood",
                finding="understood", scope="Taut fibres", transfer="Tested on a lute string")
c.dao.advance("ning", "last", 2, evidence="Held the gate on the singing strand",
              pursuit="Could she hear a chain about to break?")
assert "feel tension" in c.arts.assess("cut", "ning").missing
c.dao.develop("ning", "last", "Weaver's Fingers", kind="embodiment", degree=2,
              sense="feel tension", effect="Read a vibrating fibre by touch",
              evidence="She distinguished the loaded strand while blindfolded")
assert c.arts.assess("cut", "ning").possible
c.dao.disclose("ning", "last", evidence="Ning recognised her discovery")
assert Chronicle.loads(c.dumps()).dumps() == c.dumps()
```

The keeper supplies the discovery and decides how scope, resistance and timing apply. During play, call `advance` for a gain. A partial finding can support a glimpse. Higher comprehension requires a demonstrated transfer in the path history. A clue, a mistaken theory and repeat use of the same demonstration cannot supply a new degree. Sudden enlightenment may cross many degrees. Record the time or cost of an exercise through the existing training, art or interval service.

For uncertain cases, `c.dao.test(key, person, path, goal, focus=..., ...)` frames one ordinary [comparison](../living_wuxia/rulings.py). Supply the same stakes, scale, partial outcome, danger and opposition as for `c.rulings.frame`. Choose `notice` for sensitivity, `interpret` for affinity, `express` for compatibility or `conviction` for Heart. Applicable aptitude and a personal affinity use the better score once. Resolve the question through `c.rulings.draw`. Record what the practitioner actually learned. A successful roll can make a discovery possible without settling its meaning.

## The 24 parts at the table

| Part | Where it changes play |
| --- | --- |
| 1 · Paths | Define any named interpretation in `c.paths` with a principle, practice, source and limit. |
| 2 · Classification | `classify` allows overlapping families and forms. The twelve family keys and six forms are in [the scale](../living_wuxia/dao_scale.py). A civilisation's catalogue of Three Thousand Great Daos can be incomplete. |
| 3 · Depth | Stages 1–12 each have Initial, Developed, Profound and Perfection degrees. Zero is unawakened. |
| 4 · Discovery | `c.paths.examine` records findings. `c.dao.advance` cites a specific finding, by default the most recent. |
| 5 · Interpretation | Different schools can use separate keys and the same name. Each person retains their own history and pursuit. |
| 6 · Synthesis | Register parents on the new path, then record a distinct insight. Ancestors supply lineage alone. Combined arts can require two resonant paths. |
| 7 · Talent | Personal affinity and sensitivity range from 0 to 3. Compatibility runs from −3 to 3. Negative compatibility obstructs resonance and refinement. |
| 8 · Intent | Nine grades. Bind a minimum Intent and actual effects to a specific taught application. Inscribing an inheritance needs grade VI. |
| 9 · Heart | Six states of development. An unresolved demon suppresses the conviction advantage. Fracture or corruption obstructs a Heart-dependent form. The player decides how their convictions change. |
| 10 · Embodiment | Five degrees of acquired bodily features. A named trait can enable a circulation route, tool, remedy or technique. Damage disables the feature on that body. |
| 11 · Soul | Six grades. A soul property follows the individual across vessels and fails if its supporting soul grade falls. Separate successors require a demonstrated transmission. |
| 12 · Unity | Five grades can remove 10, 20, 35, 50 or 60 percent of the alignment delay of an eligible action. Use a supporting working for a temporary state. |
| 13 · Manifestations | Five degrees, from Emerging through Independent. A real working, its duration and upkeep support its properties. [Orders](endurance-and-command.md) direct autonomous releases. Give a genuinely independent person a separate body, motive and reserves. |
| 14 · Passive functions | `innate`, `reactive`, `sustained` and `conditional` properties depend on the body, responding art or live working. The strongest contribution of a given kind applies once. |
| 15 · Interactions | Record the context of resonance or opposition. In a resolved clash, attach suppression to the real working. It lapses with support or range. |
| 16 · Authority | Nine grades. `c.dao_world.enact` checks realm, authority, comprehension, host and anchors. Personal authority can gate a release separately from public law. |
| 17 · Worlds | `project`, `current` and `originate` retain the celestial operations' costs, clocks, addresses and limits. |
| 18 · Combat | Flow, readiness, pressure, movement, wounds, healing and interruption use the existing encounter. Cleanse a Dao scar before reconstructing its wound. |
| 19 · Professions | A recipe can specify a path. A supported craft changes quality and yield. Manuals and techniques retain the link. |
| 20 · Inheritance | Use `c.dao.inherit(person, path, gift=..., meaning=...)` for a recorded, expressed bloodline or `memory=0` for the first carried recollection. Each is a clue. |
| 21 · Sacred grounds | A surviving, accessible imprint on a legacy can support a school workshop. Loss of the site, permission or inscription changes the result. |
| 22 · Origins | New independent careers can draw a path from occupation and history. Explicit records can establish unusual pre-existing lives. |
| 23 · Realm scale | `dao_scale(rank)` supplies guidance. Existing qi, physical, world and authority services limit actual expression. |
| 24 · Presentation | The keeper sees history and current scope. The player sees disclosed grades. Existing saves acquire no retroactive mastery. Dao events use journal format lw-56. |

## Ruling an unfamiliar ability

When the player asks whether a sword can separate poison from living tissue, look for a demonstrated separation, a way to perceive the boundary and a way to sustain the patient. The poison may already have become a component of the blood. That should change the question. If an unfamiliar application works, preserve the new conditions on a distinct ability and record the finding on the path.

Use `bind` once per school application. Its `stage`, `intent`, `heart`, `unity`, `soul` and `authority` are minimums. `minimums=(("Weaver's Fingers", 3),)` requires an actual third-degree property on the same path. `properties` accepts names without a minimum. `law` requires a personally supported law. An existing art with only an `Ability.path` remains usable under its previous terms. An explicit measured qi minimum always stays payable.

Use separate contexts for each relationship with `relate(first, second, kind, context=..., evidence=...)`. A physician and brewer can cooperate while opening a poisonous husk and oppose each other as soon as the medicine is exposed. Shared classification grants no advantage. For a combined art, specify the partner and context. The shallower understanding limits its refinement. For a contest between different paths, use the same context on both abilities and record the relevant overlap, opposition, contradiction or restraint. One stage of difference gives one step, two to three give two and four or more give three. If the insight already opened a previously inaccessible target, give that interaction its real consequence and avoid counting the same advantage twice.

Use `suppress(working, body, path, depth, evidence=...)` only after adjudicating contact. Depth zero lifts a particular interference. At five, `dismiss(working, seized, evidence=...)` can end a controlled manifestation at the contested site. It conveys no permanent understanding. A broken source, loss of its reach, healing, a newly restored anchor or a changed objective can all call for a fresh decision.

A revelation about the Heart belongs to the person. Use `revise` for supported changes in conviction, condition, demon, soul, aptitude or expression. Use `forget` only for actual loss of understanding. When appropriate, `disclose` captures a new recognised state for the player. Record occult discoveries privately until the character has a way to learn them.
