# Combat methods and living capabilities

A novice can learn a thunder palm, lose the meridian it uses and still remember the form. A spirit ox can be hard to cut without knowing a single art. Keep training, physical capability and the conditions of a specific release separate.

## Read the body before judging an opening

`c.methods.brief(body)` returns private keeper notes. `c.methods.profile(body)` returns an immutable view of the present body under its current owner. Read it again after a wound, awakening, regression or change of form. Tell players what they can observe, such as a trembling wrist or a stance that leaves one side open. Keep hidden gifts, remaining reserves and exact resistance private unless a character has learned them.

| Reading | Basis |
| --- | --- |
| Rank, force, guard and spirit | Current attainment. The three scores start at three times rank. An unrecorded attainment uses rank zero. |
| Burst and response | Scale VI local burst speed in metres per second and exact response in microseconds. `reaction` rounds up to whole milliseconds. A mundane baseline uses 5 m/s and 220 ms. Ranks 17–30 have individual [local embodiment references](physical-scale.md). Older encounters retain the previous World Lord comparison. The keeper establishes the law or connection for the encounter. |
| Skill | Best demonstrated practice supported by the form, from 0 to 4. A missing sense, missing trait or injury blocking the practice removes that contribution. Applying a particular art also checks its own working conditions. |
| Experience | One point after a completed bout with a move or a closed encounter with active participation. A second point follows after five. A linked bout counts once. Either participant can learn from a loss. |
| Stamina | Current amount and capacity from the body's actual reserve. Unmeasured stamina remains unknown. Establish it before sustained fighting. |
| Resistance | Spirit for spiritual, meridian, mental, spatial, Dao and causal effects. Guard for other damage. Typed adjustments total at most ±6. Final resistance cannot fall below zero. |

A creature's species, title or reputation alone grants no supernatural release. Calibrate a tested capability for a particular form. Remeasure after ownership, form or attainment changes. Each calibration replaces the previous set of measurements. Only specify the fields the evidence supports.

```python
from fractions import Fraction

c.methods.calibrate("ash", force=2, speed=Fraction(7, 2), reaction=180,
                    reason="The calf charged across seven marked metres in two seconds.")
c.methods.adapt("ash", "trait", "river hide", guard=1, resistances={"slash": 2},
                evidence="A sharp edge slid along the thick hide.")
c.methods.adapt("ash", "injury", "foreleg", force=-1,
                evidence="The animal cannot plant its hoof for the charge.")
```

Each `adapt` entry belongs to one body and one exact source name. Repeating that pair replaces its terms. A missing source contributes nothing. Individual force, guard and spirit adjustments lie between −3 and +3. Their total per score is capped at ±4.

* `trait` and `condition` read the present form. `injury` reads the active injury key and stops when reassessment clears it.
* `expression` reads a gift's current expression. `affinity` reads an established spiritual root response. `function` follows cultivation access including seals and assistance.
* `channel` requires an independent opening with positive capacity and compatible body, gift and root. An actual release must still pass the path, supply and contextual checks.
* `working` names an ability sustained by that body at the same site. Its benefit ends with the last live instance, interruption or departure. Repeating one ward cannot multiply the same benefit.

## Apply a learned method

Assume `palm` is an area ability that Li has learned, with action `strike`, required function `echo`, a cost of one qi and occupation of the palm. The body's independent `pulse` channel can carry two units and consumes one qi. These are ordinary Arts, Progression and Channels records. The following terms describe their combat use.

```python
from fractions import Fraction
from living_wuxia.combat_methods import CombatMethod

c.methods.define(
    "palm",
    CombatMethod(kind="elemental", force=2, reach=Fraction(5, 2), area=1,
                 activation=40, recovery=400, duration=500, minimum_rank=3,
                 channels=("pulse",), load=Fraction(3, 2), counters=("pierce",)),
    evidence="Li dispersed three close spear thrusts on the wet practice floor.",
)
c.methods.adapt("li", "working", "palm", guard=1,
                evidence="Lingering mist deflected ash until the palm relaxed.")
preview = c.methods.ready("li", "strike", art="palm", conditions=("against/pierce",))
```

The preview costs nothing. Here it exposes a combined cost of two qi, 2.5 metres of reach, an effect radius of one metre and a one-step counter benefit. The load of 1.5 measures channel demand. The path consumes its recorded supply once, even if multiple segments share it. Ability costs and channel supply must fit the same reserve amount and outlet. A missed release still pays. A rejected release spends nothing.

During an encounter, pass the art key and its action to the move. The encounter supplies opposing conditions, combines weapon and support costs, advances the clock and commits the release. Do not call `commit` a second time. The lower-level `c.methods.commit(key, body, action, art=..., conditions=..., target=..., result=...)` is available for an independently adjudicated attempt. It checks live readiness again and leaves elapsed time to its caller.

* `activation`, `recovery` and `duration` use local milliseconds. In the example the palm stays occupied for half a second from invocation, subject to the ordinary Arts termination rules. A zero duration leaves the deed alone. Use an actual ability for a sustained effect or area.
* An ability defaults to its recorded action. Pure martial practice defaults to `strike`. Set `actions` for demonstrated alternative applications. Register an independent branch when the costs, principles or effects differ. A fabricated teaching still requires the current realm and compatible body. Copy quality and grade remain visible while learning and correction use Fabrication.
* Martial control progresses from −1 for a novice to +2 at perfected mastery. A match against a known art or incoming damage kind adds one step, capped at +2. The keeper judges what could be read from an opening. A counter cannot supply missing training, channels or a blocked hand.
* A named injury can prevent the art, its action, invocation, required functions, senses, traits, expressions or occupied slots. This also applies to direct and measured Arts invocations. Earlier journaled deeds remain part of history. New attempts use current restrictions.
