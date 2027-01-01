# The Drowned Register · Opportunities, adventures and encounters

A bell hangs under a lock on the Salt Cut. For thirty-seven minutes of the ebb there is one dry place to stand. Nian believes her father's last words might still be inside a shell set into the bronze. Su wants to pull a missing boatman out of the ice. You keep the floodgate and its old records.

```sh
python3 -m living_wuxia --drowned-register trust
python3 -m living_wuxia --drowned-register doubt
```

These examples print the scene and leave the answer to you. The [playable opening](../living_wuxia/drowned_register.py) can also be run in memory, saved at any decision or changed before the tide turns.

## Behind the floodgate

Both travellers hear the same report. Nian's opinion of Old Peng's judgement of the tide is the only starting difference. The engine runs the same appointments in both versions.

| Moment | Nian trusts Peng | Nian doubts Peng |
| --- | --- | --- |
| 12:05 | The ebb exposes the bell. | The same stair emerges. |
| 12:09 | Nian finishes the walk down the short steps. | Nian stays at the jetty. |
| 12:13 | After inspecting the stair she takes the foothold. | Nobody has taken the place. |
| 12:16 | Su reaches the lock by the towpath. | Su reaches the lock by the same route. |
| 12:18–12:25 | Nian spends two qi to answer the bell. Su arrives too late to stand on the print. The shell gives its only reading. | Su takes the place and hauls on the chain. His palm burns, a sleeve comes free and the bell falls through the ice. |
| 12:28–12:34 | Nian interprets what she heard. Su finds the salt on the rim and earns four copper copying the name. | Su's search for salt finds nothing. Bubbles under the ice give divers a new reason to visit. |
| 12:46 | Su asks to see the order that closed the gate. | Su asks to borrow your bell rope. |

Only Su's request reaches the keeper. His words are evidence of what he said. Whether Qiao survived, whether the old keeper did wrong and who owes whom a rescue remain live questions. The private site history records the changed chain and the remaining hazards. Separately, the street may have several incompatible stories.

### Change the world before the visit

```python
from living_wuxia import Chronicle
from living_wuxia.drowned_register import before_ebb

c = before_ebb()
c.atlas.set_route_conditions("steps", closed=True, reason="Ice broke the stair.")
c.background.run(limit=4)
saved = c.dumps()
c = Chronicle.loads(saved)
assert c.background.run().due == ("review/request/1",)
assert c.leads.accepted("bell") == {"su"}
assert c.leads.lineage("divers") == ("bell", "divers")
assert c.adventures.state("witness") == "latent"
assert c.legacies.remaining("shell") == 1
assert c.markets.balance("pilot chest") == 4
assert len(c.known("keeper")) == 1
```

Close the towpath as well and the bell's window expires without a visitor. The shell still holds its reading. There is no compulsory encounter with the player. A later ebb could expose a different stair or bring someone with a diving bell. Create a fresh lead with `previous="bell"` to preserve the first missed chance.

### Answer in character

```python
from living_wuxia.drowned_register import drowned_register

c = drowned_register(trust=False)
print(c.scenes.inspect())
c.social.answer("activity/request/1", "keeper", "decline")
c.intervals.resolve("review/request/1", "Keep the bell rope here. Send for the divers.")
c.intervals.end("Set down the splice and call across the jetty.")
assert not c.social.agreed("activity/request/1")
assert c.endurance.active("su")
```

This records a refusal. Recruiting divers, lending actual equipment, interrupting another duty and carrying somebody back through the ice are separate actions. Use the existing expedition, custody and injury records as the response develops.

## Build a living opportunity

A keeper supplies a cause, place, source, purpose, obstruction, neutral subject for accounts, and any required agreement. The engine does not need to know which traveller will care. `c.leads.offer` still establishes an ordinary known opportunity immediately. Use `c.adventures.seed` when its existence depends on something that may never happen.

