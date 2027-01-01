"""Exercise spoken turns through the real argument parser and private journals."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from living_wuxia import Chronicle
from living_wuxia.__main__ import main


def run_cli(*args):
    with patch("sys.argv", ["living_wuxia", *map(str, args)]), redirect_stdout(StringIO()) as out:
        main()
        return out.getvalue()


class ReplyCliTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.first = self.root / "first.json"
        opening = run_cli("--ink-fan", "--save", self.first)
        self.original = self.first.read_bytes()
        self.assertIn(run_cli("--resume", self.first), opening)
        self.assertIn("12:01", opening)
        self.assertNotIn("verse/", opening)

    def branch(self, name, command, source, *args):
        path = self.root / name
        before = source.read_bytes()
        shown = run_cli(command, source, *args, "--save", path)
        self.assertEqual(source.read_bytes(), before)
        raw = path.read_text(encoding="utf-8")
        c = Chronicle.loads(raw)
        self.assertEqual(c.dumps(), raw)
        self.assertEqual(shown, c.scenes.inspect() + "\n")
        self.assertEqual(run_cli("--resume", path), shown)
        self.assertEqual(path.read_text(encoding="utf-8"), raw)
        for private in ("activity/", "review/", "The hidden change of grip", "Her daughter Yan"):
            self.assertNotIn(private, shown)
        return path, c

    def reject(self, *args):
        before = {f: f.read_bytes() for f in self.root.iterdir()}
        with self.assertRaises(SystemExit) as error, redirect_stderr(StringIO()) as err:
            run_cli(*args)
        self.assertEqual(error.exception.code, 2)
        self.assertNotIn("Traceback", err.getvalue())
        self.assertEqual({f: f.read_bytes() for f in self.root.iterdir()}, before)

    def test_ask_then_clarify_preserves_spoken_words_and_the_same_open_invitation(self):
        question = "  If I say yes, how much qi will you spend?  "
        asked, c = self.branch("asked", "--reply", self.first, "--decision", "ask",
                               "--say", question)
        offer, = c.requests.pending()
        self.assertEqual(c.known("yan", "fan")[-1].statement, question)
        self.assertEqual(c.now, 1)
        self.assertEqual(len(c.social.answers(offer.event)), 1)
        self.assertFalse(c.simulation.history("cut"))
        self.assertFalse(c.simulation.history("warm"))

        words = "Two breaths for the cut. I’ll ask again before I spend the last three."
        clarified, c = self.branch("clarified", "--clarify", asked, "--say", words)
        self.assertEqual(c.requests.pending(), (offer,))
        self.assertEqual(c.intervals.due(), (offer.review,))
        self.assertEqual(len(c.social.answers(offer.event)), 1)
        self.assertEqual(c.now, 1)
        self.assertEqual(c.scenes.resume().last.statement, words)
        self.assertEqual(c.scenes.resume().last.source, "Yan")
        recall = run_cli("--resume", clarified, "--recall", "fan")
        self.assertIn(offer.words, recall)
        self.assertIn(question, recall)
        self.assertIn(words, recall)
        self.assertNotIn("Two black thumbprints", recall)
        self.assertFalse(c.simulation.history("cut"))
        self.assertFalse(c.simulation.history("warm"))
        self.reject("--clarify", clarified, "--say", "One more thing.",
                    "--save", self.root / "duplicate")

        trial, c = self.branch("trial", "--reply", clarified, "--decision", "accept",
                               "--say", "Make the cut.", "--advance")
        self.assertEqual((c.now, c.scenes.resume().last.subject), (6, "trial"))
        self.assertTrue(c.social.agreed(offer.event))
        self.assertEqual(c.reserves.get("yan", "qi").amount, 3)
        self.assertIn(words, run_cli("--resume", trial, "--recall", "fan"))

        # A separate choice from the same question uses the hinge and leaves the qi intact.
        _, other = self.branch("tile", "--reply", clarified, "--decision", "decline",
                               "--say", "The ring stays closed.", "--advance")
        self.assertEqual((other.now, other.scenes.resume().last.subject), (7, "tile"))
        self.assertEqual(other.legacies.remaining("hinge"), 0)
        self.assertEqual(other.reserves.get("yan", "qi").amount, 5)
        self.assertEqual(Chronicle.loads(trial.read_text(encoding="utf-8")).dumps(), c.dumps())
        self.assertEqual(self.first.read_bytes(), self.original)

    def test_reply_alone_spends_no_time_and_play_on_stops_at_the_next_decision(self):
        answer, c = self.branch("answer", "--reply", self.first, "--decision", "accept",
                                "--say", "Take the fan into the ring.")
        self.assertEqual((c.now, c.reserves.get("yan", "qi").amount), (1, 5))
        self.assertFalse(c.requests.pending())
        self.assertFalse(c.known("keeper", "trial"))
        self.assertTrue(c.simulation.history("cut"))
        trial, c = self.branch("trial", "--play-on", answer)
        self.assertEqual((c.now, c.requests.pending()[0].subject), (6, "trial"))
        self.assertFalse(c.simulation.history("ring"))
        self.assertFalse(c.simulation.history("brake"))

        end, c = self.branch("hush", "--reply", trial, "--decision", "decline",
                             "--say", "Keep the bell silent.", "--advance")
        self.assertEqual((c.now, c.scenes.resume().last.subject), (10, "verse/hush"))
        self.assertIn("Leave the bell asleep", run_cli("--resume", end, "--recall", "verse/hush"))
        for subject in ("verse/chime", "verse/clay", "verse/silk"):
            secret, = c.known("yan", subject)
            self.assertNotIn(secret.statement, run_cli("--resume", end))
            self.assertEqual(run_cli("--resume", end, "--recall", subject).strip(),
                             "No account recalled.")
        self.reject("--reply", end, "--decision", "accept", "--say", "Yes.",
                    "--save", self.root / "answered-a-relay")

    def test_old_watch_replies_to_the_original_body_and_stops_at_the_endpoint(self):
        old = self.root / "lock"
        run_cli("--split-oar", "--save", old)
        accepted, c = self.branch("entry", "--reply", old, "--decision", "accept",
                                  "--say", "The last tag is yours.")
        reply, = c.requests.history("review/tag/1")
        self.assertEqual(c.scenes.speech(reply.line).to, ("fisher",))
        self.assertEqual(c.known("xiu", "tag")[-1].statement, reply.words)
        self.assertEqual(c.now, 20)
        end, c = self.branch("end", "--play-on", accepted)
        self.assertEqual(c.now, 30)
        self.assertNotIn("crewmate", run_cli("--resume", end, "--recall", "winter-advice"))
        self.reject("--play-on", end, "--save", self.root / "past-end")

    def test_invalid_commands_cannot_write_a_branch_or_overwrite_a_save(self):
        destination = self.root / "unused"
        reply = ("--reply", self.first)
        answer = (*reply, "--decision", "accept", "--say", "Go.")
        clarify = ("--clarify", self.first)
        self.reject(*answer)
        self.reject(*answer, "--save", self.first)
        self.reject("--resume", self.first, "--save", destination)
        for args in ((*reply, "--say", "Go."), (*reply, "--decision", "accept"),
                     (*reply, "--decision", "decline", "--say", "  "),
                     (*reply, "--decision", "ask", "--say", "Why?", "--advance"),
                     (*answer, "--recall", "fan"), ("--play-on", self.first),
                     clarify, (*clarify, "--say", "No question yet.")):
            with self.subTest(args=args):
                self.reject(*args, "--save", destination)
        asked, _ = self.branch("asked", *reply, "--decision", "ask", "--say", "Why?")
        self.reject("--clarify", asked, "--save", destination)
        for args in (("--advance",), ("--decision", "accept")):
            self.reject("--clarify", asked, "--say", "Two breaths.", *args, "--save", destination)
        self.reject("--clarify", asked, "--say", "Two breaths.", "--save", self.first)
        self.reject("--play-on", asked, "--save", destination)
