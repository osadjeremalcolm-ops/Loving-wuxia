"""A single loan can outlive a missed boat, a deadline and a mistaken appraisal."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia import Body, Chronicle, Listing, Person, Place, Route, Turning, Ware


class KeepingTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("lake", rate=2, reading=10)
        c.add_world("hill", rate=3)
        for name in ("pier", "dock"):
            c.atlas.add_place(name, Place("lake", name.title()))
        c.atlas.add_route("ship", Route("pier", "dock", mode="ferry", duration=10,
                                       departures=(20,), period=100, capacity=2))
        for who in ("a", "b", "c"):
            c.people.add_person(who, Person(who), Body("Human"), place="pier")
        c.markets.fund("b", 3, "Tin cup")
        c.markets.fund("c", 20, "Household")
        c.markets.register("cup", Ware("Tin cup", "Dented", "pier", "a", "a"), "Home use")
        c.markets.register("cloth", Ware("Brocade", "Whole", "pier", "b", "b"), "Wrapper")
        c.keeping.entrust("cup", "a", "b", terms="Bring it back with water.", before=30)
        self.leg = c.atlas.plan("pier", "dock", modes=("ferry",), actor="b", load=2).legs[0]

    def sail(self, *goods):
        return self.c.keeping.travel("b", self.leg, goods, fare=3, payee="crew", reason="Passage")

    def rejected(self, call):
        before = self.c.dumps()
        with self.assertRaises((ValueError, TypeError, KeyError)):
            call()
        self.assertEqual(self.c.dumps(), before)

    def test_gate_once_exact_time_and_payer(self):
        c = self.c
        c.atlas.set_budget("b", "ferry", 12, reason="Bird's remaining strength")
        c.intervals.schedule("call", Turning("hill", 30, "Call", "Who heard?"))
        self.assertEqual(self.sail("cup", "cloth"), ("call",))
        self.assertEqual(c.markets.entries("crew")[0].when, 5)
        self.assertEqual(c.markets.balance("b"), 0)
        self.assertEqual(c.atlas.budgets("b")["ferry"], 2)
        self.assertEqual((c.now, c.reading("lake"), c.reading("hill")), (10, 30, 30))
        recovered = Chronicle.loads(c.dumps())
        self.assertEqual(c.dumps(), recovered.dumps())
        for item in ("cup", "cloth"):
            self.assertEqual(recovered.markets.ware(item).place, "dock")
        self.assertEqual(recovered.markets.ware("cup").owner, "a")
        self.assertEqual(recovered.markets.ware("cup").holder, "b")
        self.rejected(lambda: self.sail("cup"))

    def test_time_and_payment_do_not_pass_a_decision_on_another_clock(self):
        self.c.intervals.schedule("call", Turning("hill", Fraction(1, 3), "Call", "Who heard?"))
        self.rejected(lambda: self.sail("cup"))
        self.c.intervals.withdraw("call", reason="Runner lost")
        self.sail("cup")

    def test_no_move_on_a_stale_plan_nonpayment_or_invalid_goods(self):
        c = self.c
        self.rejected(lambda: self.sail("cup", "cup"))
        self.rejected(lambda: self.sail("cup", "missing"))
        self.rejected(lambda: self.sail())
        self.rejected(lambda: c.keeping.travel("b", self.leg, ("cup",), reason="Cross", fare=1))
        c.atlas.set_route_conditions("ship", closed=True, reason="Fog")
        self.rejected(lambda: self.sail("cup"))
        c.atlas.set_route_conditions("ship", reason="A clear lake")
        c.markets.pay("b", "cook", 1, "Breakfast")
        self.rejected(lambda: self.sail("cup"))

    def test_a_load_cannot_be_enlarged_after_travel_or_during_replay(self):
        c = self.c
        c.atlas.revise_route("ship", replace(c.atlas.route("ship"), capacity=1),
                             reason="Three benches lost")
        self.rejected(lambda: self.sail("cup", "cloth"))
        self.sail("cup")
        self.rejected(lambda: c.markets.carry("cloth", "b", "Forgot it"))
        self.assertEqual(c.markets.ware("cloth").place, "pier")
        data = json.loads(c.dumps())
        data["events"][-1][-2].append("cloth")
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_plain_ownership_travel_cannot_take_a_loan(self):
        self.c.atlas.travel("b", self.leg)
        self.rejected(lambda: self.c.markets.carry("cup", "b", "Slipped it into a sleeve"))

    def test_borrower_has_no_authority_to_sell_consign_or_relend(self):
        c = self.c
        self.rejected(lambda: c.keeping.entrust("cup", "b", "c", terms="Try it"))
        self.rejected(lambda: c.markets.sell("cup", "b", "c", 3, "An interested buyer"))
        self.rejected(lambda: c.markets.consign("cup", Listing("c", 3, 1, "Agent's fee")))
        self.rejected(lambda: c.keeping.restore("cup", "b", "c", evidence="No right"))
        self.rejected(lambda: c.keeping.entrust("cloth", "b", "b", terms="Pass it on"))
        self.rejected(lambda: c.keeping.entrust("cloth", "b", "a", terms="Late", before=10))

    def test_exact_deadline_lender_in_another_place_and_damage_preserved(self):
        c = self.c
        self.sail("cup")
        self.rejected(lambda: c.keeping.restore("cup", "b", "a", evidence="Too far"))
        c.atlas.locate("a", "dock", reason="Travelled in the same crossing")
        c.markets.mend("cup", "b", "Split", "Impact on landing")
        row = c.keeping.restore("cup", "b", "a", evidence="Lender points out the split")
        self.assertFalse(row.on_time)
        self.assertEqual((row.local_return, row.returned), (30, 10))
        self.assertEqual((row.condition, row.received_condition), ("Dented", "Split"))
        self.rejected(lambda: c.keeping.restore("cup", "b", "a", evidence="Already home"))
        loan = c.keeping.entrust("cup", "a", "b", terms="Find a tinker")
        self.assertIsNone(loan.on_time)
        self.assertEqual(Chronicle.loads(c.dumps()).keeping.history("cup"), (row, loan))

    def test_custody_does_not_break_a_sale_after_a_return(self):
        c = self.c
        c.keeping.restore("cup", "b", "a", evidence="Returned dry")
        c.markets.sell("cup", "a", "c", 4, "An agreed sale")
        c.keeping.entrust("cup", "c", "a", terms="Carry it for the new buyer")
        self.assertEqual(c.keeping.current("cup").owner, "c")
        self.assertEqual(c.markets.ware("cup").holder, "a")
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())
