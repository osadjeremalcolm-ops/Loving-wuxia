# Package XIV · Free-form gameplay and turn resolution

> Buy three medicinal pills, head up to the pass, practise my swordwork along the way and quietly assess a cultivator if I see one.

The GM reads the whole instruction. Which path is open? Can the player practise while walking? What could someone see from across the stall? The GM supplies those judgements and the player's limits. The engine checks each step when it comes due. A player can speak in ordinary language, change their mind or try something the GM has never prepared.

The [turn runner](../living_wuxia/turns.py) belongs to every Chronicle. [Pine Pass](../living_wuxia/pine_pass.py) is one campaign using it. The GM has prepared an encounter there. An instruction to look for a cultivator does not conjure one or give the player a list of hidden people.

## A climb in five steps

```sh
python3 -m living_wuxia --pine-pass --save station.json
python3 -m living_wuxia --resume station.json --purse
python3 -m living_wuxia --reply station.json --decision ask --say "Who will see the rubbing?" --save question.json
python3 -m living_wuxia --clarify question.json --say "Only the couple whose seals I am cutting." --save answer.json
python3 -m living_wuxia --reply answer.json --decision accept --say "Then take the print. Leave my name off it." --advance --save pass.json
python3 -m living_wuxia --resume pass.json --recall breath
```

The GM supplies Chen's clarification. Asking spends no extra time here. Omit `--advance` to stay with Chen after the answer. Use `--play-on FILE --save NEW_FILE` to continue later. You can instead decline from the same earlier save and compare what Chen learns.

| Local time | What happens | What remains open |
| --- | --- | --- |
| 06:00 | Apothecary Lin sells three pills for nine copper. Qiu has six coins left. The jar holds two pills. | Carry the pills, climb, train and observe. |
| 06:08 | Qiu reaches Birch Station. Four of the eight walking minutes also count towards the opening stride. | A separate four-minute guard drill begins. |
| 06:10 | Chen sees the two heel marks and asks to take a rubbing. Stamina is nine of fourteen. | Two minutes of the drill remain. Chen has no permission yet. |
| 06:12 | After an answer and continued practice, Qiu completes the guard. Chen can practise the impression only with permission. | The ridge, the cargo and the encounter still need checking. |
| 06:22 | Qiu reaches Pine Pass with all three pills, three stamina and no remaining walking allowance. | A minute of quiet observation. |
| 06:23 | A comparison determines what Qiu can see. On a miss, the stranger can notice the scrutiny. | The player decides how to interpret the sign and what to do about it. |

The demonstration supplies a d20 face of 16 so the command always gives a reproducible reading. Try 10 for a partial clue, 3 for a miss, or `None` for an engine draw. The same comparison uses both practitioners' established circumstances. The stranger's name, realm, exact defence and private observations stay out of Qiu's account.

```python
from living_wuxia import Chronicle
from living_wuxia.pine_pass import before_ascent

c = before_ascent(face=3)
assert c.turns.get("ascent").words.startswith("buy three medicinal pills")
print(c.turns.play("ascent").render())
assert c.turns.event("ascent") == "turn/ascent/3"
assert len(c.turns.pending("ascent")) == 3
c = Chronicle.loads(c.dumps())
print(c.requests.turn("decline", "Leave the marks to the wind.", advance=True).render())
assert c.now == 23
assert c.known("guest", "glance") and not c.known("qiu", "glance")
assert not c.training.history("prints")
assert c.turns.history("ascent")[-1].result == "failure"
assert not c.turns.run("ascent").outcomes
```

## A new instruction at any ordinary pause

At the tea stall, Qiu might say “Feel for a draught under the shutters, then ask for tea.” The keeper establishes that a loose shutter is within reach and gives the half-minute spent checking it. Nobody has promised to serve tea. Save the following private interpretation as `tea.json` in a working directory.

```json
{
  "key": "shutters",
  "words": "Feel for a draught under the shutters, then ask for tea.",
  "limits": "Ask only. Spend nothing.",
  "steps": [
    {
      "clause": {"kind": "act", "text": "Feel for a draught."},
      "action": ["Attempt", {
        "goal": "Feel for a draught",
        "basis": "A loose shutter is within reach.",
        "site": "pass",
        "sense": "touch",
        "subject": "draught",
        "source": "Your fingers",
        "outcome": "A cold thread of air touches your knuckles."
      }],
      "duration": "1/2"
    },
    {
      "clause": {"kind": "quote", "text": "Is there any tea left?", "listener": "guest"},
      "action": ["Say", {"subject": "tea", "source": "You"}]
    }
  ]
}
```

