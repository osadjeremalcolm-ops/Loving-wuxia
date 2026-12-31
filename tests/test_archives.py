"""XVI.13–15, 19. Persistence, recovery, corrections and competing continuations."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
import json
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from living_wuxia.archives import Archive, compare_checkpoints
from living_wuxia.ash_case import answer, ash_case
from living_wuxia.twice_paid import landing, twice_paid


def speak(c):
    answer(c, "Yes, from the theatre.")


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "crane #3 ?.db"
        self.a = Archive(self.path, "Black Crane", rules="XVI, third winter")
        self.before = self.a.start(ash_case(), revision=38, handover="Wren holds the crest.")

    def test_reading_is_exact_private_and_never_an_answer(self):
        cp = self.a.load()
        self.assertEqual(cp, self.before)
        if os.name == "posix":
            self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
        c = cp.session()
        self.assertEqual(c.reading("stage"), 1273)
        self.assertFalse(c.known("actor", "answer"))
        self.assertEqual(cp.require_handover(), "Wren holds the crest.")
        self.assertNotIn("Wren", repr(cp))
        self.assertNotIn("forged", repr(cp))
        speak(c)
        c.advance(20)
        self.assertEqual(self.a.load(), self.before)
        self.assertFalse(cp.session().known("actor", "answer"))

    def test_copy_cannot_open_under_another_identity_or_rules(self):
        for campaign, rules, branch in (("Blue Crane", self.a.rules, "main"),
                                        (self.a.campaign, "Other rules", "main"),
                                        (self.a.campaign, self.a.rules, "red")):
            wrong = Archive(self.path, campaign, rules=rules, branch=branch)
            with self.assertRaises(ValueError):
                wrong.load()
            with self.assertRaises(ValueError):
                wrong.apply(self.before, "speak", "Answer", speak)
        with self.assertRaises(FileExistsError):
            self.a.start(ash_case())
        self.assertEqual(self.a.load(), self.before)

    def test_missing_revision_is_not_the_nearest_record(self):
        for index in (37, 39, True, -1, 38.0):
            with self.assertRaises(ValueError):
                self.a.load(index)
        other = Archive(self.path.parent / "absent", self.a.campaign, rules=self.a.rules)
        with self.assertRaises(sqlite3.OperationalError):
            other.load()
        self.assertFalse(other.path.exists())

    def test_retried_words_with_old_or_current_point(self):
        after = self.a.apply(self.before, "question", "Reply", speak)
        self.assertEqual(after.revision, 39)
        for start in (self.before, after):
            self.assertEqual(self.a.apply(start, "question", "Reply", self.fail), after)
        with self.assertRaises(ValueError):
            self.a.apply(after, "question", "Buy the case", self.fail)
        with self.assertRaises(ValueError):
            self.a.apply(after, "question", "Reply", self.fail, handover="Changed")
        c = after.session()
        self.assertEqual(len(c.known("actor", "answer")), 1)
        self.assertEqual(c.markets.ware("case").holder, "actor")
        self.assertEqual(c.markets.ware("case").condition, "Sealed")
        self.assertEqual(self.a.load(38), self.before)
        self.assertFalse(c.known("visitor", "crest"))
        self.assertFalse(after.handover)
        with self.assertRaises(ValueError):
            after.require_handover()

    def test_retries_preserve_later_changes_and_stale_edits_stop(self):
        first = self.a.apply(self.before, "speak", "Reply", speak)
        latest = self.a.apply(first, "leave", "Wait", lambda c: c.advance(4))
        with self.assertRaises(ValueError):
            self.a.apply(first, "other", "A stale command", self.fail)
        self.assertEqual(self.a.apply(self.before, "speak", "Reply", self.fail), latest)
        self.assertEqual(self.a.load().session().reading("stage"), 1277)

    def test_conflicting_start_cannot_reuse_the_same_request(self):
        latest = self.a.apply(self.before, "speak", "Reply", speak)
        for cp in (replace(self.before, branch="west"), replace(latest, stamp="other"),
                   replace(self.before, handover="It was opened"), replace(latest, rules="I")):
            with self.assertRaises(ValueError):
                self.a.apply(cp, "speak", "Reply", self.fail)
        self.assertEqual(self.a.load(), latest)

    def test_failed_resolution_rolls_back_every_owner(self):
        def failure(c):
            speak(c)
            c.advance(10)
            c.markets.pay("visitor", "actor", 20, "An unaffordable offer.")

        with self.assertRaises(ValueError):
            self.a.apply(self.before, "reply", "Answer", failure)
        self.assertEqual(self.a.load(), self.before)
        self.assertEqual(len(self.a.review()), 1)
        self.assertEqual(self.a.apply(self.before, "reply", "Answer", speak).revision, 39)

    def test_concurrent_delivery_once(self):
        def deliver(_):
            return self.a.apply(self.before, "reply", "Answer", speak)

        with ThreadPoolExecutor(max_workers=2) as pool:
            first, second = pool.map(deliver, range(2))
        self.assertEqual(first, second)
        self.assertEqual(len(first.session().known("actor", "answer")), 1)
        self.assertEqual(len(self.a.review()), 2)

    def test_branches_recover_the_first_conflicting_event(self):
        red = self.a.fork(self.before, "red")
        first = self.a.apply(self.before, "reply", "Answer", speak)
        second = red.apply(red.load(), "reply", "Wait", lambda c: c.advance(9))
        longer = red.apply(second, "later", "Later", speak)
        difference = compare_checkpoints(first, longer)
        self.assertTrue(difference.competing)
        self.assertEqual(difference.shared, len(self.before.events))
        self.assertEqual(difference.right, ["advance", "9"])
        self.assertEqual(self.a.load(), first)
        self.assertFalse(compare_checkpoints(second, longer).competing)
        self.assertIsNone(compare_checkpoints(second, longer).left)
        self.assertIsNone(compare_checkpoints(longer, longer).right)
        with self.assertRaises(ValueError):
            self.a.fork(self.before, "red")
        with self.assertRaises(ValueError):
            red.fork(first, "blue")
        with self.assertRaises(ValueError):
            compare_checkpoints(first, replace(first, campaign="Other"))

    def test_transfer_carries_receipts_and_only_the_selected_branch(self):
        first = self.a.apply(self.before, "reply", "Answer", speak)
        red = self.a.fork(first, "red")
        self.a.apply(first, "stay", "Wait", lambda c: c.advance(5))
        other_path = self.path.parent / "transfer.db"
        with self.assertRaises(ValueError):
            self.a.transfer(first, other_path)
        self.assertFalse(other_path.exists())
        copy = red.transfer(red.load(), other_path)
        self.assertEqual(copy.load(), red.load())
        self.assertEqual(red.review(), copy.review())
        self.assertEqual(copy.load(38).journal, self.before.journal)
        self.assertEqual(copy.apply(copy.load(), "reply", "Answer", self.fail), red.load())
        with self.assertRaises(ValueError):
            Archive(other_path, self.a.campaign, rules=self.a.rules).load()
        with self.assertRaises(FileExistsError):
            red.transfer(red.load(), other_path)

    def test_whole_edition_preserves_text_and_marked_variations(self):
        pages = self.path.parent / "rules"
        pages.mkdir()
        files = {"core.txt": b"Original\r\n", "phase-01.txt": "雪".encode(),
                 "phase-02.txt": b"Second edition\n"}
        for name, raw in files.items():
            (pages / name).write_bytes(raw)
        (pages / "unrelated.txt").write_text("Another campaign")
        to = self.path.parent / "winter"
        copy = self.a.transfer_book(self.before, to, rules_dir=pages, variations=("No guessing.",))
        self.assertEqual(copy.load(), self.before)
        index = json.loads((to / "handover.json").read_text())
        self.assertEqual(index["revision"], 38)
        self.assertEqual(index["rules"], self.a.rules)
        self.assertEqual(index["variations"], ["No guessing."])
        self.assertEqual(index["handover"], self.before.handover)
        self.assertEqual(index["files"], list(files))
        self.assertEqual({p.name: p.read_bytes() for p in (to / "rules").iterdir()}, files)
        if os.name == "posix":
            self.assertEqual(to.stat().st_mode & 0o777, 0o700)
            for child in to.rglob("*"):
                self.assertEqual(child.stat().st_mode & 0o077, 0)
        with self.assertRaises(FileExistsError):
            self.a.transfer_book(self.before, to, rules_dir=pages)

    def test_incomplete_edition_or_stale_guide_cannot_publish_a_book(self):
        pages = self.path.parent / "rules"
        pages.mkdir()
        (pages / "core.txt").write_text("Original")
        (pages / "phase-02.txt").write_text("Second chapter")
        to = self.path.parent / "winter"
        with self.assertRaises(ValueError):
            self.a.transfer_book(self.before, to, rules_dir=pages)
        (pages / "phase-01.txt").write_text("First chapter")
        latest = self.a.apply(self.before, "reply", "Answer", speak)
        for point in (self.before, latest):
            with self.assertRaises(ValueError):
                self.a.transfer_book(point, to, rules_dir=pages)
        self.assertFalse(to.exists())

    def test_truncated_head_cannot_silently_restore_an_old_branch(self):
        first = self.a.apply(self.before, "reply", "Answer", speak)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("DELETE FROM history WHERE revision=?", (first.revision,))
        with self.assertRaises(ValueError):
            self.a.load()
        self.assertEqual(self.a.load(38), self.before)

    def test_failed_replay_and_missing_segments(self):
        first = self.a.apply(self.before, "reply", "Answer", speak)
        last = self.a.apply(first, "later", "Later", lambda c: c.advance(9))
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("DELETE FROM history WHERE revision=?", (first.revision,))
        with self.assertRaises(ValueError):
            self.a.load(last.revision)
        self.assertEqual(self.a.load(38), self.before)
        with self.assertRaises(ValueError):
            self.a.load()


class CorrectionTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.archive = Archive(Path(folder.name) / "fare", "Fare", rules="XVI")
        self.before = self.archive.start(twice_paid())
        self.first, self.duplicate = [
            i for i, e in enumerate(self.before.events) if e[:2] == ["market", "pay"]]

    def test_restore_fare_without_refund_or_additional_crossing(self):
        new = self.archive.correct(self.before, "repair", "One seat, two entries",
                                   self.duplicate, landing, handover="Offer the bed again.")
        old, c = self.before.session(), new.session()
        self.assertEqual(old.markets.balance("traveller"), 7)
        self.assertEqual(c.markets.balance("traveller"), 19)
        self.assertEqual(c.markets.balance("ferry"), 12)
        self.assertEqual(len(c.markets.entries("ferry")), 1)
        self.assertEqual(c.reading("inlet"), old.reading("inlet"))
        self.assertEqual(c.atlas.position("traveller"), "far")
        self.assertEqual(old.known("traveller"), c.known("traveller"))
        self.assertEqual(self.archive.load(0), self.before)
        self.assertEqual(self.archive.review()[-1][-1], self.duplicate)
        self.assertEqual(new.events, self.before.events[:self.duplicate] +
                         self.before.events[self.duplicate + 1:])
        self.assertEqual(self.archive.correct(new, "repair", "One seat, two entries",
                                              self.duplicate, self.fail,
                                              handover="Offer the bed again."), new)

    def test_reopen_an_affected_choice_and_preserve_discarded_history(self):
        old = self.archive.apply(
            self.before, "decline", "Decline the room",
            lambda c: c.tell("host", "bed", "Brass", "Seven is all I have."))
        new = self.archive.correct(old, "repair", "Duplicated fare", self.duplicate, landing)
        self.assertTrue(self.archive.load(1).session().known("host", "bed"))
        self.assertFalse(new.session().known("host", "bed"))
        self.assertEqual(self.archive.apply(old, "decline", "Decline the room", self.fail), new)
        self.assertTrue(new.session().known("traveller", "room"))

    def test_bad_boundary_does_not_damage_a_branch(self):
        for index in (-1, False, len(self.before.events), 3.5):
            with self.assertRaises(ValueError):
                self.archive.correct(self.before, "repair", "Wrong boundary", index, self.fail)
        self.assertEqual(self.archive.load(), self.before)
