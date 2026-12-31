# Phase VI · Cultivation anatomy, constitutions, bloodlines and innate abilities

The [full chapter](../rules/phase-06.txt) contains all fourteen reviewed sections. Each example below starts a fresh optional scene. These are fictional traditions. A river teacher counts roads, a potter listens to wet clay and an awakened mask can spend somebody else's breath. Use the words a person would know.

```sh
mkdir -p saves
python3 -m living_wuxia --anatomy roads --save saves/night.json
```

To pick up a private save, import `Chronicle` and replace the opening call with `c = Chronicle.loads(path.read_text(encoding="utf-8"))` for a Python `Path`. Use the opening text or an appropriate account for narration. The full journal can contain a mistaken public diagnosis, the actual root and an examiner's private doubts all at once.

## The log in the dark

[Tan Su](../living_wuxia/oar_house.py) is holding a punt in the current while her aunt draws in the net. Ask the player where the pole is planted, which hand can move and how much time remains. If they let go immediately, losing the pole might be the only cost. If they try to hold it, a push from the crew changes the angle. The plate beneath her aunt's oarlock has a row of bright scratches on a part that ought never to move.

The House hangs up a painted oar, repaired many times. The ancient seams on the blade have become part of the diagram. These are its six roads for this keeper at the start of the shift.

| Road | Passage | What Su can do now | What changes the answer |
|---|---|---|---|
| Root | Field to foot | Take the first shove | The floor drops away. |
| Crook | Foot to waist | Receive pressure and turn | The foot slips before the turn. |
| Sweep | Waist to hand | Propel the boat without waking a passenger | An inquiry into the wood competes with the stroke. |
| Little Door | Hand to grip | Reach the grain under a teacher's hand | The teacher is ashore. A deadening lacquer would also silence the wood. |
| Eel | Grip to ribs | Feel a fish knock and carry a light shock | The log is much too heavy. |
| Home Bend | Ribs to field | No return established | The test is a clean second ripple in the stern bowl under load. |

The cuff takes the shock from the ribs into wet reeds. It counts as equipment. Its dry lining is spent when it does its work. Su can put physical force through a pole without opening the Little Door to the wood's spiritual response.

```python
from living_wuxia import Chronicle
from living_wuxia.oar_house import night_shift, oar_house

c = oar_house()
roads = c.channels.openings("keeper")
assert roads.independent == ("root", "crook", "sweep", "eel")
assert roads.assisted == ("door",) and roads.closed == ("bend",)
assert roads.total == 6
before = c.dumps()
assert night_shift(c).possible
impact = night_shift(c, shock=3)
assert not impact.possible
assert len(impact.issues) == 2
assert c.dumps() == before

# In one continuation the crew pushes the punt clear in time.
flow = night_shift(c, commit=True)
assert flow.loops == ()
assert dict(flow.costs) == {"qi": 2, "stamina": 1, "reeds": 1}
assert c.channels.openings("keeper") == roads
assert not c.martial.recognised("house", "badge")
assert not night_shift(c).possible
resumed = Chronicle.loads(c.dumps())
assert resumed.reserves.get("keeper", "qi").amount == 6
assert resumed.reserves.get("keeper", "reeds").amount == 0
```

An ordinary shift costs two qi, one stamina and one lining in this example. Its light shock has load one and the log has load three. The Eel and cuff each take one. These units are local judgements. The GM sets the length of the shift and advances the clock. A failed preview spends nothing. If Su actually tries and fails, settle the real expenditure, damage and time separately.

A second possible continuation begins with a physical answer. Su notices the scratches and asks her aunt to show her why the plate moves. If time permits, a hinge can turn a direct impact into a glance. A carpenter could teach the same solution to a crew who cannot circulate qi at all.

```python
from living_wuxia.oar_house import oar_house

c = oar_house()
before = c.channels.openings("keeper")
c.martial.demonstrate("keeper", "punt", "Slipped the pole free as the plate turned.",
                      witnesses=("aunt",))
c.reserves.spend("keeper", {"stamina": 1}, reason="Pulled the pole across the current")
assert c.channels.openings("keeper") == before
assert c.martial.mastery("keeper", "punt") == "Skilled"
assert c.reserves.get("keeper", "reeds").amount == 1
```

