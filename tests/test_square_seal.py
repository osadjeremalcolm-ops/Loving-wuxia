"""One clerk, two possible records and a minute at the far desk."""

from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from living_wuxia import Chronicle, ReedDate, Turning, YEAR, life_report
from living_wuxia.__main__ import main
from living_wuxia.history_views import VIEWS
from living_wuxia.square_seal import ask_clerk, square_seal


def cli(*args):
    with patch("sys.argv", ["living_wuxia", *args]), redirect_stdout(StringIO()) as out:
        main()
        return out.getvalue()


class SquareSealTests(unittest.TestCase):
    def test_two_histories_and_three_different_kinds_of_evidence(self):
        c = square_seal()
        original = c.dumps()
        self.assertEqual(json.loads(original)["format"], "lw-26")
        h = c.history
        self.assertEqual(h.date("sky", subject="road"), ReedDate(-2140, 1, 1))
        self.assertEqual(h.date("sky"), ReedDate(51, 1, 1, 540))
        self.assertEqual(h.memories("seal", "clerk")[0].age, 21)
        self.assertEqual(h.memories("well", "ma")[0].age, 16)
        self.assertEqual(h.memories("treaty", "pan")[0].age, 12)
        self.assertEqual(h.memories("ash", "pan"), ())
        self.assertEqual(c.known("pan", "ash")[0].source, "Pan’s father")
        self.assertEqual(c.known("yan", "seal"), ())
        self.assertEqual(c.known("clerk", "refund"), ())
        self.assertEqual(c.intervals.span("service").elapsed, 30 * YEAR)
        self.assertEqual(c.intervals.span("service").ended, 2190 * YEAR)
        life = life_report(c, "clerk")
        self.assertEqual(life.age, 51 + F(540, 73 * YEAR))
        self.assertEqual(life.scale.rank, 0)
        self.assertEqual(life.age - life.active_years, 21)
        self.assertEqual(c.dumps(), original)

    def test_only_the_asked_question_is_answered_and_the_channel_expires(self):
        start = square_seal().dumps()
        for choice, other in (("list", "marks"), ("marks", "list")):
            c = Chronicle.loads(start)
            before, office = c.now, c.reading("west")
            ask_clerk(c, choice)
            self.assertEqual((c.now - before, c.reading("west") - office), (73, 1))
            self.assertEqual(c.known("yan", choice)[0].received, before + F(73, 2))
            self.assertEqual(c.known("yan", other), ())
            self.assertEqual(c.known("pan", choice), ())
            self.assertIsNone(c.gates.preview("reply", "voice"))
            self.assertEqual(len(c.gates.history("ask")), 1)
            self.assertEqual(len(c.gates.history("reply")), 2)
            self.assertEqual(c.intervals.history("bell")[0].local, office + 1)
            saved = c.dumps()
            with self.assertRaises(ValueError):
                ask_clerk(c, other)
            self.assertEqual(c.dumps(), saved)
            d = Chronicle.loads(saved)
            self.assertEqual(d.scenes.inspect(), c.scenes.inspect())
            self.assertEqual(d.dumps(), saved)

    def test_changed_circumstances_require_a_fresh_ruling_before_sending(self):
        for change in ("rate", "interruption", "gate"):
            c = square_seal()
            if change == "rate":
                c.change_rate("west", F(1, 200), reason="Cold")
            elif change == "gate":
                c.gates.close("reply", reason="The tube is blocked.")
            else:
                c.intervals.schedule("visitor", Turning("sky", c.now + 4, "Footsteps", "Who is it?"))
            c.scenes.pause("yan", "The cord is moving.", location="At the window", last="window")
            saved = c.dumps()
            with self.assertRaises(ValueError):
                ask_clerk(c, "list")
            self.assertEqual(c.dumps(), saved)

    def test_cli_and_recall_protect_the_other_side_of_the_window(self):
        with TemporaryDirectory() as home:
            path = Path(home) / "yan.json"
            scene = cli("--history", "--save", str(path)).split("Verified private journal ")[0]
            self.assertIn("luggage marks", scene)
            self.assertNotIn("2,190", scene)
            self.assertNotIn("two oars", scene)
            self.assertEqual(cli("--history", "seal"), scene)
            self.assertEqual(cli("--resume", str(path)), scene)
            self.assertIn("Lodging returned", cli("--resume", str(path), "--recall", "refund"))

    def test_keeper_views_are_read_only(self):
        with patch.object(Chronicle, "__init__", side_effect=AssertionError):
            views = {name: cli("--history", name) for name in VIEWS}
            self.assertIn("18,600,000,000", views["ages"])
            self.assertIn("12,800,000,000,000", views["ages"])
            self.assertIn("30–100 years ago", views["eras"])
            self.assertIn("2,140 before opening", views["timeline"])
            self.assertIn("75 / 48 / 25", views["8"])
            self.assertIn("600 / 300 / 120", views["11"])
            self.assertIn("30 · Origin Ancestor", views["30"])
            self.assertIn("1,000,000,000,000 / 300,000,000,000 / 50,000,000,000", views["30"])
            self.assertIn("3–10×", views["conditions"])
            self.assertIn("900,000,000,000,000", views["golden"])
            self.assertIn("10,000,000,000", views["inner"])
            for row in views.values():
                self.assertGreater(len(row.splitlines()), 2)
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                cli("--history", "eras", "--save", "unused")
