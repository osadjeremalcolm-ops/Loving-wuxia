"""Resume under one point of view. A handover and every earlier edition remain private."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from living_wuxia import Archive, Body, Chronicle, compare_checkpoints, open_book
from living_wuxia.__main__ import _LIVE, live_demo, main
from living_wuxia.bean_lantern import at_board, move
from living_wuxia.last_court import last_court
from living_wuxia.oven_snow import oven_snow, reply


RULES = Path(__file__).resolve().parents[1] / "rules"


class LiveOpenings(unittest.TestCase):
    def test_place_time_known_and_hidden(self):
        samples = (
            ("nan", "Which would you rather?", "red coat belongs to a delivery runner"),
            ("shoes", "both shoes this time", "the second sole"),
            ("courier", "Next departure at 09:30", "hollow beneath the seal"),
            ("draw", "your reed is singing", "opens only in salt water"),
            ("elder", "your old pupil", "sealed the west gate"),
            ("antlers", "stops under the bridge", "a bell behind its jaw"),
            ("wake", "orders from your heel", "second pulse under the tongue"),
            ("pickles", "Last bowl of broth", "burnt rice at the bottom"),
            ("edge", "which He do you mean", "repair plug from a broken bell"),
            ("hinge", "loose pin slides", "a roof tile"),
            ("reminder", "fifth pair", "the blue sash hides"),
            ("lamps", "under the lintel", "the guard has borrowed"),
            ("heel", "basket of eggs", "the broken brass buckle"),
            ("plum-wood", "paint it green", "a second wedding"),
            ("fare", "one dry bed", "ferry count is wrong"),
            ("crest", "recognise this crest", "forged from a stage stamp"),
            ("lantern", "The first move is yours", "guardian's dream"),
        )
        self.assertEqual(set(_LIVE), {s[0] for s in samples})
        for scene, visible, hidden in samples:
            with self.subTest(scene=scene):
                out = StringIO()
                with redirect_stdout(out):
                    c = live_demo(scene)
                raw = c.dumps()
                self.assertIn(visible, out.getvalue())
                self.assertNotIn(hidden, out.getvalue())
                self.assertIn(hidden, raw)
                loaded = Chronicle.loads(raw)
                self.assertEqual(loaded.scenes.inspect() + "\n", out.getvalue())
                self.assertEqual(loaded.dumps(), raw)
                data = json.loads(raw)
                self.assertEqual(data["format"], "lw-16")
                data["format"] = "lw-15"
                with self.assertRaises(ValueError):
                    Chronicle.loads(json.dumps(data))

    def test_a_game_from_an_earlier_chapter_upgrades_only_after_a_stop_is_recorded(self):
        old = last_court()
        original = old.dumps()
        c = Chronicle.loads(original)
        self.assertEqual(json.loads(c.dumps())["format"], "lw-15")
        with self.assertRaises(ValueError):
            c.scenes.resume()
        self.assertEqual(c.dumps(), original)
        at_board(c)
        self.assertEqual(old.leads.meetings("play"), c.leads.meetings("play"))
        self.assertEqual(old.known("child"), c.known("child"))
        self.assertEqual(c.scenes.recall("child", "game"), old.known("child", "game"))
        self.assertEqual(c.now, old.now)
        c = Chronicle.loads(c.dumps())
        move(c, choice="Put the warm bean over the hearth.")
        with self.assertRaises(ValueError):
            move(c, choice="Put the bean back.")
        self.assertEqual(len(c.leads.meetings("play")), 1)
        self.assertIn("bread", c.scenes.resume().last.statement)
        self.assertEqual(c.forces.history("return"), old.forces.history("return"))

    def cli(self, *args, reject=False):
        output = StringIO()
        with patch.object(sys, "argv", ["living_wuxia", *map(str, args)]), \
                redirect_stdout(output), redirect_stderr(StringIO()):
            if reject:
                with self.assertRaises(SystemExit) as exc:
                    main()
                self.assertNotEqual(exc.exception.code, 0)
                self.assertFalse(output.getvalue())
            else:
                main()
        return output.getvalue()

    def test_cli_reads_never_trigger_replies_or_duplicate_fees(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "nan.json"
            opening = self.cli("--live", "--save", path)
            raw = path.read_bytes()
            view = self.cli("--resume", path)
            self.assertIn(view, opening)
            self.assertEqual(self.cli("--resume", path, "--purse"), "17:10  ◇  17 coppers\n")
            self.assertIn("red coat", self.cli("--resume", path, "--recall", "coat"))
            self.assertNotIn("runner", self.cli("--resume", path, "--recall", "coat"))
            self.cli("--resume", path, "--save", path, reject=True)
            self.cli("--purse", reject=True)
            self.cli("--live", "edge", "--resume", path, reject=True)
            self.assertEqual(raw, path.read_bytes())

    def test_two_views_of_the_courier_preserve_the_same_journal(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "courier.json"
            self.cli("--live", "courier", "--save", path)
            raw = path.read_bytes()
            for view, title in (("classic", "CULTIVATOR STATUS"), ("narrow", "LU YAN")):
                result = self.cli("--resume", path, "--record", view)
                self.assertIn(title, result)
                self.assertIn("26 coppers", result)
                self.assertNotIn("hollow", result)
                self.assertNotIn("second tide", result)
            self.assertEqual(raw, path.read_bytes())

    def test_missing_or_obsolete_view_never_falls_back_to_a_fresh_opening(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "old.json"
            self.cli("--resume", path, reject=True)
            c = oven_snow()
            c.advance(2)
            for data in (c.dumps(), last_court().dumps(), '{"events": []}'):
                path.write_text(data)
                self.cli("--resume", path, reject=True)

    def test_handover_38_and_two_incompatible_replies(self):
        with TemporaryDirectory() as d:
            a = Archive(Path(d) / "oven", "Winter", rules="XVI")
            point = a.start(oven_snow(), revision=38, handover="Nan is waiting.")
            other = a.fork(point, "stairs")
            chosen = a.apply(point, "reply", "Leave it here", lambda c: reply(c, under_box=True))
            away = other.apply(other.load(), "reply", "Take it down",
                               lambda c: reply(c, under_box=False))
            diff = compare_checkpoints(chosen, away)
            self.assertEqual(diff.shared, len(point.events))
            self.assertTrue(diff.competing)
            self.assertEqual(chosen.revision, 39)
            self.assertEqual(chosen.session().letters.carrier("charcoal"), "guest")
            self.assertEqual(away.session().letters.carrier("charcoal"), "baker")
            self.assertEqual(a.apply(point, "reply", "Leave it here", self.fail), chosen)
            self.assertEqual(a.load(38), point)

    def test_verified_transfer_resumes_only_the_selected_edition(self):
        with TemporaryDirectory() as d:
            folder = Path(d) / "handover"
            a = Archive(Path(d) / "original", "Snow", rules="reviewed XVI")
            point = a.start(oven_snow(), revision=38, handover="Private detail. Keep folded.")
            copy = a.transfer_book(point, folder, rules_dir=RULES, variations=("No panels",))
            self.assertEqual(open_book(folder, rules_dir=RULES), point)
            self.assertEqual(self.cli("--resume", folder), point.session().scenes.inspect() + "\n")
            self.assertNotIn("Private detail", self.cli("--resume", folder))
            page = folder / "rules" / "phase-16.txt"
            text = page.read_bytes()
            page.write_bytes(text[:-1])
            self.cli("--resume", folder, reject=True)
            page.write_bytes(text)
            copy.apply(point, "reply", "Downstairs", lambda c: reply(c, under_box=False))
            self.cli("--resume", folder, reject=True)
            self.assertEqual(a.load(), point)

    def test_failed_resolution_in_a_branch_preserves_the_active_choice(self):
        with TemporaryDirectory() as d:
            a = Archive(Path(d) / "oven", "Winter", rules="XVI")
            point = a.start(oven_snow(), revision=38)
            def changed(c):
                c.people.change_form("nan", Body("Mist"), reason="A disappearing act.")
                reply(c, under_box=True)
            with self.assertRaises(ValueError):
                a.apply(point, "reply", "Under the box", changed)
            self.assertEqual(a.load(), point)
