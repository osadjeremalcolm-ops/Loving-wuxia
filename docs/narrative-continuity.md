# Package XXII · Return to the same breath

A travelling swordsman has three pills in his sleeve. He has practised two minutes of a four-minute guard drill. Chen wants to take a rubbing of his heel marks. If you resume tomorrow, the pills have already been paid for, the drill has two minutes left, and Chen is still waiting.

## Read the scene or take the next action

From the repository root, run the example in a fresh directory for your saves. Each command that changes the campaign writes a new file. Keep the old one to try a different answer.

```sh
python3 -m living_wuxia --pine-pass --save station.json
python3 -m living_wuxia --resume station.json --context
python3 -m living_wuxia --remember station.json --thread seals --after 5 --save marked.json
python3 -m living_wuxia --reply marked.json --decision ask --say "Whose wedding?" --save question.json
python3 -m living_wuxia --clarify question.json --say "My sister's." --save answer.json
python3 -m living_wuxia --reply answer.json --decision accept --say "For that pair only." --advance --save ridge.json
python3 -m living_wuxia --resume ridge.json --context --subject plum
python3 -m living_wuxia --play-on ridge.json --save pass.json
```

| Local time | What the engine recovers |
| --- | --- |
| 06:10 | Birch Station. Step three of five has two minutes left. Six copper remain. Chen asks for a rubbing. |
| 06:10 | The question and clarification supply two more lines. Neither gives Chen permission. |
| 06:12 | The accepted branch has finished the guard drill. A refusal would leave Chen without permission to practise the impression. |
| 06:15 | The reminder pauses travel. Three pills are in transit. Seven walking minutes remain. |
| 06:23 | Qiu has reached the pass and spent the final minute assessing the stranger. The comparison stands. |

Run `--resume` without a view for the original stopping point, or add `--context` for a short account of the scene, work, available resources, last visit and related memories. Repeating either read leaves the journal byte-for-byte unchanged. Use `--subject` more than once to bring two topics together. `--depth 3` budgets three accounts for the memory section. The current scene and the full save remain intact.

A thread starts with `--remember FILE --thread NAME`. It points to the displayed exchange or, if there is none, the moment on screen. Select an older account with `--subject TOPIC` and optionally `--receipt N`, counted from zero in delivery order. An unidentified voice can be remembered. It cannot supply a listener for a later conversation.

The optional `--after` counts positive minutes on the clock where the reminder was set. It follows changes to that clock when you travel elsewhere. During a turn or a delegated watch, an invitation, contested event or hazard due at the same moment takes priority. A reminder at a step boundary preserves the completed step. Several reminders due together share one pause. The next `--play-on` continues authorised work once any pending question is settled. The reminder stays on the list until dismissed. Dismissal leaves the original words, promises, debts and agreements in place.

## The promise beside the lamps

Visit the [city letter round](living-people.md), speak with the courier, and leave. The engine uses the actual quay and the person you met. A different quay with the same name has its own visit history.

```sh
python3 -m living_wuxia --new --origin crown --form eel --standing merchant --choose training adept --choose coins 100 --seed 4 --save home.json
python3 -m living_wuxia --journey home.json --way low --world-seed kelp --save crofts.json
python3 -m living_wuxia --journey crofts.json --way city --save landing.json
python3 -m living_wuxia --journey landing.json --way streets --save quay.json
python3 -m living_wuxia --journey quay.json --way meet --save round.json
python3 -m living_wuxia --journey round.json --way talk --option courier --save talk.json
python3 -m living_wuxia --remember talk.json --thread lamps --save promise.json
python3 -m living_wuxia --journey promise.json --way bazaar --save market.json
python3 -m living_wuxia --journey market.json --way quay --save return.json
python3 -m living_wuxia --journey return.json --way talk --option courier --save again.json
python3 -m living_wuxia --resume again.json --context
python3 -m living_wuxia --revisit again.json --thread lamps --say "What made you promise to keep the lamps lit?" --save follow.json
python3 -m living_wuxia --dismiss follow.json --thread lamps --save homeward.json
```

