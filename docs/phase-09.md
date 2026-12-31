# Phase IX · Dao, laws, supernatural abilities, manifestations and transformations

Read the [full thirteen sections](../rules/phase-09.txt) alongside [overlapping laws in I.5](../rules/phase-01.txt), [the twenty realms](phase-07.md) and [the working life of an Inner World](phase-08.md). The question that opens this chapter can be as small as a shoe landing on a wet plank. Why did the bells stay quiet when the plank still fell?

Run `python3 -m living_wuxia --dao ladder` for the student's opening. Each of the ten scenes starts independently and stops before a consequential choice. The examples below include **keeper information**. Run each Python block separately. For a saved scene, substitute `c = Chronicle.loads(path.read_text(encoding="utf-8"))` with `Chronicle` from `living_wuxia` and the path of the private save. Keep alternate continuations on separate copies.

## Review of depth, originality and balance

| Test | What a shallow treatment loses | How to tell in play |
|---|---|---|
| Depth of an insight | A correct phrase can disguise a bad explanation. An incorrect phrase can hide an excellent skill. | Change the surface beneath the pupil. See which part of the observation still predicts what happens. |
| Originality of a path | A label such as Sword Dao tells us little about what a person would try. | Put two pupils of one sword teacher at the same supper. One uses a turn to part a flame. The other uses its boundary to protect the diners. |
| Development of an art | A larger attack can leave the next hundred decisions identical. | A courier can recall a slope, put a slope into a yard or lend a road to a caravan. Each use raises a different question. |
| Ordinary expertise | A powerful customer can overshadow the only person who understands a small task. | Make the immortal bring a sample to the mender. She can ask a better question than he can. |
| Balance at the summit | Surviving a blow can be mistaken for achieving a purpose. | The last note lasts a minute. A complete return after a season leaves an immortal alive and the note gone. |
| Agency | An apparition that looks alive might be treated as obedient forever. | Establish whether it repeats a movement, shares a mind, carries an instruction or has become someone with a choice. |

The numerical costs, ages, margins and recovery times below belong to particular examples. Use a limitation that follows from the method. A cook can have a wondrous gift that works every evening without a combat reserve. An elder who has crossed a continent to offer supper may still need someone to accept a bowl.

## What did the practitioner learn? · IX.1–2

Distinguish the direction of a deliberate action, the repeatable performance, the explanation, the path the person continues to pursue and the relation they can sustain in the world. Each can change at a different time. An innkeeper who can tell that a guard intends to draw steel has gained a warning. What the guard will do after recognising an old friend remains open.

### The Soft Ladder

Old Gao walks across falling tiles. Xia Bei hears nothing. The drawing says to put no sound between foot and roof. Bei spends forty minutes distributing pressure through the sole and achieves five beautifully silent failures. Bai Zhi, an acrobat, wants those quiet shoes for a noisy entrance in the next play.

```python
from living_wuxia.soft_ladder import follow_rise, soft_ladder

c = soft_ladder()
assert [x.finding for x in c.paths.history("student", "rise")] == ["clue", "mistaken"]
assert c.martial.mastery("student", "hush") == "Familiar"
assert c.martial.mastery("student", "ladder") is None
follow_rise(c)
steps = c.paths.history("student", "rise")
assert [x.finding for x in steps[-2:]] == ["partial", "understood"]
assert c.martial.mastery("student", "ladder") == "Novice"
assert c.martial.mastery("acrobat", "hush") == "Novice"
```

The continuation assumes Bei accepts the trade. First the student keeps one end of the familiar plank dry. Then, on a vat lid pivoting around its centre, Bei predicts the moment to step without Zhi counting. That second result supports an understanding of the turn. The roof in a storm is still an open question.

For a different student, a single observation might settle a problem studied for years. Record the long effort once through Training. In `paths.examine` preserve the observation, conditions and the person's own interpretation. Use `clue` when the significance is open, `mistaken` for an explanation contradicted by the evidence, `partial` for an established scope and `understood` when there is also evidence of transfer. No compulsory sequence links these findings. The last two require a statement of scope. For understanding, give the different case the person could handle or recognise.

A student can demonstrate comprehension without knowing the school's term for it. A student who reads a correction might still need someone to show them the turn. Connect a particular edition only when the practitioner wrote or received that edition. A course cited as evidence needs actual work by that practitioner. Record a witness's impressions separately from the keeper's judgement.

