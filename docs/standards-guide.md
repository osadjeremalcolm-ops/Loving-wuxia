# Nine marks on a reed

The wind takes the smallest skiff first. It scuttles away sideways with a load of empty baskets, trailing one end of the harvest song. Downstream the children in the eel boats take up the tune. By the time they have it back, somebody has composed a thoroughly unflattering verse about the knot.

Aunt Yan is still holding the two measuring reeds against the side of your boat.

“Tell me again how you learnt three turns while I was making tea.”

## XVII.11 and XVII.20 · What did the six measure?

Open `python3 -m living_wuxia --balance circuits`. Read [the whole chapter](../rules/phase-17.txt) alongside [the bodily evidence in VI](../rules/phase-06.txt), [VII.23–28 on actual achievements](../rules/phase-07.txt) and [XVI on preserving a moment](../rules/phase-16.txt). Each Python passage here starts independently. The keeper sees the private work records and the evidence behind them. In play, return to what the character can see or has been told.

Bi has demonstrated six named returns using a reed knife. Until this morning the school taught eight. The new deep skiffs require four more. The school also drew a line at six eighths on an old reed to measure the steadiness of Bi's wake. The replacement reed spans the same length in twelve divisions.

| Question | Before | Now | What changed |
|---|---|---|---|
| How many named returns can Bi demonstrate? | 6 of 8 | 6 of 12 | Four new manoeuvres enter the boat test |
| How steady was the wake? | 6 of 8 | 9 of 12 | The reed carries finer marks |
| How many independent passages have we seen? | 6 | 6 | The reed has no effect on a wrist |
| Has Bi reached Qi Gathering? | No | No | There is still no evidence of an independent reserve |

```python
from living_wuxia.forked_reed import forked_reed, CIRCUITS

c = forked_reed()
s = c.standards
turns, wake = s.report("boats"), s.report("steadiness")
assert (turns.progress, turns.standard.target) == (6, 12)
assert turns.missing == CIRCUITS[6:]
assert (wake.progress, wake.standard.target) == (9, 12)
assert c.channels.openings("apprentice").independent == CIRCUITS[:6]
assert c.progression.get("apprentice").current.name == "Meridian Opening"
assert c.scenes.resume().last.source == "Aunt Yan"
```

Inspect the earlier reading before deciding a change is needed. Both earlier reports survive, dated at the change. Looking at the old boat test does not return Bi to the old boat.

```python
from fractions import Fraction
from living_wuxia.forked_reed import forked_reed

c = forked_reed()
before = c.dumps()
for key in ("boats", "steadiness"):
    report, reason = c.standards.assessments(key)[0]
    assert report.fraction == Fraction(3, 4)
    first, current = c.standards.history(key)
    assert report.standard == first
    assert report.when == current.when
    assert reason == current.source
assert c.dumps() == before
```

In another school the pupil might own a scale that remains in sevenths all winter. Preserve the exact proportion in the chronicle. Round only in the spoken description. A later reading requires fresh work and a source. A pupil with a sprained wrist might receive a lower reading without losing the earlier observation.

```python
from fractions import Fraction
from living_wuxia.forked_reed import forked_reed

c = forked_reed()
s = c.standards
old = s.revise("steadiness", 7, reason="The visiting pilot uses seven divisions.")
assert old.progress == Fraction(21, 4)
c.advance(8)
c.training.record("tide", "Guide the empty skiff back.", spent=8,
                  conditions="A crosswind has sprung up.")
new = s.mark("steadiness", 5, source="The water breaks at the fifth mark.")
assert new.fraction == Fraction(5, 7)
assert s.readings("steadiness")[0][2] == Fraction(3, 4)
assert s.report("boats").progress == 6
```

Use `named` for a checklist of work in a training course. `revise` takes the entire new requirement. A route can drop out of a test while remaining part of a practitioner's history. The course keeps a catalogue of every named step introduced for that work. Ask for the particular test's report when a pupil needs its current requirements. Other tests on the course remain independent.

```python
from living_wuxia.forked_reed import CIRCUITS, forked_reed

c = forked_reed()
s = c.standards
s.named("pilot", "tide", steps=CIRCUITS[:6], source="Old shallow watch.")
first = s.assess("pilot", reason="The pilot passed before the change.")
assert first.met
c.advance(45)
second = s.revise("pilot", CIRCUITS[2:9], reason="Deep boats join the evening watch.")
assert second.missing == ("Kite", "Clam", "White Wake")
assert s.assessments("pilot")[0][0] == first
assert c.training.get("tide").completed == CIRCUITS[:6]
assert s.report("boats").missing == CIRCUITS[6:]
```

