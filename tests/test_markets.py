import json
import unittest
from dataclasses import replace
from fractions import Fraction

from living_wuxia import Chronicle, Place, Route, Service
from living_wuxia.markets import Listing, SpiritStone, TradeNote
from living_wuxia.mourning_jar import mourning_jar
from living_wuxia.rain_wages import rain_wages
from living_wuxia.river_lamps import river_lamps
from living_wuxia.swollen_sheath import display, swollen_sheath
from living_wuxia.wet_silk import wet_silk


class MarketTests(unittest.TestCase):
    def replay(self, c):
        result = Chronicle.loads(c.dumps())
        self.assertEqual(result.dumps(), c.dumps())
        return result.markets

    def rejects(self, c, method, *args, **kwargs):
        old = c.dumps()
        with self.assertRaises((ValueError, KeyError, TypeError)):
            method(*args, **kwargs)
        self.assertEqual(old, c.dumps())

    def test_accounts_need_real_money_and_distinct_parties(self):
        c = Chronicle()
        m = c.markets
        for value in (0, True, 2.1, -1, Fraction(1, 2)):
            self.rejects(c, m.fund, "inn", value, "Till")
        m.fund("inn", 7, "Till")
        for payer, recipient, amount in (("inn", "inn ", 2), ("inn", "shop", 8), ("a", "b", 1)):
            self.rejects(c, m.pay, payer, recipient, amount, "Order")
        m.pay("inn", "shop", 7, "Order")
        self.assertEqual(m.balance("inn"), 0)
        self.assertEqual(m.balance("shop"), 7)
        self.assertEqual(m.entries("inn")[-1], self.replay(c).entries("shop")[0])

    def test_rain_is_a_shortfall_not_negative_coins(self):
        c = rain_wages()
        m = c.markets
        self.assertEqual(m.balance("pot") - c.households.claim("roof").remaining, -50)
        self.rejects(c, m.pay_claim, "roof", 60, "Short")
        self.assertEqual(m.pay_claim("roof", 10, "Part of Lou's tally"), 50)
        self.assertEqual(self.replay(c).balance("pot"), 0)
        c = rain_wages(20)
        self.rejects(c, c.markets.pay_claim, "roof", 61, "Too much")
        self.assertEqual(c.markets.pay_claim("roof", 60, "The tally is clear."), 0)
        self.assertEqual(self.replay(c).balance("pot"), 150)
        self.assertFalse(c.households.unpaid("pot"))

    def test_purchase_uses_current_quote_provider_and_place(self):
        c = rain_wages()
        m = c.markets
        m.fund("porter", 8, "A tip")
        self.assertEqual(m.buy("bread", "porter", "aunt", 3), 3)
        for service in (Service("landing", "Cake", 2, capacity=1),
                        Service("landing", "Cake", 1, provider="plum"),
                        Service("landing", "Cake", 1, unit="shell"),
                        Service("landing", "Cake", Fraction(1, 3))):
            c.services.set("bread", service, reason="New terms")
            self.rejects(c, m.buy, "bread", "porter", "aunt", 2)
        c.services.set("bread", Service("landing", "Cake", 2), reason="Flour shortage")
        self.assertEqual(m.buy("bread", "porter", "aunt", 2), 4)
        self.assertEqual(self.replay(c).balance("porter"), 1)

    def test_charge_and_ownership_travel_together(self):
        c = river_lamps()
        m = c.markets
        self.assertEqual(m.drain("bow", "boat", 4, "One lamp, four nights"), 6)
        self.rejects(c, m.drain, "bow", "boat", 7, "No more")
        m.sell("bow", "boat", "tester", 135, "Tested residue")
        self.rejects(c, m.drain, "bow", "boat", 1, "Paid away")
        self.assertEqual(m.drain("bow", "tester", 6, "Two matched lamps, three nights"), 0)
        self.rejects(c, m.drain, "bow", "tester", 1, "Empty")
        m.sell("hold", "boat", "tester", 240, "Full")
        self.assertEqual(m.ware("stern").stone.charge, 10)
        self.assertEqual(m.ware("bow").owner, "tester")
        self.assertEqual(self.replay(c).ware("bow").stone.charge, 0)
        with self.assertRaises(ValueError):
            SpiritStone("a", "b", "c", "d", "night", 10, 11)

    def test_no_spread_arbitrage(self):
        c = river_lamps()
        m = c.markets
        for key in ("bow", "hold", "stern"):
            m.sell(key, "boat", "tester", 240, "Passed")
        self.assertEqual(m.balance("boat"), 720)
        for key in ("bow", "hold"):
            m.sell(key, "tester", "boat", 300, "Bought back")
        self.rejects(c, m.sell, "stern", "tester", "boat", 300, "Too little cash")
        self.assertEqual(self.replay(c).balance("boat"), 120)

    def test_silk_retained_then_sold_after_an_actual_journey(self):
        c = wet_silk()
        m = c.markets
        self.assertTrue(c.escorts.cargo("run", "bolt1").receipt.on_time)
        self.assertEqual(c.now, 240)
        self.rejects(c, m.buy, "dry", "buyer", "factor", 18)
        self.rejects(c, m.buy, "stained", "liner", "factor", 2, stock="dry", share="lost")
        self.rejects(c, m.buy, "dry", "liner", "factor", 1, share="lost")
        self.assertEqual(c.harvest.available("dry"), 18)
        m.buy("dry", "buyer", "factor", 18, stock="dry", share="inn")
        self.assertEqual(m.balance("factor") - 1720, 80)
        self.assertEqual(c.harvest.available("stained"), 2)
        self.assertEqual(c.harvest.lot("inn").holder, "buyer")
        self.rejects(c, m.buy, "stained", "liner", "factor", 2, share="inn")
        self.assertEqual(m.balance("liner"), 90)
        m.buy("stained", "liner", "factor", 2, share="lining")
        self.assertEqual(self.replay(c).balance("factor") - 1720, 170)
        self.assertEqual(c.harvest.available("stained"), 0)

    def test_quote_requires_its_own_receipt_on_replay(self):
        c = wet_silk()
        c.markets.buy("dry", "buyer", "factor", 1, share="sample")
        data = json.loads(c.dumps())
        data["events"][-1][5] = 2
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_lamps_partial_acceptance_and_spent_advance(self):
        c = Chronicle()
        c.add_world("coast")
        m = c.markets
        m.fund("merchant", 900, "Lamp fund")
        note = TradeNote("merchant", "refiner", 600, 900, "coast", 4320,
                         "Repair rejects, fifty due per accepted lamp.")
        m.advance("lamps", note)
        self.rejects(c, m.advance, "lamps", note)
        self.assertEqual(m.outstanding("lamps"), 300)
        m.pay("refiner", "cook", 100, "Rice")
        m.settle("lamps", 200, "Four accepted.")
        self.rejects(c, m.settle, "lamps", 300, "Already partly paid")
        self.assertEqual(m.outstanding("lamps"), 100)
        m.settle("lamps", 100, "Two repaired.")
        self.assertEqual(self.replay(c).balance("refiner"), 800)
        self.rejects(c, m.settle, "lamps", 1, "No double payment")

    def test_loan_transfer_and_local_date_survive_rate_change(self):
        c = Chronicle()
        c.add_world("yard", rate=2)
        m = c.markets
        m.fund("lender", 90, "Reserve")
        m.fund("borrower", 10, "First crop")
        note = TradeNote("lender", "borrower", 90, 100, "yard", Fraction(9, 2),
                         "One harvest extension on request", loan=True, security="Tools")
        m.advance("note", note)
        self.rejects(c, m.assign, "note", "new", "")
        m.assign("note", "new", "Borrower counterstamped the transfer.")
        c.advance(2)
        c.change_rate("yard", 1, "Pass closed")
        self.assertFalse(m.due_now("note"))
        c.advance(Fraction(1, 2))
        self.assertTrue(m.due_now("note"))
        self.assertEqual(m.outstanding("note"), 100)
        m.settle("note", 100, "Collected")
        self.assertFalse(m.due_now("note"))
        self.assertEqual(self.replay(c).balance("new"), 100)

    def test_sword_cash_needs_working_capital(self):
        c = swollen_sheath()
        m = c.markets
        m.sell("reed", "traveller", "smith", 480, "Cash today")
        self.assertEqual(m.balance("smith"), 40)
        self.rejects(c, m.pay, "smith", "finisher", 80, "Cannot yet afford work")
        m.fund("smith", 40, "An old invoice clears")
        m.pay("smith", "finisher", 80, "Sheath and finishing")
        m.mend("reed", "smith", "Restored", "New sheath")
        m.sell("reed", "smith", "guard", 700, "Collected")
        self.assertEqual(self.replay(c).balance("smith") - 520 - 40, 140)

    def test_commission_locks_custody_and_preserves_floor(self):
        c = swollen_sheath()
        display(c)
        m = c.markets
        self.assertEqual(m.ware("reed").holder, "smith")
        self.assertEqual(m.ware("reed").owner, "traveller")
        self.assertEqual(m.balance("traveller"), 0)
        self.assertEqual(m.balance("smith"), 440)
        self.rejects(c, display, c)
        self.rejects(c, m.sell, "reed", "traveller", "guard", 700, "Wrong holder")
        self.rejects(c, m.sell, "reed", "smith", "guard", 679, "Too low")
        self.rejects(c, m.sell, "reed", "smith", "guard", 701, "Cannot pay")
        self.assertEqual(m.sell("reed", "smith", "guard", 700, "Accepted"), 560)
        self.assertEqual(self.replay(c).balance("smith"), 580)
        self.assertIsNone(m.listing("reed"))

    def test_unsold_returns_no_proceeds(self):
        c = swollen_sheath()
        m = c.markets
        display(c)
        m.unsold("reed", "traveller", "No buyer")
        self.assertEqual(self.replay(c).balance("smith"), 440)
        self.assertEqual(m.balance("traveller"), 0)
        self.assertEqual(m.ware("reed").holder, "traveller")
        self.assertIn("Fresh sheath", m.ware("reed").condition)

    def test_auction_deposits_and_revisions(self):
        c = mourning_jar()
        m = c.markets
        self.assertEqual(m.balance("collector"), 360)
        self.rejects(c, m.bid, "moon", "healer", 280, 275, "Over private limit")
        self.rejects(c, m.bid, "moon", "healer", 350, 500, "Over funds")
        self.rejects(c, m.bid, "moon", "owner", 230, 300, "Vendor")
        m.bid("moon", "healer", 280, 290, "Paddle")
        m.bid("moon", "healer", 290, 290, "Raised once")
        self.assertEqual(m.balance("healer"), 290)
        self.rejects(c, m.sell, "moon", "clerk", "collector", 260, "Lower bid")
        self.rejects(c, m.sell, "moon", "clerk", "healer", 280, "Outdated")
        self.assertEqual(m.sell("moon", "clerk", "healer", 290, "Hammer"), 270)
        result = self.replay(c)
        self.assertEqual(result.balance("collector"), 400)
        self.assertEqual(result.balance("healer"), 40)
        self.assertEqual(result.balance("clerk"), 20)
        self.assertFalse(m.bids("moon"))

    def test_failed_payment_leaves_deposit_and_goods_intact(self):
        c = mourning_jar()
        m = c.markets
        m.pay("collector", "tailor", 200, "An earlier bill")
        self.rejects(c, m.sell, "moon", "clerk", "collector", 260, "Short")
        self.assertEqual(m.balance("collector"), 160)
        self.assertEqual(m.ware("moon").holder, "clerk")
        m.retract("moon", "collector", "Withdraws")
        self.rejects(c, m.retract, "moon", "collector", "Double refund")
        m.bid("moon", "healer", 200, 300, "Below reserve")
        self.rejects(c, m.sell, "moon", "clerk", "healer", 200, "Reserve")
        m.unsold("moon", "owner", "Inscription disputed")
        self.assertEqual(m.balance("collector"), 200)
        self.assertEqual(self.replay(c).balance("healer"), 330)

    def test_physical_ware_moves_after_owner_and_never_while_listed(self):
        c = swollen_sheath()
        a, m = c.atlas, c.markets
        a.add_place("pass", Place("reach", "Mountain pass"))
        a.add_route("steps", Route("forge", "pass", duration=20))
        self.rejects(c, m.carry, "reed", "traveller", "Still here")
        walk = a.plan("forge", "pass", actor="traveller")
        a.travel("traveller", walk.legs[0])
        self.rejects(c, m.sell, "reed", "traveller", "smith", 480, "Gone")
        m.carry("reed", "traveller", "Xu leaves with the blade.")
        self.assertEqual(m.ware("reed").place, "pass")
        a.locate("smith", "pass", reason="Shen follows after closing.")
        m.consign("reed", Listing("smith", 500, 10, "Sell at the pass"))
        a.locate("smith", "forge", reason="Shen leaves the booth.")
        self.rejects(c, m.carry, "reed", "smith", "No authority")
        self.assertEqual(self.replay(c).ware("reed").place, "pass")

    def test_disallow_bad_charges_and_replay_of_created_cash(self):
        c = swollen_sheath()
        m = c.markets
        listing = Listing("smith", 680, 60, "Display", expenses=600, supplier="finisher")
        self.rejects(c, m.consign, "reed", listing)
        self.assertEqual(m.ware("reed").holder, "traveller")
        with self.assertRaises(ValueError):
            replace(listing, fee=100)
        m.sell("reed", "traveller", "smith", 480, "Accepted")
        data = json.loads(c.dumps())
        data["events"][-1][-2] = 800
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
