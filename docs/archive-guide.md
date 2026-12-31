# The same hand at the curtain

“How did the old fellow know you'd bought two seats?”

“He counted the feet.”

“There were only two of you?”

“One of me. The other two belonged to his dog.”

The boatman laughs. The question remains. Did the boatman actually charge for two seats, did a witness mistake the dog for a passenger, or did the keeper enter the same twelve coppers twice? The first calls for a conversation about fares. The second concerns somebody's testimony. The third is a correction to the record.

## XVI.13 · A private record and a place to stop

Use [the full chapter](../rules/phase-16.txt) with these independent examples. Each runs inside a temporary directory that disappears on leaving the example. For an actual continuing campaign, choose a persistent private location on the keeper's machine, outside the public repository. Use Python's standard SQLite support on a local filesystem with working locks. Establish the identity of the campaign and the edition and variations of the rules before creating or opening its archive.

The ordinary command line save remains a private Chronicle journal. To bring an existing life into an archive, start with the Chronicle recovered from that file. Keep the original. A new archive adds a revision history, recorded instructions, private handovers and receipts for requests. Starting the archive takes no fictional time.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from living_wuxia.archives import Archive
from living_wuxia.ash_case import ash_case

with TemporaryDirectory() as folder:
    archive = Archive(Path(folder) / "theatre.db", "Black crane", rules="XVI, winter edition")
    point = archive.start(ash_case(), revision=38, handover="Wren holds the case. Await Tuo.")
    assert archive.load() == point
    assert point.session().reading("stage") == 1273
```

A revision counts settled changes according to the campaign's own record. A transaction can include many journal events. An imported revision of 38 does not imply we possess thirty-eight earlier files. If the same traveller and companion appear in a second campaign, use a different campaign identity and a separate file. Use an explicit branch for an alternative within this one.

## XVI.14 · Wren's question

Run `python3 -m living_wuxia --live crest`. Wren has been tapping her thumbnail against the lid all evening. There is a small black crane in the wax. One toe is drawn back almost far enough to pierce the heel. Tuo might know a bird like that. Wren is still holding the case.

If the player asks whether the lid is open, restore the present. Keep the private truth about how the seal was made outside the reply. A question about possession cannot transfer it. The player might know neither who owns an object nor why the holder has it.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from living_wuxia.archives import Archive
from living_wuxia.ash_case import ash_case

with TemporaryDirectory() as folder:
    a = Archive(Path(folder) / "door", "Crane", rules="XVI")
    saved = a.start(ash_case(), handover="Wren is waiting for an answer.")
    c = saved.session()
    item = c.markets.ware("case")
    assert (item.holder, item.condition) == ("actor", "Sealed")
    assert c.known("visitor", "case")[-1].source == "Small Wren"
    assert not c.known("visitor", "crest")
    assert a.load() == saved
```

The player says “Yes, from the theatre.” Carry the words to the other person. A short answer can be the whole turn. Nothing requires Wren to pull the seal open or the visitor to speak again. In a campaign with a detailed scene, record that changed exchange and any new suspension on the supplied working copy before the action returns.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from living_wuxia.archives import Archive
from living_wuxia.ash_case import ash_case, answer

with TemporaryDirectory() as folder:
    a = Archive(Path(folder) / "door", "Crane", rules="XVI")
    p = a.start(ash_case())
    def reply(c):
        answer(c, "Yes, from the theatre.")
    q = a.apply(p, "door-1", "Answer Wren", reply, handover="Wren has heard the reply.")
    assert q.session().known("actor", "answer")[-1].statement == "Yes, from the theatre."
    assert q.session().markets.ware("case").holder == "actor"
    assert q.session().now == p.session().now
```

Use a stable key for each actual request. Keep the original instruction with the key and retain the same handover for a retry. A later genuine repetition of the same words needs a fresh key. On a retry the archive checks the earlier request and returns the current head of the branch. It never runs a second callback for that key. Use the request history to locate the original revision if you need the original receipt.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from living_wuxia.archives import Archive
from living_wuxia.ash_case import ash_case, answer

with TemporaryDirectory() as folder:
    path = Path(folder) / "door"
    a = Archive(path, "Crane", rules="XVI")
    p = a.start(ash_case())
    def speak(c):
        answer(c, "It stood on one foot in the play.")
    first = a.apply(p, "door-1", "Mention the bird", speak)
    reopened = Archive(path, "Crane", rules="XVI")
    same = reopened.apply(reopened.load(), "door-1", "Mention the bird", speak)
    assert first == same
    assert len(same.session().known("actor", "answer")) == 1
```