The former pilot may keep the right to take out a shallow boat. Look to the actual terms of the appointment. A test result alone never grants or revokes a post. A change to the official standard can wait until the next hiring, prompt a dispute about the old appointment or leave it untouched.

A changed rule and a faulty tally require different responses. A new rule takes effect at the current reference minute. For an earlier wrong tally, follow [the correction procedure](archive-guide.md) from the first mistaken observation. Check whose subsequent choices depended on it. Restore those choices when they matter. Return the player to the pending conversation with the original words and the equipment actually there.

## XVII.11 · Which count are we chasing?

Open `python3 -m living_wuxia --balance returns`. Old Nie hangs a bell at Su Qi's ankle. Qi wants ten quiet landings across three calls. Nie insists on ten in a row. Set both requirements before the practice begins. Charge the minutes once. Use a single ordered observation shared by every applicable test.

```python
from living_wuxia.bell_returns import bell_returns, MEASURE

c = bell_returns()
s = c.standards
home, yard = s.report("home"), s.report("yard")
assert (home.attempts, home.held) == (12, 9)
assert (yard.longest, yard.current) == (4, 3)
assert home.tested == home.demonstrated == ("single", "double", "late")
assert len(s.series("bell", MEASURE)) == 1
assert c.training.get("bell").spent == 24
```

A successful thirteenth landing can satisfy Qi. Nie can acknowledge the improvement and still point at the bell. A later streak can continue across two reports if the teacher was still counting and the work records are adjacent. Begin a fresh run after a break. The default starts anew.

```python
from living_wuxia.bell_returns import bell_returns, MEASURE
from living_wuxia.standards import Repetition

c = bell_returns()
c.advance(2)
c.training.record("bell", "One more drop.", spent=2, conditions="Still on the line.")
c.standards.observe("bell", MEASURE, [Repetition("double", True)],
                    source="Nie keeps the count with his fingers.", continue_run=True)
assert c.standards.report("home").met
assert c.standards.report("yard").current == 4
assert not c.standards.report("yard").met
```

A new trial gets a new name. It starts after the work already recorded, even if an old success would look splendid on its first page. The longest run may reach the target while missing a required rhythm. A complete fraction alone answers only the numerical question. Ask `met` for the whole test.

```python
from living_wuxia.bell_returns import bell_returns, MEASURE
from living_wuxia.standards import Repetition

c = bell_returns()
s = c.standards
s.test("answer", "bell", MEASURE, target=2, consecutive=True,
       rhythms=("single", "late"), source="Two quiet drops in one run, using both calls.")
assert s.report("answer").attempts == 0
c.advance(8)
c.training.record("bell", "Four drops.", spent=8, conditions="The low line.")
s.observe("bell", MEASURE, [Repetition("single", True), Repetition("single", True),
                           Repetition("late", False), Repetition("late", True)],
          source="Old Nie")
r = s.report("answer")
assert r.fraction == 1 and r.demonstrated == ("single", "late")
assert not r.met
```

The count can help a teacher ask a better question. Does the ankle bell ring on the late call because Qi guesses when it will come? Does the cord brush the wall when the drying lines sway? If a loose brick caused the noise, make the test fair again. A trusted recording from the rafters might settle which bell was heard. The pupil could also pick up a sleeping child and show exactly why the whole exercise mattered.

### Sixty available mornings on paper

The next sixty mornings contain twelve family duties. Nie visits every sixth day. Two visits fall during those duties. The high line consumes one humming lotus pod per charged attempt and can be set only once each morning. The low line needs no pods. These are arrangements in one yard.

```python
from living_wuxia.bell_returns import bell_returns, season

c = bell_returns()
before = c.dumps()
plan = season(c)
assert len(plan.available) == 48
assert plan.meetings == (18, 24, 30, 36, 42, 48, 54, 60)
assert plan.charged_limit == 20
extra = tuple(d for d in plan.available if d not in plan.meetings)[:12]
free = plan.plan(lessons=plan.meetings, charged=plan.meetings + extra)
assert len(free) == 28
assert c.dumps() == before
```

That leaves twenty-eight mornings unallocated when every lesson includes charged work. Reserving eight visits for entirely separate demonstrations would leave twenty. The visits can be spent talking through a single bad landing. A player who finds a useful way to recover the gum in the husks can change the material limit once a tested process exists.

