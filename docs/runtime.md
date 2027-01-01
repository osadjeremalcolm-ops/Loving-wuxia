# Package XXV · Performance, persistence and runtime

A courier has stopped on the ridge. Seven minutes into a twenty-minute exercise, the chime sounds. When the player returns they should find the same decision, the same reserve balances and thirteen minutes left. This guide shows how to keep that promise across multiple turns, a closed app and a repeated request.

## Keep playing in one process

For an ongoing chat, keep the same `Archive` object for the session. Each successful `play` writes a revision to the private SQLite file. The game can recover from that file without the running process. For a one-off command, use the standalone file examples below.

The example starts a fresh private archive in a temporary directory. Use a persistent location outside the public repository for a real campaign.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from living_wuxia import Archive, new_campaign

with TemporaryDirectory() as folder:
    path = Path(folder) / "ridge.db"
    book = Archive(path, "Salt Ridge", rules="Scale IX")
    life = new_campaign(origin="crown", choices={"people": "eel", "training": "adept"}, seed=4)
    home = book.start(life, handover="At the gate with a quiet hour.")
    bell = book.play(home, "mark-1", "remember", key="Listen for the ferry", after=7)
    stop = book.play(bell.point, "practice-1", "journey", way="practice", option="pulse",
                     handover="The ferry bell has interrupted the return.")
    print(stop.text)
    retry = book.play(bell.point, "practice-1", "journey", way="practice", option="pulse",
                      handover="The ferry bell has interrupted the return.")
    assert retry.repeated and retry.point == stop.point
    assert stop.point.session().intervals.current().elapsed == 7

    reopened = Archive(path, "Salt Ridge", rules="Scale IX")
    now = reopened.load()
    assert now == stop.point
    finished = reopened.play(now, "return-1", "continue")
    print(finished.text)
    assert finished.point.session().training.get("foundation").spent == 20
    assert reopened.load(stop.point.revision) == stop.point
```

`Playback.text` is the player-facing scene, with the same automatic panel used by [Package XXIII](character-panels.md) when material readings change. `Playback.point` holds the complete private checkpoint, including the handover. Keep it on the keeper's side of the conversation. Pass that point to the next call. Calling `point.session()` requests a full, independent reconstruction. Use it when you actually need a detached copy.

Use a fresh request identifier for each new instruction. If delivery is uncertain, resend the same identifier, action, arguments and handover. A retry returns the current branch head and its scene with `repeated=True`. It cannot spend again, repeat speech or produce a fresh die result. A later GM ruling can leave no displayable scene, in which case a retry returns an empty text field. A stale point cannot authorise a new turn.

### Available actions

| Action | Arguments for a typical call |
| --- | --- |
| `journey` | `way="guard", option="prolonged"` or `way="low", seed="kelp"`. Use actual lot identifiers in `carry`. |
| `remember` | `key="The seals", after=5`. A positive fractional delay is also supported. |
| `dismiss` | `key="The seals"` |
| `revisit` | `key="The seals", words="Did you ever finish the second one?"` |
| `speak` | `words="Who will you ask?"` during an exchange that permits a reply |
| `reply` | `decision="ask", words="Whose wedding?"`, or a final decision with optional `advance=True` |
| `clarify` | `words="My sister's."` for the keeper's response |
| `continue` | Continue the existing instruction, optionally with `limit` |
| `turn` | Supply the keeper's [structured plan](free-form-turns.md) as keyword arguments, including its own `key` |

The archive request identifier and an in-world reminder or plan key have distinct roles. Apart from exact reminder delays, pass JSON values. The runtime freezes the arguments before opening the transaction. Use `Archive.apply` for an arbitrary GM operation. Its working copy is always detached because the callback could retain a reference. Use `correct` and `fork` as described in the [archive guide](archive-guide.md).

### A conversation at Birch Station

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from living_wuxia import Archive
from living_wuxia.pine_pass import pine_pass

with TemporaryDirectory() as folder:
    book = Archive(Path(folder) / "pass.db", "Two wedding seals", rules="Scale IX")
    start = book.start(pine_pass())
    question = book.play(start, "ask-1", "reply", decision="ask", words="Whose wedding?")
    answer = book.play(question.point, "say-1", "clarify", words="My sister's.")
    final = book.play(answer.point, "allow-1", "reply", decision="accept",
                      words="Only for those two seals.", advance=True)
    assert final.point.session().scenes.resume().clock == "06:23"
    print(final.text)
```

