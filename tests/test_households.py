"""Authority, succession, physical repayment and two independent choices at a reunion."""

from dataclasses import replace
import json
import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.duan_orchards import cross_at_dawn, duan_orchards, repay
from living_wuxia.identity import Body, Practice
from living_wuxia.summer_silk import hear_shuttle, summer_silk, wedding


def agree(c):
    for key in ("heir", "sister", "worker"):
        c.social.answer("cross", key, "accept")


class HouseholdTests(unittest.TestCase):
    def reject(self, c, operation, *args, **kwargs):
        old = c.dumps()
        with self.assertRaises((ValueError, TypeError)):
            operation(*args, **kwargs)
        self.assertEqual(c.dumps(), old)

    def replay(self, c):
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(copy.dumps(), c.dumps())
        return copy

    def test_fosterage_and_deeds_have_different_effects(self):
        c = duan_orchards()
        h = c.households
        self.assertEqual(h.kin("duan", "sister")[0].relation, "foster daughter")
        self.assertEqual(len(h.kin("duan", "mother")), 2)
        self.assertEqual(h.holder("duan", "land"), "heir")
        self.assertEqual(h.holder("duan", "bridges"), "aunt")
        self.assertIsNone(h.holder("duan", "rites"))
        self.assertTrue(h.can_act("duan", "treasury", "cousin", place="porch"))
        self.assertFalse(h.can_act("duan", "bridges", "aunt", place="porch"))
        self.assertEqual(c.people.specialists("cliff song"), {"sister"})
        self.assertEqual(dict(h.divisions("duan")[0].changes)["land"], "mother")
        self.assertEqual(len(self.replay(c).households.divisions("duan")), 2)

    def test_authority_can_change_without_reviving_the_founder_or_clearing_loans(self):
        c = duan_orchards()
        h = c.households
        self.reject(c, h.divide, "duan", {"land": "sister", "rites": "mother"}, evidence="Will")
        self.reject(c, h.divide, "duan", {"land": "sister", "land ": None}, evidence="Will")
        self.assertEqual(h.holder("duan", "land"), "heir")
        changes = {"rites": "sister", "land": "worker"}
        h.divide("duan", changes, evidence="A negotiated transfer in settlement of a dispute.")
        changes.clear()
        self.assertEqual(h.holder("duan", "land"), "worker")
        self.assertEqual(h.unpaid("duan"), ("winter", "repairs"))
        self.assertEqual(c.atlas.position("worker"), "porch")
        c.people.set_state("sister", "dormant", reason="Sleeping in the mourning chair")
        self.assertFalse(h.can_act("duan", "rites", "sister"))
        self.assertEqual(self.replay(c).households.holder("duan", "rites"), "sister")

    def test_all_signatories_and_a_capable_singer_matter(self):
        for change in (
            lambda c: c.social.answer("cross", "worker", "withdraw"),
            lambda c: c.people.set_practice("sister", "cliff song", Practice(True), reason="Ill"),
            lambda c: c.people.change_form("sister", Body("Ink"), reason="Now a letter"),
            lambda c: c.atlas.locate("worker", "city", reason="Hired elsewhere"),
            lambda c: c.atlas.set_route_conditions("span", closed=True, reason="New fracture"),
            lambda c: c.advance(11),
        ):
            c = duan_orchards()
            self.reject(c, cross_at_dawn, c)
            agree(c)
            change(c)
            self.reject(c, cross_at_dawn, c)
            self.assertEqual(c.households.claim("winter").remaining, 12)

    def test_baskets_move_in_instalments_while_carpenters_still_wait(self):
        c = duan_orchards()
        agree(c)
        before = c.now
        self.reject(c, repay, c, 1, receipt="early")
        cross_at_dawn(c)
        self.assertEqual(c.now - before, 14)
        self.assertFalse(c.known("heir", "terrace"))
        self.assertTrue(c.known("worker", "terrace"))
        self.reject(c, cross_at_dawn, c)
        self.assertEqual(repay(c, 4, receipt="part").remaining, 8)
        self.reject(c, repay, c, 9, receipt="rest")
        self.reject(c, repay, c, 1, receipt="part")
        c = self.replay(c)
        self.assertEqual(repay(c, 8, receipt="rest").remaining, 0)
        self.assertEqual(c.harvest.available("first"), 0)
        self.assertEqual(c.harvest.available("part") + c.harvest.available("rest"), 12)
        self.assertEqual(c.households.unpaid("duan"), ("repairs",))
        self.reject(c, c.households.settle, "repairs", True, evidence="Smudge")
        c.households.settle("repairs", 9, evidence="Shi signs for nine strings of bridge rents.")
        self.assertEqual(self.replay(c).households.unpaid("duan"), ())

    def test_a_forged_or_duplicate_receipt_cannot_settle_a_claim(self):
        c = duan_orchards()
        agree(c)
        cross_at_dawn(c)
        h = c.households
        self.reject(c, h.settle, "winter", 12, evidence="A promise")
        self.reject(c, h.settle, "winter", 12, evidence="The harvest", receipt="first")
        c.harvest.allocate("first", "stolen", 1, holder="worker", seize=True, reason="A theft")
        self.reject(c, h.settle, "winter", 1, evidence="A theft", receipt="stolen")
        c.harvest.allocate("first", "share", 2, holder="worker", reason="Two baskets delivered.")
        self.reject(c, h.settle, "winter", 1, evidence="Partial receipt", receipt="share")
        h.settle("winter", 2, evidence="The original receipt", receipt="share")
        self.reject(c, h.settle, "winter", 2, evidence="Another copy", receipt="share")
        data = json.loads(c.dumps())
        data["events"].append(data["events"][-1])
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        self.assertEqual(self.replay(c).households.claim("winter").remaining, 10)

    def test_waiting_changes_the_fruit_without_paying_the_workers(self):
        c = duan_orchards()
        agree(c)
        cross_at_dawn(c)
        c.advance(106)
        self.assertEqual(c.harvest.balance("first").spoiled, 12)
        self.reject(c, repay, c, 12, receipt="late")
        self.assertEqual(self.replay(c).households.claim("winter").remaining, 12)

    def test_splitting_a_receipt_cannot_make_the_same_baskets_payable_twice(self):
        for first, second in (("whole", "part"), ("part", "whole")):
            c = duan_orchards()
            agree(c)
            cross_at_dawn(c)
            c.harvest.allocate("first", "whole", 4, holder="worker", reason="Delivery.")
            c.harvest.allocate("whole", "back", 2, holder="keeper", reason="Check the weight.")
            c.harvest.allocate("back", "part", 2, holder="worker", reason="Weight confirmed.")
            sizes = {"whole": 4, "part": 2}
            c.households.settle("winter", sizes[first], receipt=first, evidence="First count.")
            c = self.replay(c)
            self.reject(c, c.households.settle, "winter", sizes[second],
                        receipt=second, evidence="Second count.")
            self.assertEqual(repay(c, 2, receipt="fresh").remaining, 10 - sizes[first])

    def test_different_households_can_disagree_and_change_their_minds(self):
        c = summer_silk()
        h = c.households
        self.assertTrue(h.kin("mu", "reader"))
        self.assertFalse(h.kin("chart", "reader"))
        tie = ("chart", "reader", "mother", "adopted daughter")
        self.reject(c, h.recognise, *tie, evidence="Rumour", accepted=1)
        h.recognise(*tie, evidence="The other half of the seal fits.")
        self.assertEqual([k.accepted for k in h.kin_history(*tie)], [False, True])
        self.assertEqual(self.replay(c).households.kin("chart", "mother")[0].person, "reader")
        self.assertFalse(c.gifts.expressions("reader"))
        self.assertFalse(c.social.agreed("boat"))

    def test_the_key_the_title_the_language_and_the_permission_to_teach(self):
        c = summer_silk()
        self.assertEqual(c.households.holder("mu", "looms"), "mother")
        self.assertTrue(c.institutions.has("school", "cousin", "teach"))
        self.assertFalse(c.institutions.has("school", "mother", "teach"))
        hear_shuttle(c)
        self.assertIn("shelter", c.known("reader", "shuttle")[0].statement)
        self.assertIn("syllables", c.known("cousin", "shuttle")[0].statement)
        self.assertFalse(c.known("pilot", "shuttle"))
        c.gifts.change("thumb", replace(c.gifts.get("thumb"), dormant="A burn"), reason="Injury")
        self.reject(c, hear_shuttle, c)
        self.replay(c)

    def test_absent_or_unable_partners_and_witnesses(self):
        c = summer_silk()
        c.social.answer("boat", "reader", "accept")
        c.atlas.locate("pilot", "dock", reason="Survey duty")
        self.reject(c, wedding, c)
        c.people.set_state("reader", "dormant", reason="Sleep")
        self.reject(c, hear_shuttle, c)
        self.reject(c, c.households.marry, "boat", evidence="Two neighbours attend")
        self.assertFalse(c.known("cousin", "shuttle"))

    def test_family_assent_cannot_replace_a_partner(self):
        c = summer_silk()
        c.social.propose("other", "mother", ("mother", "pilot"), "Read wedding verses.")
        self.reject(c, c.households.negotiate, "other", "reader", "pilot",
                    residence="Loft", succession="Decide later")
        self.reject(c, c.households.negotiate, "boat", "reader", "pilot",
                    residence="Loft", succession="Disinherit")
        self.reject(c, c.households.dissolve, "boat", cause="Pressure")
        for answer in ("decline", "undecided", "withdraw"):
            c.social.answer("boat", "reader", answer)
            self.reject(c, wedding, c)
        self.assertIsNone(self.replay(c).households.match("boat").celebrated)

    def test_wedding_does_not_move_people_property_or_affection(self):
        c = summer_silk()
        original = c.social.standing("reader", "pilot")
        c.social.answer("boat", "reader", "accept")
        c.social.answer("boat", "pilot", "withdraw")
        self.reject(c, wedding, c)
        c.social.answer("boat", "pilot", "accept")
        self.assertEqual(wedding(c).celebrated, 0)
        self.assertEqual(c.households.holder("mu", "dowry"), "reader")
        self.assertEqual(c.atlas.position("reader"), "loft")
        self.assertFalse(c.households.kin("chart", "reader"))
        self.assertEqual(c.social.standing("reader", "pilot"), original)
        self.reject(c, wedding, c)
        c.advance(30)
        c.households.dissolve("boat", cause="The partners part by mutual agreement.")
        self.reject(c, c.households.dissolve, "boat", cause="Duplicate")
        self.assertEqual(self.replay(c).households.match("boat").ended, 30)