The river school awards its badge after a complete, independently directed return under load. A useful independent passage with safe release can meet the central achievement of Meridian Opening much earlier. Check the earlier preparation and the actual demonstration before making that ruling. A count, a current, a new teacher and a public badge are four different events.

## How to check a circulation

Record only the roads relevant to the scene. A `Channel` connects a named start to an end in one direction. Use the same junction name on meeting roads. A `Current` follows an ordered path at a stated load. Its mode names the use that might interfere with another. Give it an optional Phase V art to check that art's bodily and situational requirements too.

- Use `preview` for simultaneous currents. Their loads add at each common passage. Traversing a passage twice in one action counts twice. The result lists the loads, total costs, assisted roads, issues and the zero-based indices of complete loops in a feasible plan.
- Supply actual scene conditions. The service looks up bodily traits, active gift expressions and root responses on the body itself. A declared condition cannot stand in for a missing organ. The individual must be able to direct that body.
- Name a guide only after establishing their ability and willingness to help. A guide needs a focused body at the same site and must be a different person. The teacher's help leaves the opening assisted.
- Use `use` for an approved action. It checks everything again, spends the combined costs once and records the currents together. A named disposable supply costs one unit per use even if several currents share it. Omit that supply from the explicit costs. The pressure in a path and the amount expended in the attempt can be very different.
- Resolve an actual alternation as successive uses with the appropriate time, attention and expenditure. A second named channel requires an actual second route. Naming the same one twice does not widen it.

```python
from living_wuxia import Current
from living_wuxia.oar_house import DRIVE, PUNT, ROADS, oar_house

c = oar_house()
h = c.channels
listen = Current(("sweep",), 1, "listen")
trial = h.preview("keeper", (DRIVE, listen), conditions=PUNT)
assert dict(trial.loads)["sweep"] == h.get("keeper", "sweep").capacity
assert trial.issues == ("drive and listen interfere at sweep",)
assert h.preview("keeper", (listen,), conditions=PUNT).possible

# Later, while the boat lies at the landing, He comes aboard.
walk = c.atlas.plan("shed", "punt", actor="teacher")
c.atlas.travel("teacher", walk.legs[0])
guided = h.preview("keeper", (Current(ROADS, 1),), guide="teacher",
                   conditions=PUNT + ("responsive wood",))
assert guided.assisted == ("door",)
assert guided.issues == ("bend is closed",)
```

The Home Bend still needs work. On a later day, check whether Su felt the return and whether the bowl was still enough to show it. A passing barge might ruin a public demonstration without undoing a private achievement. The keeper can record the experienced return with `martial.demonstrate`, revise the appropriate channel and let the examiner describe the test they actually saw.

## A sore return and a full field

An opening is a historical achievement. A restriction describes today's narrower possibilities. Distinguish ordinary fatigue, a temporary restriction, structural injury and fundamental change. Name the remaining use, aggravation, care and the first credible sign that something has improved. A `Restriction` can bring throughput to zero on just one connection.

```python
from dataclasses import replace
from fractions import Fraction
from living_wuxia import Restriction
from living_wuxia.oar_house import night_shift, oar_house

c = oar_house()
h = c.channels
old = h.get("keeper", "eel")
scar = Restriction("injury", Fraction(1, 4), "A fish knock still travels",
                   "Sudden weight", "Rest the Eel and practise a separate release",
                   "A single knock comes back clean even as the boat turns")
h.set("keeper", "eel", replace(old, restriction=scar), reason="Took a shock from the log")
c.reserves.recover("keeper", "qi", 2, reason="Rested at the landing")
assert c.reserves.get("keeper", "qi").amount == 10
assert not night_shift(c).possible
assert night_shift(c, shock=Fraction(1, 4)).possible
assert len(h.history("keeper", "eel")) == 2
```

A hip brace or an altered grip may become a permanent method. Establish the device, the new connection and what still requires practice. Preserve the old trial. If the proposed solution needs an unfamiliar turn, record the trials of that variation with its own art. A quiet river may be enough to establish first use while a storm remains beyond reach.

