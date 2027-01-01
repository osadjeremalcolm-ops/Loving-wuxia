"""A shop can sell out while the miller waits, without selling the miller's seed."""

import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.moth_rice import moth_rice
from living_wuxia.services import Service


class MothRiceTests(unittest.TestCase):
    def test_two_purchases_then_a_real_question(self):
        c = moth_rice()
        self.assertEqual(c.now, 30)
        self.assertEqual(c.scenes.resume().clock, "06:30")
        self.assertEqual(c.intervals.current().elapsed, 30)
        self.assertEqual(c.intervals.due(), ("review/ferry/3",))
        trades = c.background.history("ferry")
        self.assertEqual([d.choice.index for d in trades], [0, 0, 1])
        self.assertIn("stock", trades[-1].choice.obstacles[0])
        self.assertEqual(c.harvest.available("basket"), 0)
        for key in ("activity/ferry/1", "activity/ferry/2"):
            self.assertEqual(c.harvest.lot(key).holder, "luo")
            self.assertEqual(c.harvest.available(key), 1)
        self.assertEqual((c.markets.balance("luo"), c.markets.balance("dou")), (6, 6))
        self.assertEqual(c.harvest.lot("seed").holder, "miller")
        self.assertEqual(c.harvest.available("seed"), 1)
        self.assertEqual(c.markets.balance("miller"), 0)
        proposal = "activity/ferry/3"
        self.assertFalse(c.social.agreed(proposal))
        self.assertFalse(any(x.person == "miller" for x in c.social.answers(proposal)))
        speech = c.scenes.speech(proposal)
        self.assertEqual(speech.to, ("miller",))
        self.assertEqual(c.scenes.resume().last.statement, speech.words)
        self.assertIn("six coppers", c.scenes.inspect())

    def test_same_instant_different_clocks_and_knowledge(self):
        c = moth_rice()
        self.assertEqual(c.reading("rift"), 60)
        self.assertIn("lan", c.institutions.members("swallows", "pupil"))
        self.assertEqual(c.training.get("flight").spent, 45)
        self.assertEqual([work.when for work in c.training.history("flight")], [10, 20, 30])
        self.assertEqual(c.known("miller"), (c.scenes.resume().last,))
        self.assertNotIn("Swallow", c.scenes.inspect())
        self.assertNotIn("sandbag", c.scenes.inspect())

    def test_resume_then_decline_without_spending_seed_or_time(self):
        original = moth_rice()
        c = Chronicle.loads(original.dumps())
        self.assertEqual(c.dumps(), original.dumps())
        self.assertEqual(c.scenes.resume("miller"), original.scenes.resume())
        self.assertEqual(c.intervals.due(), ("review/ferry/3",))
        self.assertEqual(c.background.run().reason, "question")
        self.assertEqual(c.dumps(), original.dumps())
        c.social.answer("activity/ferry/3", "miller", "decline")
        c.intervals.resolve("review/ferry/3", "Yun keeps the seed for spring.")
        c.intervals.end("Go home to sow.")
        self.assertEqual(c.now, 30)
        self.assertEqual(c.harvest.available("seed"), 1)
        self.assertFalse(c.social.agreed("activity/ferry/3"))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_acceptance_still_requires_a_handover(self):
        c = moth_rice()
        c.social.answer("activity/ferry/3", "miller", "accept")
        self.assertTrue(c.social.agreed("activity/ferry/3"))
        self.assertEqual(c.harvest.available("seed"), 1)
        self.assertEqual(c.markets.balance("miller"), 0)
        c.services.set("deal", Service("quay", "Moth rice", 6, provider="miller"),
                       reason="Yun unties the red knot.")
        c.markets.buy("deal", "luo", "miller", stock="seed", share="third")
        c.intervals.resolve("review/ferry/3", "The third crew can eat.")
        c.intervals.end("Find seed for the lower field.")
        self.assertEqual(c.harvest.available("seed"), 0)
        self.assertEqual(c.harvest.lot("third").holder, "luo")
        self.assertEqual((c.markets.balance("luo"), c.markets.balance("miller")), (0, 6))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