### Two pupils at a wedding

An apprentice sees a mason catch a leaning wall by moving a single wedge. A magistrate sees one tired household meet a hundred obligations because its neighbours relieve it of one duty. Either can form an interpretation of support. Name what each can recognise, who pays when a burden is transferred and what happens if the receiving surface fails.

```python
from living_wuxia import Dao
from living_wuxia.expressions import guest_house

c = guest_house()
c.paths.define("hinge", Dao(
    "The Door Left Standing",
    "Part a moving joint while its weight still has somewhere to go.",
    "Lift a gate on two poles and ease one pin loose.",
    "A shared turn of the wrist and a second support.",
    "Lifting the hinge can break the lintel if the load has nowhere to settle.",
    parents=("part", "keep"),
))
assert c.paths.lineage("hinge") == ("part", "keep", "hinge")
assert not c.paths.history("guard", "hinge")
```

The synthesis has a place in the history of the two schools. Han Yue has yet to learn it. In a possession case, the important question might be whether a connection also carries the patient's breath. The North Window pupil can practise identifying a current to sever while the Painted Door pupil builds a holding boundary. If they can distinguish only one of three interwoven currents, let them decide what risk to accept. A second person with an independent focus may be worth more than a second sword.

## Give doctrine a livelihood · IX.3–4

Ask which ordinary people want a school nearby, who fears it and what kind of work a disciple can do on a bad day. The same method can produce a celebrated household in one province and a prohibited business in another.

| Tradition | A first lesson | Work beyond the training ground | A revealing problem |
|---|---|---|---|
| Hall of Quiet Bowls | Carry soup up the hill. Bring back an empty bowl and the guest's name. | The novice who learns to take the shake out of a spoon can feed a parent again. | A visitor asks to share a night of grief. What can the host take into sleep, and what will each remember? |
| Valley of the Crooked Reed | Move through a reed bed without bending a stalk. | A teacher's daughter guides carts through market traffic by reading gaps between wheels. | The apprentice who diverts a dangerous flow through an easier path has entered a sealed chamber. |
| Red Ledger | Recognise the trace left by an injury once survived. | A hospice uses family donations to preserve familiar names through lost memories. | A magistrate has a genuine list of donors from one branch and credible accounts of prisoners from another. Who can establish which house took which years? |
| Paired Horizon | Follow a partner's changing rhythm while keeping an independent current. | Two ferries time their approaches to one narrow pier. | An observer detects that a drummer is lagging before either practitioner notices. Can the signal reach them in time? |
| Weavers of the Fifth Gap | Leave one line of a formation open to the wind. | Kiln crews learn which foreign flame can be admitted without spoiling a firing. | Inserting the wooden plug ends the entire work. A student can save the kiln and spoil the commission. |

For a shared method, put the precise offer in Social and give each participant their own response. A common beat does not let one partner spend another's reserves, read their memories or speak for them. Track each participant's costs on the body that actually pays. If the partner's signal must cross worlds, settle that connection first.

## Turn an idea into a usable art · IX.5 and IX.7

Ask for the intended change in ordinary words. If a pupil wants to hold back a flood with a single finger, find the real means they have. Perhaps their finger can keep a gate pin from vibrating free. If they can genuinely hold the whole river, account for the upstream pressure, the return of the water and the people who see it. Keep the ambition available for later attempts.

A named `Ability` describes one application. Its origin, action, subject, effect, burden, continuance, resistance and growth explain why it works. A parent records descent. `arts.learn` records who has demonstrated a use. `arts.retire` preserves the reason a former application is no longer available. Someone who has changed principle can keep both versions where the evidence supports both.

### The Shrine of the Long Table

A cook sees a seated figure behind the serving bench whenever the tables are full. Imagine a student who can copy the silhouette alone in an empty hall. What lets the warm hands appear? A row of paid actors, an invited stranger, a meal sent home in a basket and an offering left for a deceased friend each test a different interpretation of hospitality.

