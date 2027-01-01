"""Only voluntary handovers can advance a shared aim."""

from dataclasses import replace
import json
import unittest

from living_wuxia import Body, Chronicle, Crop, Institution, Person, Place, PublicFund, Service
from living_wuxia.background import Ambition, Gather, Join, Purchase
from living_wuxia.group_aims import Launch, Sponsor
from living_wuxia.motives import Heard, View
from living_wuxia.personality import Goal, Reaction, Temperament
from living_wuxia.relationships import Response


class GroupAimsTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky")
        c.atlas.add_place("pier", Place("sky", "Crane Pier"))
        c.atlas.add_place("hill", Place("sky", "Temple Hill"))
        for who in ("mei", "lin", "tan", "bao", "pc"):
            c.people.add_person(who, Person(who.title()), Body("Human", senses=("hearing",)),
                                place="hill" if who == "pc" else "pier")
        for who in ("mei", "lin", "bao"):
            c.markets.fund(who, 8, "Fare money")
        c.groups.prepare("crane", Institution("White Crane", "Fellowship", "pier",
                                             "Aid the stranded", "Dues", "Pilgrims", "One vote"))
        self.plan("call", 1, "mei", Gather("lin", "crane", "Stand with me?", "Mei"))
        self.plan("assent", 2, "lin", Join("mei", "crane", "accept", "Yes.", "Lin",
                                          terms="Stand with me?"))
        self.launch = Launch("crane", "roof", "tan", "New thatch", 5)
        self.give = Sponsor("tan", 3, "New thatch", keep=5, group="crane", aim="roof")

    def plan(self, key, first, actor, action):
        return self.c.background.plan(key, Ambition(actor, "pier", key, (action,)),
                                      first=first, reason="Mend the storm damage")

    def begin(self):
        self.c.intervals.begin("watch", "pc", 25, activity="Watch the road",
                               limits="Stay here", interrupt_for="Returning pilgrims")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def test_real_payments_from_two_members_complete_a_private_drive(self):
        c = self.c
        c.relationships.watch("tan", Response("aid", "storm", "helpful", "Help after the storm",
                                              subject="New thatch"))
        self.plan("post", 3, "mei", self.launch)
        self.plan("first", 4, "lin", self.give)
        self.plan("second", 5, "mei", replace(self.give, amount=2))
        self.begin()
        c.background.run(limit=3)
        fresh = c.groups.aims.get("crane", "roof")
        self.assertEqual((fresh.leader, fresh.recipient, fresh.remaining), ("mei", "tan", 5))
        self.assertFalse(c.markets.entries("tan"))
        self.assertIn("0 of 5", c.known("tan", fresh.event)[0].statement)
        self.assertFalse(c.known("lin", fresh.event))
        c.background.run(limit=1)
        c = self.replay()
        part = c.groups.aims.get("crane", "roof")
        self.assertEqual((part.paid, part.remaining, part.complete), (3, 2, False))
        self.assertEqual(c.markets.balance("lin"), 5)
        self.assertEqual(c.social.standing("tan", "lin"), {"storm": "helpful"})
        c.background.run()
        c = self.replay()
        drive = c.groups.aims.get("crane", "roof")
        self.assertTrue(drive.complete)
        self.assertEqual([(g.giver, g.amount) for g in drive.gifts], [("lin", 3), ("mei", 2)])
        self.assertEqual([(g.when, g.giver, g.amount) for g in drive.gifts],
                         [(e.when, e.payer, e.amount) for e in c.markets.entries("tan")])
        self.assertEqual((fresh.paid, part.paid, drive.paid), (0, 3, 5))
        self.assertEqual(c.markets.balance("tan"), 5)
        self.assertEqual(c.markets.balance("mei"), 6)
        self.assertIn("3 of 5", c.known("lin", fresh.event)[-1].statement)
        self.assertIn("5 of 5", c.known("mei", fresh.event)[-1].statement)
        self.assertFalse(c.known("pc") or c.known("bao"))

    def test_sponsor_requires_a_perceptible_local_entry(self):
        c = self.c
        self.plan("post", 3, "mei", self.launch)
        self.plan("gift", 4, "lin", self.give)
        self.begin()
        c.background.run(limit=3)
        c.people.change_form("lin", Body("Clay vessel"), reason="No eyes or ears")
        c.background.run()
        self.assertFalse(c.background.history("gift")[0].choice.action)
        self.assertEqual(self.replay().markets.balance("tan"), 0)

    def test_beneficiary_uses_the_completed_receipt_to_purchase_finite_supplies(self):
        c = self.c
        c.harvest.reap("stock", Crop("Thatch", "bundle", "pier", "bao", 1, 1,
                                     "Pier", "Bao", "Bao", "Market", "Reeds"))
        c.services.set("roof", Service("pier", "Thatch", 5, provider="bao"), reason="Dry reeds")
        self.plan("post", 3, "mei", self.launch)
        self.plan("first", 4, "lin", self.give)
        self.plan("second", 6, "mei", replace(self.give, amount=2))
        c.personality.set("tan", Temperament(("home",)), reason="Shelter the stranded")
        ready = Heard("activity/post/1", statement="New thatch has received 5 of 5 copper.")
        goal = Goal("Buy thatch", "home", (Purchase("roof", "bao", "stock", 1, 5),),
                    requires=(ready,))
        c.personality.pursue("buy", "tan", "pier", (goal,), first=5, period=2, through=7,
                             reason="Cover the roof")
        self.begin()
        c.background.run(limit=5)
        self.assertFalse(c.background.history("buy")[0].choice.action)
        self.assertEqual(c.harvest.available("stock"), 1)
        c = self.replay()
        c.background.run()
        self.assertEqual(c.markets.balance("tan"), 0)
        self.assertEqual(c.markets.balance("bao"), 13)
        self.assertEqual(c.harvest.available("stock"), 0)
        self.assertEqual(c.harvest.lot("activity/buy/2").holder, "tan")
        self.assertTrue(self.replay().groups.aims.get("crane", "roof").complete)

    def test_launch_requires_the_current_leader_and_never_replaces_a_target(self):
        self.plan("early", 0, "mei", self.launch)
        self.plan("member", 3, "lin", self.launch)
        self.plan("before", 4, "lin", self.give)
        self.plan("post", 5, "mei", self.launch)
        self.plan("rewrite", 6, "mei", replace(self.launch, target=8))
        self.begin()
        self.c.background.run()
        c = self.replay()
        for key in ("early", "member", "before", "rewrite"):
            self.assertIsNone(c.background.history(key)[0].choice.action)
        self.assertEqual(c.groups.aims.get("crane", "roof").target, 5)
        self.assertEqual(c.markets.balance("tan"), 0)

    def test_wrong_purpose_beneficiary_nonmember_reserve_and_overpayment(self):
        self.plan("post", 3, "mei", self.launch)
        self.plan("wrong", 4, "mei", replace(self.give, reason="Ferry"))
        self.plan("other", 5, "lin", replace(self.give, guest="bao"))
        self.plan("outsider", 6, "bao", self.give)
        self.plan("reserve", 7, "mei", replace(self.give, keep=6))
        self.plan("paid", 8, "mei", self.give)
        self.plan("excess", 9, "lin", self.give)
        self.begin()
        self.c.background.run()
        c = self.replay()
        for key in ("wrong", "other", "outsider", "reserve", "excess"):
            self.assertIsNone(c.background.history(key)[0].choice.action)
        self.assertEqual(c.groups.aims.get("crane", "roof").remaining, 2)
        self.assertEqual(c.markets.balance("tan"), 3)
        self.assertEqual(c.markets.balance("bao"), 8)

    def test_leaving_stops_new_contributions_and_preserves_earlier_payments(self):
        c = self.c
        self.plan("post", 3, "mei", self.launch)
        self.plan("first", 4, "lin", self.give)
        self.plan("second", 5, "lin", replace(self.give, amount=2, keep=0))
        self.begin()
        c.background.run(limit=4)
        c.institutions.leave("crane", "lin", "member", by="lin", reason="Crossing the river")
        c.background.run()
        c = self.replay()
        self.assertIsNone(c.background.history("second")[0].choice.action)
        self.assertEqual(c.groups.aims.get("crane", "roof").paid, 3)
        self.assertEqual(c.markets.balance("lin"), 5)

    def test_shared_deadline_stops_for_a_ruling_and_rechecks_the_remaining_sum(self):
        c = self.c
        self.plan("post", 3, "mei", replace(self.launch, target=3))
        self.plan("one", 4, "mei", self.give)
        self.plan("two", 4, "lin", self.give)
        self.begin()
        stop = c.background.run()
        self.assertEqual(stop.reason, "conflict")
        self.assertIn("group/crane", stop.disputed)
        self.assertEqual(c.markets.balance("tan"), 0)
        c = self.replay()
        c.background.act("two", reason="Lin reached the pier first")
        c.background.run()
        self.assertIsNone(c.background.history("one")[0].choice.action)
        self.assertEqual(self.replay().groups.aims.get("crane", "roof").paid, 3)
        self.assertEqual(c.markets.balance("mei"), 8)

    def test_a_personal_reason_can_redirect_a_sponsor_to_a_competing_aim(self):
        c = self.c
        self.plan("roof", 3, "mei", self.launch)
        self.plan("oars", 4, "mei", Launch("crane", "boat", "bao", "Oars", 3))
        oars = replace(self.give, aim="boat", guest="bao", reason="Oars")
        c.personality.set("lin", Temperament(("care", "passage"), reactions=(
            Reaction("Bao has found a ferry", when=(View("bao", "river", "reliable"),),
                     prefer=("passage",)),)), reason="Lin wants to get the children home.")
        c.personality.pursue("aid", "lin", "pier", (
            Goal("Repair the stall", "care", (self.give,)),
            Goal("Launch the boat", "passage", (oars,)),
        ), first=5, reason="Choose one gift")
        self.begin()
        c.background.run(limit=4)
        self.assertEqual(c.background.preview("aid").action, self.give)
        c.social.record("lin", "bao", "river", "reliable", reason="Saw Bao save the ferryman.")
        c = self.replay()
        self.assertEqual(c.background.preview("aid").action, oars)
        c.background.run()
        self.assertTrue(c.groups.aims.get("crane", "boat").complete)
        self.assertEqual(c.groups.aims.get("crane", "roof").paid, 0)
        self.assertEqual(self.replay().markets.balance("bao"), 11)

    def test_protected_guest_gets_no_money_and_causes_no_personal_setback(self):
        c = self.c
        self.plan("post", 3, "mei", self.launch)
        c.personality.set("lin", Temperament(("care",)), reason="Help the stranded")
        c.personality.pursue("aid", "lin", "pier", (Goal("Repair", "care", (self.give,)),),
                             first=4, reason="Roof repairs")
        self.begin()
        c.background.run(limit=3)
        c.background.protect("tan")
        c.background.run()
        self.assertFalse(c.personality.memory("lin", "Repair", "setback"))
        self.assertEqual(self.replay().markets.balance("tan"), 0)

    def test_public_funds_and_departed_recipients_cannot_take_private_aid(self):
        c = self.c
        self.plan("post", 3, "mei", self.launch)
        self.plan("early", 4, "mei", self.give)
        self.plan("late", 5, "lin", self.give)
        self.begin()
        c.background.run(limit=3)
        c.atlas.locate("tan", "hill", reason="Look for firewood")
        c.background.run(limit=1)
        c.atlas.locate("tan", "pier", reason="Return")
        c.districts.open("tan", PublicFund("pier", "gate"))
        c.background.run()
        self.assertEqual(self.replay().groups.aims.get("crane", "roof").paid, 0)

    def test_bad_terms_and_tampered_payment_receipt(self):
        for action, change in ((self.launch, {"target": True}), (self.launch, {"aim": ""}),
                               (self.give, {"keep": -1}), (self.give, {"group": " "})):
            with self.subTest(change=change), self.assertRaises(ValueError):
                replace(action, **change)
        for action in (self.launch, self.give):
            with self.assertRaises(ValueError):
                action.validate(self.c, "mei", "hill")
        self.plan("post", 3, "mei", self.launch)
        self.plan("pay", 4, "lin", self.give)
        self.begin()
        self.c.background.run(limit=4)
        raw = json.loads(self.c.dumps())
        event = raw["events"][-1]
        payment, = (row for row in event[-1] if row[:2] == ["market", "pay"])
        payment[4] = 1
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(raw))
