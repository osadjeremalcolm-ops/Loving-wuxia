"""The keeper's reference and a player's resumable visit use separate views."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from living_wuxia import Chronicle, SCALE, WORLD_CLASSES, rule_text
from living_wuxia.__main__ import main


def run_cli(*args):
    with patch("sys.argv", ["lw", *args]), redirect_stdout(StringIO()) as output:
        main()
        return output.getvalue()


class CosmosCliTests(TestCase):
    def test_scale_matches_the_book_without_opening_a_campaign(self):
        with patch.object(Chronicle, "__init__", side_effect=AssertionError):
            result = run_cli("--cosmos", "scale")
        for unit, lo, hi, reference in SCALE.references():
            line = f"{unit} · {lo:,}–{hi:,} · reference {reference:,}"
            self.assertIn(line, result)
            self.assertIn(line, rule_text("S1.4"))
        for size in (SCALE.worlds_per_sea, SCALE.worlds_per_universe,
                     SCALE.worlds_per_multiverse, SCALE.local_worlds):
            self.assertIn(f"{size:,}", result)
            self.assertIn(f"{size:,}", rule_text("S1.4"))
        for name in WORLD_CLASSES:
            self.assertIn(name + " World.", rule_text("S1.6"))
        with TemporaryDirectory() as folder:
            dest = Path(folder) / "unwritten"
            with self.assertRaises(SystemExit), redirect_stderr(StringIO()):
                run_cli("--cosmos", "scale", "--save", str(dest))
            self.assertFalse(dest.exists())

    def test_geography_and_visits_have_a_live_map_without_a_public_census(self):
        with TemporaryDirectory() as folder:
            for option in ("--geography", "--cosmos"):
                dest = Path(folder) / option
                opening = run_cli(option, "--save", str(dest))
                self.assertNotIn("3,000", opening)
                self.assertNotIn("nephew", opening)
                self.assertEqual(Chronicle.loads(dest.read_text()).cosmos.get("sky")
                                 .profile.classification, "Grand")
            before = dest.read_bytes()
            self.assertEqual(run_cli("--resume", str(dest)),
                             opening.split("Verified private journal")[0])
            self.assertIn("Hollow Drum", run_cli("--resume", str(dest),
                                                "--recall", "performance"))
            self.assertEqual(dest.read_bytes(), before)