```python
from living_wuxia import Ability, Chronicle, Body, Person, Place, Reserve

c = Chronicle()
c.add_world("river")
c.atlas.add_place("bench", Place("river", "Shrine of the Long Table"))
c.people.add_person("cook", Person("Fen"), Body("Human", traits=("hands",)), place="bench")
c.reserves.set("cook", "fire", Reserve(3, 3, 1), reason="Charcoal kept beneath the rice")
c.arts.define("welcome", Ability(
    "Two Hands Beyond the Table", "A winter feeding boat crews",
    "Open both palms.", "The dishes set before a guest",
    "The food stays warm.", "Keep both hands open.",
    "Until the serving ends or the cook loses attention.",
    "Carry a bowl beyond the table.", "Hear a guest at the far end.",
    traits=("hands",), requires=("shared meal",), occupies=("left palm", "right palm"),
    focus=True, establishes=("lasting warmth",),
), costs={"fire": 1})
c.arts.learn("cook", "welcome", evidence="The last bowl steamed after the ice broke.")
assert c.arts.assess("welcome", "cook").missing == ("shared meal",)
c.arts.invoke("supper", "welcome", "cook", target="Soup", conditions=("shared meal",),
              result="A pair of hands opens behind Fen.", duration=60)
assert c.arts.assess("welcome", "cook").occupied == ("left palm", "right palm")
assert c.reserves.get("cook", "fire").amount == 2
c.people.attend("cook", ())
c.people.attend("cook", ("cook",))
assert not c.arts.active("supper")
```

A little boy can remember the warmth for decades. Nobody automatically knows what the apparition was. If the cook can hear a whisper, use a receiving body with the relevant sense and give it only the words it could distinguish.

| Check | What the keeper supplies | What comes from existing records |
|---|---|---|
| `requires` | Facts about the present attempt, such as a shared meal or a recent wingbeat | The use needs every named condition. A declaration of “hands” here cannot replace actual hands. |
| `traits`, `senses` and `expressions` | The current body to direct | People and Gifts determine the form, senses and waking expressions. |
| `functions` and `technique` | The named function or taught technique needed here | Progression applies aid and seals. Martial checks personal mastery, traits, senses, conditions and usable supports. |
| `path` and `parent` | The interpretation or application that led here | Lineages survive changes in individual knowledge. Learning a branch gives no automatic mastery of its ancestor. |
| `costs` | A minimum when defining a use, any greater actual cost on invocation and the consequences of innate expenditure | Reserves checks the current balance and outlet. An override replaces that pool's total payment for this use. It must meet the minimum. |
| `laws` and `establishes` | The local relation needed to start or the one this working supplies | The site's persistent laws and active workings determine what is possible there. |
| `compact` and `focus` | The agreement for active cooperation and whether uninterrupted control matters | Withdrawal, loss of active participation or loss of required focus ends the relevant working. Renewing the agreement does not revive it. |

Use `assess` before resolving a contested attempt. It never spends. `invoke` commits a reachable use after the GM has settled its actual result. For a costly failure that establishes no continuing effect, give it zero duration and describe the consequence. Record an unreachable attempt through observation or training. If a technique needs a specific circulation, test it with Channels. Represent the same payment once. Use separate pools or costs only for genuinely distinct steps.

Duration is in minutes at the site of the work. Zero is an instant. A positive duration ends at the stated local reading. An omitted duration leaves the working in place until an established ending. Scope is the exact site unless `area=True` includes its atlas subdivisions. Moving a practitioner does not drag a stationary field across the map. For a moving shelter resolve each significant relocation and the conditions that sustain it.

Recheck changing circumstances in the fiction. A shut kitchen, a drowned lamp or the loss of a sustaining donation may end an effect before its time. Call `arts.end` with a reason and record what remains. A one-time charge covers the resolved use. For continuing upkeep stop at the next payment, spend through Reserves and resolve any lapse. A diverted river keeps its new bed through a change to the terrain, even after the working ends.

## Whose body, whose decision? · IX.6

A divine inheritance can be real while dormant. To give the Three Glances of the Heron a history, record the surfaces the bearer personally saw. Establish what counts as a reflection. A child who sees herself in three sides of a polished teapot may spend all three glances on one object or only one, depending on that ruling. Keep the ruling when an opponent breaks a mirror. Turning it to a wall can defeat a perfectly intact channel.

