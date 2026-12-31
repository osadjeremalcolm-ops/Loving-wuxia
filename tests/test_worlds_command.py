"""Scale VII. The keeper's tables are separate from Lan's saved viewpoint."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from living_wuxia.__main__ import main
from living_wuxia.chronicle import Chronicle
from living_wuxia.inner_scale import PRIMARY_WORLDS, inner_scale
from living_wuxia.realms import REALMS


def cli(*args):
    with patch("sys.argv", ["lw", *args]), redirect_stdout(StringIO()) as output:
        main()
        return output.getvalue()


class WorldsCommandTests(TestCase):
    def test_scale_and_each_rank_read_the_same_comparisons(self):
        with patch.object(Chronicle, "__init__", side_effect=AssertionError):
            all_ranks = cli("--worlds", "scale")
            for step in REALMS:
                result = cli("--worlds", str(step.rank))
                self.assertIn(f"{step.rank} · {step.name}", result)
                self.assertIn(inner_scale(step.rank).guidance, result)
                self.assertIn(result.split("\n", 1)[1], all_ranks)
            self.assertIn("100 m²–1 km² · ordinary 1× · exceptional 2×", cli("--worlds", "6"))
            self.assertIn("Intelligent residents · 10–2,000", cli("--worlds", "7"))
            self.assertIn("1,000,000,000,000,000+", cli("--worlds", "16"))
            self.assertNotIn("km²", cli("--worlds", "17"))

    def test_people_groups_highest_ranks_and_keeps_estimates_separate(self):
        with patch.object(Chronicle, "__init__", side_effect=AssertionError):
            result = cli("--worlds", "people")
        self.assertIn("opening estimates", result)
        self.assertIn("World Lord and above", result)
        for row in PRIMARY_WORLDS:
            self.assertIn(f"{row.primary:,} primary · {row.inhabited:,} permanently inhabited", result)
            self.assertIn(f"{row.mean_residents:,} residents per inhabited world", result)
            self.assertIn(f"· {row.residents:,} residents", result)
        self.assertIn("6,000,000,000 primary · 10,875,957 permanently inhabited"
                      " · 199,717,683,840,000 residents", result)

    def test_invalid_ranks_and_reference_saves_are_rejected(self):
        with TemporaryDirectory() as folder, redirect_stderr(StringIO()):
            dest = Path(folder) / "unwritten"
            for view in ("scale", "people", "7"):
                with self.assertRaises(SystemExit):
                    cli("--worlds", view, "--save", str(dest))
            self.assertFalse(dest.exists())
            for rank in ("0", "21"):
                with self.assertRaises(SystemExit):
                    cli("--worlds", rank)

    def test_harvest_opens_as_lan_and_resumes_privately(self):
        with TemporaryDirectory() as folder:
            dest = Path(folder) / "harvest.json"
            scene = cli("--worlds", "--save", str(dest)).split("Verified private journal ")[0]
            self.assertIn("The fourth opening · Six Harvests", scene)
            self.assertNotIn("199,717,683,840,000", scene)
            self.assertEqual(cli("--worlds", "harvest"), scene)
            before = dest.read_bytes()
            self.assertEqual(Chronicle.loads(before.decode()).scenes.player(), "lan")
            self.assertEqual(cli("--resume", str(dest)), scene)
            self.assertEqual(dest.read_bytes(), before)