Resolve only local state in the callback. Decide uncertain outcomes before committing, preserve any relevant evidence, and avoid external side effects such as sending messages to another person. A database can undo a local payment when a later step fails. It cannot unsend a message. If a new handover is omitted, the next revision has no guide. This prevents a previous “awaiting reply” note from masquerading as the present after the answer.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from living_wuxia.archives import Archive
from living_wuxia.ash_case import ash_case, answer

with TemporaryDirectory() as folder:
    a = Archive(Path(folder) / "door", "Crane", rules="XVI")
    p = a.start(ash_case())
    def impossible_sale(c):
        answer(c, "I can pay for it.")
        c.markets.sell("case", "actor", "visitor", 15, "The agreed price")
    try:
        a.apply(p, "trade", "The whole exchange", impossible_sale)
    except ValueError:
        assert a.load() == p
    else:
        raise AssertionError("Tuo has no money.")
```

If the words had already been spoken aloud and only the payment was in doubt, preserve the words. Choose transaction boundaries that reflect what actually happened.

## XVI.15 · Count the seats

Run `--live fare`. In this example the keeper has already made a mistake. Little Brass earned thirty-one coppers. The board says twelve for a seat. The far bank is fifteen minutes away. Grandfather Pu offers a bed for eight coppers. Little Brass has the impression that only seven remain. Before deciding where to sleep, check the count.

```python
from living_wuxia.twice_paid import twice_paid

c = twice_paid()
assert c.reading("inlet") == 1080
assert [r.amount for r in c.markets.entries("ferry")] == [12, 12]
assert c.markets.balance("traveller") == 7
assert c.atlas.position("traveller") == "far"
```

Two equal amounts are evidence to examine. An actual second seat for a passenger, a crate or an expensive dog might justify both charges. Here the keeper has checked the ferry's count, the single crossing and the original instruction. Locate the first incorrect event by its zero-based position. Review the entire affected portion before replacing it.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from living_wuxia.archives import Archive
from living_wuxia.twice_paid import twice_paid, landing

with TemporaryDirectory() as folder:
    a = Archive(Path(folder) / "ferry", "Rope stairs", rules="XVI")
    p = a.start(twice_paid())
    charges = [i for i, e in enumerate(p.events) if e[:4] == [
        "market", "pay", "traveller", "ferry"]]
    original, duplicate = charges
    assert p.events[original] == p.events[duplicate]
    q = a.correct(p, "count", "One passenger was charged twice.", duplicate, landing,
                  handover="The room costs eight. Does Brass want it?")
    c = q.session()
    assert c.markets.balance("traveller") == 19
    assert c.markets.balance("ferry") == 12
    assert c.atlas.position("traveller") == "far"
    assert c.reading("inlet") == 1080
    assert c.known("traveller") == p.session().known("traveller")
    assert a.load(0) == p
```

The correction starts from a detached copy just before the second charge. In that copy the boat is still at the near bank. The supplied `landing` function restores the crossing, the room offer and the boy's gossip. The new record contains one passage, one receipt and no fictitious refund. A changed departure, intervening injury or missed connection would need independent review.

If the traveller actually declined the room because of the bad count, restore that choice too. Keep the rejected account for audit and give the player the corrected amount. Leave the answer open.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from living_wuxia.archives import Archive
from living_wuxia.twice_paid import twice_paid, landing

with TemporaryDirectory() as folder:
    a = Archive(Path(folder) / "ferry", "Rope stairs", rules="XVI")
    p = a.start(twice_paid())
    wrong = a.apply(p, "bed", "Decline for lack of cash",
                    lambda c: c.tell("host", "bed", "Brass", "I've only seven."))
    first, extra = [i for i, e in enumerate(p.events) if e[:2] == ["market", "pay"]]
    revised = a.correct(wrong, "count", "Restore the disputed choice.", extra, landing)
    assert a.load(1).session().known("host", "bed")
    assert not revised.session().known("host", "bed")
    assert a.review()[-1] == (2, "count", "Restore the disputed choice.", extra)
```

A fresh decision may still be to decline the room. The roof is suspect. There is a warm stable. The player may have been waiting all evening for the chance to ask the dock boy about the wedding.

## XVI.19 · Two possible evenings

A longer account need not have priority over a shorter one. Make the alternatives explicit when the histories differ. In the red branch Tuo waits until the curtain comes down. In the main branch the answer comes quickly. Wren's memories differ even if their clocks eventually agree.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from living_wuxia.archives import Archive, compare_checkpoints
from living_wuxia.ash_case import ash_case, answer

with TemporaryDirectory() as folder:
    a = Archive(Path(folder) / "door", "Crane", rules="XVI")
    p = a.start(ash_case())
    red = a.fork(p, "red curtain")
    left = a.apply(p, "reply", "A quick reply", lambda c: answer(c, "I know the bird."))
    right = red.apply(red.load(), "wait", "Watch the curtain", lambda c: c.advance(3))
    difference = compare_checkpoints(left, right)
    assert difference.competing
    assert difference.shared == len(p.events)
    assert difference.right == ["advance", "3"]
    assert not right.session().known("actor", "answer")
```

