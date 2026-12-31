"""IX.2. A good quiet step and a bad explanation can coexist."""

import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.soft_ladder import follow_rise, soft_ladder


class SoftLadderTests(unittest.TestCase):
    def test_a_real_gain_remains_available_when_an_explanation_fails(self):
        c = soft_ladder()
        self.assertEqual([x.finding for x in c.paths.history("student", "rise")],
                         ["clue", "mistaken"])
        self.assertEqual(c.martial.mastery("student", "hush"), "Familiar")
        self.assertIsNone(c.martial.mastery("student", "ladder"))
        self.assertIn("quiet", c.training.get("board").retained[0])
        self.assertNotIn("third tile", repr(c.known("student")))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_transfer_is_scoped_even_after_a_successful_lesson(self):
        c = soft_ladder()
        follow_rise(c)
        partial, broader = c.paths.history("student", "rise")[-2:]
        self.assertEqual((partial.finding, broader.finding), ("partial", "understood"))
        self.assertIn("plank", partial.scope)
        self.assertIn("vat lid", broader.transfer)
        self.assertEqual(c.training.get("board").spent, 60)
        self.assertEqual(c.martial.mastery("student", "ladder"), "Novice")
        self.assertEqual(c.martial.mastery("acrobat", "hush"), "Novice")
        self.assertFalse(c.martial.assess("student", "ladder").possible)
        self.assertTrue(c.martial.assess("student", "ladder", conditions=("rising tile",)).possible)
        raw = c.dumps()
        self.assertEqual(Chronicle.loads(raw).dumps(), raw)
        with self.assertRaises(ValueError):
            follow_rise(c)
        self.assertEqual(c.dumps(), raw)

    def test_the_trade_needs_both_participants(self):
        c = soft_ladder()
        c.people.attend("acrobat", ())
        raw = c.dumps()
        with self.assertRaises(ValueError):
            follow_rise(c)
        self.assertEqual(c.dumps(), raw)
