"""Phase V freight, changes of orders, private risks and receipts."""

from dataclasses import replace
from fractions import Fraction as F
import json
import unittest

from living_wuxia import Body, Chronicle, Place, Route
from living_wuxia.panels import glazed_panels


BOTH = ("sun", "moon")


class EscortTests(unittest.TestCase):
    def setUp(self):
        self.c = glazed_panels()
        self.e = self.c.escorts

    def unchanged(self, call, *args, **kwargs):
        before = self.c.dumps()
        with self.assertRaises((KeyError, TypeError, ValueError)):
            call(*args, **kwargs)
        self.assertEqual(self.c.dumps(), before)

    def roundtrip(self):
        saved = self.c.dumps()
        restored = Chronicle.loads(saved)
        self.assertEqual(restored.dumps(), saved)
        return restored

    def test_unplayed_choices_and_partial_briefings(self):
        c, e = self.c, self.e
        before = c.dumps()
        boat = e.plan("panels", "reed", BOTH, modes=("boat", "cart"), observer="reed")
        cart = e.plan("panels", "plum", BOTH, modes=("cart",))
        self.assertEqual((boat.start, boat.waiting, boat.arrival), (330, 30, 600))
        self.assertEqual(cart.arrival, 750)
        self.assertTrue(c.calendar.active("fitting", cart.arrival))
        self.assertFalse(c.calendar.active("fitting", 840))
        self.assertEqual(c.calendar.next("rehearsal").start, e.contract("panels").deadline)
        self.assertIn("spray", e.contract("panels").declared[0])
        self.assertIn("hinges", e.risks("panels")[0])
        self.assertNotIn("hinges", repr(c.known("reed", "panels")))
        self.assertIn("wedding", repr(c.known("reed", "panels")))
        self.assertNotIn("wedding", repr(c.known("plum", "panels")))
        self.assertEqual(e.outstanding("panels"), BOTH)
        self.assertEqual(c.dumps(), before)
        self.assertEqual(self.roundtrip().escorts.risks("panels"), e.risks("panels"))

    def test_wait_budget_and_clock_spent_once_receipt_keeps_damage(self):
        c, e = self.c, self.e
        c.change_rate("sky", F(3, 2), "Quickened")
        c.atlas.set_budget("reed", "boat", 240, reason="One long shift")
        trip = e.plan("panels", "reed", BOTH, modes=("boat",))
        e.travel("panels", "reed", BOTH, trip.legs[0])
        self.assertEqual(c.atlas.budgets("reed"), {"boat": 0})
        self.assertEqual(c.atlas.position("plum"), "willowwake")
        self.assertEqual(c.atlas.position("reed"), "quay")
        self.assertEqual(c.people.experience("reed").elapsed, 270)
        self.assertIsNone(e.cargo("panels", "moon").receipt)
        e.inspect("panels", "moon", condition="Upright, gilt lifted", source="Yu examined it")
        receipt = e.deliver("panels", "reed", BOTH, evidence="Yu signed with reservations")
        self.assertEqual((receipt.when, receipt.local_time, receipt.on_time), (510, 600, True))
        self.assertEqual(dict(receipt.conditions)["moon"], "Upright, gilt lifted")
        self.assertFalse(e.outstanding("panels"))
        self.unchanged(e.inspect, "panels", "moon", condition="Untouched", source="Rumour")
        self.unchanged(e.deliver, "panels", "reed", BOTH, evidence="Second tally")
        restored = self.roundtrip()
        self.assertEqual(restored.now, 510)
        self.assertEqual(restored.escorts.cargo("panels", "sun").receipt, receipt)

    def test_split_and_handover_at_exact_deadline(self):
        c, e = self.c, self.e
        boat = e.plan("panels", "reed", ("sun",), modes=("boat",))
        e.travel("panels", "reed", ("sun",), boat.legs[0])
        self.assertEqual(e.cargo("panels", "moon").place, "willowwake")
        self.unchanged(e.deliver, "panels", "reed", BOTH, evidence="Promised")
        self.unchanged(e.deliver, "panels", "plum", ("moon",), evidence="Promised")
        self.unchanged(e.deliver, "panels", "reed", ("sun",), evidence=" ")
        first = e.deliver("panels", "reed", ("sun",), evidence="Yu's first tally")
        self.assertEqual(e.outstanding("panels"), ("moon",))
        self.unchanged(e.plan, "panels", "reed", ("moon",), modes=("cart",))
        cart = e.plan("panels", "plum", ("moon",), modes=("cart",))
        e.travel("panels", "plum", ("moon",), cart.legs[0])
        c.advance(60)
        last = e.deliver("panels", "plum", ("moon",), evidence="Yu's second tally")
        self.assertTrue(first.on_time)
        self.assertEqual(last.local_time, 1080)
        self.assertFalse(last.on_time)
        self.assertEqual(self.roundtrip().escorts.outstanding("panels"), ())

    def test_ford_changes_after_report_and_orders_need_authority(self):
        c, e = self.c, self.e
        self.unchanged(e.reroute, "panels", "plum", ("boat",), reason="Rain")
        self.unchanged(e.reroute, "panels", "reed", ("canal",), reason="Rain")
        self.unchanged(e.plan, "panels", "seller", BOTH, modes=("cart",))
        c.atlas.set_route_conditions("cart", closed=True, reason="Ford flooded")
        self.assertIsNone(e.plan("panels", "reed", BOTH, modes=("cart",)))
        stale = e.plan("panels", "reed", BOTH, modes=("cart",), observer="reed")
        self.unchanged(e.travel, "panels", "reed", BOTH, stale.legs[0])
        e.reroute("panels", "reed", ("boat",), reason="The ford has gone")
        c.atlas.set_route_conditions("cart", reason="Water fell")
        self.unchanged(e.travel, "panels", "plum", BOTH, stale.legs[0])
        self.assertEqual(self.roundtrip().escorts.contract("panels").routes, ("boat",))

    def test_letter_can_fly_frame_cannot_even_with_permission(self):
        c, e = self.c, self.e
        e.reroute("panels", "seller", ("flight",), reason="Ask the courier")
        speeds = {"flight": 40}
        self.assertIsNone(e.plan("panels", "reed", ("moon",), modes=("flight",), speeds=speeds))
        letter = c.atlas.plan("willowwake", "quay", actor="swift", modes=("flight",),
                              speeds=speeds)
        self.unchanged(e.travel, "panels", "reed", ("moon",), letter.legs[0], speeds=speeds)
        c.atlas.travel("swift", letter.legs[0], speeds=speeds)
        self.assertEqual(c.now, 360)
        self.assertEqual(e.cargo("panels", "moon").place, "willowwake")
        self.assertFalse(c.known("carpenter", "panels"))

    def test_load_and_focus_checked_on_each_leg(self):
        c, e = self.c, self.e
        c.atlas.add_place("ford", Place("sky", "The ford"))
        c.atlas.add_route("first", Route("willowwake", "ford", duration=10, capacity=1))
        c.atlas.add_route("last", Route("ford", "quay", duration=15))
        e.reroute("panels", "reed", ("first", "last"), reason="Borrowed a handcart")
        self.assertIsNone(e.plan("panels", "plum", BOTH))
        goods = ("sun",)
        one, two = e.plan("panels", "plum", goods).legs
        self.unchanged(e.travel, "panels", "plum", BOTH, one)
        e.travel("panels", "plum", goods, one)
        self.assertEqual(e.cargo("panels", "sun").place, "ford")
        self.unchanged(e.deliver, "panels", "plum", goods, evidence="At the ford")
        c.people.attach("plum", "crane", Body("Paper crane"), place="ford", reason="Folded")
        self.unchanged(e.travel, "panels", "crane", goods, two)
        c.people.attend("plum", ("crane",))
        self.unchanged(e.travel, "panels", "plum", goods, two)
        e.travel("panels", "crane", goods, two)
        self.assertEqual(self.roundtrip().escorts.cargo("panels", "sun").place, "quay")

    def test_one_crossing_cannot_be_replayed_as_two_separate_loads(self):
        c, e = self.c, self.e
        boat = e.plan("panels", "reed", ("sun",), modes=("boat",))
        e.travel("panels", "reed", ("sun",), boat.legs[0])
        data = json.loads(c.dumps())
        data["events"].append(["escort", "arrive", "panels", "reed", ["moon"], "boat"])
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        self.assertEqual(self.roundtrip().escorts.cargo("panels", "moon").place, "willowwake")

    def test_invalid_manifest_terms_and_replay(self):
        c, e = self.c, self.e
        terms = e.contract("panels")
        self.unchanged(e.open, "other", terms, {"a": "wet", " a": "dry"})
        self.unchanged(e.open, "other", replace(terms, crew=("nobody",)), {"a": "dry"})
        self.unchanged(e.open, "other", terms, {})
        self.unchanged(e.open, "panels", terms, {"a": "dry"})
        self.unchanged(e.plan, "panels", "plum", ("sun", "sun"))
        self.unchanged(e.plan, "panels", "plum", "moon")
        c.add_world("sea")
        c.atlas.add_place("shore", Place("sea", "Shore"))
        self.unchanged(e.open, "other", replace(terms, destination="shore"), {"a": "dry"})
        data = json.loads(c.dumps())
        data["events"].append(["escort", "arrive", "panels", "plum", ["moon"], "boat"])
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