In this start Zhu Su is back at the quay when you return. The earlier promise appears alongside the new greeting. `--revisit` addresses your exact words to Zhu Su on the original subject. It requires a current exchange with the same identified speaker. A person who has moved away, an overheard fragment or an unrelated speaker with a similar name cannot receive that line. The GM can now decide how Zhu Su responds. The player's question creates no automatic assent.

## Separate the witnesses from the GM

Nan has a folded sketch. Lin saw a hand resting on it. Aunt Nine saw a red coat moving down the steps. The porter heard one word through a door. The keeper knows who actually wore the coat. Compare these two views privately.

```sh
python3 -m living_wuxia --live nan --save snow.json
python3 -m living_wuxia --remember snow.json --thread supper --subject cake --after 50 --save oven.json
python3 -m living_wuxia --resume oven.json --context --subject sketch --subject coat
python3 -m living_wuxia --resume oven.json --keeper --subject sketch --subject coat --actor nan --actor porter
```

**Only the player view is suitable for sharing.** The keeper can see the established coat record, scheduled errand, delegation limits, the people involved and their separate recollections. A character can use only their own evidence. A report may be wrong. A personal inference can guide behaviour without becoming a public fact. Reading the briefing never opens the sketch, adds a witness or answers Nan.

## Use inside a campaign

Every Chronicle has `continuity`. The keeper can prepare a scene before writing narration, then bind a ruling to that exact pause. A new reply, an edited journal, another branch or a reload requires a fresh briefing. This prevents a delayed response from answering a different offer at the same time of day.

```python
from pathlib import Path
from living_wuxia import Chronicle

c = Chronicle.loads(Path("station.json").read_text())
brief = c.continuity.keeper("plum")
assert brief.player.work.left == 2
assert brief.player.work.request == "reply"
assert brief.cast[0].actor == "chen"
print(brief.player.render())

c.continuity.reply(brief, "decline", "Leave the prints as they are.")
c.continuity.continue_turn(c.continuity.keeper())
assert c.scenes.resume().clock == "06:23"
assert not c.training.get("prints").completed
assert c.markets.balance("qiu") == 6
```

For a fresh [free-form instruction](free-form-turns.md), use the same step objects or records the turn runner accepts. The keeper supplies the interpretation. Spoken words, the intended listener and any private reason remain separate.

```python
from pathlib import Path
from living_wuxia import Chronicle, Clause, Step
from living_wuxia.turns import Say

c = Chronicle.loads(Path("oven.json").read_text())
frame = c.continuity.keeper("sketch", "coat", cast=("nan", "porter"))
words = "Did anyone ask you to bring that paper here?"
c.continuity.play(
    frame, key="ask-nan", words="Find out who sent Nan without naming the visitor.",
    steps=(Step(Clause("quote", words, listener="nan"), Say("sketch", "Lin")),),
    limits="Ask only. Leave the paper where it is.")
assert c.known("nan", "sketch")[-1].statement == words
assert not c.known("porter", "sketch")
assert c.letters.carrier("charcoal") == "nan"
```

### What survives a handover

- `c.continuity.player("subject", limit=6)` returns the current stop, the status of the instruction, personal receipts and open reminders. A `partner=` person ID restricts the memory search to recognised incoming lines. A familiar-sounding source label alone supplies no identification.
- `c.continuity.keeper(*topics, cast=...)` adds private facts only for the selected subjects. It checks the current orders, appointment book and consent records. Each character note draws separately on bodily presence, responsibilities, priorities, recent attempts, relationships and personal evidence. Explicit cast choices can include someone who is away.
- `c.continuity.threads(include_closed=True)` recovers the current observer's reminder history. A newer report on the same topic can appear beside the earlier quotation. The engine preserves their order even if both arrived in the same minute.
- Existing saves reconstruct their visits and recall indexes on load. Using a personal thread adds `lw-46` events. The [archive and handover](archive-guide.md) still use the full Scale IX edition. Keep the journal private. A rendered view cannot replace it.