```python
from living_wuxia import Body, Chronicle, Opportunity, Person, Place
from living_wuxia.adventures import Method, Trigger
from living_wuxia.background import Ambition, Approach, Search, Undertake
from living_wuxia.traces import SignOfPassage

c = Chronicle()
c.add_world("river")
c.atlas.add_place("mill", Place("river", "Reed Mill"))
for who in ("fen", "keeper"):
    c.people.add_person(who, Person(who.title()), Body("Human", senses=("sight",)), place="mill")
c.markets.fund("mill chest", 3, "Approved fee for a new depth mark")
c.traces.leave("old", "mill", SignOfPassage(
    "Doorpost", "A charcoal stroke.", "sight", "Yesterday's water level."), life=5)
notice = SignOfPassage("Chalkboard", "Three copper for a new mark.", "sight", "The river rose.")
c.adventures.seed("mark", Opportunity("mill", "Millers", "The line washed away",
    "Mark the depth", "Slippery steps", "depth"), duration=20, places=1,
    trigger=Trigger("trace gone", "old"), notice=notice)
c.adventures.prepare("mark", "cut", Method(
    4, "success", "A fresh line survives the next wave.", signs=("notice/mark",),
    fund="mill chest", reward=3))
for key, at, action in (
    ("read", 9, Search("depth", "read the board", 2, ("sight",), ("notice/mark",))),
    ("ask", 10, Approach("mark", "I know these steps", "Apply to the mill")),
    ("work", 16, Undertake("mark", "cut")),
):
    c.background.plan(key, Ambition("fen", "mill", "Earn a fee", (action,)),
                      first=at, reason="Buy rice before dark.")
c.intervals.begin("rest", "keeper", 30, activity="Sort sacks", limits="Mill",
                  interrupt_for="A visitor asks for help.")
assert c.adventures.state("mark") == "latent"
assert c.background.run().reason == "endpoint"
assert c.leads.get("mark").local == 5
assert c.leads.accepted("mark") == {"fen"}
assert c.markets.balance("fen") == 3
assert c.markets.balance("mill chest") == 0
assert not c.known("keeper")
```

The example uses a public chalkboard. The keeper decided what the notice says, who offered the fee and how a new line could be made. The visitor still has to be there, see it, get the job and spend four usable minutes on the work. The fund can run out.

### Which changes can open a lead?

Use an optional `at` as the earliest local reading. For a scheduled opening such as a festival, omit the trigger. For a conditional opening, supply `Trigger(kind, key)`. Conditions are tested against the current books, so an existing fact can qualify immediately. Use distinct identifiers for genuinely new events.

| Kind | What the engine examines | Possible consequence |
| --- | --- | --- |
| `filled` | The named lead has no places left. | A guide recruits for the longer route. |
| `expired` | The original unfilled window has run out. | The ferry family needs winter lodging. |
| `closed` | The keeper explicitly withdrew the opportunity. | Buyers seek a refund. |
| `success`, `partial`, `failure` | A particular result occurred on the earlier lead. | A saved witness needs an escort, a torn seal needs repair or a new expedition must recover the boat. |
| `road closed` | The atlas reports an actual closure, including environmental effects. | A village seeks a courier who can cross the ridge. |
| `trace gone` | A recorded trace decayed or was erased. | A guild offers a fee to survey the river again. |
| `sold out` | A specific lot has zero remaining units, including physical consumption. | A restaurant offers work gathering fresh reeds. |
| `inheritance spent` | The last limited impression of a source has been used. | A scribe offers to compare the surviving accounts. |
| `breakthrough` | The named training course has a successful crossing. | A school opens a place to challenge the new practitioner. |

`filled` concerns admissions. The closing time separately limits the work of admitted travellers. A late visitor may still learn all places were taken. The three result triggers refer to work on the named lead, so different participants can produce different consequences. Each seed opens once. A successor connected by a lead trigger keeps that predecessor automatically. Use `previous` for other historical links.

During `background.run` the engine checks causes at decision boundaries and makes time for scheduled openings, relevant closing times and trace decay even across different world clocks. It honours player questions, lifespan reassessments and the endpoint. Outside a delegated interval, use `c.adventures.refresh()` at the relevant moment after resolving world changes. This checks the current instant and never reconstructs a visit during an unobserved gap.

### Revealing only what is there

A seed can leave a sign at `notice/<lead>`. Give it a source, perceptible detail, sense and private explanation. It lasts for the window unless erased earlier. The sign can remain after all places are taken, like a recruiting poster on a wall. An opportunity alone tells nobody. Hearing a story from a traveller, following a rumour and seeing the original mark leave different records.

Use `watch` only for an obvious, decision-worthy sign that should interrupt the named player's current activity at that site. It requires a matching body, location, awareness and sense when the sign appears. Hidden clues still need a search. The interruption tells the player the visible detail and leaves the choice of approach to them.

