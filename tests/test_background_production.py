"""A reed mill's inputs, work, investment, deliveries and receivables."""

from dataclasses import replace
import json
import unittest

from living_wuxia import Body, Chronicle, Crop, Injury, Person, Place, Routine, Service
from living_wuxia.background import Ambition, Purchase
from living_wuxia.background_production import (StartBatch, FinishBatch, Deliver, InspectDelivery,
                                                Invest, Retool)
from living_wuxia.workshops import Workshop, SupplyOrder


class ProductionTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("river", 2, reading=100)
        c.atlas.add_place("pier", Place("river", "Salt Pier"))
        for who in ("li", "bo", "mei", "su", "pc"):
            c.people.add_person(who, Person(who.title()), Body("Human"), place="pier")
        c.markets.fund("li", 13, "Last commission")
        c.markets.fund("bo", 17, "Savings")
        c.markets.fund("su", 10, "Wages")
        c.services.set("stalk", Service("pier", "Reed", 2, provider="mei"), reason="Harvest")
        c.harvest.reap("reed", Crop("Reed", "stem", "pier", "mei", 1, 8, "Mei", "Mei", "Mei",
                                    "Rent paid", "Final harvest", shelf_life=50))
        self.line = Workshop("pier", "li", "Whistle", "piece", 6, (("cut", 3), ("tune", 2)),
                             5, "One tuning fork", "Li controls the line.")
        c.workshops.open("mill", self.line, reason="New shop")
        self.order = SupplyOrder("bo", "bo", "pier", 4, 5, "river", 140, "Pay on inspection")
        c.workshops.order("music", "mill", self.order)
        self.buy = Purchase("stalk", "mei", "reed", 4, 8)
        self.supply = StartBatch("mill", "activity/buy/1", "reed", 4, order="music")
        self.finish = FinishBatch("mill", "activity/start/1", "One split stem", 9,
                                   losses=(("cut", 1),))
        self.deliver = Deliver("music", self.finish.batch, 3)
        self.inspect = InspectDelivery("music", "activity/deliver/1", 3, "Three clean notes", 15,
                                       keep=2)
        self.stake = Invest("mill", "share", 7, "one fourth", "lose the investment",
                            "each spring", "one season's notice", keep=2)
        self.fitting = Service("pier", "Second fork", 9, provider="mei")
        c.services.set("tool", self.fitting, reason="Mei offers fittings")
        self.upgrade = Retool("mill", "tune", 4, "Second fork", 5, "tool", "mei", 9, keep=5)

    def plan(self, key, at, action, actor="li", **opts):
        self.c.background.plan(key, Ambition(actor, "pier", key, (action,)), first=100 + at,
                               reason="Equip the ferry musicians", **opts)

    def begin(self):
        self.c.intervals.begin("wait", "pc", 155, activity="Listen", limits="Stay",
                               interrupt_for="A visitor calls")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(raw, self.c.dumps())
        return self.c

    def run_order(self, finishing=None, handing=None):
        self.plan("buy", 2, self.buy)
        self.plan("start", 3, self.supply)
        self.plan("finish", 12, finishing or self.finish)
        self.plan("deliver", 13, handing or self.deliver)

    def agree(self, consequences=None):
        c = self.c
        c.social.propose("share", "su", ("li", "su"), self.stake.terms,
                         consequences=consequences)
        for p in ("li", "su"):
            c.social.answer("share", p, "accept")

    def test_counted_input_cost_loss_handover_no_cash_until_inspection_and_no_repayment(self):
        c = self.c
        self.run_order()
        self.plan("inspect", 15, self.inspect, "bo", period=6, through=129)
        self.begin()
        c.background.run(limit=4)
        self.assertEqual(c.workshops.sale("music").pending, 3)
        self.assertEqual(c.workshops.sale("music").paid, 0)
        self.assertEqual(c.markets.balance("li"), 5)
        self.assertEqual(c.harvest.balance("reed").used, 4)
        self.assertEqual(c.workshops.stock("mill"), 0)
        self.assertTrue(c.calendar.busy("li", "river", 103, 112))
        c = self.replay()
        c.background.run()
        sale = c.workshops.sale("music")
        self.assertEqual((sale.unshipped, sale.accepted, sale.paid, sale.owed), (1, 3, 15, 0))
        self.assertEqual([c.markets.balance(w) for w in ("li", "mei", "bo")], [20, 8, 2])
        self.assertEqual(c.workshops.batch(self.finish.batch).losses, (("cut", 1),))
        self.assertFalse(self.replay().known("pc"))

    def test_order_cannot_charge_too_much_or_overdraw_and_partial_acceptance_reopens_demand(self):
        c = self.c
        self.run_order()
        self.plan("ceiling", 15, replace(self.inspect, ceiling=14), "bo")
        self.plan("keep", 16, replace(self.inspect, keep=3), "bo")
        self.plan("partial", 17, replace(self.inspect, accepted=2, judgement="One cracked"), "bo")
        self.begin()
        c.background.run(limit=6)
        self.assertIsNone(c.workshops.freight(self.inspect.delivery).accepted)
        self.assertEqual(c.markets.balance("bo"), 17)
        c = self.replay()
        c.background.run()
        sale = c.workshops.sale("music")
        self.assertEqual((sale.pending, sale.unshipped, sale.paid), (0, 2, 10))
        self.assertEqual(c.markets.balance("bo"), 7)

    def test_short_materials_cannot_commit_any_input_or_claim_production(self):
        c = self.c
        self.plan("wrong", 1, replace(self.supply, stock="reed"))
        self.plan("buy", 2, self.buy)
        self.plan("large", 3, replace(self.supply, quantity=5, order=""))
        self.plan("finish", 14, self.finish)
        self.plan("old", 51, self.supply)
        self.begin()
        c.background.run()
        self.assertEqual(c.workshops.blanks("mill"), 0)
        self.assertEqual(c.workshops.stock("mill"), 0)
        self.assertEqual(c.harvest.balance("reed").used, 0)
        self.assertEqual(self.replay().harvest.balance("reed").spoiled, 8)

    def test_conflicting_commitments_pause_before_the_same_reeds_go_to_two_lines(self):
        c = self.c
        c.workshops.open("shop", self.line, reason="Overflow")
        self.plan("buy", 2, self.buy)
        self.plan("start", 4, self.supply)
        self.plan("other", 4, replace(self.supply, shop="shop", order=""))
        self.begin()
        self.assertIn("lot/activity/buy/1", c.background.run().disputed)
        self.assertEqual(c.harvest.balance("reed").used, 0)
        c.background.act("start", reason="The first order has priority")
        c.background.run()
        self.assertEqual(c.workshops.batch(self.finish.batch).blanks, 4)
        self.assertEqual(self.replay().harvest.balance("reed").used, 4)

    def test_no_backdating_work_before_start_or_through_a_duty_or_impossible_bottleneck(self):
        c = self.c
        self.plan("buy", 2, self.buy)
        self.plan("start", 3, self.supply)
        self.plan("early", 11, self.finish)
        self.plan("short", 12, replace(self.finish, losses=(("tune", 1),)))
        c.calendar.add("guard", Routine("river", "Watch", 113, 3, participants=("li",)))
        self.plan("clash", 24, self.finish)
        self.plan("finish", 25, self.finish)
        self.begin()
        c.background.run(limit=5)
        self.assertIsNone(c.workshops.batch(self.finish.batch).finished)
        c.background.run()
        self.assertEqual(self.replay().workshops.batch(self.finish.batch).finished, 125)

    def test_total_loss_never_earns_a_success_or_material_for_a_new_effect(self):
        c = self.c
        loss = replace(self.finish, losses=(("cut", 4),))
        self.plan("buy", 2, self.buy)
        self.plan("start", 3, self.supply)
        self.plan("impossible", 12, replace(loss, effect="Whisper"))
        self.plan("finish", 13, loss)
        self.begin()
        c.background.run()
        self.assertEqual(c.workshops.batch(self.finish.batch).finished, 113)
        self.assertEqual(c.workshops.stock("mill"), 0)
        self.assertEqual(self.replay().background.history("finish")[0].successes, 0)

    def test_property_can_expire_between_delivery_and_inspection(self):
        c = self.c
        c.workshops.order("spell", "mill", replace(self.order, effect="Hush"))
        self.run_order(replace(self.finish, effect="Hush", life=4),
                       replace(self.deliver, order="spell"))
        action = replace(self.inspect, order="spell")
        self.plan("too-late", 16, action, "bo")
        self.plan("refusal", 17, replace(action, accepted=0, judgement="Silent"), "bo")
        self.begin()
        c.background.run()
        self.assertEqual(c.workshops.freight(self.inspect.delivery).accepted, 0)
        self.assertEqual(c.workshops.sale("spell").unshipped, 4)
        self.assertEqual(self.replay().markets.balance("bo"), 17)

    def test_a_protected_customer_cannot_be_committed_by_the_owner(self):
        c = self.c
        self.run_order()
        self.plan("inspect", 16, self.inspect, "bo")
        c.background.protect("bo")
        self.begin()
        c.background.run()
        self.assertEqual(c.workshops.stock("mill"), 3)
        self.assertEqual(c.workshops.sale("music").pending, 0)
        self.assertEqual(self.replay().markets.balance("bo"), 17)

    def test_total_transit_loss_leaves_nothing_to_inspect_or_refuse(self):
        c = self.c
        self.plan("buy", 2, self.buy)
        self.plan("start", 3, self.supply)
        self.plan("finish", 12, self.finish)
        self.plan("inspect", 15, replace(self.inspect, accepted=0), "bo")
        self.begin()
        c.background.run(limit=3)
        c.workshops.send(self.inspect.delivery, "music", self.finish.batch, 3, loss=3,
                         reason="The shelf collapsed")
        c.background.run()
        self.assertIsNone(c.workshops.freight(self.inspect.delivery).accepted)
        self.assertEqual(c.workshops.sale("music").unshipped, 4)
        self.assertEqual(self.replay().markets.balance("bo"), 17)

    def test_investment_checked_once_and_paid_retool_reveals_the_new_bottleneck(self):
        c = self.c
        self.agree()
        self.plan("raise", 2, self.stake, "su", period=10, through=123)
        self.plan("fork", 9, self.upgrade, period=10, through=121)
        self.begin()
        c.background.run(limit=1)
        c = self.replay()
        self.assertEqual(c.markets.balance("su"), 3)
        c.background.run()
        stake, = c.workshops.investments("mill")
        self.assertEqual(stake.risk, self.stake.risk)
        self.assertEqual([c.markets.balance(w) for w in ("su", "li", "mei")], [3, 11, 9])
        self.assertEqual(c.workshops.get("mill").capacity, 3)
        self.assertEqual(self.replay().workshops.idle_since("mill"), 109)

    def test_one_agreement_even_with_more_than_enough_money(self):
        c = self.c
        c.markets.fund("su", 100, "Extra savings")
        self.agree()
        self.plan("invest", 2, self.stake, "su", period=10, through=133)
        self.begin()
        c.background.run(limit=1)
        c = self.replay()
        c.background.run()
        self.assertEqual(len(c.workshops.investments("mill")), 1)
        self.assertEqual(self.replay().markets.balance("su"), 103)

    def test_withdrawn_altered_or_protected_subscription_is_unavailable(self):
        for cause in ("withdrawn", "altered", "protected", "extra terms"):
            self.setUp()
            c = self.c
            self.agree("Li must leave town" if cause == "extra terms" else None)
            stake = self.stake
            if cause == "withdrawn":
                c.social.answer("share", "li", "withdraw")
            if cause == "altered":
                stake = replace(stake, risk="all debts")
            if cause == "protected":
                c.background.protect("li")
            self.plan("invest", 2, stake, "su")
            self.begin()
            c.background.run()
            self.assertFalse(c.workshops.investments("mill"))
            self.assertEqual(self.replay().markets.balance("su"), 10)

    def test_busy_line_blocks_a_retool_and_a_revised_provider_cannot_take_payment(self):
        c = self.c
        self.run_order()
        c.markets.fund("li", 25, "Savings")
        self.plan("busy", 11, self.upgrade)
        self.plan("too-soon", 16, self.upgrade)
        self.plan("shift", 22, self.upgrade)
        self.begin()
        c.background.run(limit=6)
        self.assertEqual(c.workshops.get("mill").capacity, 2)
        c.services.set("tool", replace(self.fitting, provider="bo"), reason="New supplier")
        c.background.run()
        self.assertEqual(c.workshops.get("mill").capacity, 2)
        self.assertEqual(self.replay().markets.balance("bo"), 17)

    def test_no_work_credit_for_the_time_before_healing(self):
        c = self.c
        self.plan("buy", 2, self.buy)
        self.plan("start", 3, self.supply)
        self.plan("finish", 12, self.finish)
        self.begin()
        c.background.run(limit=2)
        c.endurance.injure("li", "hand", Injury("palm", "burn", "forge", "Cannot grip", "scar",
                           "salve", "check grip", blocked=("cut",)), evidence="Slipped")
        c.intervals.step(until=110)
        c.endurance.reassess("li", "hand", None, evidence="Can grip")
        c.background.run()
        self.assertIsNone(self.replay().workshops.batch(self.finish.batch).finished)

    def test_no_debit_on_duplicate_batch_key(self):
        c = self.c
        c.workshops.open("other", self.line, reason="Overflow")
        c.workshops.supply("other", 1, source="Prior stock")
        c.workshops.start(self.finish.batch, "other", 1, reason="Old order")
        self.plan("buy", 2, self.buy)
        self.plan("start", 3, self.supply)
        self.begin()
        c.background.run(limit=1)
        c.intervals.step()
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.background.run()
        self.assertEqual(c.dumps(), before)

    def test_replay_rejects_altered_delivery_or_bill(self):
        c = self.c
        self.run_order()
        self.plan("inspect", 15, self.inspect, "bo")
        self.begin()
        c.background.run()
        raw = c.dumps()
        for step in ("deliver", "inspect"):
            record = json.loads(raw)
            action = next(e for e in record["events"] if e[1:3] == ["act", step])
            action[-1].pop(0)
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(record))
