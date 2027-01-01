"""A retained branch must produce the same private journal and public scene as cold play."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from fractions import Fraction
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from living_wuxia import Archive, Chronicle, new_campaign, open_book
from living_wuxia.pine_pass import pine_pass
from living_wuxia.wayfarer_lands import HOME


RULES = Path(__file__).resolve().parents[1] / "rules"


def crown():
    return new_campaign(origin="crown", choices=dict(
        people="eel", standing="merchant", coins=20, training="adept"), seed=4)


class RuntimeTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.a = self.reopen()

    def reopen(self):
        return Archive(self.folder / "life.db", "Basin", rules="Scale IX")

    def compare(self, point):
        self.assertEqual(self.a.load(), point)
        self.assertEqual(self.reopen().load(), point)
        rebuilt = point.session()
        self.assertEqual(point.journal, rebuilt.dumps())
        for session in (self.a._head.verifier, self.a._head.live):
            if session is not None:
                self.assertEqual(session.dumps(), rebuilt.dumps())
                self.assertEqual(session.panels.folio(), rebuilt.panels.folio())
                self.assertEqual(session.continuity.player(), rebuilt.continuity.player())
                self.assertEqual(session.continuity.keeper(), rebuilt.continuity.keeper())

    def test_uninterrupted_path_uses_only_the_new_events_and_replays_once(self):
        first = self.a.start(crown())
        point = self.a.play(first, "bell", "remember", key="Work", after=Fraction(1, 2)).point
        steps = (
            ("journey", dict(way="guard")), ("continue", {}),
            ("dismiss", dict(key="Work")), ("journey", dict(way="practice", option="pulse")),
            ("journey", dict(way="low", seed="kelp", carry=(("kit", 2),))),
            ("journey", dict(way="wild")), ("journey", dict(way="survey")),
            ("journey", dict(way="meditate")), ("journey", dict(way="town")),
            ("journey", dict(way="rest")), ("journey", dict(way="city")),
            ("journey", dict(way="streets")), ("journey", dict(way="inn")),
        )
        with patch("living_wuxia.turn_checks.randbelow", return_value=12) as roll:
            for i, (action, options) in enumerate(steps):
                with patch.object(Chronicle, "loads", side_effect=AssertionError("full replay")), \
                        patch.object(Chronicle, "_from_data", side_effect=AssertionError("cold read")):
                    result = self.a.play(point, f"step/{i}", action, **options)
                point = result.point
                self.assertFalse(result.repeated)
                self.assertIn(point.session().scenes.resume().render(), result.text)
                self.compare(point)
                if i == 0:
                    self.assertEqual(point.session().intervals.current().elapsed, Fraction(1, 2))
            roll.assert_called_once_with(20)
        self.assertEqual(json.loads(point.journal)["format"], "lw-47")
        self.assertEqual(self.a.load(0), first)
        self.assertNotIn("CHANGES", repr(result))

    def test_random_retries_and_old_receipts_cannot_spend_or_draw_twice(self):
        start = self.a.start(crown())
        with patch("living_wuxia.turn_checks.randbelow", return_value=6) as draw:
            tried = self.a.play(start, "work", "journey", way="practice")
            after = self.a.play(tried.point, "road", "journey", way="rest")
            repeat = self.a.play(start, "work", "journey", way="practice")
            self.assertTrue(repeat.repeated)
            self.assertEqual(repeat.point, after.point)
            self.assertEqual(repeat.text, after.point.session().scenes.resume().render())
            draw.assert_called_once_with(20)
        for before, key in ((start, "stale"), (after.point, "work")):
            with self.assertRaises(ValueError):
                self.a.play(before, key, "journey", way="guard")
        self.compare(after.point)

    def test_pine_pass_and_quoted_words_survive_retries_and_format_changes(self):
        point = self.a.start(pine_pass())
        words = 'Which pair? 雪\n  "events": [\n  ]\n}\n'
        for action, options in (
                ("reply", dict(decision="ask", words=words)),
                ("clarify", dict(words="The wedding seals.")),
                ("reply", dict(decision="accept", words="For those two.", advance=True))):
            result = self.a.play(point, f"reply/{point.revision}", action, **options)
            point = result.point
            self.compare(point)
        self.assertIn(words, [a.statement for a in point.session().known("qiu")])
        self.assertEqual(point.session().scenes.resume().clock, "06:23")

    def test_version_47_handover_keeps_the_same_scale_edition_and_resume(self):
        first = self.a.start(crown())
        point = self.a.play(first, "draw", "journey", way="practice", handover="Keep the beat.").point
        self.assertIn('"lw-47"', point.journal)
        folder = self.folder / "book"
        self.a.transfer_book(point, folder, rules_dir=RULES)
        recovered = open_book(folder, rules_dir=RULES)
        self.assertEqual(recovered, point)
        self.assertEqual(recovered.session().panels.folio(), point.session().panels.folio())
        with self.assertRaises(ValueError):
            open_book(folder, rules_dir=RULES, through=25)

    def test_all_origins_match_plain_play_including_foreign_edition_rejection(self):
        for origin in HOME:
            book = Archive(self.folder / origin, origin, rules="IX")
            c = new_campaign(origin=origin, seed=4)
            before = book.start(c, revision=38)
            for way in ("rest", "guard", "low"):
                options = dict(seed="cane") if way == "low" else {}
                mark = c.panels.mark()
                c.exploration.go(way, **options)
                result = book.play(before, way, "journey", way=way, **options)
                self.assertEqual(result.point.journal, c.dumps())
                self.assertEqual(result.text, c.panels.present(mark))
                before = result.point
            with self.assertRaises(ValueError):
                Archive(book.path, origin, rules="VIII").play(before, "i", "journey", way="rest")

    def test_a_callback_cannot_retain_either_of_the_running_sessions(self):
        start = self.a.start(crown())
        first = self.a.play(start, "practice", "journey", way="practice").point
        leaked = []

        def scene(c):
            leaked.append(c)
            c.establish("sluice", "keeper only")
            c.scenes.pause("player", "Wind in the reeds.", location="Gate")

        point = self.a.apply(first, "new", "Resolve the gate", scene)
        leaked[0].tell("player", "sluice", "Leak", "keeper only")
        result = self.a.play(point, "rest", "journey", way="rest")
        self.assertNotIn("keeper only", result.text)
        self.assertFalse(result.point.session().known("player", "sluice"))
        self.compare(result.point)

    def test_concurrent_keepers_one_receipt_and_external_head_advance(self):
        first = self.a.start(crown())
        before = self.a.play(first, "rest", "journey", way="rest").point
        with ThreadPoolExecutor(max_workers=2) as workers:
            results = list(workers.map(
                lambda a: a.play(before, "guard", "journey", way="guard"), (self.a, self.reopen())))
        self.assertEqual(results[0].point, results[1].point)
        self.assertEqual(sum(r.repeated for r in results), 1)
        current = results[0].point
        external = self.reopen().play(current, "outer", "journey", way="rest")
        with self.assertRaisesRegex(ValueError, "newer changes"):
            self.a.play(current, "stale", "journey", way="rest")
        final = self.a.play(external.point, "last", "journey", way="guard")
        self.assertEqual(final.point.revision, 4)
        self.compare(final.point)

    def test_earlier_segment_tamper_invalidates_even_an_unchanged_head_stamp(self):
        before = self.a.start(crown())
        point = self.a.play(before, "first", "journey", way="rest").point
        with closing(sqlite3.connect(self.a.path)) as db, db:
            db.execute("UPDATE history SET tail = ? WHERE revision = 0",
                       (json.dumps(dict(format="unknown", events=list(before.events))),))
        with self.assertRaises(ValueError):
            self.a.load()
        with self.assertRaises(ValueError):
            self.a.play(point, "more", "journey", way="rest")

    def test_failure_after_branch_generation_leaves_no_ghost_territory(self):
        start = self.a.start(crown())
        point = self.a.play(start, "rest", "journey", way="rest").point
        with self.assertRaises(ValueError):
            self.a.play(point, "road", "journey", way="low", seed="mist",
                        carry=(("kit", 2000),))
        self.assertEqual(self.a.load(), point)
        after = self.a.play(point, "road", "journey", way="low", seed="beech")
        self.assertEqual(len(after.point.session().exploration.history()), 1)
        self.compare(after.point)

    def test_empty_append_revised_prefix_and_untrusted_callback(self):
        empty = self.a.start(Chronicle())
        first = self.a.apply(empty, "clock", "Add first clock", lambda c: c.add_world("sky"))
        self.assertEqual(first.journal, first.session().dumps())
        same = self.a.apply(first, "nothing", "One decision, no additions", lambda c: None)
        self.assertEqual(same.journal, first.journal)
        with self.assertRaises(ValueError):
            self.a.apply(same, "alter", "Rewrite earlier time", lambda c: c._journal[0].append(2))
        self.assertEqual(self.reopen().load(), same)
        fixed = self.a.correct(same, "fix", "Different world", 0, lambda c: c.add_world("reed"))
        self.assertEqual(fixed.session().reading("reed"), 0)
        self.assertEqual(self.a.load(first.revision), first)

    def test_rates_snapshot_changes_at_every_descendant_and_not_the_sibling(self):
        c = Chronicle()
        c.add_world("reed", 2)
        c.add_world("nest", 3, parent="reed")
        c.add_world("river", 5, parent="nest")
        c.add_world("mountain")
        old = c._rates()
        c.advance(2)
        c.change_rate("nest", Fraction(1, 8), "Winter")
        c.advance(4)
        self.assertEqual(old["river"], 30)
        self.assertEqual(c.reading("river"), 65)
        self.assertEqual(c.ratio("mountain", "river"), Fraction(5, 4))
        c._rates().clear()
        self.assertEqual(Chronicle.loads(c.dumps())._rates(), c._rates())

    def test_retry_after_unframed_ruling_returns_head_without_inventing_a_scene(self):
        origin = self.a.start(crown())
        step = self.a.play(origin, "road", "journey", way="rest")
        pending = self.a.apply(step.point, "late", "Time passes", lambda c: c.advance(2))
        retry = self.a.play(origin, "road", "journey", way="rest")
        self.assertTrue(retry.repeated)
        self.assertEqual(retry.text, "")
        self.assertEqual(retry.point, pending)

    def test_unsupported_action_and_invalid_append_are_not_partially_committed(self):
        start = self.a.start(crown())
        point = self.a.play(start, "one", "journey", way="rest").point
        with self.assertRaises(ValueError):
            self.a.play(point, "action", "not-a-method")
        self.assertEqual(self.a.load(), point)

        def bad(c):
            c.advance(9)
            c._journal.append(["unknown operation"])

        with self.assertRaises(ValueError):
            self.a.apply(point, "broken", "Discard this operation", bad)
        self.assertEqual(self.a.load(), point)
        next_turn = self.a.play(point, "action", "journey", way="rest")
        self.assertEqual(next_turn.point.revision, point.revision + 1)
        self.compare(next_turn.point)
