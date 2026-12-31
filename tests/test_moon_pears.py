"""Branches after the harvest division in VIII.6."""

import unittest

from living_wuxia import Chronicle
from living_wuxia.moon_pears import moon_pears


class MoonPearsTests(unittest.TestCase):
    def setUp(self):
        self.c = moon_pears()

    def lift(self, key, quantity):
        h = self.c.harvest
        h.ship("pears", key, quantity, gate="pear-gate", recipient="buyer")
        return h.receive(key)

    def test_divided_once_and_unresolved(self):
        c, h = self.c, self.c.harvest
        self.assertEqual(h.crop("pears").total, 8 * 5)
        self.assertEqual([h.available(k) for k in ("compact", "families", "pears")], [4, 12, 24])
        self.assertEqual([step.lot.quantity for step in h.history("pears")], [40, 36, 24])
        self.assertFalse(c.social.agreed("dry"))
        self.assertFalse(c.gates.history("pear-gate"))
        self.assertIn("six blue knots", c.fact("blue-thread"))
        self.assertFalse(c.known("keeper", "boats"))
        self.assertFalse(c.known("keeper", "blue-thread"))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_two_openings_and_a_local_supper(self):
        c, h = self.c, self.c.harvest
        first = self.lift("first", 9)
        with self.assertRaises(ValueError):
            self.lift("another", 1)
        self.assertEqual(c.now, 0)
        c.advance(60)
        second = self.lift("second", 9)
        self.assertEqual(first.quantity + second.quantity, 18)
        self.assertEqual(first.holder, "buyer")
        self.assertEqual(second.place, "quay")
        self.assertEqual(h.available("pears"), 6)
        h.use("pears", 6, reason="Shared among the pickers at supper")
        self.assertEqual(h.available("pears"), 0)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_nine_is_the_total_across_claims_and_closing_the_gate_does_not_reset_it(self):
        c, h = self.c, self.c.harvest
        self.lift("small", 7)
        c.gates.close("pear-gate", reason="A loose hook")
        c.advance(1)
        c.gates.reopen("pear-gate", reason="Fixed")
        with self.assertRaises(ValueError):
            h.ship("families", "aid", 3, gate="pear-gate", recipient="buyer")
        h.ship("families", "aid", 2, gate="pear-gate", recipient="buyer")
        c.advance(4)
        with self.assertRaises(ValueError):
            self.lift("closed", 1)
        c.advance(55)
        self.lift("full", 9)
        self.assertEqual([x.units for x in c.gates.history("pear-gate")], [7, 2, 9])
        self.assertEqual(h.lot("families").quantity, 10)
        self.assertEqual(h.lot("pears").quantity, 8)

    def test_exact_expiry_and_a_different_product_if_the_tender_agrees(self):
        c, h = self.c, self.c.harvest

        def dry():
            return h.preserve("pears", workshop="drying", shelf_life=1440, method="Dried slices")

        with self.assertRaises(ValueError):
            dry()
        self.lift("first", 9)
        c.advance(60)
        self.lift("second", 9)
        before = c.dumps()
        c.advance(60)
        self.assertTrue(h.spoiled("pears"))
        self.assertEqual(h.available("pears"), 0)
        self.assertEqual(h.available("first") + h.available("second"), 18)
        with self.assertRaises(ValueError):
            self.lift("late", 6)
        with self.assertRaises(ValueError):
            dry()
        self.c = c = Chronicle.loads(before)
        h = c.harvest
        c.social.answer("dry", "keeper", "accept")
        self.assertTrue(c.social.agreed("dry"))
        c.advance(30)
        dry()
        h.stow("pears", "cupboard", reason="Ready for the lift")
        c.advance(30)
        self.assertEqual(self.lift("third", 6).preparation, "Dried slices")
        self.assertEqual(h.lot("third").expires, 1500)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