For a Lantern Boxer, settle whether the second shadow repeats a physical movement or has a mind. A mechanical echo follows the abandoned punch a breath later. Mark the intended path and time before anyone steps into it. A conscious partner might pull the blow, then refuse to take another such risk. An ancestral presence, an inherited movement and a living weapon can cast the very same silhouette.

### The rain courier

There are twenty minutes to the drum. The walking route takes forty-five. The rain chain offers another way through the brass mesh. The courier has seen one drop arrive and knows which end of the winch is inside.

```python
from living_wuxia.rain_letter import fall, rain_letter

c = rain_letter()
fall(c)
assert not c.martial.assess("courier", "wind").possible
leg = c.atlas.plan("eaves", "court", actor="courier").legs[0]
assert leg.route == "drain"
c.atlas.travel("courier", leg)
c.forms.restore("courier", duration=1, costs={"mist": 1}, reason="Gather in the carp pool.")
assert c.martial.assess("courier", "wind").possible
assert c.letters.carrier("score") == "writer"
assert c.calendar.next("drum").start - c.reading("city") == 11
```

The courier can now open the gate for the writer. They have eleven minutes, no mist and a score still in the writer's hands. The sister knows nothing yet. Someone could instead ask the writer to sing through the gate. Let the answer follow from the relationship and what can be heard.

A `Shape` names the resulting body, the source of the change, the fate of equipment and the means of return. Require a local habitat only if it matters. A dragon needs space to unfold. A narrow hall might be adequate for a partial change. A borrowed shape can itself wear a second shape. Local time counts for the outermost worn form while an underlying one waits. A temporary condition ends with the form. A separate injury can survive it. Resolve healing, the fate of each important carried object and damage to the surroundings explicitly.

### The clay courier

Feng Wan gave a rice bowl one instruction. A crab has already cut the thread. A falling bead can complete the sentence. It cannot decide which of two boats the potter meant.

```python
from living_wuxia import Chronicle
from living_wuxia.clay_voice import awaken, clay_voice

c = clay_voice()
other = Chronicle.loads(c.dumps())
c.forms.deliver("clay", "captain", sense="hearing", subject="order", source="A clay throat")
assert c.known("captain", "order")[0].statement == "Keep the ferry tied up until I come down."
assert not c.known("captain", "warning")
awaken(other)
assert other.people.owner("clay") == "clay"
assert not other.known("clay", "warning")
```

In the second history, a new person named Rice Grain feels the writing inside her throat. She chooses what to say. Someone might offer her a ferry fare. The potter's memory of the damaged pier belongs to the potter unless it was shared. For a continuing avatar, track connected attention, sensory access and the body whose clock governs experience. For a true split, decide which past memories the new person carries before following either future.

## Three ways an art can grow · IX.8

### Roads in a Travelling Coat

The Falling Stitch helps Fan Sha recognise a descent in the dark. It preserves the old road faithfully enough to be dangerous after a landslide. Long Climb imposes the grade of a familiar slope across a yard. The missing ground remains missing. The Half House Road lends the yard an actual stretch of inner stone. A caravan wants to know how long the stone will last and what it will bear.

```python
from living_wuxia.expressions import travelling_coat

c = travelling_coat()
a = c.arts
assert a.lineage("span") == ("feel", "grade", "span")
a.invoke("slope", "grade", "courier", target="Yard", result="The paving tips uphill.")
assert a.laws("lip") == {"uphill"}
a.end("slope", reason="The cook sets down his cart.")
a.invoke("bridge", "span", "courier", target="The gap", result="Indigo stones unfold.")
assert a.laws("lip") == {"weight borne by indigo"}
assert c.reserves.get("courier", "thread").amount == 0
c.advance(12)
assert not a.active("bridge")
assert not a.laws("lip")
```

Only one donkey has actually crossed before. Ask how heavy a cart is, where a wheel can snag and who is watching the seam. A cart that tilts on a loose stone may have time to shed a load of noodles. A successful permanent junction would need terms with the people now responsible for repairs.

Here `conduit` names a direct, instantaneous power gate ending at the working's site. Activation takes one unit of the current opening. The connection lasts at most to the end of that opening, even if a later one is available. A cut breaks the dependent working immediately. A stored charge brought through a slow gate is a different method. Follow the delivery and its expiry, then draw from the actual supply. For a route a caravan can physically use, establish the load test, travel time and what happens if someone is still on the road at closure. A law at the lip does not move a cart.

