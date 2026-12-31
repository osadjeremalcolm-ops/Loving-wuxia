"""An inward ordeal can be answered or left alone without grading the player."""

import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.geography import Place
from living_wuxia.sixth_place import bank_fire, compare_places, sixth_place


class SixthPlaceTests(unittest.TestCase):
    def replay(self, c):
        save = c.dumps()
        restored = Chronicle.loads(save)
        self.assertEqual(restored.dumps(), save)
        return restored

    def reject(self, c, fn, **kwargs):
        save = c.dumps()
        with self.assertRaises(ValueError):
            fn(c, **kwargs)
        self.assertEqual(c.dumps(), save)

    def test_custom_count_cannot_cost_time_or_disclose_a_reply_after_the_fire(self):
        c = sixth_place()
        c.ordeals.turn("supper", "count", change="Someone else lifts the pan.",
                       basis="The cook is away.", clear=("oil",), outcome="ended")
        self.reject(c, bank_fire, words="Until tomorrow.")
        self.assertEqual(c.now, 0)
        self.assertFalse(c.known("cook", "reply"))

    def test_same_opening_and_different_causes(self):
        memory, visitor = sixth_place(), sixth_place(visitor=True)
        for observer in ("scribe", "cook"):
            self.assertEqual(memory.known(observer), visitor.known(observer))
            self.assertNotIn("bitter orange", repr(memory.known(observer)))
        self.assertIn("sixth bowl", repr(memory.known("scribe")))
        self.assertNotIn("sixth bowl", repr(memory.known("cook")))
        self.assertIn("bitter orange", memory.fact("source"))
        self.assertEqual(memory.souls.get("master").state, "gone")
        self.assertEqual(visitor.souls.get("master").person, "guest")
        self.assertEqual(visitor.people.experience("teacher").state, "ended")
        self.assertEqual(len(self.replay(visitor).souls.recollections("guest")), 1)

    def test_count_supplies_evidence_without_answering_for_the_player(self):
        for visitor, count in ((True, "six rings"), (False, "five rings")):
            with self.subTest(visitor=visitor):
                c = sixth_place(visitor=visitor)
                step = compare_places(c)
                self.assertEqual((step.outcome, step.when), ("open", 1))
                self.assertEqual(step.hazards[0].name, "oil")
                self.assertEqual(c.known("cook", "reply"), ())
                self.assertIn(count, c.known("scribe", "count")[-1].statement)
                self.reject(c, compare_places)
                c = self.replay(c)
                result = bank_fire(c, words="I refuse to sign.")
                self.assertEqual(result.outcome, "ended")
                self.assertIn("remain unknown", result.effects[-1])
                self.assertEqual(c.known("cook", "reply")[0].statement, "I refuse to sign.")
                self.assertEqual(bool(c.known("guest", "reply")), visitor)
                self.assertEqual(self.replay(c).now, 2)
                self.reject(c, bank_fire)

    def test_silence_uncertainty_and_accusation_all_allow_a_safe_supper(self):
        for words in ("", "Can I see the rope?", "I think Yan sold us out."):
            with self.subTest(words=words):
                c = sixth_place(visitor=True)
                result = bank_fire(c, words=words)
                self.assertEqual((result.outcome, result.hazards), ("ended", ()))
                self.assertEqual(bool(c.known("cook", "reply")), bool(words))
                self.assertEqual(c.known("scribe", "count"), ())
                self.assertEqual(c.known("teacher", "reply"), ())
                self.assertEqual(self.replay(c).souls.get("master").state, "embodied")

    def test_absent_witness_cannot_count_or_hear_a_reply(self):
        c = sixth_place()
        c.atlas.add_place("bank", Place("ferry", "The landing"))
        c.atlas.locate("cook", "bank", reason="Pan checks the mooring.")
        self.reject(c, compare_places)
        self.reject(c, bank_fire, words="I need the rope.")
        self.assertEqual(bank_fire(c).when, 1)

    def test_clock_reaches_a_decision_instead_of_burning_the_ledger(self):
        c = sixth_place()
        c.change_rate("ferry", 3, "The river takes the hall into spring.")
        c.advance(1)
        self.assertEqual(c.ordeals.due("supper")[0].name, "oil")
        self.reject(c, compare_places)
        self.reject(c, bank_fire)
        self.assertEqual(self.replay(c).ordeals.get("supper").step, "onset")
        self.assertEqual(c.known("scribe", "table"), ())