```python
from living_wuxia.bell_returns import bell_returns, season, DAY

c = bell_returns()
c.calendar.cancel("lessons", 18 * DAY + 420, reason="Nie goes to his sister's wedding.")
c.harvest.use("pods", 2, reason="Two pods split during the night.", discard=True)
p = season(c)
assert len(p.meetings) == 7 and p.charged_limit == 18
assert len(c.training.history("bell")) == 1
```

For another life supply the local morning numbers directly. The planner checks overlap and available materials. It never spends stock, arranges consent, awards skill, books the dates or advances a clock. When playing through a chosen plan, use [the interval guide](interval-guide.md) to stop when an invitation, injury, change of duty or lack of access matters.

```python
from living_wuxia.standards import practice_season

p = practice_season(8, teacher=(1, 3, 5, 7), unavailable=(3, 6), materials=4)
assert p.plan(lessons=(1, 5), charged=(1, 2, 4, 5)) == (7, 8)
```

## XVII.11 · Twelve anchors above water

Open `python3 -m living_wuxia --balance anchors`. Dai has to seat a living iron root in each of thirty-six sockets and test each echo. Three days of six working hours at four installations per day have put twelve roots in the ground. The first forecast assumed the other sockets would stay dry. The water has now risen over the middle twelve. The actual stock, retained work and current obstacle all survive that change.

```python
from living_wuxia.low_anchors import low_anchors, estimate

c = low_anchors()
dry = estimate(c, rate=4, conditions="Dry bank throughout.")
assert dry.remaining == 24 and dry.working_days == 6
assert c.training.get("ward").spent == 18 * 60
assert c.standards.report("tested").progress == 0
assert c.harvest.available("roots") == 24
assert c.training.blockers("ward") == ("Flooded sockets",)
assert estimate(c, rate=0, conditions="No way down yet.").working_days is None
```

If Mirror Fang can reach the submerged sites, learn how much can be done before returning to the surface. A rate of three roots every two working days would put the twelve submerged roots at eight days. The last twelve would need a further three dry days if the water stays down there. Establish whether the dry and submerged work can actually proceed in parallel before adding their durations.

```python
from fractions import Fraction
from living_wuxia.standards import work_forecast

wet = work_forecast(12, 0, rate=Fraction(3, 2), supply=12, conditions="Diver and air jars.")
dry = work_forecast(12, 0, rate=4, supply=12, conditions="Upper bank stays dry.")
assert wet.working_days + dry.working_days == 11
short = work_forecast(12, 0, rate=4, supply=11, conditions="One root lost.")
assert short.shortfall == 1 and short.effort is None
```

A root can be seated, return an echo when struck and still fail during the spring flood. Which observation would actually show an enduring ward? The lake's oldest diver may have an answer. A teacher who has demonstrated a better mounting angle has improved the craft even if neither person's cultivation has changed. When efficiency, sustained reach or recovery improves enough to change what an existing practitioner can do, record the specific function at the same realm.

```python
from living_wuxia.forked_reed import forked_reed

c = forked_reed()
old = c.progression.get("apprentice")
c.advance(20)
c.training.record("tide", "Work the knife through two more verses.", spent=20,
                  conditions="No guide and the same wet handle.",
                  retained=("Keep the knife steady through the whole refrain.",))
new = c.progression.change("apprentice", "adaptation", basis="Two full refrains in wet reeds.",
                           reason="A shorter return reduces tremor.",
                           functions=(*old.functions, "Keep cutting through the refrain."))
assert old.rank == new.rank and len(new.functions) == len(old.functions) + 1
assert c.standards.report("boats").progress == 6
```

## XVII.12 · Who eats the second bowl?

Open `python3 -m living_wuxia --balance herons`. The office has a spring register of usual residents and a separate fair-day count. Its ink-eating herons are a nuisance. One clerk swears that no one ever pays tax twice on a page they have walked across.

Count current attainment in descending order when working by hand. Each line in the source includes everyone above it. Subtract adjacent cumulative totals to recover distinct groups. The row for Inner Seed includes the world bearer. Omitted higher ranks in this operation mean a known zero. If an upper tail is unknown, retain that uncertainty separately until the evidence supports bounds.

| Highest current realm | At least this realm | In this realm alone |
|---|---:|---:|
| Body Tempering | 1,200 | 900 |
| Meridian Opening | 300 | 228 |
| Qi Gathering | 72 | 54 |
| Foundation Establishment | 18 | 14 |
| Inner Seed | 4 | 3 |
| Inner World Formation | 1 | 1 |