### Red ink at a court window

```python
from living_wuxia.expressions import compare_lines, red_ink

c = red_ink()
assert compare_lines(c, "one", "crossing", 0, 1) == (("north", "west"),)
assert c.reserves.get("scribe", "ink").amount == 1
assert not c.known("scribe", "copy")
```

The demonstration compares two passages the scribe received. It uses the actual words, including attached punctuation, and disregards differences in whitespace. The bead marks a difference. Ask when each order was issued, who could amend it and whether the tide has changed. Both might have been honest. For a sword exchange, the same principle needs a performance the observer has watched closely and a movement they can still see. A novice's irregular motions may produce more red than an expert can use. If Wu later lends two library desks to a court, record exactly which pages people place on them and who can see the results.

### The Reed Bearer's Returning Flock

```python
from living_wuxia.expressions import returning_flock

c = returning_flock()
a = c.arts
assert a.assess("wing", "herder", conditions=("recent wingbeat",)).possible
assert not a.assess("flight", "herder", conditions=("signal heard",)).possible
c.social.answer("flight", "crane", "accept")
a.invoke("wake", "flight", "herder", target="The ford", conditions=("signal heard",),
         result="The flock opens a path in the fog.")
c.social.answer("flight", "crane", "withdraw")
assert not a.active("wake")
site = c.interiors.assess("reeds", needs=("shallow water", "nesting room", "small fish"))
assert not site.missing and site.occupants == ("reed cutters",)
assert c.gates.preview("in", "body") and c.gates.preview("out", "body")
```

The herder can recall an old wingbeat without asking a real bird to do anything. Broken Comb has her own reasons to answer a present call. A second rider in the slipstream may be a danger or a straggler. Let her decide whom to warn. For migration, settle food over the entire season, the space available, the cutters' livelihood and the birds' willingness to stay. Give the altered marsh a history even if the herder leaves tomorrow.

An agreement establishes permission and active cooperation. Whether the partners can hear one another across fog, distance or a broken instrument remains a question about the scene. If a practitioner loses all directed attention, an active compact dependent on that person breaks. If someone merely changes from one directed body to another, establish whether the new body can still send the agreed signal.

## The exact point of conflict · IX.9

Aunt Fei has tied knots for every guest place. A guard draws a sabre to part the wick of a lamp. A kitchen knife already lies on the table. A guest may worry about all three, yet the law concerns steel drawn inside the house wounding a seated guest. Give the guard's action its ordinary meaning first.

```python
from living_wuxia.expressions import guest_house

c = guest_house()
r = c.laws.rule("light", ("knot", "turn"), place="room",
                question="Does the ward prevent the guard from dividing a flame?",
                basis="A wick is outside the ward's protection.",
                decision="One flame lights two lamps. The ward holds.",
                aftermath=("The servant can take one lamp upstairs.",))
assert c.arts.in_force("room") == ("knot", "turn")
assert c.laws.precedents("supper") == (r,)
assert not c.arts.in_force("roof")
```

A second ruling about a loose knife needs its own evidence. The host may be sincerely unaware that the kitchen staff put it out before the knots were tied. A guest falling through a broken table presents a different cause of injury again. Keep the interpretation when the original host becomes a guest. A recorded precedent is available to the GM. Tell an observer only what reached them.

For a direct conflict, identify the two unopposed results and the smallest change that both cannot have. Compare the sources, attachment, concentration, specificity, actual condition and remaining supply. Who knows the weak point? Who can reach it before the release? A prepared cut at a hinge may free a single gate. A broad wind might keep the blade a courtyard away. If both movements are clear, resolve them without inventing uncertainty.

For a genuinely uncertain beat, section 39 combines attribute, skill, technique, equipment, circumstances, preparation and experience. Treat the numbers as **private**. Use a comparable opposition and bounded variation. The five lower margins divide the six outcomes in ascending order. These particular values are an example the keeper can replace to suit the campaign.

