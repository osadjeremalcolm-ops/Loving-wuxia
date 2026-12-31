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
import re
import sqlite3
from uuid import uuid4

from .chronicle import Chronicle, _unique_fields
from .geography import label
from .harvest import _count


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


def _restore(version, events):
    return Chronicle.loads(json.dumps({"format": version, "events": events}))


class Archive:
    """One campaign per file. Branches share a rule edition and no live state."""

    def __init__(self, path, campaign, *, rules, branch="main"):
        self.path = Path(path).absolute()
        self.campaign, self.rules, self.branch = map(label, (campaign, rules, branch))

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

    def _read(self, db, revision=None):
        row = db.execute("SELECT revision FROM heads WHERE branch=?", (self.branch,)).fetchone()
        if row is None:
            raise ValueError("no such branch")
        if revision is None:
            revision = row[0]
        if _count(revision, zero=True) > row[0]:
            raise ValueError("no such revision")
        rows = db.execute(
            "SELECT revision, stamp, handover, correction, retained, tail FROM history "
            "WHERE branch=? AND revision<=? ORDER BY revision", (self.branch, revision))
        events, previous = [], None
        for number, stamp, guide, first, kept, raw in rows:
            if previous is not None and number != previous + 1:
                raise ValueError("a revision is missing")
            if first is not None and (first != kept or not 0 <= first < len(events)):
                raise ValueError("missing correction boundary")
            if first is None and kept != len(events):
                raise ValueError("missing or incompatible earlier events")
            part = json.loads(raw, object_pairs_hook=_unique_fields)
            if (not isinstance(part, dict) or set(part) != {"format", "events"}
                    or not isinstance(part["events"], list)):
                raise ValueError("incomplete journal segment")
            events[kept:] = part["events"]
            previous = number
        if previous != revision:
            raise ValueError("no such branch or revision")
        journal = _restore(part["format"], events).dumps()
        if json.loads(journal)["events"] != events:
            raise ValueError("the restored journal differs from its record")
        return Checkpoint(self.campaign, self.rules, self.branch, previous,
                          label(stamp), _guide(guide), journal)

    def load(self, revision=None) -> Checkpoint:
        with self._transaction() as db:
            return self._read(db, revision)

    def _append(self, db, c, revision, key, instruction, guide, kept, first):
        raw = c.dumps()
        data = json.loads(raw)
        data["events"] = data["events"][kept:]
        db.execute("INSERT INTO history VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                   (self.branch, revision, uuid4().hex, key, instruction, guide,
                    first, kept, json.dumps(data, ensure_ascii=False)))
        db.execute("INSERT OR REPLACE INTO heads VALUES (?, ?)", (self.branch, revision))
        recorded = self._read(db, revision)
        if recorded.journal != raw:
            raise ValueError("the resulting journal did not round-trip")
        return recorded

    def start(self, c: Chronicle, *, revision=0, handover="") -> Checkpoint:
        """Create a private file exclusively. Import the exact saved point once."""
        revision, guide = _count(revision, zero=True), _guide(handover)
        if not isinstance(c, Chronicle) or Chronicle.loads(c.dumps()).dumps() != c.dumps():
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

    def _commit(self, before, key, instruction, action, handover, first):
        key, instruction, handover = label(key), label(instruction), _guide(handover)
        with self._transaction(write=True) as db:
            current = self._read(db)
            if current != before and self._read(db, before.revision) != before:
                raise ValueError("the starting record is from another history")
            prior = db.execute(
                "SELECT instruction, handover, correction FROM history WHERE branch=? AND request=?",
                (self.branch, key)).fetchone()
            if prior is not None:
                if prior != (instruction, handover, first):
                    raise ValueError("request key already used for a different change")
                return current
            if current != before:
                raise ValueError("newer changes exist, recover the present decision")
            data = json.loads(current.journal)
            kept = len(data["events"])
            if first is not None:
                if first >= kept:
                    raise ValueError("identify the first incorrect event")
                kept = first
            c = _restore(data["format"], data["events"][:kept])
            action(c)
            return self._append(db, c, current.revision + 1, key, instruction,
                                handover, kept, first)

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
        phases = []
        for path in source.glob("phase-*.txt"):
            match = re.fullmatch(r"phase-([0-9]+)\.txt", path.name)
            if match:
                phases.append((int(match[1]), path))
        phases.sort()
        if not phases or any(i != n for i, (n, _) in enumerate(phases, 1)):
            raise ValueError("supply one complete numbered sequence of phase texts")
        texts = {}
        for path in [source / "core.txt", *(p for _, p in phases)]:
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
    For an earlier book explicitly select its last chapter. Verify every
    page of that edition against the unchanged local originals.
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
    names = ["core.txt"] + sorted(p.name for p in edition.glob("phase-*.txt"))
    if through is not None:
        if _count(through) >= len(names):
            raise ValueError("the requested edition is unavailable")
        names = names[:through + 1]
    if (len(names) < 2 or data["files"] != names
            or sorted(p.name for p in (folder / "rules").glob("phase-*.txt")) != names[1:]
            or names[1:] != [f"phase-{n:02}.txt" for n in range(1, len(names))]):
        raise ValueError("recover the matching edition before continuing")
    for name in names:
        page = folder / "rules" / name
        if page.is_symlink() or page.read_bytes() != (edition / name).read_bytes():
            raise ValueError("the transferred rules differ from this edition")
    archive = Archive(folder / "campaign.db", data["campaign"], rules=data["rules"],
                      branch=data["branch"])
    point = archive.load()
    if through is not None and int(json.loads(point.journal)["format"].split("-")[1]) > through:
        raise ValueError("journal contains events from a later edition")
    if (point.revision != data["revision"] or point.stamp != data["stamp"]
            or point.require_handover() != data["handover"]):
        raise ValueError("reconcile the handover and current revision")
    return point