```sh
python3 -m living_wuxia --turn pass.json --plan tea.json --save shutters.json
python3 -m living_wuxia --resume shutters.json --recall draught
```

The command uses the verified viewpoint in the save. The plan cannot select a different player. Use a fresh key for a new instruction. The GM can generate the `steps` list using `[step.record() for step in steps]` and read it with `c.turns.submit(**record)`. Write rational times as strings or whole minutes as integers. Private plan files can contain secrets, target IDs and alternate outcomes. Only give the player the resulting scene.

At an outstanding question, use [the existing reply system](player-replies.md). At the end of The Ink Fan, Yan quotes her mother's verse. That message has no terms to accept. You can answer freely.

```sh
python3 -m living_wuxia --ink-fan --save noon.json
python3 -m living_wuxia --reply noon.json --decision accept --say "One cut." --advance --save cut.json
python3 -m living_wuxia --reply cut.json --decision accept --say "Try the bell." --advance --save verse.json
python3 -m living_wuxia --speak verse.json --say "Did your mother sing that while she worked?" --save song.json
```

`--speak` checks the actual receipt, messenger, listener, place, hearing and open review. A repeated line from another speaker cannot authorise an answer. In a running turn this short exchange leaves the larger instruction open. At a legacy message it closes the old watch at that instant. Yan's answer is still hers to give.

## Giving a keeper a new scene

Use the player's exact words as the instruction and keep the GM's interpretation in its clauses. The engine supports one active turn at a time. Orders for the background cast continue separately. In the following example the GM treats the movement as routine and puts the letter's condition at stake only for the second part.

```python
from living_wuxia import Body, Chronicle, Clause, Pace, Person, Place, Reserve, Step, TurnAttempt

c = Chronicle()
c.add_world("river")
c.atlas.add_place("pier", Place("river", "South Pier"))
c.people.add_person("mei", Person("Mei"), Body("Human"), place="pier")
c.reserves.set("mei", "stamina", Reserve(4, 4, 1), reason="A morning on the oars.")
c.scenes.pause("mei", "Water beads on the wax seal.", location="South Pier")
words = "Hold the letter over the brazier. See if I can save the address."
dry = TurnAttempt("Warm the letter", "Steam curls from the corners.",
                  basis="The brazier is lit and the page is within reach.")
read = TurnAttempt("Recover the address", "The address says Reed Gate.",
                   difficulty=12, obstacle="The ink has run across the fold.",
                   scale="One address", stake="Find the intended landing.",
                   partial="Only the word Gate remains.", danger="The fibres may split.",
                   failure="The wet corner tears off.")
c.turns.plan("letter", "mei", words, (
    Step(Clause("act", "Hold the page over the coals."), dry, duration=2,
         paces=(Pace("mei", "stamina", 2, draw=1),)),
    Step(Clause("act", "Read the address."), read, face=10),
), limits="Do not break the seal.")
print(c.turns.play("letter").render())
assert c.turns.history("letter")[-1].result == "partial"
assert c.reserves.get("mei", "stamina").amount == 3
```

### Choose the owner of each effect

| Action | What the keeper establishes | What the engine enforces |
| --- | --- | --- |
| `Say` | Listener, known source, subject and genuine witnesses. | A quote goes out verbatim. A gist requires current permission. Only the audience receives the words. |
| `Buy` | Quote, seller, lot, quantity and total price ceiling. | Check live terms, control, access, availability and cash. Move real goods and copper. |
| `Travel` | One route, load, carried lots, public arrival name, optional speed and time limit. | Check the directed leg, schedule, restrictions, allowances, occupancy and cargo. Move the traveller and carried shares at arrival. |
| `TurnPractice` | Existing course, work, minutes, conditions, evidence and any demonstrated named steps. | Check presence, usable functions, free time, blockers and prior credit. Record only completed work. |
| `TurnAttempt` | Feasibility and basis for certainty, or stakes, scale, danger, factors, outcomes and either a difficulty or an opponent. | Recheck named capabilities, site, senses, targets and prior attempts. Use the existing [ruling system](ruling-guide.md) for one comparison. |
| `None` | An improvised action that needs another system or a live ruling. | Stop at this step, after any authorised time. Keep the rest of the instruction outstanding. |

