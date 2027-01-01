"""Household purchasing power, live markets, paid work and persistent custody."""

import json
from unittest import TestCase

from living_wuxia import (Body, Chronicle, Crop, Market, Person, Place,
                          Service, SpiritStone, Ware, start_world)
from living_wuxia.background import Ambition, SeekGoods
from living_wuxia.economy import DAY


class DistrictTests(TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("river", 2)
        for p in ("dock", "hill"):
            c.atlas.add_place(p, Place("river", p.title()))
        for person in ("boatman", "merchant", "potter"):
            c.people.add_person(person, Person(person.title()), Body("Human"), place="dock")
        c.markets.fund("boatman", 500, "Earned wages")
        self.e = c.economy
        self.e.open("yard", "dock", reason="Willowwake lamp yard")
        self.e.open("pass", "hill", price_level=145, wage_level=85, silver=800,
                    fee=20, reason="Snowbound village")

    def test_willowwake_household_and_money_are_plans_only(self):
        e, c = self.e, self.c
        before = c.dumps()
        self.assertEqual(e.change("yard"), (9, 90))
        self.assertEqual(e.change("pass"), (7, 80))
        self.assertEqual([e.ask("yard", k) for k in ("grain", "meal", "staff", "spear", "weapon")],
                         [2, 3, 22, 240, 900])
        self.assertEqual(e.wage("yard", minutes=240), 20)
        self.assertEqual(e.wage("yard", "smith"), 80)
        ordinary = e.budget("yard")
        self.assertEqual((ordinary.income, ordinary.costs, ordinary.margin), (800, 650, 150))
        self.assertEqual(e.budget("yard", workdays=15).margin, -50)
        self.assertEqual(e.budget("yard", fed=True, housed=True, debt=0).costs, 50)
        self.assertLess(e.budget("pass").margin, 0)
        self.assertEqual(before, c.dumps())

    def test_physical_stone_spread_and_spent_shell(self):
        e, c = self.e, self.c
        stone = SpiritStone("River", "Warm", "Clean", "Steady", "lamp night", 10, 10)
        c.markets.register("lamp", Ware("River stone", "Sound", "dock", "merchant", "merchant",
                                        stone), reason="Inspected at the yard.")
        def offer():
            return e.assay("yard", "lamp", character="Warm", sound=True)
        self.assertEqual((e.ask("yard", "stone"), offer()), (300, 240))
        self.assertEqual(e.assay("yard", "lamp", character="Frost", sound=True), 0)
        self.assertEqual(e.assay("yard", "lamp", character="Warm", sound=False), 0)
        c.markets.drain("lamp", "merchant", 4, "Four nights")
        self.assertEqual(offer(), 135)
        c.markets.drain("lamp", "merchant", 6, "Six nights")
        self.assertEqual(offer(), 20)
        self.assertEqual(c.markets.balance("merchant"), 0)

    def test_order_book_changes_advice_only_until_expiry(self):
        c, e = self.c, self.e
        c.commerce.open("tea", Market("dock", "Gold tea", "brick", 10, 4, 15, 1, 3),
                        source="Port notices")
        e.revise("yard", "gold tea", reference=10, normal=10, board="tea", reason="Auction")
        normal = e.ask("yard", "gold tea")
        c.background.plan("pot", Ambition("merchant", "dock", "Buy tea",
                          (SeekGoods("tea", 10, 15, 10),)), first=1, reason="Stock the shop")
        c.markets.fund("merchant", 75, "Trade purse")
        c.intervals.begin("watch", "potter", 2, activity="Watch", limits="Stay",
                          interrupt_for="Danger")
        self.assertEqual(c.background.run().reason, "endpoint")
        c.intervals.end("Back to work")
        self.assertEqual(e.quote("yard", "gold tea").orders, 5)
        self.assertGreater(e.ask("yard", "gold tea"), normal)
        self.assertEqual(c.markets.spendable("merchant"), 0)
        c.advance(5)
        self.assertEqual(e.ask("yard", "gold tea"), normal)
        self.assertEqual(c.markets.spendable("merchant"), 75)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_transport_replacement_spoilage_and_custom_commodity(self):
        c, e = self.c, self.e
        e.revise("yard", "salt", reference=10, freight=2, loss=20, reason="Spray damage")
        self.assertEqual(e.ask("yard", "salt"), 15)
        self.assertEqual(e.ask("yard", "salt", replacement=18), 25)
        e.revise("yard", "salt", demand=200, reason="Road closed")
        self.assertEqual(e.ask("yard", "salt"), 30)
        self.assertGreater(e.ask("yard", "weapon", grade=3, quality=5),
                           e.ask("yard", "weapon", grade=2, quality=5))
        with self.assertRaises(ValueError):
            e.revise("yard", "salt", loss=100, reason="Gone")
        with self.assertRaises(KeyError):
            e.ask("pass", "salt")
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_sale_is_single_funded_local_handover_with_shipment_basis(self):
        c, e = self.c, self.e
        c.harvest.reap("reed", Crop("Reed", "stem", "dock", "merchant", 1, 8, "Field",
                                     "Broker", "merchant", "Free", "Summer", shelf_life=11 * DAY))
        e.offer("yard", "herb", "reed", seller="merchant", reason="Open")
        e.revise("yard", "herb", normal=8, reason="A full rack")
        c.services.set("counter", Service("dock", "Reed", 2, provider="merchant"),
                       reason="An alternate sale")
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.markets.bind_stock("counter", "reed", "Duplicate claim")
        for payer, limit in (("boatman", 5), ("potter", 100)):
            with self.assertRaises(ValueError):
                e.purchase("reed", "load", payer, 4, limit=limit, reason="One order")
        self.assertEqual(c.dumps(), before)
        sale = e.purchase("reed", "load", "boatman", 4, limit=60, reason="To ship")
        self.assertEqual(sale.total, 48)
        self.assertEqual(c.commerce.account("load").basis.acquisition, 48)
        self.assertEqual(c.commerce.account("reed").receipts, 48)
        self.assertEqual((c.markets.balance("boatman"), c.markets.balance("merchant")), (452, 48))
        self.assertEqual(e.quote("yard", "herb").recent, 4)
        self.assertGreater(e.ask("yard", "herb"), 12)
        with self.assertRaises(ValueError):
            e.record("yard", "herb", 4, 48, seller="merchant", buyer="boatman", reason="To ship")
        c.advance(4 * DAY)
        self.assertEqual(e.quote("yard", "herb").recent, 0)
        self.assertEqual(e.stock("yard", "herb"), {"reed": 4})
        c.advance(2 * DAY)
        self.assertFalse(e.stock("yard", "herb"))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
        raw = json.loads(c.dumps())
        next(row for row in raw["events"] if row[:2] == ["economy", "purchase"])[-1] += 1
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(raw))

    def test_penniless_start_limited_shift_then_groceries(self):
        c = start_world(seed=42, blueprint=dict(site="market", coins=0, economy=dict(
            capital=20, wage_level=100, price_level=100, portions=2, freight=0)))
        initial = c.reserves.get("player", "stamina").amount
        with self.assertRaises(ValueError):
            c.exploration.go("provisions")
        self.assertIn("labour", c.exploration.guide())
        c.exploration.go("labour")
        self.assertEqual(c.now, 240)
        self.assertEqual(c.reserves.get("player", "stamina").amount, initial - 4)
        # The carrier bought five bundles during the first shift, funding one more.
        self.assertEqual(c.markets.entries("vendor")[1].payer, "carrier")
        c.exploration.go("labour")
        self.assertEqual(c.now, 480)
        self.assertEqual(c.markets.balance("vendor"), 0)
        with self.assertRaises(ValueError):
            c.exploration.go("labour")
        c.exploration.go("provisions")
        self.assertEqual(c.markets.balance("player"), 38)
        self.assertEqual(c.markets.balance("vendor"), 2)
        flow = c.economy.statement("vendor")
        self.assertEqual((flow.external, flow.received, flow.paid, flow.closing), (20, 22, 40, 2))
        self.assertEqual(c.economy.statement("vendor", since=241).opening, 20)
        self.assertEqual(c.harvest.available("district/rice"), 1)
        self.assertEqual(Chronicle.loads(c.dumps(compact=True)).dumps(), c.dumps())

    def test_reprice_is_prospective_and_local(self):
        e = self.e
        other = e.budget("pass")
        first = e.budget("yard")
        e.reprice("yard", price_level=150, reason="Three poor harvests")
        self.assertLess(e.budget("yard").margin, first.margin)
        e.reprice("yard", wage_level=150, reason="The porters renegotiated")
        self.assertEqual(e.wage("yard"), 60)
        self.assertEqual(e.budget("pass"), other)
        self.assertEqual(self.c.markets.balance("boatman"), 500)
        self.assertEqual(Chronicle.loads(self.c.dumps()).dumps(), self.c.dumps())

    def test_failed_institutional_purchase_has_no_partial_effects(self):
        c = start_world(seed=42, blueprint=dict(site="market", coins=200))
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.economy.purchase("district/rice", "salt", "player", 1, estate="polity",
                               limit=200, reason="Spend the council purse")
        self.assertEqual(c.dumps(), before)
        c.economy.purchase("district/rice", "porridge", "steward", 1, estate="polity",
                           limit=200, reason="Approved expense")
        self.assertEqual(c.harvest.lot("porridge").holder, "steward")
        self.assertEqual(c.markets.balance("steward"), 0)
        self.assertEqual(c.economy.history("district", "grain")[-1].buyer, "polity")
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
