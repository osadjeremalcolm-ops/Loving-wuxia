"""XVI.13–15 and 19. Private, revisioned campaign journals for a local keeper.

The existing Chronicle remains the sole interpreter of events. A transaction
appends only the new portion of its journal. Corrections retain a known prefix
and explicitly rebuild the affected history. Earlier revisions remain readable.
"""

from contextlib import closing, contextmanager
from dataclasses import dataclass, field
import json
import os
from pathlib import Path
import sqlite3
from uuid import uuid4

from .chronicle import Chronicle, _journal_text, _unique_fields, _VERSIONS
from .runtime import Playback, execute, instruction
from .geography import label
from .harvest import _count
from .rulebook import _edition_files


@dataclass(frozen=True, slots=True)
class Checkpoint:
    """Identity, an optional private guide and the complete canonical journal."""

    campaign: str
    rules: str
    branch: str
    revision: int
    stamp: str
    handover: str = field(repr=False)
    journal: str = field(repr=False)

    def session(self) -> Chronicle:
        """A detached working copy. Reading or changing it cannot alter this save."""
        return Chronicle.loads(self.journal)

    @property
    def events(self):
        """Private event sequence, with zero-based positions for review."""
        return tuple(json.loads(self.journal)["events"])

    def require_handover(self):
        if not self.handover:
            raise ValueError("recover the missing handover or use the recorded scene")
        return self.handover


@dataclass(frozen=True, slots=True)
class Divergence:
    """A missing side means its journal ends immediately after the shared events."""

    shared: int
    left: list | None = field(repr=False)
    right: list | None = field(repr=False)

    @property
    def competing(self):
        return self.left is not None and self.right is not None


def compare_checkpoints(left: Checkpoint, right: Checkpoint) -> Divergence:
    """Compare actual events. Neither a longer record nor a later copy wins."""
    if (left.campaign, left.rules) != (right.campaign, right.rules):
        raise ValueError("different campaigns or rule editions")
    a, b = left.events, right.events
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return Divergence(i, x, y)
    n = min(len(a), len(b))
    return Divergence(n, a[n] if n < len(a) else None, b[n] if n < len(b) else None)


_HISTORY = """
CREATE TABLE history (
    branch TEXT NOT NULL, revision INTEGER NOT NULL, stamp TEXT NOT NULL,
    request TEXT, instruction TEXT NOT NULL, handover TEXT NOT NULL,
    correction INTEGER, retained INTEGER NOT NULL, tail TEXT NOT NULL,
    PRIMARY KEY(branch, revision), UNIQUE(branch, request)
)
"""


def _guide(text):
    return "" if text == "" else label(text)


@dataclass(frozen=True, slots=True, repr=False)
class _Head:
    """One exact SQLite snapshot. Never shared between archives or given to callbacks."""

    rows: tuple
    point: Checkpoint
    verifier: Chronicle
    version: int
    live: Chronicle | None = None


def _continued(journal, tail, kept):
    """Join canonical array interiors. Only the new records need pretty-printing.

    Both envelopes come from _journal_text. Literal newlines in a player's words
    are escaped by JSON, so they cannot introduce either structural boundary.
    """
    if not tail["events"]:
        return journal
    addition = _journal_text(tail)
    if not kept:
        return addition
    opening, closing = '\n  "events": [', '\n  ]\n}\n'
    header, sep, new = addition.partition(opening)
    _, old_sep, old = journal.partition(opening)
    if not (sep and old_sep and old.endswith(closing) and new.endswith(closing)):
        raise ValueError("invalid checkpoint envelope")
    return header + sep + old.removesuffix(closing) + "," + new