The turn module also exposes `Practice` and `Attempt` under their short names. Use `TurnExposure` to define a specific cue the opponent could detect on a failed probe. A screen must name an available function. Account for it in the defence once. Retain the actual situation in the factors. There is no automatic bonus for an impressive title. A retry for the same goal requires `follows` and `changed`.

A `Travel` action can include a compatible `practice` with the GM's `basis`. Waiting for departure earns no instruction credit. Combined effort on a shared pool needs one net pace with the actual draw and restoration. Timed work uses exact local minutes and [existing reserve and injury rules](endurance-guide.md). The atlas commits movement at the end of each leg. For a roadside inn or a planned encounter, use a real intermediate stop. Once under way the traveller cannot hear an offer back at the origin. A blocked or cancelled leg grants no arrival or training credit. Time and effort already spent stay spent.

## Improvised work and consent

An accepted offer at North Ferry does not hand over a single grain. Here the GM arranges a sale from the player to the cook. The existing market handles payment and custody. The turn closes only that one outstanding instruction.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from living_wuxia import Archive, Clause, Service, Step
from living_wuxia.moth_rice import moth_rice

c = moth_rice()
offer, = c.requests.pending()
c.requests.turn("accept", "Six coppers for the measure.")
c.turns.redirect("miller", reason="Leave the watch to weigh the seed.")
act = Clause("act", "Sell Luo the measure.", listener="luo", agreement=offer.event)
c.turns.plan("sale", "miller", act.text, (Step(act, None),), limits="One measure.")
stop = c.turns.run("sale")
assert stop.reason == "ruling" and c.markets.balance("luo") == 6

def deliver(session):
    session.services.set("deal", Service("quay", "Moth rice", 6, provider="miller"),
                         reason="Price agreed at the landing.")
    session.markets.bind_stock("deal", "seed", "The sack tied with red thread.")
    session.markets.buy("deal", "luo", "miller", stock="seed", share="third")
    session.turns.settle("sale", stop.event, outcome="Six coppers land in your palm.")
    session.scenes.pause("miller", "Luo carries the measure aboard.", location="North Ferry")

with TemporaryDirectory() as folder:
    book = Archive(Path(folder) / "ferry.db", "Ferry", rules="Scale IX")
    start = book.start(c)
    after = book.apply(start, "third-boat", act.text, deliver)
    assert book.apply(start, "third-boat", act.text, deliver) == after
    assert after.session().harvest.lot("third").holder == "luo"
    assert after.session().markets.balance("miller") == 6
```

Keep the live archive somewhere permanent in a campaign. The temporary directory here is for the demonstration. Use `Archive.apply` with one request ID per player command to make retries safe across crashes. The callback runs on a working copy and a failed settlement leaves no partial transfer in the archive. Keep independent physical effects in their own systems. The GM's public sentence alone cannot grant an item, skill, injury, consent or breakthrough.

## At an interruption

- `run` returns a private report with new outcomes, the next event, the reference time and any due work. `play` runs the same process and records a public scene. Use one at a time. Show the player `scenes.inspect()`. Keep plans, journal records, rulings and stop details private.
- `question` may be a spoken offer, a message or a private ruling. `conflict` needs explicit ordering of competing claims. `paused` needs the answer to the interruption. `overdue` needs reconciliation. Due actions at the current instant get a watch of their own even before an instant purchase. At an endpoint they precede completion.
- `depleted` stops at the exact boundary of the first exhausted pool. Establish a real recovery or stop the activity. `watch` names registered bodies whose life assessments must be revisited at `lifespan`. No forecast kills someone.
- `blocked` with a private detail leaves an unavailable step outstanding. A resolved impossibility, `partial` or `failure` records the actual result and stops before any following step. Check `pending`, reassess the player's intent and obtain their decision before carrying on. A new call to `run` continues the tail.
- `limit` caps completed steps and autonomous decisions per call. Continue from the same key. `cancel(key, reason=...)` withdraws the uncompleted tail once current questions are settled. Keep the earlier instruction in history and use a new key for changed orders.
- `complete` has no pending work. Repeating `run` on that key adds nothing. A new `lw-39` record keeps exact durations, bindings, rolls and consequences. Earlier saves keep their own format until new events require an upgrade. The rulebook remains the full Scale IX edition.