The comparison is private. It reports the length of the common event sequence and the first differing event on each side. If one record simply ends earlier, that side has no further event. Compare handovers and rules separately, and confirm the intended branch before acting. A changed handover can require clarification even when both journals agree.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from living_wuxia.archives import Archive, compare_checkpoints
from living_wuxia.ash_case import ash_case

with TemporaryDirectory() as folder:
    a = Archive(Path(folder) / "door", "Crane", rules="XVI")
    p = a.start(ash_case())
    q = a.apply(p, "wait", "Three minutes", lambda c: c.advance(3))
    difference = compare_checkpoints(p, q)
    assert difference.left is None
    assert not difference.competing
    assert q.session().reading("stage") == 1276
```

A missing guide can leave plenty of useful evidence. Use the actual words still present. If the exchange itself is gone, ask for the last line or authorisation to reconstruct that specific gap. Keep money, possession and time intact.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from living_wuxia.archives import Archive
from living_wuxia.ash_case import ash_case

with TemporaryDirectory() as folder:
    a = Archive(Path(folder) / "door", "Crane", rules="XVI")
    p = a.start(ash_case())
    assert not p.handover
    assert "little bird" in p.session().known("visitor", "case")[-1].statement
    assert p.session().markets.ware("case").condition == "Sealed"
```

## An authorised handover

Use the current point and a fresh destination to transfer a single branch. The copy includes earlier revisions, discarded outcomes, private facts and request receipts for that branch. A separate alternative made after the fork stays behind. Send the matching rule texts and variations through the authorised channel too. The rules label lets the receiving keeper check the edition. It cannot reproduce the rulebooks.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from living_wuxia.archives import Archive
from living_wuxia.ash_case import ash_case

with TemporaryDirectory() as folder:
    home = Path(folder)
    a = Archive(home / "porch", "Crane", rules="XVI")
    p = a.start(ash_case(), revision=38, handover="A question at the door.")
    a.fork(p, "another winter")
    private_copy = a.transfer(p, home / "selected.db")
    assert private_copy.load() == p
    assert private_copy.load().require_handover() == "A question at the door."
```

Use only the agreed account for a player-facing reminder. Keep the private database separate. Owner-only permissions on a local POSIX file reduce accidental sharing. They provide no secrecy from a person allowed to read the file. If the medium is a single shared conversation, explain what has actually been preserved there before offering any further transfer.

```python
from living_wuxia.ash_case import ash_case

c = ash_case()
line = c.known("visitor", "case")[-1]
reminder = f"{line.source} — {line.statement}"
assert "recognise this crest" in reminder
assert "forged" not in reminder
```

There is no need for a technical receipt under the line. Wren can simply wait, thumbnail against the lid.

### Take the matching rules too

For a full private handover, select the directory containing the original text and the complete numbered run of chapters for this campaign. Confirm that it holds the intended edition. A missing chapter between two others is detectable. Only a keeper who knows the edition can tell whether the last chapter is missing. Write the practical variations in full and use the session's established preferences for speech, scene presentation and interruption.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from living_wuxia.archives import Archive
from living_wuxia.ash_case import ash_case

with TemporaryDirectory() as folder:
    home = Path(folder)
    a = Archive(home / "porch", "Crane", rules="Living Wuxia through XVI")
    p = a.start(ash_case(), revision=38, handover=(
        "Tuo is outside the theatre. Wren still holds the sealed case. "
        "Use the last account about the case for the exact question. No reply yet."))
    book = home / "third-winter"
    copy = a.transfer_book(p, book, rules_dir="rules",
                           variations=("Keep my dialogue verbatim.", "Use short panels."))
    guide = json.loads((book / "handover.json").read_text(encoding="utf-8"))
    assert guide["stamp"] == copy.load().stamp
    assert copy.load() == p
    assert (book / "rules" / "core.txt").read_bytes() == Path("rules/core.txt").read_bytes()
```

The selected branch travels in `campaign.db`. The `rules` directory contains byte-for-byte copies. The final `handover.json` holds the campaign, branch, edition, rule filenames, variations, guide, revision and stamp. A missing guide means the export is incomplete. The stamp identifies that point in the archive. If the receiving archive has since moved on, inspect the more recent events before using the guide. Preserve both histories when another copy has taken a different course.