class Archive:
    """One campaign per file. Branches share a rule edition and no live state."""

    def __init__(self, path, campaign, *, rules, branch="main"):
        self.path = Path(path).absolute()
        self.campaign, self.rules, self.branch = map(label, (campaign, rules, branch))
        self._head = None

    @contextmanager
    def _transaction(self, *, create=False, write=False):
        if create:
            os.close(os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
        mode = "rw" if create or write else "ro"
        with closing(sqlite3.connect(self.path.as_uri() + "?mode=" + mode, uri=True)) as db:
            with db:
                db.execute("BEGIN IMMEDIATE" if create or write else "BEGIN")
                if create:
                    db.execute("CREATE TABLE identity (campaign TEXT, rules TEXT)")
                    db.execute("INSERT INTO identity VALUES (?, ?)", (self.campaign, self.rules))
                    db.execute(_HISTORY)
                    db.execute("CREATE TABLE heads (branch TEXT PRIMARY KEY, revision INTEGER)")
                elif db.execute("SELECT * FROM identity").fetchall() != [(self.campaign, self.rules)]:
                    raise ValueError("check campaign and rule edition before resuming")
                yield db

    def _rows(self, db, revision=None):
        row = db.execute("SELECT revision FROM heads WHERE branch=?", (self.branch,)).fetchone()
        if row is None:
            raise ValueError("no such branch")
        if revision is None:
            revision = row[0]
        if _count(revision, zero=True) > row[0]:
            raise ValueError("no such revision")
        rows = tuple(db.execute(
            "SELECT revision, stamp, handover, correction, retained, tail, request, instruction "
            "FROM history WHERE branch=? AND revision<=? ORDER BY revision", (self.branch, revision)))
        if not rows or rows[-1][0] != revision:
            raise ValueError("no such branch or revision")
        return rows

    def _recover(self, rows):
        # A stamp alone cannot reveal a missing revision or a changed earlier segment.
        # Never return either live instance to a caller, even on an exact cache hit.
        head = self._head
        if (head is not None and head.rows == rows
                and (head.point.campaign, head.point.rules, head.point.branch)
                == (self.campaign, self.rules, self.branch)):
            return head
        events, previous = [], None
        for number, stamp, guide, first, kept, raw, _, _ in rows:
            if previous is not None and number != previous + 1:
                raise ValueError("a revision is missing")
            if first is not None and (first != kept or not 0 <= first < len(events)):
                raise ValueError("missing correction boundary")
            if first is None and kept != len(events):
                raise ValueError("missing or incompatible earlier events")
            part = json.loads(raw, object_pairs_hook=_unique_fields)
            if (not isinstance(part, dict) or set(part) != {"format", "events"}
                    or not isinstance(part["format"], str) or part["format"] not in _VERSIONS
                    or not isinstance(part["events"], list)):
                raise ValueError("incomplete journal segment")
            events[kept:] = part["events"]
            previous = number
        # Replay adapters may decode rational fields in their input dictionaries.
        # Keep the original wire values intact for the independent comparison.
        c = Chronicle.loads(_journal_text({"format": part["format"], "events": events},
                                          compact=True))
        journal = c.dumps()
        decoded = json.loads(journal)
        if decoded["events"] != events:
            raise ValueError("the restored journal differs from its record")
        point = Checkpoint(self.campaign, self.rules, self.branch, previous,
                           label(stamp), _guide(guide), journal)
        return _Head(rows, point, c, _VERSIONS[decoded["format"]])

    def _read(self, db, revision=None):
        return self._recover(self._rows(db, revision)).point

    def load(self, revision=None) -> Checkpoint:
        with self._transaction() as db:
            return self._read(db, revision)

    def _append(self, db, c, revision, key, instruction, guide, kept, first, *, base=None,
                playing=False):
        previous = base.version if base else 1
        if kept > len(c._journal):
            raise ValueError("the retained journal was shortened")
        part = c._segment(kept, previous=previous)
        # A correction can drop the only event using a later format.
        if first is not None:
            part["format"] = c._segment()["format"]
        raw = _journal_text(part, compact=True)
        stamp = uuid4().hex
        db.execute("INSERT INTO history VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                   (self.branch, revision, stamp, key, instruction, guide, first, kept, raw))
        db.execute("INSERT OR REPLACE INTO heads VALUES (?, ?)", (self.branch, revision))
        rows = self._rows(db)
        if rows[-1] != (revision, stamp, guide, first, kept, raw, key, instruction):
            raise ValueError("could not verify the written revision")
        if base is None:
            head = self._recover(rows)
        else:
            if rows[:-1] != base.rows or kept != len(base.verifier._journal):
                raise ValueError("earlier history changed during the turn")
            # Replay only the new wire events, against an independent verified state.
            verifier = base.verifier
            verifier._extend(json.loads(rows[-1][5], object_pairs_hook=_unique_fields))
            accepted = verifier._segment(kept, previous=previous)
            if _journal_text(accepted, compact=True) != raw:
                raise ValueError("the appended events did not round-trip")
            journal = _continued(base.point.journal, accepted, kept)
            point = Checkpoint(self.campaign, self.rules, self.branch, revision, stamp, guide, journal)
            head = _Head(rows, point, verifier, _VERSIONS[accepted["format"]], c if playing else None)
        # A free-form callback may have edited an earlier entry. Check the whole
        # journal and never reuse any object the callback could have retained.
        if not playing and head.point.journal != c.dumps():
            raise ValueError("the resulting journal did not round-trip")
        self._head = head
        return head.point

    def start(self, c: Chronicle, *, revision=0, handover="") -> Checkpoint:
        """Create a private file exclusively. Import the exact saved point once."""
        revision, guide = _count(revision, zero=True), _guide(handover)
        if not isinstance(c, Chronicle):
            raise ValueError("expected a complete, replayable chronicle")
        raw = c.dumps(compact=True)
        if Chronicle.loads(raw).dumps(compact=True) != raw:
            raise ValueError("expected a complete, replayable chronicle")
        with self._transaction(create=True) as db:
            return self._append(db, c, revision, None, "Opening record", guide, 0, None)

    def apply(self, before, key, instruction, action, *, handover="") -> Checkpoint:
        """Mutate only the supplied working copy. Retrying returns the current head."""
        return self._commit(before, key, instruction, action, handover, None)

    def correct(self, before, key, instruction, first, action, *, handover="") -> Checkpoint:
        """Start at the first disputed event. Re-enter only independently justified results."""
        first = _count(first, zero=True)
        return self._commit(before, key, instruction, action, handover, first)

    def play(self, before, request, action, *, handover="", **options) -> Playback:
        """Play one named engine action and return the verified point and player text."""
        words = instruction(action, options)
        return self._commit(before, request, words, None, handover, None, playing=True)

    def _commit(self, before, key, instruction, action, handover, first, *, playing=False):
        key, instruction, handover = label(key), label(instruction), _guide(handover)
        with self._transaction(write=True) as db:
            base = self._recover(self._rows(db))
            current = base.point
            if current != before and self._read(db, before.revision) != before:
                raise ValueError("the starting record is from another history")
            prior = db.execute(
                "SELECT instruction, handover, correction FROM history WHERE branch=? AND request=?",
                (self.branch, key)).fetchone()
            if prior is not None:
                if prior != (instruction, handover, first):
                    raise ValueError("request key already used for a different change")
                if playing:
                    try:
                        scene = base.verifier.scenes.resume()
                    except ValueError:
                        # A later free-form ruling may have left no displayable stop.
                        return Playback(current, "", repeated=True)
                    return Playback(current, scene.render(), repeated=True)
                return current
            if current != before:
                raise ValueError("newer changes exist, recover the present decision")
            # Only one writer can take these private states. Any failure discards
            # them. SQLite rolls back the write and the next request rebuilds.
            self._head = None
            kept = len(base.verifier._journal)
            if first is not None:
                if first >= kept:
                    raise ValueError("identify the first incorrect event")
                data = json.loads(current.journal)
                data["events"] = data["events"][:first]
                c = Chronicle._from_data(data)
                kept = first
            elif playing and base.live is not None:
                c = base.live
            else:
                c = current.session()
            if playing:
                mark = c.panels.mark()
                execute(c, instruction)
                text = c.panels.present(mark)
            else:
                action(c)
            point = self._append(db, c, current.revision + 1, key, instruction,
                                 handover, kept, first, base=base if first is None else None,
                                 playing=playing)
            if playing:
                return Playback(point, text)
            return point

    def review(self):
        """Keeper's audit of revisions, requests, reasons and correction boundaries."""
        with self._transaction() as db:
            self._read(db)
            return tuple(db.execute(
                "SELECT revision, request, instruction, correction FROM history "
                "WHERE branch=? ORDER BY revision", (self.branch,)))

    def fork(self, before: Checkpoint, name: str):
        """Copy an identified point and its earlier receipts to a fresh branch."""
        other = Archive(self.path, self.campaign, rules=self.rules, branch=name)
        with self._transaction(write=True) as db:
            if self._read(db, before.revision) != before:
                raise ValueError("check the branch point")
            if db.execute("SELECT 1 FROM history WHERE branch=?", (other.branch,)).fetchone():
                raise ValueError("choose a new branch name")
            db.execute("INSERT INTO history SELECT ?, revision, stamp, request, instruction, "
                       "handover, correction, retained, tail FROM history "
                       "WHERE branch=? AND revision<=?", (other.branch, self.branch, before.revision))
            db.execute("INSERT INTO heads VALUES (?, ?)", (other.branch, before.revision))
            if other._read(db).journal != before.journal:
                raise ValueError("branch copy failed verification")
        return other

    def transfer(self, before: Checkpoint, destination):
        """Export one current branch, including its history. The entire copy is private."""
        copy = Archive(destination, self.campaign, rules=self.rules, branch=self.branch)
        with self._transaction() as db:
            if self._read(db) != before:
                raise ValueError("check the current branch before transfer")
            rows = db.execute("SELECT * FROM history WHERE branch=?", (self.branch,))
            with copy._transaction(create=True) as out:
                out.executemany("INSERT INTO history VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)
                out.execute("INSERT INTO heads VALUES (?, ?)", (self.branch, before.revision))
                if copy._read(out) != before:
                    raise ValueError("incomplete transfer")
        return copy

    def transfer_book(self, before: Checkpoint, destination, *, rules_dir, variations=()):
        """Take one branch and the keeper's matching edition to a new private directory.

        Write the guide last. An interrupted export without it is incomplete.
        The guide identifies a specific revision, even if the copy later advances.
        """
        if self.load() != before:
            raise ValueError("check the current branch before transfer")
        guide = before.require_handover()
        if isinstance(variations, str):
            variations = (variations,)
        variations = tuple(variations)
        for change in variations:
            label(change)
        source, folder = Path(rules_dir), Path(destination)
        texts = {}
        for name in _edition_files(source):
            path = source / name
            if path.is_symlink() or not path.is_file():
                raise ValueError("supply the original rule files")
            raw = path.read_bytes()
            if not raw.decode("utf-8").strip():
                raise ValueError("empty rule file")
            texts[path.name] = raw

        def write(path, raw):
            with open(path, "xb", opener=lambda name, flags: os.open(name, flags, 0o600)) as f:
                f.write(raw)
            if path.read_bytes() != raw:
                raise ValueError("incomplete file in transfer")

        folder.mkdir(mode=0o700)
        copy = self.transfer(before, folder / "campaign.db")
        pages = folder / "rules"
        pages.mkdir(mode=0o700)
        for name, raw in texts.items():
            write(pages / name, raw)
        if copy.load() != before:
            raise ValueError("the copied revision has changed")
        manifest = dict(campaign=self.campaign, branch=self.branch, rules=self.rules,
                        revision=before.revision, stamp=before.stamp, handover=guide,
                        variations=variations, files=list(texts))
        write(folder / "handover.json", json.dumps(manifest, ensure_ascii=False, indent=2).encode())
        return copy


def open_book(folder, *, rules_dir, through=None) -> Checkpoint:
    """Read a sealed handover against the keeper's matching local edition.

    The transfer is an exact point in time. A later session edited in place
    needs a fresh guide, or explicit selection through Archive.load.
    For an earlier book explicitly select its last chapter. The original
    seventeen phases precede the scale references, so 17 selects the last
    pre-scale edition. Verify every page against the unchanged local originals.
    """
    folder, edition = Path(folder), Path(rules_dir)
    data = json.loads((folder / "handover.json").read_text(encoding="utf-8"),
                      object_pairs_hook=_unique_fields)
    expected = {"campaign", "branch", "rules", "revision", "stamp", "handover", "variations", "files"}
    if not isinstance(data, dict) or set(data) != expected:
        raise ValueError("the transfer guide is incomplete")
    if not isinstance(data["variations"], list):
        raise ValueError("check the local variations")
    for variation in data["variations"]:
        label(variation)
    _count(data["revision"], zero=True)
    names = _edition_files(edition, through=through)
    pages = folder / "rules"
    if (data["files"] != names or pages.is_symlink() or not pages.is_dir()
            or {p.name for p in pages.iterdir()} != set(names)):
        raise ValueError("recover the matching edition before continuing")
    for name in names:
        page, original = pages / name, edition / name
        if (page.is_symlink() or not page.is_file() or original.is_symlink()
                or not original.is_file() or page.read_bytes() != original.read_bytes()):
            raise ValueError("the transferred rules differ from this edition")
    archive = Archive(folder / "campaign.db", data["campaign"], rules=data["rules"],
                      branch=data["branch"])
    point = archive.load()
    # Simulation, campaign creation and procedural exploration use the Scale IX edition.
    version = int(json.loads(point.journal)["format"].split("-")[1])
    required_edition = min(version, 26)
    if required_edition >= len(names):
        raise ValueError("journal contains events from a later edition")
    if (point.revision != data["revision"] or point.stamp != data["stamp"]
            or point.require_handover() != data["handover"]):
        raise ValueError("reconcile the handover and current revision")
    return point
