# Scale IX · The square seal

The brass speaking tube over the luggage window has been silent for 2,190 years. This morning somebody clears his throat at the other end. Su remembers sealing the list that bears the name of Yan's ancestor. Yan has a receipt for a full refund. Su can check one book before the water runs out of the reed.

```sh
python3 -m living_wuxia --history --save yan.json
python3 -m living_wuxia --resume yan.json
python3 -m living_wuxia --resume yan.json --recall refund
```

The opening stops before Yan asks a question. Let the player decide what matters to the family. Two possible requests are implemented below. A different question can be resolved with the same clocks, gates, accounts and interval system.

## What each witness could know

[The opening](../living_wuxia/square_seal.py) plays through thirty years of Su's service in a sheltered Court wing. For each year at his desk, seventy-three pass in the Reed Sky. He starts work at twenty-one. At the fiftieth anniversary of the treaty he is fifty-one. His job gave him a view of the seal. It gave him no way of knowing who slept at the inn.

| Witness | Lived history | Evidence |
| --- | --- | --- |
| Su | 30 years at the far desk and in the valley behind it | Sealed the list of intended guests |
| Pan | 62 years in ordinary time | Watched the ferry treaty at twelve. Heard about the first ash from her father |
| Ma | 250 years on the Long Loom | Helped restore the district well at sixteen |
| Yan | 18 years in Willowwake | Has the inn receipt and can hear the clerk through the tube |

```python
from living_wuxia import Chronicle, YEAR, life_report
from living_wuxia.square_seal import ask_clerk, square_seal

opening = square_seal().dumps()
for choice, unread in (("list", "marks"), ("marks", "list")):
    c = Chronicle.loads(opening)
    assert c.intervals.span("service").ended == 2_190 * YEAR
    assert int(life_report(c, "clerk").age) == 51
    assert c.history.memories("well", "ma")[0].age == 16
    assert c.known("pan", "ash")[0].source == "Pan’s father"
    assert c.history.memories("ash", "pan") == ()
    here, there = c.reading("sky"), c.reading("west")
    ask_clerk(c, choice)
    assert c.reading("sky") - here == 73
    assert c.reading("west") - there == 1
    assert c.known("yan", choice) and not c.known("yan", unread)
    assert c.gates.preview("reply", "voice") is None
    assert Chronicle.loads(c.dumps()).scenes.inspect() == c.scenes.inspect()
```

Both books are genuine. The guest list names a traveller. The luggage marks tell Yan where a parcel went. The question of where the traveller actually slept stays open. If circumstances change, use the new scene and the ordinary rules of testimony.

## Put a campaign on the calendar

The [Long Loom calendar](../living_wuxia/era_scale.py) begins each year with twelve months of thirty days followed by five festival days. The year immediately before 1 OF is labelled −1. Year 51 OF begins fifty years after the treaty. The keeper can align an existing Reed Sky world without changing its clock or the player's stopping point.

```python
from living_wuxia import Chronicle, ReedDate, YEAR, reed_minutes
from living_wuxia.returning_tide import returning_tide

c = returning_tide()
scene = c.scenes.inspect()
c.history.reed_sky("sky")
assert c.history.date("sky") == ReedDate(51, 1, 1, 18 * 60)
assert reed_minutes(ReedDate(1, 1, 1)) == -50 * YEAR
assert Chronicle.loads(c.dumps()).scenes.inspect() == scene
```

The default assumes local minute zero is the beginning of 51 OF. Pass `opening` to give the exact local reading of that anniversary instead. In Su's story it is `2190 * YEAR`. If a campaign already uses another history, keep its original dates. Any clock can carry a dated fact using `ago` in local standard years. Only an aligned Reed Sky uses the sample anchors and OF labels.

```python
from living_wuxia import LivedSpan, ReedDate
from living_wuxia.square_seal import square_seal

c = square_seal()
c.establish("wake", "A pole caught on the submerged jetty.")
c.history.record("wake", "sky", date=ReedDate(1, 1, 1),
                 source="The ferryman's daybook", place="willowwake")
span = LivedSpan(50, 50, "Pan lived on the reach until her age was recorded.")
assert c.history.witness_age("wake", "pan", spans=(span,)) == 12
assert c.history.witness_age("wake", "yan", spans=(span,)) is None
assert len(c.history.eras("wake")) == 2
assert c.known("pan", "wake") == ()
c.history.witness("wake", "pan", "I heard wood crack.", spans=(span,),
                  sense="hearing", evidence="Pan was watching from the fence.")
assert not c.known("yan", "wake")
```

The historical span ends at **age registration**. The engine already knows how much this body has lived since then. Supply consecutive spans for absences, shelters or interrupted ageing. The first figure is elapsed time in the event's world and the second is time lived by that body, both in standard years. Missing years require evidence. Never extrapolate a modern clock rate into the distant past.

For a current event, establish the fact, date it and record each confirmed witness while present. The engine checks the site, sense and attention. For older events the keeper establishes presence, perception and memory. A personal account, a story learnt from a relative and a private fact are distinct. Use `c.tell`, `c.scenes.say` or a working channel for the information that actually reaches somebody else.

## Compare a lifespan to the crossing

