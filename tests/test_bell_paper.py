"""The same warning can cost a run, or never reach the player's ears."""

import unittest

from living_wuxia.bell_paper import bell_paper
from living_wuxia.chronicle import Chronicle


class PaperBellTests(unittest.TestCase):
    def test_two_rivals_receive_the_same_report_and_choose_differently(self):
        c = bell_paper()
        self.assertEqual(c.scenes.resume().clock, "05:24")
        self.assertEqual(c.intervals.current().elapsed, 24)
        qiao, = c.known("qiao", "stair")
        min_report, = c.known("min", "stair")
        self.assertEqual((qiao.received, min_report.received), (13, 15))
        self.assertEqual(qiao.statement, min_report.statement)
        self.assertEqual(qiao.statement, c.known("bo", "stair")[0].statement)
        self.assertEqual(c.scenes.speech("activity/whisper-min/1").to, ("min",))
        self.assertEqual([w.when for w in c.training.history("qiao")], [10, 20])
        self.assertEqual([w.when for w in c.training.history("min")], [12])
        self.assertEqual(c.training.get("qiao").spent, 10)
        self.assertEqual(c.training.get("min").spent, 5)
        before, after = c.personality.history("qiao")
        self.assertEqual(before.refused, ())
        self.assertEqual(after.refused, ("rescue",))
        self.assertEqual(after.aim, c.training.get("qiao").goal)
        first, second = c.personality.history("min")
        self.assertEqual(first.aim, c.training.get("min").goal)
        self.assertEqual(second.aim, "Call out the rope crew.")
        self.assertIn("strike three", c.scenes.inspect())

    def test_private_explanation_remains_with_its_recipient(self):
        c = bell_paper()
        self.assertIn("straw", c.known("qiao", "effigy")[0].statement)
        for person in ("min", "bo", "keeper"):
            self.assertEqual(c.known(person, "effigy"), ())
        self.assertEqual(c.known("keeper"), (c.scenes.resume().last,))
        self.assertNotIn("straw", c.scenes.inspect())
        with self.assertRaises(KeyError):
            c.fact("stair")

    def test_changing_only_mins_judgement_changes_the_request(self):
        c = bell_paper(trusts_runner=False)
        self.assertEqual(c.social.standing("bo", "min")["warnings"], "reliable")
        self.assertEqual(c.social.standing("min", "bo")["warnings"], "doubtful")
        self.assertEqual(c.known("min", "stair"), bell_paper().known("min", "stair"))
        self.assertEqual(c.scenes.resume().clock, "05:36")
        self.assertEqual([w.when for w in c.training.history("min")], [12, 24])
        self.assertEqual(c.personality.history("min")[-1].aim, "Ask for a timed run.")
        self.assertEqual(c.intervals.due(), ("review/min/3",))
        self.assertIn("One stroke for my run", c.scenes.inspect())
        self.assertNotIn("Bo says", c.scenes.inspect())
        self.assertEqual(c.known("keeper", "stair"), ())

    def test_both_requests_wait_for_a_player_even_after_reload(self):
        for trust, occurrence in ((True, 2), (False, 3)):
            with self.subTest(trust=trust):
                original = bell_paper(trusts_runner=trust)
                raw = original.dumps()
                c = Chronicle.loads(raw)
                self.assertEqual(c.scenes.resume(), original.scenes.resume())
                self.assertEqual(c.background.run().reason, "question")
                self.assertEqual(c.dumps(), raw)
                self.assertEqual(c.intervals.due(), (f"review/min/{occurrence}",))
                offer = f"activity/min/{occurrence}"
                self.assertEqual(c.scenes.speech(offer).to, ("keeper",))
                self.assertFalse(c.social.agreed(offer))
                self.assertEqual([a.person for a in c.social.answers(offer)], ["min"])
                self.assertEqual(c.personality.history("min"), original.personality.history("min"))

    def test_refusing_min_leaves_qiao_free_to_finish_her_own_work(self):
        c = bell_paper()
        c.social.answer("activity/min/2", "keeper", "decline")
        c.intervals.resolve("review/min/2", "The keeper leaves the mallet on the hook.")
        c = Chronicle.loads(c.dumps())
        report = c.background.run()
        self.assertEqual((report.reason, report.when), ("question", 40))
        self.assertEqual(c.training.get("min").spent, 5)
        self.assertEqual(c.training.get("qiao").spent, 15)
        self.assertEqual(c.intervals.due(), ("review/qiao/4",))
        self.assertEqual(c.scenes.speech("activity/qiao/4").body, "qiao")
        self.assertFalse(c.social.agreed("activity/qiao/4"))
        self.assertEqual([a.source for a in c.known("keeper", "bell")], ["Min", "Qiao"])
