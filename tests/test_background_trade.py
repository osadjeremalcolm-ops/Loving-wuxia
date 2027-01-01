"""Checks for local exchange and council payments outside the player's scene."""

from dataclasses import replace
from fractions import Fraction
import unittest

from living_wuxia import Body, Chronicle, Crop, Institution, Person, Place, PublicFund, Routine, Service
from living_wuxia.background_trade import Contribute, Disburse, Purchase


class BackgroundTradeTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("market", 2)
        c.atlas.add_place("steps", Place("market", "Canal steps"))
        c.atlas.add_place("loft", Place("market", "Boat loft"))
        for who in ("mei", "lin", "shu"):
            c.people.add_person(who, Person(who), Body("Human"), place="steps")
        c.markets.fund("mei", 20, "Guard wages")
        c.markets.fund("lin", 3, "Change for the market")
        c.institutions.found("guild", Institution(
            "Watermen", "Guild", "steps", "Maintain the quay", "Contributions",
            "The pilots", "Pay the repairer before sailing."),
            founder="shu", powers=("pay",), reason="Founding vote")
        c.districts.open("repair", PublicFund("steps", "guild", "Planks"))
        crop = Crop("Fig", "fruit", "steps", "lin", 1, 4, "Family", "Lin",
                    "Lin", "The crew", "Lin holds the basket", shelf_life=9)
        for key in ("ripe", "second"):
            c.harvest.reap(key, crop)
        self.offer = Service("steps", "Fig", 4, provider="lin")
        c.services.set("stall", self.offer, reason="Market opens")
        c.markets.bind_stock("stall", "ripe", "Today's basket")
        self.buy = Purchase("stall", "lin", "ripe", 2, ceiling=10, keep=10)

    def check_hold(self, action, *, actor="mei", protected=()):
        before = self.c.dumps()
        self.assertTrue(action.blocked(self.c, actor, "steps", frozenset(protected)))
        self.assertEqual(self.c.dumps(), before)

    def run_action(self, action, key, actor="mei"):
        c = self.c
        before = c.dumps()
        action.validate(c, actor, "steps")
        self.assertEqual(action.blocked(c, actor, "steps", frozenset()), "")
        self.assertEqual(c.dumps(), before)
        when = c.now
        self.assertTrue(action.apply(c, actor, "steps", key, "An agreed payment"))
        self.assertEqual(c.now, when)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_current_price_and_accessible_stock_control_a_purchase(self):
        c = self.c
        self.check_hold(self.buy, protected=("lin",))
        self.check_hold(self.buy, protected=("mei",))
        self.check_hold(replace(self.buy, keep=13))
        for offer in (replace(self.offer, price=6), replace(self.offer, provider="shu"),
                      replace(self.offer, price=Fraction(4, 3)), replace(self.offer, capacity=1)):
            c.services.set("stall", offer, reason="A changed offer")
            self.check_hold(self.buy)
        c.services.set("stall", replace(self.offer, price=5), reason="The season turns")
        self.run_action(self.buy, "bowl")
        self.assertEqual((c.markets.balance("mei"), c.markets.balance("lin")), (10, 13))
        self.assertEqual(c.harvest.lot("bowl").holder, "mei")
        self.assertEqual(c.harvest.available("ripe"), 2)
        self.check_hold(self.buy)
        c.services.set("stall", replace(self.offer, price=3), reason="Evening discount")
        self.check_hold(replace(self.buy, keep=0, quantity=3))
        c.advance(5)
        self.check_hold(replace(self.buy, keep=0))

    def test_working_at_the_stall_is_compatible_but_a_second_job_is_not(self):
        c = self.c
        c.calendar.add("shop", Routine("market", "Sell fruit", 0, 9, place="steps",
                                       participants=("lin",)))
        c.services.set("stall", replace(self.offer, hours=("shop",)), reason="Shop hours")
        self.run_action(self.buy, "basket")
        c.markets.fund("mei", 20, "Extra wages")
        c.calendar.add("weigh", Routine("market", "Weigh boats", 0, 4, participants=("lin",)))
        self.check_hold(self.buy)
        c.advance(2)
        self.run_action(self.buy, "last")

    def test_duties_and_restocking_can_block_an_old_offer(self):
        c = self.c
        c.forces.engage("lin", "Count the boats", authority="Pier guard", willing=True,
                        until=1, recovery=1)
        self.check_hold(self.buy)
        c.advance(1)
        self.check_hold(self.buy)
        c.advance(1)
        c.markets.bind_stock("stall", "second", "New crate")
        self.check_hold(self.buy)
        self.run_action(replace(self.buy, stock="second"), "bowl")
        self.assertEqual(c.harvest.available("ripe"), 4)

    def test_live_authority_due_date_and_existing_partial_payment(self):
        c = self.c
        dues = Contribute("repair", 16, keep=4)
        self.check_hold(dues, protected=("mei",))
        self.run_action(dues, "dues")
        self.check_hold(dues)
        self.assertEqual(c.markets.balance("mei"), 4)
        c.districts.commit("planks", "repair", "lin", "Planks", 15,
                           authority="Council approved", due=4)
        action = Disburse("planks", "pay")
        self.check_hold(action, actor="shu")
        c.advance(2)
        c.districts.pay("planks", 5, receipt="Deposit")
        self.check_hold(action, actor="shu", protected=("lin",))
        self.check_hold(action, actor="mei")
        self.run_action(action, "payment", actor="shu")
        self.assertEqual((c.markets.balance("lin"), c.markets.balance("repair")), (18, 1))
        self.assertEqual(c.districts.owing("repair"), ())
        self.check_hold(action, actor="shu")
        c.districts.commit("extra", "repair", "lin", "Planks", 1, authority="Council approved")
        c.institutions.leave("guild", "shu", "founder", by="shu", reason="Retirement")
        self.check_hold(Disburse("extra", "pay"), actor="shu")

    def test_shape_and_location_checks_precede_a_plan(self):
        for create in (lambda: replace(self.buy, quantity=True),
                       lambda: replace(self.buy, ceiling=0), lambda: replace(self.buy, keep=-1),
                       lambda: Contribute("repair", True), lambda: Disburse(" ", "pay")):
            with self.assertRaises(ValueError):
                create()
        for action in (self.buy, Contribute("repair", 1)):
            with self.assertRaises(ValueError):
                action.validate(self.c, "mei", "loft")
            self.assertIn("account/mei", action.claims(self.c, "mei", "steps"))

    def test_deferred_bill_must_wait_for_actual_cash(self):
        c = self.c
        dues = Contribute("repair", 8)
        self.run_action(dues, "first")
        c.districts.commit("planks", "repair", "lin", "Planks", 8, authority="Quay repair")
        c.districts.defer("planks", 2, agreement="Lin accepts a later payment")
        c.districts.commit("beam", "repair", "shu", "Planks", 8, authority="Urgent repair")
        c.districts.pay("beam", 8, receipt="Beam delivered")
        c.advance(1)
        act = Disburse("planks", "pay")
        self.check_hold(act, actor="shu")
        self.assertEqual(c.districts.bill("planks").outstanding, 8)
        self.run_action(dues, "second")
        self.run_action(act, "late", actor="shu")
        self.assertEqual(c.markets.balance("repair"), 0)
        self.assertEqual(c.districts.bill("planks").outstanding, 0)