```python
from living_wuxia import Count
from living_wuxia.heron_register import heron_register

c = heron_register()
d = c.standards.current("dykes")
assert d.at_least("Inner Seed") == Count(4)
assert d.at("Inner Seed") == Count(3)
assert d.between(1, 20) + d.others == Count(12000)
assert d.others == Count(10800)
assert d.census.totals.midday == Count(12800)
```

The other 10,800 include the boat pilots who could tell Gao exactly which visiting schools reached the fair. There may be more people with established Inner Worlds on the judges' bench than on the resident roll. The register keeps its boundary. The judges still need food. The arrival of two extraordinary guests may affect attendance long before Gao learns either name.

A new census edition needs its own classification. A second classification on the same edition can record a rival estimate. Earlier ones remain available. The latest entry is the latest interpretation, with its own source. Establish its accuracy in play. For uncertain counts use [the same independent bounds as the census](../living_wuxia/census.py). Every allowed upper value must fit the preceding lower bound. For a band spanning several ranks, subtract only the outer boundaries with `between`. The ranges of adjacent groups share an endpoint and cannot be added independently.

```python
from living_wuxia import Change, Count
from living_wuxia.heron_register import heron_register

c = heron_register()
c.censuses.project("dykes", Change(settled=10), source="Ten new household entries.")
d = c.standards.count("dykes", (Count(1200, 1210), Count(300, 310), 72, 18, 4, 1),
                      source="All ten are below Qi Gathering. Earlier training uncertain.")
assert d.between(1, 2) == Count(1128, 1138)
assert d.others == Count(10800, 10810)
assert c.standards.distributions("dykes")[0].census.totals.residents == Count(12000)
```

### Thirty new pupils each autumn

Count each overlapping intake and the people who have already left that particular class. Count those sleeping elsewhere separately. A pupil can travel every evening and still need a seat at supper. Food, beds and instruction can each be the reason a school cannot sustain its advertised intake.

```python
from living_wuxia.standards import school_capacity

claim = school_capacity([(30, 0)] * 10, beds=60)
assert claim.attending == 300 and claim.lodging_shortfall == 240
actual = school_capacity([(30, 0)] * 10, beds=60, commuters=300, meals=300,
                         teaching_places=270)
assert actual.lodging_shortfall == 0 and actual.meal_shortfall == 0
assert actual.teaching_shortfall == 30
```

A visit to the evening dock could establish that two hundred pupils row home. A hundred more might live in town. Who sleeps in the sixty beds? Check who holds the keys, ask the cook how many breakfasts she serves and see if the altar boys are drying sixty pairs of sheets. Leave the player's next question open. The keeper's private figures are one possibility. A shortage calculated on paper is a reason to look.

```python
from living_wuxia.standards import school_capacity

cohorts = [(30, 0), (30, 2), (30, 7), (30, 9)]
small = school_capacity(cohorts, beds=60, commuters=40, teaching_places=100)
assert small.attending == 102
assert small.lodging_shortfall == 2 and small.teaching_shortfall == 2
```

Use the same caution with the names of immortals carved into a mountain. A hundred inscriptions in fifty thousand years might commemorate a hundred attainments. A traveller could have signed twice. A family might have removed a name after a quarrel. Several could be abroad, dead, sleeping, living under quieter names or attending this very fair. Establish the group being counted before making a living expert available to an army or an applicant.

## Review of depth, originality and balance

**Depth.** The measured event, the requirement and the decision based on it have separate histories. A keeper can show which landings rang the bell, how the school judged them, where the pupil spent the time and what a later change left intact. A question about an earlier result leaves the current speaker waiting.

**Originality.** A cultivation school's arithmetic enters daily life through the wake on a reed, a baby asleep below a drying line, a flooded ward and hungry paper herons. A dispute over a measurement can end with a fair hiring, a better song, an extra bowl or a difficult choice of teacher. Give the people involved interests that can outlast the dispute.

**Balance.** Reliable work can become easy. Let that development stand. A faster pupil may reach the next meaningful difficulty sooner, and a practitioner who stays in the same realm may discover the cheapest way through it. Give an old master the advantages their history supports. Let younger residents inherit the effects on boat traffic, food prices and wages even if they never cultivate. Keep the district figures local. A projected timetable, a percent display, an exam pass and a realm breakthrough each answer a different question.
