"""The money, labour, residence and services behind the official account."""

import json
import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.districts import PublicFund, Stage
from living_wuxia.harvest import Crop
from living_wuxia.identity import Body, Person
from living_wuxia.markets import Listing, TradeNote, Ware
from living_wuxia.pearskin_ford import bypass, frame, pearskin_ford, share, winter
from living_wuxia.porcelain_keys import porcelain_keys, roof, settle
from living_wuxia.services import Service
from living_wuxia.stepping_hill import lift, ramp, stepping_hill
from living_wuxia.toll_district import restore, shelter, toll_district


class DistrictTests(unittest.TestCase):
    def rejected(self, c, fn, *args, **kwargs):
        before = c.dumps()
        with self.assertRaises((ValueError, KeyError, TypeError)):
            fn(*args, **kwargs)
        self.assertEqual(c.dumps(), before)

    def reload(self, c):
        saved = c.dumps()
        restored = Chronicle.loads(saved)
        self.assertEqual(restored.dumps(), saved)
        return restored

    def test_local_retention_and_remittance_loss(self):
        c = toll_district()
        c.markets.fund("ore", 80, "Mine concession")
        self.rejected(c, c.districts.collect, "tolls", "ore", 100,
                      share=50, local="villages", basis="Mine")
        self.rejected(c, c.districts.collect, "tolls", "ore", 80,
                      share=20, local="tolls", basis="Mine")
        self.assertEqual(c.districts.collect("tolls", "ore", 80, share=20,
                                             local="villages", loss=3, basis="Mine"), 57)
        c = self.reload(c)
        self.assertEqual(c.markets.balance("villages"), 20)
        self.assertEqual(c.markets.balance("ore"), 0)
        self.assertEqual(c.districts.free("tolls"), 5057)

    def test_restriction_survives_collect_and_lending(self):
        c = toll_district()
        self.assertEqual(c.markets.balance("tolls"), 19000)
        self.assertEqual(c.markets.spendable("tolls"), 5000)
        self.assertEqual(c.markets.spendable("gift"), 0)
        self.rejected(c, c.districts.commit, "inn", "gift", "inns", "beds", 1, authority="Fan")
        self.rejected(c, c.markets.pay, "tolls", "inns", 5001, "Gift")
        self.rejected(c, c.markets.pay, "gift", "inns", 1, "Gift")
        self.rejected(c, c.districts.collect, "tolls", "gift", 10, basis="Claim")
        note = TradeNote("gift", "inns", 5, 6, "fen", 20, "Loan", loan=True)
        self.rejected(c, c.markets.advance, "loan", note)
        self.assertEqual(c.markets.balance("inns"), 0)
        self.assertEqual(c.markets.balance("gift"), 4000)

    def test_cannot_bid_sell_or_buy_against_gift(self):
        c = toll_district()
        for who in ("gift", "agent", "seller"):
            c.people.add_person(who, Person(who), Body("Human"), place="arch")
        m = c.markets
        m.register("pole", Ware("Pole", "Oak", "arch", "seller", "seller"), "Examined")
        self.rejected(c, m.sell, "pole", "seller", "gift", 1000, "Private treaty")
        m.consign("pole", Listing("agent", 1000, 40, "A day", deposit=50))
        self.rejected(c, m.bid, "pole", "gift", 1000, 1500, "Agent")
        c.services.set("seat", Service("arch", "Ticket", 2, provider="seller"), reason="Ferry")
        self.rejected(c, m.buy, "seat", "gift", "seller")
        self.assertFalse(m.bids("pole"))
        self.assertEqual(m.balance("gift"), 4000)

    def test_no_defer_without_agreement(self):
        c = toll_district()
        restore(c)
        self.assertEqual(c.markets.balance("masons"), 7500)
        self.assertEqual(c.districts.free("tolls"), 1500)
        self.assertEqual(c.districts.free("gift"), 0)
        self.rejected(c, shelter, c)
        self.rejected(c, c.districts.defer, "stone", 9999, agreement="Too late")
        self.rejected(c, c.districts.pay, "stone", 1, receipt="Duplicate payment")

    def test_debt_reappears_on_due_date_and_is_paid_once(self):
        c = toll_district()
        restore(c, defer=True)
        self.assertEqual(c.districts.free("tolls"), 2000)
        self.assertEqual(c.districts.free("tolls", include_deferred=True), 1500)
        shelter(c)
        c = self.reload(c)
        d = c.districts
        self.assertNotIn("stone", d.owing("tolls", due_only=True))
        self.rejected(c, d.pay, "stone", 1, receipt="Would invade payroll")
        for key in ("staff", "watch", "tribute"):
            d.pay(key, d.bill(key).amount, receipt="The monthly roll")
        c.advance(7 * 1440)
        self.assertEqual(d.owing("tolls", due_only=True), ("stone",))
        self.assertEqual(d.free("tolls"), -500)
        self.rejected(c, d.pay, "stone", 500, receipt="Short")
        c.markets.fund("tolls", 500, "Voluntary levy")
        self.assertEqual(d.pay("stone", 500, receipt="Final instalment"), 0)
        self.assertEqual(self.reload(c).markets.balance("masons"), 7500)

    def test_bill_cannot_support_two_builds(self):
        c = toll_district()
        restore(c)
        self.rejected(c, c.districts.begin, "bridge", Stage(
            "New arch", "dressers", "Reuse old receipts", 120, bills=("stone",)))

    def test_local_clock_and_interruptions(self):
        c = pearskin_ford()
        frame(c)
        c.change_rate("banks", 2, "Three moons in a day")
        c.advance(3 * 1440 - 1)
        self.rejected(c, c.districts.finish, "loft", "Too soon")
        c.advance(1)
        c.districts.finish("loft", "Dry", uses=("school",), review=6 * 1440 + 2)
        self.assertFalse(c.districts.due("loft"))
        c.advance(1)
        self.assertTrue(self.reload(c).districts.due("loft"))
        c.districts.begin("loft", Stage("Paint", "mill", "Lime", 60))
        c.districts.finish("loft", "The walls leak.", interrupted=True)
        self.assertFalse(c.districts.history("loft")[-1].uses)
        self.rejected(c, c.districts.finish, "loft", "Duplicate")

    def test_stock_and_crew_are_finite(self):
        c = pearskin_ford()
        self.rejected(c, c.districts.begin, "loft",
                      Stage("Mill", "mill", "Line", 80, (("roof", 10), ("missing", 2))))
        self.assertEqual(c.harvest.available("roof"), 12)
        frame(c)
        self.rejected(c, c.districts.begin, "room", Stage("Level", "mill", "Dig", 2))
        c.services.set("saw", Service("ford", "Cut", provider="sawyer"), reason="Rao offers two skills.")
        self.rejected(c, c.districts.begin, "room", Stage("Cut", "saw", "Trim", 2))
        self.assertEqual(c.harvest.balance("roof").used, 12)
        c.advance(6 * 1440)
        c.districts.finish("loft", "Raised")
        self.rejected(c, frame, c, "room")
        self.assertEqual(self.reload(c).harvest.balance("roof").used, 12)

    def test_duplicate_or_unavailable_inputs(self):
        c = pearskin_ford()
        self.rejected(c, Stage, "Level", "mill", "Dig", 2, (("roof", 8), (" roof ", 6)))
        c.harvest.reap("rush", Crop("Rush", "roll", "ford", "sawyer", 1, 2,
                                    "Bank", "Mill", "Town", "School", "Rao", shelf_life=60))
        c.advance(60)
        self.rejected(c, c.districts.begin, "loft",
                      Stage("Mill", "mill", "Line", 5, (("roof", 1), ("rush", 1))))
        self.assertEqual(c.harvest.available("roof"), 12)
        c.people.set_state("sawyer", "dormant", reason="Winter sleep")
        self.rejected(c, c.districts.begin, "loft", Stage("Level", "mill", "Dig", 2))

    def test_counts_and_reuse(self):
        c = pearskin_ford()
        share(c)
        winter(c)
        for series, permanent, present in (("hearths", 17, 18), ("bowls", 64, 66)):
            totals = c.censuses.history(series)[-1].totals
            self.assertEqual(totals.residents.low, permanent)
            self.assertEqual(totals.overnight.low, present)
        bypass(c)
        records = self.reload(c).districts.history("loft")
        self.assertIn("wool storage", records[0].uses)
        self.assertNotIn("wool storage", records[1].uses)
        self.assertFalse(c.services.quote("storage").possible)

    def test_access_after_engineering(self):
        c = stepping_hill()
        self.rejected(c, ramp, c)
        lift(c)
        self.assertEqual(c.reserves.get("mao", "earth").amount, 2)
        self.assertIsNone(c.atlas.plan("bank", "isle", modes=("cart",)))
        self.assertEqual(c.atlas.plan("bank", "isle", modes=("boat",)).arrival, c.now + 33)
        ramp(c)
        self.rejected(c, ramp, c)
        self.assertEqual(self.reload(c).atlas.plan("bank", "isle", modes=("cart",)).arrival,
                         c.now + 45)

    def test_residency_may_change_without_a_single_arrival(self):
        c = porcelain_keys()
        roof(c)
        self.assertFalse(c.services.quote("beds", 22).possible)
        self.assertTrue(c.services.quote("beds", 20).possible)
        settle(c)
        self.rejected(c, settle, c)
        c = self.reload(c)
        self.assertEqual(c.censuses.history("street")[-1].totals.absent.low, 19)
        self.assertEqual(c.censuses.history("host")[-1].totals.overnight.low, 56)
        self.assertEqual([s.keeper for s in c.districts.succession("kiln", "hear claims")],
                         ["guild", None, "boat court"])
        self.assertEqual(c.districts.succession("kiln", "draw water")[-1].keeper, "washerwomen")
        self.assertIsNone(c.households.holder("bai", "sell the kiln"))
        self.assertEqual(len(c.atlas.claims("kiln")), 2)

    def test_replay_rejects_redirected_spending(self):
        c = toll_district()
        restore(c)
        saved = json.loads(c.dumps())
        for event in saved["events"]:
            if event[:3] == ["district", "commit", "giftwork"]:
                event[5] = "wedding"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(saved))