## Carry standalone saves

```sh
python3 -m living_wuxia --new --origin crown --form eel --standing merchant --choose training adept --seed 4 --save life.json
python3 -m living_wuxia --remember life.json --thread bell --after 7 --save marked.json.gz
python3 -m living_wuxia --journey marked.json.gz --way practice --option pulse --panel auto --save paused.json.gz
python3 -m living_wuxia --resume paused.json.gz --panel quests
python3 -m living_wuxia --play-on paused.json.gz --panel auto --save complete.json.gz
python3 -m living_wuxia --resume complete.json.gz --panel changes --since life.json
python3 -m living_wuxia --resume complete.json.gz --folio player.html
```

Use a fresh destination for each save. A `.json.gz` destination stores compact UTF-8 JSON inside gzip. A plain JSON destination keeps the readable journal. Both retain the existing journal format, event order, private testimony and unresolved decisions. The reader recognises gzip by its header, so a renamed file remains readable. Character drafts use the same convention.

The writer reads back the staged bytes and replays them before publishing the verified file. Publication is exclusive even on filesystems without hard links. These files contain private campaign information. Compression is not encryption. Only share the player text or an inspected folio.

Full handovers through Scale IX also accept `lw-47` practice and examination records. A directory containing an earlier rules edition still cannot open a later campaign by changing the manifest.

## What the engine verifies

- **Current branch.** Each write checks the campaign, rules, branch and ordered SQLite history in a write transaction. The archive can reuse state only when the stored rows match. Corrections rebuild the retained prefix. A failed action discards the working state.
- **New events.** The running archive keeps a working chronicle and an independent verifier. It reads the new segment back from SQLite, replays it on the verifier and checks the resulting events. The verifier uses recorded decisions and rolls. Neither live instance is handed to an arbitrary callback.
- **Time.** Each world's next question stays on that world's clock. The scheduler compares the earliest local deadlines using current rates. Ties and overdue questions all return. A calendar lookup skips expired one-off commitments and still checks revisions, cancellations and recurring work.
- **Memory.** Per-observer indexes keep recent accounts, recognised voices and relationship changes in order. A single line matching several subjects still counts once. Inheriting an account does not create a new witness. The [continuity rules](narrative-continuity.md) and the player's knowledge boundary still apply.

## Measure a campaign

Run `python3 -m tests.runtime_comparison` from the repository root. The [comparison](../tests/runtime_comparison.py) creates a seed-4 life, performs 150 rests and measures five repetitions of each operation. Archive paths receive one untimed turn first. Every run checks the on-disk branch from a separate archive and compares both continuation journals.

One local run compared the same script on Package XXIV (`72f5747`) and Package XXV. Times are medians in milliseconds.

| Operation | XXIV | XXV |
| --- | ---: | ---: |
| Reconstruct all 150 rests from JSON | 912.99 | 142.78 |
| Take one more rest in memory | 12.34 | 1.55 |
| Save another rest with the general `Archive.apply` callback | 1,643.35 | 149.03 |
| Save another rest with `Archive.play` on an open archive | — | 6.01 |

The readable journal was 486,246 bytes in both versions. The optional gzip file was 21,425 bytes, a 95.6% reduction for this repetitive history. A campaign with more varied dialogue may compress less.

These figures measure local engine work. They exclude network latency and the time to generate narration. A fresh process still reconstructs the session. An active archive trades memory for speed by retaining a working session and a separate verifier for one head. The memory indexes also grow with the history they cover. Even on a warm turn, checking stored rows and preparing a complete checkpoint still take more work as a campaign grows. Run the comparison on the intended host before using these times for planning.
