"""The game, its keeper and the books must agree on one developing world."""

from unittest import TestCase

from living_wuxia import Chronicle, start_world
from living_wuxia.economy import DAY


def wait(c, days):
    c.intervals.begin("stay", "player", c.reading("sky") + DAY * days,
                      activity="Attend the library", limits="Remain here", interrupt_for="Danger")
    result = c.background.run()
    if result.reason != "endpoint":
        raise AssertionError(result)
    c.intervals.end("The visit ends.")
    c.scenes.pause("player", "A new notice has gone up.", location="Home")


def branch(**terms):
    return start_world(seed=42, blueprint=dict(people="human", rank=3, site="home",
                       family={"kind": "none"}, coins=1000, qi=0, qi_capacity=15,
                       sect=dict(kind="disciple", members=50, treasury=800),
                       estates={"sect": dict(vein=True, **terms)}))


class WorldTradeTests(TestCase):
    def test_established_sect_pays_for_firing_and_receives_first_sale(self):
        c = branch()
        before = c.dumps()
        brief = c.continuity.keeper()
        self.assertIn("vein grade", brief.render())
        self.assertNotIn("vein grade", brief.player.render())
        self.assertNotIn("800", c.panels.render("sect", width=96))
        self.assertEqual(c.dumps(), before)
        wait(c, 10)
        self.assertTrue(c.husbandry.stock("sect"))
        self.assertTrue(c.economy.stock("neighbourhood", "herb"))
        wages = c.markets.balance("sect/teacher")
        self.assertGreater(wages, 0)
        self.assertEqual(c.markets.balance("sect"), 800 - wages)
        jobs = [k for k, j in c.fabrication._jobs.items() if j.state == "finished"]
        self.assertGreaterEqual(len(jobs), 1)
        key = jobs[0]
        price = c.fabrication.sell(key, "player", "neighbourhood", reason="The agreed tonic price")
        self.assertEqual(c.creation.get(key).holder, "player")
        self.assertEqual(c.markets.balance("player"), 1000 - price)
        self.assertEqual(c.markets.balance("sect/teacher"), wages)
        self.assertEqual(c.markets.balance("sect"), 800 - wages + price)
        self.assertEqual(c.economy.history("neighbourhood", "pill")[-1].seller, "sect")
        self.assertEqual(c.fabrication.payee(key, "player"), "player")
        c.fabrication.dose(key, "player")
        self.assertGreater(c.reserves.get("player", "qi").amount, 0)
        self.assertEqual(c.creation.batch(key).remaining, 0)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_gate_trade_resale_and_deterioration(self):
        c = branch(refine=False)
        wait(c, 8)
        e = c.economy
        row = c.husbandry.yields("sect")[0]
        price = e.cost(row.lot)
        self.assertEqual(price, e.ask("neighbourhood", "herb", quality=row.quality))
        self.assertIn("herb", c.exploration.guide())
        c.exploration.go("herb")
        self.assertEqual(c.markets.balance("sect"), 800 + price)
        self.assertEqual(c.markets.balance("sect/teacher"), 0)
        lot = next(k for k, _, _ in c.exploration.pack() if c.harvest.lot(k).crop == row.lot)
        e.offer("neighbourhood", "herb", lot, seller="player", reason="A spare stem.")
        self.assertEqual(e.recipient(lot, "player"), "player")
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
        c.advance(15 * DAY)
        self.assertFalse(e.stock("neighbourhood", "herb"))
        with self.assertRaises(ValueError):
            e.cost(lot)

    def test_sole_founder_and_overcrowding(self):
        c = start_world(seed="branch", blueprint=dict(founding="ruined-sect",
                        arrival="transmigrated", age=21, people="human",
                        estates={"founding": {"vein": {"grade": 2, "affinity": "Water"}}}))
        self.assertEqual(c.estates.report("founding").members, 1)
        self.assertFalse(c.estates.report("founding").facilities)
        self.assertEqual(c.admissions.vacancies("founding/intake"), 0)
        self.assertEqual(c.markets.balance("founding"), 0)
        self.assertFalse(c.husbandry.stock("founding"))
        self.assertIn("Water vein", c.continuity.keeper().render())
        self.assertNotIn("Water vein", c.continuity.player().render())
        self.assertNotIn("Water vein", c.panels.render("sect", width=96))
        c = branch()
        self.assertGreater(c.admissions.vacancies("sect/intake"), 0)
        c.estates.wear("sect", "kitchen", 80, reason="Flood")
        self.assertEqual(c.admissions.vacancies("sect/intake"), 0)
        self.assertEqual(c.organisations.report("sect").direct, 50)

    def test_monthly_work_does_not_conflict_or_spend_for_the_player(self):
        c = branch()
        cash = sum(c.markets._cash.values())
        wait(c, 35)
        self.assertEqual(c.markets.balance("player"), 1000)
        self.assertEqual(c.estates.due("polity"), 0)
        self.assertEqual(c.estates.due("vendor"), 0)
        self.assertTrue(any(e.reason == "Maintenance of polity" for e in c.markets.entries("polity")))
        self.assertEqual(cash, sum(c.markets._cash.values()))
        self.assertEqual(Chronicle.loads(c.dumps(compact=True)).dumps(), c.dumps())

    def test_route_market_then_a_city_school_gains_real_facilities(self):
        c = start_world(seed=4, blueprint=dict(age=22, people="human", coins=100, stamina=36,
                        rank=3, site="market", location=dict(land="Long Meridian")))
        go = c.exploration.go
        go("low", seed="kelp")
        self.assertIn("provisions", c.exploration.guide())
        go("city")
        self.assertIn("labour", c.exploration.guide())
        for way in ("streets", "bazaar", "terrace", "compound", "rest", "convene"):
            go(way)
        go("found", option="sect")
        key = next(k for k in c.estates.keys() if k.endswith("/banner"))
        self.assertEqual(c.estates.capacity(key, "furnace"), 0)
        go("annex", option="ridge")
        go("raise", option="kiln")
        go("raise", option="yard")
        self.assertEqual(c.estates.capacity(key, "furnace"), 2)
        self.assertEqual(c.estates.capacity(key, "yard"), 2)
        self.assertEqual(c.markets.balance(key), 4)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_public_kitchen_consumes_finite_stock_without_a_hidden_subsidy(self):
        for purse, served in ((0, False), (500, True)):
            with self.subTest(purse=purse):
                c = start_world(seed=42, blueprint=dict(site="home", economy=dict(
                                public_fund=purse, portions=10, relief=2)))
                wait(c, 8)
                rows = c.economy.history("district", "grain")
                self.assertEqual(bool(rows), served)
                if served:
                    sale, = rows
                    self.assertEqual(sale.buyer, "polity")
                    self.assertEqual(sale.seller, "vendor")
                    self.assertEqual(c.markets.balance("polity"), purse - sale.total)
                    self.assertEqual(c.harvest.available("district/rice"), 10 - sale.quantity)
                else:
                    self.assertEqual(c.harvest.available("district/rice"), 10)
                self.assertEqual(c.markets.balance("steward"), 0)
                self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
