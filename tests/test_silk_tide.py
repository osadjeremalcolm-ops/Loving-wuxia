"""The same recorded offer, the same loan and two different arrivals."""

from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

from living_wuxia import Chronicle, Market
from living_wuxia.archives import Archive, open_book
from living_wuxia.background import Ambition, Reprice, WithdrawOrder
from living_wuxia.silk_tide import before_market, silk_tide


class SilkTideTests(unittest.TestCase):
    def test_damage_changes_the_balance_and_the_visitor_not_the_player_answer(self):
        for wet, lost, net, remaining, words in ((False, 0, 280, 0, "second frame"),
                                                (True, 5, -220, 220, "night treadle")):
            c = silk_tide(rain=wet)
            self.assertEqual(c.now, 38)
            self.assertEqual(c.background.run().due, ("review/request/1",))
            self.assertEqual(len(c.social.answers("activity/request/1")), 1)
            self.assertIn(words, c.scenes.resume().last.statement)
            self.assertFalse(c.known("keeper", "market/wake"))
            self.assertNotIn("1720", c.scenes.inspect())
            self.assertEqual(c.commerce.order("activity/offer/1").bid, 80)
            self.assertEqual([a.price for a in c.commerce.prices("tent")], [95, 100])
            self.assertEqual(c.commerce.sales("wake")[0].quantity, 20 - lost)
            self.assertEqual(c.harvest.balance("silk").lost, lost)
            self.assertEqual(c.harvest.balance("silk").total, 20)
            self.assertEqual(c.commerce.account("activity/haul/1").net_cash, net)
            self.assertEqual(c.markets.outstanding("float"), remaining)
            self.assertEqual(c.markets.balance("lin"), max(0, net))
            self.assertEqual(c.markets.balance("porters"), 120)
            self.assertEqual(c.markets.balance("he"), 1600)
            self.assertEqual(sum(c.markets.balance(p) for p in ("su", "lin", "he", "qiu", "porters")),
                             3920)
            self.assertEqual(c.commerce.held("su"), 0)
            self.assertEqual(json.loads(c.dumps())["format"], "lw-33")

    def test_buyer_withdraws_after_the_quote_without_remote_warning_or_forced_sale(self):
        c = before_market()
        c.background.plan("cancel", Ambition("su", "willow", "Cancel the order",
                          (WithdrawOrder("wake"),)), first=370, reason="The festival is postponed.")
        c.background.run()
        self.assertEqual(c.commerce.heard("wake", "lin").bid, 100)
        self.assertIsNone(c.commerce.board("wake").bid)
        self.assertEqual(c.commerce.board("wake").lowest, 90)
        self.assertFalse(c.commerce.sales("wake"))
        self.assertEqual(c.harvest.available("activity/haul/1"), 20)
        self.assertEqual(c.markets.outstanding("float"), 1720)
        self.assertEqual(c.markets.spendable("su"), 2200)

    def test_no_purchase_on_expired_unknown_or_corrected_information(self):
        for which in ("stale", "missing", "changed"):
            c = before_market()
            if which == "missing":
                c.background.cancel("look", reason="No one can read the board.")
                out = c.background.revisions("out")[-1].ambition
                c.background.revise("out", replace(out, options=(replace(out.options[0], subject=""),)),
                                    reason="Visit the weaver anyway.")
            elif which == "stale":
                bid = c.background.revisions("offer")[-1].ambition
                c.background.revise("offer", replace(bid, options=(replace(bid.options[0], within=11),)),
                                    reason="A short quotation window.")
            else:
                c.background.run(limit=4)
                c.tell("lin", "market/wake", "Courier", "Wait for the second bell.")
            c.background.run()
            with self.subTest(which=which):
                self.assertEqual(c.atlas.position("lin"), "steps")
                self.assertFalse(c.commerce.sales("loom"))
                self.assertEqual(c.markets.balance("porters"), 0)
                self.assertEqual(c.markets.balance("lin"), 1720)
                self.assertEqual(c.harvest.available("silk"), 20)

    def test_closed_return_road_leaves_the_original_load_and_loan_upriver(self):
        c = before_market()
        c.atlas.set_route_conditions("down", closed=True, reason="Rockfall")
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertEqual(c.harvest.available("activity/buy/1"), 20)
        self.assertEqual(c.markets.balance("lin"), 120)
        self.assertEqual(c.markets.outstanding("float"), 1720)
        self.assertFalse(c.commerce.prices("tent"))
        self.assertFalse(c.known("keeper"))

    def test_merchant_can_withhold_a_cargo_that_cannot_break_even_here(self):
        c = before_market(rain=True)
        offer = c.background.revisions("pitch")[-1].ambition
        c.background.revise("pitch", replace(offer, options=(replace(offer.options[0], cover=True),)),
                            reason="Hold for winter unless this market can cover the load.")
        c.background.run()
        self.assertFalse(c.commerce.prices("tent"))
        self.assertFalse(c.commerce.sales("wake"))
        self.assertEqual(c.harvest.available("activity/haul/1"), 15)
        self.assertGreater(c.commerce.account("activity/haul/1").break_even, 105)

    def test_a_seller_can_choose_to_cover_costs_before_cutting_a_price(self):
        c = before_market()
        c.background.cancel("sale", reason="Su cannot collect today.")
        c.background.cancel("request", reason="Tend the stall until it closes.")
        c.background.plan("cut", Ambition("lin", "willow", "Recover the cost of the load",
                          (Reprice("tent", "cover"),)), first=393, period=3, through=399,
                          reason="Clear surplus only above cost.")
        c.background.run()
        self.assertEqual(c.commerce.account("activity/haul/1").break_even, 86)
        self.assertEqual([a.price for a in c.commerce.prices("tent")], [95, 100, 95, 90, 86])

    def test_one_decision_per_reload_and_a_real_refusal(self):
        for rain in (False, True):
            c = before_market(rain=rain)
            direct = Chronicle.loads(c.dumps())
            direct.background.run()
            for _ in range(20):
                result = c.background.run(limit=1)
                c = Chronicle.loads(c.dumps())
                if result.reason == "question":
                    break
            self.assertEqual(c.dumps(), direct.dumps())
            c.social.answer("activity/request/1", "keeper", "decline")
            c.intervals.resolve("review/request/1", "The spare frame is promised to a widow.")
            c.intervals.end("Finish threading the loom.")
            self.assertFalse(Chronicle.loads(c.dumps()).social.agreed("activity/request/1"))

    def test_book_preserves_the_market_and_waiting_visitor(self):
        c = silk_tide(rain=True)
        pending = c.scenes.resume()
        c.commerce.open("tea", Market("steps", "Tea", "brick", 5, 3, 8, 1, 5), source="Winter")
        self.assertEqual(c.scenes.resume(), pending)
        with TemporaryDirectory() as path:
            db = Archive(Path(path) / "record.db", "Silk", rules="Scale IX")
            first = db.start(c, handover="Lin is waiting.")
            book = Path(path) / "book"
            rules = Path(__file__).resolve().parents[1] / "rules"
            db.transfer_book(first, book, rules_dir=rules)
            loaded = open_book(book, rules_dir=rules).session()
            self.assertEqual(loaded.scenes.resume(), pending)
            self.assertEqual(loaded.commerce.account("activity/haul/1").net_cash, -220)
            self.assertEqual(loaded.dumps(), c.dumps())