## Intake, storage and the last coal

In the [Dawn Glaze Workshop](../living_wuxia/furnace.py), Min Xiu and Old Ge have the same immediate task. Ge can read the moment a glaze should cool through an unfamiliar firing door. Xiu can draw scattered warmth that Ge would lose. The merchant has asked for two cups that feel identical to the touch.

```python
from living_wuxia.furnace import CINDERS, COOL, WARM, last_coals

c = last_coals()
h, r = c.channels, c.reserves
for who in ("junior", "senior"):
    assert h.preview(who, (WARM,), conditions=("visible glaze",)).possible
assert h.preview("junior", (CINDERS,), conditions=("live embers",)).possible
assert not h.preview("senior", (CINDERS,), conditions=("live embers",)).possible
assert c.martial.mastery("senior", "glaze") == "Expert"

# Xiu gathers the remaining warmth. The keeper establishes the actual intake.
h.use("junior", (CINDERS,), conditions=("live embers",),
      reason="Gather the glow under the ash", costs={"focus": 1})
r.intake("junior", "last", 4, source="The remaining live coals in the firebox")
made = r.refine("junior", "last", "heat", 4, method="Bank the warmth", yielded=3)
assert made.delta == 3 and r.remaining("junior", "last") == 0
assert r.get("junior", "heat").amount == 5
trial = h.preview("junior", (WARM, COOL), conditions=("visible glaze",))
assert trial.issues == ("feed can carry 2, asked for 4",)
```

The Ninefold Furnace Body currently has two mature chambers. Xiu can keep a fragrance apart from the glaze. Both chambers share one feed. A full store would last longer, and the bottleneck would still be there. Let the workshop divide the job, wait for the cart or alternate operations if the fragrance will keep. A patient apprenticeship might produce a second passage.

```python
from dataclasses import replace
from living_wuxia.furnace import COOL, WARM, last_coals

c = last_coals()
h = c.channels
h.set("junior", "second", h.get("junior", "feed"),
      reason="A later winter trial demonstrated a separate feed to the second chamber")
scent = replace(COOL, path=("second", "cool"))
used = h.use("junior", (WARM, scent), conditions=("visible glaze",),
             costs={"heat": 2, "focus": 1}, reason="Hold the scent apart while firing")
assert dict(used.loads)["second"] == 2
assert c.reserves.get("junior", "heat").amount == 0
```

Keep the outcome of the commission open. A perfect circulation can still leave one cup with a thicker lip.

### Where a cost belongs

Use integers or exact fractions. A `Reserve` carries a current amount, capacity, per-use outlet, optional centre, innate flag and condition. Create as many or as few as the being needs. Two changes of clothing or form on the same body never create a second store. Additional vessels have separate accounts. For a power shared across vessels, keep one source of truth and charge it once at the source.

| Question | What to record |
|---|---|
| What is available outside? | The world source and actual delivery. A preview of a vein has delivered nothing. |
| What entered? | A named intake. Use `from_vein` for a share already delivered through an atlas branch. Each unit can be allocated once across all bodies. |
| What was refined? | Amount consumed, method and actual yield in the same units. Waste and overflow consume input. The stored gain is `delta`. |
| What can be used at once? | The pool outlet and all the routes involved. Narrowest relevant limits govern the attempt. |
| What persists? | Record expenditure and recovery separately. An innate expenditure requires its actual consequence. Refill alone leaves the condition in place. |

A bowl of noodles can satisfy hunger. Record a special intake only when the food, the being and the method support one. A sore shoulder, a depleted reserve of attention and a loss of vitality are different limits. If a technique turns stored qi into lightning, pay for that qi. Charge an Inner World storm only when the method really draws on it.

