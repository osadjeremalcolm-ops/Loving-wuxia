"""A brief view cannot spend time, commit an order or turn a reply into consent."""

from fractions import Fraction
import unittest

from living_wuxia import Body, Chronicle, Clause, Person, Place, Reserve, Step
from living_wuxia.context_turn import snapshot
from living_wuxia.endurance import Injury
from living_wuxia.markets import Ware
from living_wuxia.moth_rice import moth_rice
from living_wuxia.pine_pass import ASCENT, before_ascent, pine_pass


def court():
    c = Chronicle()
    c.add_world("sky")
    c.atlas.add_place("house", Place("sky", "Private court"))
    for who in ("yao", "bo"):
        c.people.add_person(who, Person(who.title()), Body("Human"), place="house")
    return c


class TurnContextTests(unittest.TestCase):
    def view(self, c):
        raw = c.dumps()
        view = snapshot(c)
        self.assertEqual(view.render(), "\n".join(view.lines()))
        self.assertEqual(raw, c.dumps())
        self.assertEqual(snapshot(Chronicle.loads(raw)), view)
        return view

    def test_just_the_current_step_and_spent_time(self):
        c = pine_pass()
        row = self.view(c)
        self.assertEqual((row.status, row.completed, row.total), ("active", 2, 5))
        self.assertEqual((row.elapsed, row.left, row.request), (2, 2, "reply"))
        self.assertIn("Birch Station", row.activity)
        self.assertEqual(row.goods, (("Camellia pill", 3),))
        self.assertEqual((row.purse, row.spendable), (6, 6))
        self.assertIn("stamina 9/14", row.render())
        for private in ("Xue", "guest", "teacup", "quietly assess", "turn/", "review/"):
            self.assertNotIn(private, row.render())

    def test_clarification_and_reply_do_not_restart_the_guard(self):
        c = pine_pass()
        c.requests.turn("ask", "Whose wedding?")
        question = self.view(c)
        self.assertEqual(question.request, "asked")
        self.assertIn("Arrived at Birch Station", question.last)
        c.requests.clarify("My sister's.")
        self.assertEqual(self.view(c).request, "clarified")
        c.requests.turn("accept", "You have my leave.")
        answered = self.view(c)
        self.assertEqual((answered.request, answered.left), ("", 2))
        c.requests.play_on()
        row = self.view(c)
        self.assertEqual((row.status, row.completed, row.total), ("complete", 5, 5))
        self.assertIsNone(row.left)
        self.assertEqual(row.last, "")
        self.assertEqual(row.goods, question.goods)
        self.assertEqual(row.purse, 6)

    def test_legacy_watch_and_an_identical_second_receipt(self):
        c = moth_rice()
        row = self.view(c)
        self.assertEqual((row.status, row.elapsed, row.left, row.request),
                         ("watch", 30, 30, "reply"))
        offer, = c.requests.pending()
        c.tell("miller", offer.subject, offer.source, offer.words)
        c.scenes.pause("miller", "A second account.", location="Ferry", last=offer.subject)
        self.assertEqual(self.view(c).request, "pending")

    def test_travel_shows_only_the_load_in_motion_and_exact_time(self):
        c = before_ascent()
        c.turns.play(ASCENT, limit=1)
        c.turns._begin(ASCENT)
        c.turns._advance(Fraction(723, 2))
        c.scenes.pause("qiu", "The road slopes up.", location="On the road")
        row = self.view(c)
        self.assertTrue(row.travelling)
        self.assertEqual((row.elapsed, row.left), (Fraction(3, 2), Fraction(13, 2)))
        self.assertIn("In transit · Camellia pill × 3", row.render())
        self.assertIn("53/4 of 14", row.render())

    def test_no_ledger_and_private_ownership(self):
        c = court()
        c.scenes.pause("yao", "Waiting.", location="Outside")
        blank = self.view(c)
        self.assertIsNone(blank.purse)
        self.assertEqual(blank.status, "idle")
        c.markets.register("chisel", Ware("Chisel", "Sharp", "house", "bo", "bo"), "Tool.")
        c.markets.register("awl", Ware("Awl", "Fine", "house", "yao", "yao"), "Tool.")
        c.reserves.set("yao", "secret/reservoir", Reserve(1, 2, 1), reason="Unseen.")
        c.endurance.injure("yao", "bruise/id", Injury(
            "Heel", "Swelling", "Secret cause", "Painful", "Hidden risk", "Rest", "Tomorrow"),
            evidence="Secret evidence")
        c.scenes.pause("yao", "Waiting.", location="Outside")
        row = self.view(c)
        self.assertEqual(row.goods, (("Awl", 1),))
        self.assertIn("Heel · Swelling", row.render())
        for private in ("Chisel", "Secret", "Hidden", "bruise/id", "reservoir", "Private court"):
            self.assertNotIn(private, row.render())

    def test_cancel_does_not_erase_paid_steps(self):
        c = before_ascent()
        c.turns.play(ASCENT, limit=1)
        c.turns.cancel(ASCENT, reason="Keep the upper encounter secret.")
        c.scenes.pause("qiu", "Staying here.", location="Shop")
        row = self.view(c)
        self.assertEqual((row.status, row.completed, row.total, row.purse), ("cancelled", 1, 5, 6))
        self.assertNotIn("secret", row.render())

    def test_direct_order_and_other_body_do_not_mix(self):
        c = court()
        c.directions.plan("seal", "yao", (Clause("act", "Inspect the seal."),
                          Clause("quote", "This is a forgery.", "bo")), limits="No promises.")
        c.turns.plan("open", "bo", "Steal the seal.", (Step(Clause("act", "Hide it."), None),),
                     limits="Only if alone.")
        c.scenes.pause("yao", "Waiting.", location="Outside")
        row = self.view(c)
        self.assertEqual((row.status, row.total), ("active", 2))
        self.assertIn("Inspect the seal", row.render())
        for private in ("Hide it", "Steal", "forgery"):
            self.assertNotIn(private, row.render())
        c.directions.settle("seal", outcome="Private GM outcome.")
        c.scenes.pause("yao", "A chipped edge.", location="Outside")
        row = self.view(c)
        self.assertEqual(row.completed, 1)
        for private in ("Private GM", "forgery"):
            self.assertNotIn(private, row.render())

    def test_elapsed_time_alone_cannot_finish_a_ruling(self):
        c = court()
        c.turns.plan("look", "yao", "Examine the seal.",
                     (Step(Clause("act", "Examine the seal."), None, duration=2),),
                     limits="Leave it in place.")
        c.turns.play("look")
        row = self.view(c)
        self.assertEqual((row.status, row.completed, row.elapsed, row.left), ("active", 0, 2, 0))
        self.assertIn("result still open", row.render())
        c.turns.settle("look", c.turns.event("look"), outcome="Counterfeit")
        c.scenes.pause("yao", "Counterfeit or genuine?", location="Outside")
        row = self.view(c)
        self.assertEqual(row.status, "complete")
        self.assertNotIn("Counterfeit", row.render())