Use [the live lifespan comparisons](physical-scale.md) for all thirty realms. A 600-year-old Domain Formation practitioner has a 2,000–3,000-year total human comparison. Earlier scale texts retain their historical estimates. To set a personal estimate after an examination, use `c.lifetime_balance.adopt(body, point="middle", reason=...)` or give an individual value with `assess_lifetime`. An Immortal or higher practitioner needs a description of continuing support for an open forecast. Historical witness comparisons now follow the earliest realm whose favourable span reaches that anniversary.

## Stop a long retreat at a real decision

In [Six Harvests](scale-07.md), Lan is twenty-three and lives six years for each of Xu's. Suppose a physician gives Lan an individual estimate of eighty-three healthy years. Xu intends to study for a century, but the keeper needs to review Lan's health much sooner. A village hearing falls on the same day.

```python
from living_wuxia import Turning, YEAR, assess_lifetime, life_report
from living_wuxia.six_harvests import garden

c = garden()
assess_lifetime(c, "lan", 83, reason="The village physician examined Lan.")
c.history.begin_years("study", "xu", 100, activity="Study the flood records",
                      limits="Stay at the ford", interrupt_for="A petition from the valley")
c.intervals.schedule("hearing", Turning("garden", 60 * YEAR, "The charter expires.",
                                      "Who will keep the beds?"))
plan = c.history.review(watch=("lan",))
assert plan.reassess == ("lan",) and plan.boundary.due == ("hearing",)
assert c.now == 0
assert c.history.review(watch=("lan",), proceed=True) == plan
assert c.now == 10 * YEAR and life_report(c, "lan").age == 83
c.intervals.resolve("hearing", "The growers request Xu's presence.", interrupt="Attend?")
assert c.intervals.current().paused == ("Attend?",)
```

Lan remains alive. Decide what the physician finds. The hearing can be resolved privately unless a message actually reaches Xu. The player chooses how to answer an interruption. A watched estimate that has fallen due returns a zero-length stop until the keeper revises the estimate or leaves that body out of the next review. For repeating questions use `c.history.anniversary` on an existing dated event. A date falling due never settles the outcome.

## A rate change has a date

```python
from living_wuxia import Chronicle, YEAR, inner_span
from living_wuxia.six_harvests import garden

c = garden()
c.advance(YEAR)
c.inner_worlds.retime("garden", 3, body="xu", function="turn the spring",
                      costs={"qi": 1}, support="Three of the six vanes are turning.")
c.advance(YEAR)
c = Chronicle.loads(c.dumps())
assert c.history.reading_at("shoot", YEAR) == 12 * YEAR
assert c.history.elapsed("shoot", 0) == 18
assert inner_span(c, "shoot", 1, exterior="sky").projected_years == 6
```

The island inside the garden lived twelve years during the first exterior year and six during the second. A current projection of six cannot replace those first twelve. For an institution use `institution_span(c, school, world=...)` to follow a chosen local clock through its charter history. A reference minute is an instant on the campaign clock. A local reading is the time shown at one place.

## A golden generation can be local

```python
from living_wuxia import Chronicle, GenerationWindow, YEAR
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
window = GenerationWindow("willowwake", 0, 50 * YEAR, "The old well flows again",
                          "golden", "Genius", 5)
c.history.document("spring", window)
c = Chronicle.loads(c.dumps())
assert c.history.generations("willowwake") == ("spring",)
assert c.history.generations("white-ox") == ()
w = c.history.generation("spring")
assert w.project(c, 10_000)["Genius"] == 5
assert w.project(c, 10_000, site="white-ox")["Genius"] == 1
c.lives.begin("pei", "Ferry households", concept="An apprentice pilot")
w.weigh(c, "pei", field="aptitude", pool="Young pilots")
c.lives.draw("pei", "aptitude", ticket=1)
c.advance(50 * YEAR)
assert c.history.generations("willowwake") == ()
assert c.history.generations("willowwake", at=0) == ("spring",)
```

Those five are an expected number at Genius or higher in the comparison group. No five people are promised. The keeper chooses an evidenced influence where several overlap. The original draw and its source survive the end of the window. The same mechanism can use a different Scale V cohort and an appropriate threshold.

## Find a reference quickly

Run `python3 -m living_wuxia --history` with one of the following arguments for a private comparison. These views never start a session.

| Argument | Contents |
| --- | --- |
| `ages`, `calendar`, `eras`, `timeline` | Age of existence, world lifetimes, units, 24 eras and dated anchors |
| `golden` | Cumulative cultivation thresholds in the Great Golden Age and the present |
| `lifespans`, `realms`, `0` through `30` | Species, realm comparisons, time pursuing each realm and [illustrative attainment ages](cultivation-history.md) |
| `witnesses`, `society` | Possible witnesses and social perceptions of age |
| `schools`, `families`, `states` | Institutional lifetimes |
| `conditions`, `generations` | Duration and intensity of a generation, and intervals between golden generations |
| `wars`, `recovery`, `geology`, `events` | Conflict, reconstruction and changes in the wider world |
| `inner`, `activities` | Interior years and durations of individual or collective undertakings |

Read [the complete chapter](../rules/scale-09.txt) with `python3 -m living_wuxia --rules S9`. A dated record, alignment, witness or generation window uses `lw-26`. Calculating a comparison or rebuilding historical rates leaves the saved format alone. Sealed handovers through Scale IX use all 27 rule files and edition 26. For [Scale VIII](scale-08.md) select `--through 25`.