```python
from living_wuxia import Contest, Score
from living_wuxia.expressions import guest_house

c = guest_house()
score = Score(attribute=3, skill=4, technique=1, equipment=1,
              circumstances=-2, preparation=2, experience=1)
check = Contest(score, opposition=10, thresholds=(-6, -2, 0, 3, 7), spread=2, draw=-1)
assert check.margin == -1 and check.outcome == "Partial Success"
c.laws.rule("sleeve", ("knot", "turn"), place="room",
            question="Can Han divide the flame before the guest's sleeve passes?",
            basis="The ward spares the guest. Han must still see the join in the flame.",
            decision="One wick catches before the sleeve hides the other.",
            stopped=("turn",), aftermath=("The stair still needs a lamp.",), check=check)
assert c.arts.in_force("room") == ("knot",)
```

The block replays a known draw. For a fresh one, call `Contest.roll(score, 10, (-6, -2, 0, 3, 7), spread=2)` once. The signed draw here ranges from minus two through plus two. Keep it with the ruling. Reopening a journal never rolls again. The keeper describes the consequence of that result. Only working IDs in `stopped` end. A local exception can leave both powers in force. Move displaced people and record lasting debris, wounds or losses through their existing records. When one power is instantaneous, establish the overlap before resolving the moment of release or record the consequence against the continuing work directly.

### A practical continuation from Phase VIII

At the end of the Vale of Split Fruit example, a graft grows on the coast. It survives first frost but lacks divided ripening. Suppose the keeper and the master of the Vale have since tested a way to lend that relation to a single tree. Establish the evidence for this new ability in play before using the following continuation.

```python
from living_wuxia import Ability, Gate, Passage
from living_wuxia.split_fruit import GRAFT, SPLITTING, across_the_gate, split_fruit

c = split_fruit()
across_the_gate(c)
failed = c.discoveries.trials("split")[-1]
c.link("wire", Passage("vale", "coast"))
c.gates.open("wire", Gate("orchard", "yard", ("power",), capacity=1),
             reason="A single strand of copper is tied to the original tree.")
c.arts.define("row", Ability(
    "A Row Beneath Two Skies", "Six trials with the orchard keeper",
    "Keep the wire singing.", "A single graft in the courtyard",
    "Frost can now divide the dates of ripening.", "Both hands hold the wire.",
    "The keeper has promised an hour.", "Slack stops the note.",
    "Find out whether a cutting can hold the law.", establishes=(SPLITTING,),
    focus=True, conduit="wire",
))
c.arts.learn("owner", "row", evidence="Held a divided bud open at the scales.")
c.arts.invoke("loan", "row", "owner", target="Graft", result="Copper sings.", duration=60)
assert c.discoveries.assess("split", "yard", materials=(GRAFT,)).possible
c.advance(60)
assert c.discoveries.assess("split", "yard", materials=(GRAFT,)).missing_laws == (SPLITTING,)
assert c.discoveries.trials("split")[-1] == failed
```

Meeting the known requirements for an hour leaves a beautiful question. Is the first touch of frost enough to set the dates, or must the relation hold until both halves ripen? Let the experiment settle that. Keep the dyer's previous failure. If the next trial works, give the keeper credit for the part they devised.

## A sabre, a theatre curtain and a sluice · IX.10–11

An Hui practised Borrowing the Sleeper's Blanket for years. The different titles are useful because another person can see the difference. The order below describes one life. A pupil may show a later quality early, and another may never want to teach.

| Mastery | Evidence in Hui's history |
|---|---|
| Novice | One corner caught in three passes. |
| Familiar | The usual length of silk lifted from the usual rail. |
| Skilled | The same turn adjusted to a wet cloak in a moving pair. |
| Expert | Hui stopped following a sleeve the moment the dancer drew back. |
| Mastered | A tired wrist could change guards and release early or late. |
| Perfected | One fold came free while a bell sewn into the other stayed silent. |
| Grandmaster | A one-armed fan player received a workable version. A feigned pull failed to catch Hui. |
| Transcendent | A braced iron fan carried a falling curtain past a crowd of dancers. Dry boards, a supported wrist and a moving fold all mattered. |

```python
from living_wuxia import MASTERY
from living_wuxia.night_watch import night_watch, watch_lesson

c = night_watch()
assert tuple(e.level for e in c.martial.evidence("master", "blanket")) == MASTERY
assert c.progression.get("master").rank == 2
assert c.martial.lineage("hook") == ("blanket", "hook")
assert c.martial.mastery("master", "hook") is None
assert watch_lesson(c, "runner").carrying == ("copy",)
assert not watch_lesson(c, "runner").received
assert watch_lesson(c, "guard").mastery == "Familiar"
assert watch_lesson(c, "witness").witnessed
```