```python
from living_wuxia import Body, Chronicle, Opportunity, Person, Place
from living_wuxia.traces import SignOfPassage

c = Chronicle()
c.add_world("hill")
c.atlas.add_place("kiln", Place("hill", "Cold Kiln"))
c.people.add_person("pc", Person("Potter"), Body("Human", senses=("hearing",)), place="kiln")
c.adventures.seed("visitor", Opportunity(
    "kiln", "Stranger", "Broken wheel", "Seek shelter", "Locked door", "knock"),
    at=7, duration=9, watch="pc",
    notice=SignOfPassage("Kiln door", "Three knocks, then a child's cough.",
                         "hearing", "Two travellers wait in the rain."))
c.intervals.begin("dry", "pc", 30, activity="Turn pots", limits="Kiln", interrupt_for="A knock")
assert c.background.run().due == ("notice/visitor",)
assert c.now == 7
assert not c.leads.accepted("visitor")
assert c.known("pc")[0].statement == "Three knocks, then a child's cough."
```

A player may call through the door, listen, leave through the yard or do something nobody anticipated. Record an actual visit through `c.leads.encounter` if it occurs. Resolve `notice/visitor` with the player's decision once taken.

## Seven actions for independent travellers

Use the same [ordered plans](living-world.md) or [personality and goals](personal-decisions.md) as other NPCs. A scheduled minute is the **end** of an elapsed activity. Place a journey at its origin and subsequent work at the destination. A traveller can arrive before a rival but still lose time finding the right room.

| Action | How the decision works |
| --- | --- |
| `Traverse` | Checks one directed leg against the real map, qualified travel mode, weather, departure time, load, available time and movement allowance. Optional report filters use the latest received account. Waiting counts as time, movement spends the travel allowance. An expedition member can charge a real ration issue. |
| `Search` | Pays for an examination even if the possible sign never appeared. Checks senses, concealment, context, attention, interruption and any reserve cost. A different method, changed context or fresh report can justify a return. |
| `Survey` | Examines a specific local question. An adequate method can establish bounded absence. An inconclusive search never rules out an entire district. The existing survey and discovery books handle wider calibrated tests. |
| `Approach` | Records what the visitor believed and tried, then checks the real window, capacity and any agreed terms. Early, filled, withdrawn and expired visits can change what the visitor knows. A place can only be taken once per person. Add `question` to pause on admission for an unsettled encounter. |
| `Undertake` | Applies one method to an admitted body after sufficient time, required firsthand signs and any necessary functions. It can consume reserves, record a specific wound, change a site, pay an authorised fee or grant permission to study a particular surviving part. |
| `Study` | Uses an actual opportunity to see or hear a source, with a specific permission, remaining exposure, sense and any living instructor's or holder's participation. A `lead` can also require admission. |
| `Interpret` | Works from the practitioner's own impression. A later reading may replace or withdraw a prior interpretation. Custody, permission to teach, mastery, cultivation achievement and obligations are still independent. |

Adapt the terms of the venture to the people involved. In the example, Su pays for a mistaken approach with a burned palm. A careful survey that establishes the absence of a hazard could earn its full fee. `Method` binds the current version of the site unless `requires_site` names an explicit future condition. A changed site demands reassessment. A failure or partial outcome keeps its costs, grants no success credit and permits a different authorised method while time remains. A successful participant cannot collect again.

Travel is settled as a completed leg. For a dangerous crossing where somebody can intervene halfway, make the shoal a place and schedule two legs. Use expedition manifests for a dedicated craft, multiple travellers boarding together or someone who needs carrying. The keeper still handles unresolved fights, bargains, unusual powers and improvised approaches. Prepare only consequences already justified in the fiction.

## Conflicts, saving and verification

If two travellers reach the same last place at the same instant, `background.run()` returns `conflict` with the linked claims. Neither has won. Establish who has precedence, or play the dispute. Use `c.background.act(plan_key, reason=...)` for the actual winner and run again to let the other person face the new situation. Competing uses of a limited source, departure, fee, witness or site also require attention. The alphabetical order of names decides nothing.

New plans and conditional openings use journal format `lw-32` with the existing Scale IX edition. Save with `c.dumps()` and restore with `Chronicle.loads(...)`. The archive preserves unanswered questions, conditional successors, visits, decisions, site changes, ability use and remaining funds. Keep this record private. The player-facing scene should include only what the character perceives.

```sh
python3 -m unittest tests.test_adventures tests.test_background_exploration tests.test_background_journey tests.test_background_inheritance tests.test_drowned_register
```
