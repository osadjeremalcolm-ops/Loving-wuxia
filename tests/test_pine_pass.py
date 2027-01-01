"""The road, the seal carver and the stranger share a single playable turn."""

import unittest

from living_wuxia import Chronicle
from living_wuxia.pine_pass import ASCENT, before_ascent, pine_pass


class PinePassTests(unittest.TestCase):
    def replay(self, c):
        saved = c.dumps()
        restored = Chronicle.loads(saved)
        self.assertEqual(restored.dumps(), saved)
        return restored

    def assert_pills(self, c, leg, place):
        lot = c.harvest.lot(f"turn/ascent/{leg}/cargo/1")
        self.assertEqual((lot.crop, lot.holder, lot.place, lot.quantity),
                         ("batch", "qiu", place, 3))
        self.assertEqual(c.harvest.available("batch"), 2)
        self.assertEqual(c.harvest.available("turn/ascent/1"), 0)
        self.assertEqual((c.markets.balance("qiu"), c.markets.balance("lin")), (6, 9))

    def test_instruction_before_departure_does_no_work(self):
        c = self.replay(before_ascent())
        self.assertEqual(c.turns.get(ASCENT).words,
                         "buy three medicinal pills, head up to the pass, practise my swordwork "
                         "along the way and quietly assess a cultivator if I see one")
        self.assertEqual((c.now, c.atlas.position("qiu")), (0, "shop"))
        self.assertEqual((c.harvest.available("batch"), c.markets.balance("qiu")), (5, 15))
        self.assertFalse(c.turns.history(ASCENT))
        self.assertFalse(c.training.history("plum"))
        self.assertFalse(c.requests.pending())
        self.assertFalse(c.known("qiu", "breath"))

    def test_question_holds_the_half_finished_guard_and_the_upper_road(self):
        c = self.replay(pine_pass())
        self.assertEqual((c.now, c.atlas.position("qiu")), (10, "station"))
        self.assert_pills(c, 2, "station")
        self.assertEqual(c.atlas.budgets("qiu")["walk"], 10)
        self.assertEqual(c.reserves.get("qiu", "stamina").amount, 9)
        self.assertEqual(c.training.get("plum").completed, ("stride",))
        self.assertEqual(c.training.get("plum").spent, 4)
        self.assertEqual(c.turns.event(ASCENT), "turn/ascent/3")
        offer, = c.requests.pending()
        still = c.scenes.resume()
        self.assertEqual((offer.speaker, offer.guest, offer.subject), ("chen", "qiu", "plum"))
        self.assertEqual((still.location, still.clock, still.last.statement),
                         ("Birch Station", "06:10", offer.words))
        self.assertFalse(c.requests.history(offer.review))
        self.assertNotIn("teacup", still.render())
        before = c.dumps()
        self.assertEqual(c.turns.run(ASCENT).due, (offer.review,))
        self.assertEqual(c.dumps(), before)
        c.requests.turn("ask", "Will you keep the print?")
        self.assertEqual(c.turns.run(ASCENT).reason, "question")
        self.assertFalse(c.training.history("prints"))
        self.assertEqual(c.now, 10)

    def test_permission_allows_a_rubbing_and_the_original_climb_can_resume_once(self):
        c = pine_pass()
        c.requests.turn("accept", "Take the rubbing. Leave my name off it.")
        self.assertFalse(c.training.history("prints"))
        self.assertEqual(c.now, 10)
        c = self.replay(c)
        self.assertEqual(c.turns.run(ASCENT).reason, "complete")
        c = self.replay(c)
        self.assertEqual(c.training.get("prints").completed, ("impression",))
        self.assertEqual(c.training.get("plum").completed, ("stride", "guard"))
        self.assertEqual(c.training.get("plum").spent, 8)
        self.assertEqual((c.now, c.atlas.position("qiu")), (23, "pass"))
        self.assertEqual(c.atlas.budgets("qiu")["walk"], 0)
        self.assertEqual(c.reserves.get("qiu", "stamina").amount, 3)
        self.assert_pills(c, 4, "pass")
        self.assertEqual(c.harvest.available("turn/ascent/2/cargo/1"), 0)
        self.assertEqual([x.when for x in c.turns.history(ASCENT)], [0, 8, 12, 22, 23])
        self.assertFalse(c.turns.pending(ASCENT))
        seen, = c.known("qiu", "breath")
        self.assertEqual(seen.source, "Your own eyes")
        self.assertIn("Three pine needles", seen.statement)
        self.assertNotIn("Xue", seen.statement)
        self.assertFalse(c.known("guest", "glance"))

    def test_refusal_keeps_the_print_private_and_the_roll_decides_who_notices(self):
        for face, result in ((10, "partial"), (3, "failure")):
            with self.subTest(face=face):
                c = pine_pass(face=face)
                still = c.requests.turn("decline", "Please leave the marks alone.", advance=True)
                c = self.replay(c)
                self.assertFalse(c.training.history("prints"))
                self.assertEqual(c.turns.history(ASCENT)[-1].result, result)
                self.assertEqual((still.location, still.clock), ("Pine Pass", "06:23"))
                self.assertNotIn("Xue", still.render())
                self.assertNotIn("Three pine needles", still.render())
                self.assertEqual(bool(c.known("guest", "glance")), result == "failure")
                self.assertEqual(bool(c.known("qiu", "breath")), result == "partial")
                self.assertFalse(c.known("qiu", "glance"))

    def test_closed_ridge_holds_the_pills_and_owner_at_the_station_until_reopened(self):
        c = pine_pass()
        c.requests.turn("decline", "Let the wind have them.")
        c.atlas.set_route_conditions("ridge", closed=True, reason="A pine fell across the road.")
        self.assertEqual(c.turns.run(ASCENT).reason, "blocked")
        c = self.replay(c)
        self.assertEqual((c.now, c.atlas.position("qiu")), (12, "station"))
        self.assert_pills(c, 2, "station")
        self.assertEqual(c.reserves.get("qiu", "stamina").amount, 8)
        self.assertEqual(c.training.get("plum").spent, 8)
        self.assertFalse(c.known("qiu", "breath"))
        c.atlas.set_route_conditions("ridge", closed=False, reason="The road crew clears a gap.")
        self.assertEqual(c.turns.run(ASCENT).reason, "complete")
        self.assert_pills(c, 4, "pass")
        self.assertEqual((c.now, c.training.get("plum").spent), (23, 8))

    def test_stranger_can_leave_before_qiu_arrives(self):
        c = pine_pass()
        c.requests.turn("decline", "Please leave the marks alone.")
        c.atlas.locate("guest", "shop", reason="The stranger descended by the garden trail.")
        self.assertEqual(c.turns.run(ASCENT).reason, "blocked")
        c = self.replay(c)
        self.assertEqual((c.now, c.atlas.position("qiu")), (22, "pass"))
        self.assert_pills(c, 4, "pass")
        self.assertEqual(c.turns.event(ASCENT), "turn/ascent/5")
        self.assertFalse(c.known("qiu", "breath"))
        with self.assertRaises(KeyError):
            c.rulings.attempt("turn/ascent/5")
