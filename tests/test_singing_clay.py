"""Yi Lan can have a rehearsal without a new diagnosis."""

import unittest

from living_wuxia import Chronicle
from living_wuxia.singing_clay import singing_clay


class SingingClayTests(unittest.TestCase):
    def setUp(self):
        self.c = singing_clay()

    def test_three_views_and_an_unanswered_question(self):
        c = Chronicle.loads(self.c.dumps())
        r = c.roots
        self.assertEqual(c.dumps(), self.c.dumps())
        self.assertEqual(r.root("lan").affinities, ("Sound",))
        self.assertEqual(len(r.history("lan")), 1)
        self.assertLess(r.report("bowls").when, r.report("dry").when)
        self.assertEqual(r.registered("school", "lan")[0].report, "bowls")
        self.assertIn("Water", c.known("lan", "register")[0].statement)
        self.assertIn("Sound", c.known("aunt", "examination")[0].statement)
        self.assertEqual([copy.observer for copy in r.copies("dry")], ["aunt"])
        self.assertNotIn("sound", repr(c.known("lan")).lower())
        self.assertFalse(c.known("cousin"))
        self.assertFalse(c.social.answers(r.request("repeat").proposal))
        self.assertIn("elbow", r.potential("lan", "profession").conditions)

    def test_refusal_and_time_alone_keep_the_old_roll(self):
        c, r = self.c, self.c.roots
        before = r.registered("school", "lan")
        r.answer("repeat", "decline")
        with self.assertRaises(ValueError):
            r.examine("repeat", "No warmth.", interpretation="Sound.", confidence="Uncertain.")
        self.assertEqual(c.calendar.next("after-market").start - c.reading("kilns"), 120)
        c.advance(120)
        self.assertTrue(c.calendar.active("after-market"))
        self.assertEqual(r.registered("school", "lan"), before)
        with self.assertRaises(KeyError):
            r.report("repeat")
        self.assertFalse(c.known("cousin"))

    def test_retest_filing_and_reading_are_separate_decisions(self):
        c, r = self.c, self.c.roots
        r.answer("repeat", "accept")
        c.advance(12)
        r.examine("repeat", "The warm pulse ceased under the felt and returned on release.",
                  interpretation="Evidence favours Sound.", confidence="Strong for these bowls.")
        self.assertEqual(len(r.registered("school", "lan")), 1)
        self.assertFalse(r.copies("repeat"))
        c.advance(60)
        r.register("school", "repeat", "Yi Lan — Sound under review.",
                   reason="Dai compared the wet and muted trials.")
        first, second = r.registered("school", "lan")
        self.assertLess(first.when, second.when)
        self.assertEqual([a.statement for a in c.known("lan", "register")], [first.statement])
        r.read_register("school", "lan", "lan", source="Amended autumn roll")
        restored = Chronicle.loads(c.dumps())
        self.assertEqual([a.statement for a in restored.known("lan", "register")],
                         [first.statement, second.statement])
        self.assertEqual(restored.roots.registered("school", "lan"), (first, second))
        self.assertNotIn("Dai compared", repr(restored.known("lan")))
        self.assertIn("Water", restored.roots.report("bowls").interpretation)
        self.assertEqual(len(restored.roots.history("lan")), 1)
        self.assertFalse(restored.known("cousin"))