```python
from living_wuxia import Body, Chronicle, Person, Place, Reserve, Vein

c = Chronicle()
c.add_world("grove")
c.atlas.add_place("bank", Place("grove", "Bank of the fifth willow"))
c.people.add_person("willow", Person("Fifth Willow"), Body("Willow spirit"), place="bank")
c.atlas.add_vein("mist", "bank", Vein(8, 8, 0, 2))
c.atlas.set_draw("mist", {"roots": 1}, reason="A cold morning tide")
c.advance(3)
r = c.reserves
r.set("willow", "winter", Reserve(0, 5, 1, "Third winter ring"), reason="A new ring")
r.from_vein("willow", "tide", "mist", "roots", 3)
r.refine("willow", "tide", "winter", 3, method="Keep the cold in the ring", yielded=2)
assert c.atlas.vein("mist").reserve == 5
assert r.get("willow", "winter").amount == 2
r.set("willow", "seed", Reserve(2, 2, 1, "Heartwood", innate=True), reason="Old pattern")
r.spend("willow", {"winter": 1, "seed": 1}, reason="Send the third winter into a graft",
        consequence="This tree can no longer replace the third ring if it burns.")
assert r.history("willow", "seed")[-1].consequence
```

The keeper still decides whether a graft remembers the winter or merely carries its cold. The vein's draw continues until changed. Remember to stop it when the tide recedes.

## A diagnosis that everyone remembers differently

At the [Pottery School](../living_wuxia/singing_clay.py), the master wets the glaze and strikes the bowl in the same movement. Water rises. Somebody has to decide which fact belongs on the roll. A later rehearsal on dry clay gives Master Dai a reason to question the earlier conclusion.

| At the opening | What that person has |
|---|---|
| Yi Lan | A Water entry on the roll, a trembling sleeve at a high note and a promise to rehearse with her cousin. |
| Her aunt | Dai's provisional interpretation and the limits of the dry clay trial. |
| Her cousin | No copy of either examination. |
| The keeper | The cause, both reports and the people who received each version. |

Yi Lan can take the bell and leave. If she stays, try a piece of felt against the same wet rim. Ask which features remain constant and what a quiet bowl could actually show.

```python
from living_wuxia.singing_clay import singing_clay

c = singing_clay()
r = c.roots
assert r.root("lan").affinities == ("Sound",)
assert not c.social.agreed(r.request("repeat").proposal)
r.answer("repeat", "accept")
c.advance(12)
r.examine("repeat", "The pulse faded under felt and returned when Dai lifted it.",
          interpretation="The response follows the ringing note.",
          confidence="Strong for this bowl. Grade still unknown.")
r.disclose("repeat", "lan", source="Dai at the wheel", fields=("observation", "limit"))
r.register("school", "repeat", "Yi Lan — Sound under review.", reason="Dai filed a comparison")
assert len(r.history("lan")) == 1
assert len(r.registered("school", "lan")) == 2
assert len(c.known("lan", "register")) == 1
r.read_register("school", "lan", "lan", source="The amended roll")
assert len(c.known("lan", "register")) == 2
assert not c.known("cousin", "examination")
```

Keep a root's affinity, quality, scarcity, refinement and expression distinct. The ten grades from Mortal to Primordial describe aptitude within the relevant affinity. List only actual properties in `responses`. A latent gift needs a cause for remaining hidden. In this example the private root is Good Sound. That choice predates the wet bowl. A later genuine change requires a cause and signs with `set_root`. A better interpretation needs a new report.

The nine `POTENTIAL_DOMAINS` from section 9 each take an independent judgement of aptitude, work, capability, conditions and outlook. Yi Lan may become a skilled examiner before she can throw a thin cup without help. Comprehension of a sound gives no free advancement in martial practice. Use the overall appraisal to summarise the evidence once.

## What travels with a gift?

A family can pass on a body, a story, a responsibility, several of these or none. For the White Antler House, ask who smells a path, whose antlers appear in frost and who has actually checked this year's map. The adopted keeper may be the only person able to say when the upper bridge fell.

A `Gift` records its origin, seat, passive expression, potential trained use, limit and development. Give each individual manifestation its own key. Use `expressions` for what the current body can reach. A dormant seal or a missing bodily trait can close that access. The keeper establishes compatibility, training and the authority to perform a transfer. A copy can carry only explicitly separable impressions.

In the [Quiet Hills](../living_wuxia/quiet_hills.py), two houses will lay a table at first snow. Lin Xi needs a pearl to count the approaching guests. Lin Yan wants only the sound it keeps. The artisan believes wax will take the tune.