Jin Cai chips a sabre twice while learning to take slack from a chain. A blunt hook saves the edge. When a resisting partner reverses the pull, the loop can still catch a wrist. At the sluice the guard has practised with a rope, the lookout has seen iron links, the runner carries an unread diagram and the clerk has read the original warning. The young inventor wants credit. The captain has a real choice of hands, tools, witnesses and risks.

A player might ask for both guards, tie the hook to a post, abandon the lift, buy time by opening a different sluice or decide the public has a right to the correction. Trace the load through the chosen arrangement. A well-placed post can save a wrist and tear loose from wet stone. If a new release works repeatedly, preserve the student's evidence even if a captain refuses recognition.

## The single note of a dying star · IX.12

The caller, Mo Shen, wants to lead twelve ships home. Sai knows only three words of her lost language. She hopes its first surviving syllable will help her find a verb. The note can be taken into one body. Before the first crossing establish what each knows about the bells, the mantle and the moving crust. The pilot on the Kite knows something about the return route that neither immortal can see.

```python
from living_wuxia import Chronicle
from living_wuxia.dying_star import (SEASON, dying_star, parley, pursuit,
                                     reconstruct, shatter, take_note)

c = dying_star()
pursuit(c)
assert c.reserves.get("caller", "heel").amount == 0
assert c.reserves.get("listener", "mantle").amount == 2
negotiation = Chronicle.loads(c.dumps())
parley(negotiation)
assert not negotiation.social.agreed("bearing")
c.advance(60)
shatter(c, "listener")
take_note(c, "caller")
c.advance(SEASON)
reconstruct(c, "listener")
assert c.people.experience("listener").state == "active"
assert not c.calendar.active("note")
assert c.reserves.remaining("caller", "note") == 1
```

These are two possible futures after the same two-day pursuit. The quieter efforts renew. The cracked heel inscription and two shed panels remain spent. In one future, a pilot's signal makes an offer possible. Neither immortal has accepted it. In the other the GM has settled a blow at the fall. Sai survives through original cloth but spends a season returning. Shen has the note. The ships still have to travel.

| Change one fact | Consequence to follow |
|---|---|
| Shen returns through the mast bell. | He reaches the fleet after three local minutes and consumes that inscription. His route back and the pilot's answering signal need reconsideration. |
| Sai keeps no original mantle. | With no other established means, the loss is final. Examine other preparations before settling the blow. |
| Someone tears the shell early. | `rupture(c)` cancels the single note. An inscription may survive on a piece of the shell. |
| The pilot warns of the reef. | Who can receive the warning, and is the route safe for all twelve ships? The pilot retains command of her own vessel. |
| Both accept Sai's offer. | Record the answers. Then resolve whether she can supply the bearing and Shen can sustain a road along an ordinary bell. |

The one-minute opening, three-minute bell return and ninety-day season are local assumptions for this encounter. No turn length is imposed on another fight. Stop when a consequential thing changes. A new line of sight, a threat to the last bell, an exhausted mantle or an unexpected answer is often enough to justify the next decision.

## The last thread · IX.13

```python
from living_wuxia.expressions import last_thread

c = last_thread()
cloth = ("woven", "within reach", "original thread")
assert c.arts.assess("thread", "mender", conditions=cloth).possible
assert not c.arts.assess("thread", "visitor", conditions=cloth).possible
assert not c.social.agreed("estate")
```

Pang Yi has a wedding collar on her knee. The bride's grandmother wants a scorch mark left alone. Lord Xin has an estate to give away and a blue glass impression of a lost sky. A cast can preserve the pattern while losing the last fibre the maker touched. Yi can ask for a surviving piece small enough to bring to the bench. She might prefer the chance to study it to a hundred apricot trees.

If the sky was woven, ask who tied the final knot. An apprentice might have finished the edge after the teacher died. A god may have repaired a single star. A marriage custom could preserve a genuine strip in a robe at the other end of the lane. Choose a history before resolving the question. Keep the mender free to finish the collar first.
