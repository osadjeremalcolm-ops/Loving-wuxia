"""Play the public release checks, then pick up an unanswered conversation."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from living_wuxia import Archive, Chronicle, new_campaign, verify_campaign
from living_wuxia.__main__ import main
from living_wuxia.pine_pass import pine_pass
from living_wuxia.playtests import OPENINGS
from living_wuxia.save_files import read_journal, save_new
from living_wuxia.wayfarer_lands import HOME


def cli(*args):
    with patch("sys.argv", ["living_wuxia", *map(str, args)]), redirect_stdout(StringIO()) as out:
        main()
        return out.getvalue()


class CampaignReleaseTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def rejected(self, *args):
        with redirect_stderr(StringIO()) as err, self.assertRaises(SystemExit) as failed:
            cli(*args)
        self.assertEqual(failed.exception.code, 2)
        return err.getvalue()

    def test_take_over_at_the_quay_without_spending_the_reply(self):
        result = self.root / "quay.json.gz"
        reply = self.root / "answer.json"
        with patch("living_wuxia.turn_checks.randbelow", side_effect=AssertionError("fresh die")):
            report = cli("--playtest", "crown", "--save", result)
        self.assertIn("bazaar without help", report)
        self.assertIn("quay after two shared watches", report)
        self.assertIn("Stay a while?", report)
        before = result.read_bytes()
        self.assertIn("Stopping point · scene", cli("--resume", result, "--verify"))
        c = Chronicle.loads(read_journal(result))
        self.assertEqual(c.turns.history("cord")[0].result, "partial")
        self.assertEqual(c.turns.history("lesson")[0].result, "partial")
        self.assertEqual(c.markets.balance("player"), 22)
        words = "Until the ferry bell. Where did my letter go?"
        courier = c.scenes.addressed().body
        self.assertFalse(any(a.statement == words for a in c.known(courier)))
        cli("--speak", result, "--say", words, "--save", reply)
        after = Chronicle.loads(read_journal(reply))
        self.assertEqual(sum(a.statement == words for a in after.known(courier)), 1)
        self.assertEqual(result.read_bytes(), before)
        self.assertEqual(set(self.root.iterdir()), {result, reply})

    def test_check_does_not_draw_finish_or_reveal_a_private_watch(self):
        c = new_campaign(seed=4)
        c.continuity.remember("Morning", after=5)
        c.exploration.go("practice")
        self.assertEqual(c.intervals.current().elapsed, 5)
        original = c.dumps()
        with patch("living_wuxia.turn_checks.randbelow", side_effect=AssertionError("rolled")):
            report = verify_campaign(original)
            self.assertEqual(verify_campaign(c.dumps(compact=True)), report)
        self.assertEqual(report.stop, "unfinished turn")
        self.assertEqual(report.events, len(json.loads(original)["events"]))
        self.assertNotIn("Morning", report.render())
        self.assertEqual(c.dumps(), original)
        self.assertFalse(c.turns.history(c.turns.current()))

    def test_invitation_in_a_sealed_book_waits_for_its_player(self):
        life = pine_pass()
        archive = Archive(self.root / "watch.db", "Ridge", rules="IX")
        start = archive.start(life, handover="Private keeper note about Chen.")
        folder = self.root / "copy"
        archive.transfer_book(start, folder, rules_dir=Path(__file__).resolve().parents[1] / "rules")
        report = cli("--resume", folder, "--verify")
        self.assertIn("open invitation", report)
        self.assertNotIn("Chen", report)
        self.assertEqual(archive.load(), start)
        self.assertIn("open invitation", verify_campaign(life.dumps()).render())
        (folder / "rules" / "core.txt").write_text("Changed", encoding="utf-8")
        self.assertIn("rules differ", self.rejected("--resume", folder, "--verify"))

    def test_damage_or_a_missing_stop_cannot_pass(self):
        saved = self.root / "damaged.json.gz"
        save_new(new_campaign(seed=4), saved)
        truncated = saved.read_bytes()[:-2]
        saved.write_bytes(truncated)
        self.assertIn("damaged gzip", self.rejected("--resume", saved, "--verify"))
        self.assertEqual(saved.read_bytes(), truncated)
        with self.assertRaisesRegex(ValueError, "stopping point"):
            verify_campaign(Chronicle().dumps())
        with self.assertRaisesRegex(ValueError, "duplicate field"):
            verify_campaign('{"format":"lw-1","events":[],"events":[]}')

    def test_mismatched_folio_or_new_evidence_cannot_pass(self):
        c = new_campaign(seed=4)
        with patch.object(type(c.panels), "folio", side_effect=["before", "after"]):
            with self.assertRaisesRegex(ValueError, "folio changed"):
                verify_campaign(c.dumps())
        with patch.object(type(c.panels), "folio", new=lambda panels:
                          panels._session.establish("late", "An unexpected new fact.")):
            with self.assertRaisesRegex(ValueError, "journal changed|stopping point"):
                verify_campaign(c.dumps())

    def test_read_only_and_batch_modes_refuse_ambiguous_output(self):
        self.assertEqual(set(OPENINGS), set(HOME))
        path = self.root / "untouched"
        path.write_bytes(b"keep")
        for args in (("--playtest", "--save", path), ("--playtest", "all", "--purse"),
                     ("--resume", path, "--verify", "--save", path),
                     ("--resume", path, "--verify", "--keeper"), ("--verify", "--new"),
                     ("--playtest", "sky"), ("--playtest", "tern", "--seed", "extra")):
            with self.subTest(args=args):
                self.rejected(*args)
        self.assertEqual(path.read_bytes(), b"keep")