```python
from living_wuxia import Chronicle
from living_wuxia.quiet_hills import cut_wax, quiet_hills

c = quiet_hills()
before = c.dumps()
for who in c.social.proposal("wax").participants:
    c.social.answer("wax", who, "accept")
cut_wax(c)
assert c.gifts.holder("pearl") == "grandmother"
assert c.gifts.expressions("granddaughter") == {"snowfall"}
assert "winter-spirits" in c.gifts.expressions("grandmother")

# A different decision at the same hearth.
other = Chronicle.loads(before)
for who in other.social.proposal("inheritance").participants:
    other.social.answer("inheritance", who, "accept")
other.gifts.move("pearl", "granddaughter", permission="Lin Xi gives it freely",
                 cost="Lin Xi will need a lookout", reason="A handover at the hearth",
                 agreement="inheritance")
assert other.gifts.holder("pearl") == "granddaughter"
assert not other.gifts.held("grandmother")
assert not other.gifts.expressions("granddaughter")
assert other.culture.circle("snow-table", "cook") == {"grandmother"}
```

Lin Yan can find a loose tile by listening to rain. The pearl still needs attunement. Its possession does not settle the question of whom the spirits promised to visit. A knock beneath both tables would be worth remembering. It might also mean that the neighbours invited a second party.

For a new proposal use `social.propose` and then `gifts.bind` before the first answer. Name the source, recipient body and exact impressions to be copied. Omit impressions for a move. Once the parties agree, a successful transfer consumes that authorisation. A change in source or ownership requires fresh terms. An event outside an agreement, such as recovering an heirloom from a collapsed shrine, needs a keeper ruling and an explicit record of permission or its absence, cost and reason. Apply any actual expenditure to the relevant reserves.

## The last fare of the ferry sisters

[Third Seat](../living_wuxia/opera_mask.py) woke three centuries ago when an actor forgot a line and the audience supplied it. The mask keeps voices distinct by the names written inside its lacquer. Its mouth is dry and intact. Rain in the prop chest took two names.

> The first sister asks for her fare. When you try to answer, her own voice asks again.

Old Ning offers to answer. The mask might accept, sing the old refrain with the room, or ask who still remembers the sisters' handwriting. Behind each answer is a different evening.

```python
from living_wuxia.opera_mask import ONE_VOICE, ROLL_CALL, opera_mask

c = opera_mask()
audience = ("remembering audience",)
assert not c.channels.preview("mask", (ROLL_CALL,), conditions=audience).possible
assert c.channels.preview("mask", (ONE_VOICE,), conditions=audience).possible
c.advance(15)
assert c.calendar.active("wake")
c.channels.use("mask", (ONE_VOICE,), conditions=audience, costs={"breath": 1},
               reason="Ning answers the first sister from the second bench")
assert c.reserves.get("mask", "breath").amount == 2
assert c.channels.get("mask", "names").limit == 0
```

If the sisters' names are recovered, decide whether a written facsimile is enough. Perhaps a surviving relative recognises the first hand and disputes the second. Perhaps Third Seat prefers this duet to restoration. Let the actor and the mask decide whether to perform together the next time the river claims a fare.

## Review for the keeper

**Depth.** Follow one resource from its source to the action and its aftermath. Can a tired porter with a full field still finish the journey by hiring someone to carry the box? Does a replacement sleeve conceal the tremor while leaving the wheel problem unchanged? Keep the answer available at the next scene.

**Originality.** Ask a local practitioner to show how they recognise success. A second ripple, a seam left visible in paint, two matching cup rims and a dead woman's perfectly timed interruption give different communities their own ways of knowing. A visitor may need to learn what to look for.

**Balance.** Repeat a situation after changing just the fuel, the route, the witness or the support. The rare gift should help exactly where its expression applies. The House can deny Su a badge while trusting her with a boat full of sleeping people. Xiu and Ge can both be indispensable to a single commission. None of the example quantities set a universal cost, promotion threshold or timetable. Campaign play will tell the keeper whether a particular school's demands fit its world.
