"""Only offers backed by actual lots and purses affect the price heard on the street."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia import (Body, Chronicle, Crop, Market, Person, Place, PublicFund, Route,
                          Service)
from living_wuxia.background import (Ambition, Haul, ReadBoard, Relay, Reprice, SeekGoods,
                                     Shop, StockStall, WithdrawOrder)
from living_wuxia.personality import Goal, Temperament


class MarketTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("river", 2, reading=100)
        for site in ("dock", "mill"):
            c.atlas.add_place(site, Place("river", site.title()))
        for who in ("pc", "lu", "yu", "mei", "bo", "jia"):
            c.people.add_person(who, Person(who.title()), Body("Human", senses=("sight", "hearing")),
                                place="dock")
        c.atlas.add_route("road", Route("dock", "mill", duration=3))
        c.atlas.set_budget("lu", "walk", 10, reason="Rested")
        self.rice = Crop("Bell rice", "sack", "dock", "mei", 1, 4, "Mei", "Mei", "Mei",
                         "Rent paid", "First crop", shelf_life=23, weight=1)
        c.harvest.reap("white", self.rice)
        c.harvest.reap("red", replace(self.rice, holder="bo", owner="Bo"))
        c.markets.fund("lu", 90, "Wages")
        c.markets.fund("yu", 70, "Festival fund")
        self.rule = Market("dock", "Bell rice", "sack", 10, 6, 15, 2, 3)
        c.commerce.open("rice", self.rule, source="Dock records")
        c.commerce.open("flour", replace(self.rule, product="Flour"), source="Dock records")
        c.commerce.stall("meis", "rice", "mei", minimum=7, terms="At the landing")
        c.commerce.stall("bos", "rice", "bo", terms="Under the lanterns")

    def plan(self, key, at, who, action, *, place="dock", **options):
        self.c.background.plan(key, Ambition(who, place, key, (action,)), first=100 + at,
                               reason="Follow the quay rules.", **options)

    def begin(self, end=20):
        self.c.intervals.begin("work", "pc", 100 + end, activity="Mend the net", limits="Stay",
                               interrupt_for="A request")

    def reload(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def test_reservation_survives_reload_and_blocks_spending_and_public_conversion(self):
        c = self.c
        self.plan("want", 1, "lu", SeekGoods("rice", 10, 12, 40, keep=10))
        self.plan("more", 2, "lu", SeekGoods("flour", 3, 10, 40, minimum=2))
        self.plan("again", 3, "lu", SeekGoods("rice", 1, 2, 40))
        self.plan("leave", 4, "lu", WithdrawOrder("rice"))
        self.begin()
        c.background.run(limit=3)
        c = self.reload()
        row = c.commerce.pending("rice", "lu")
        self.assertEqual((row.wanted, row.funded, row.bid), (10, 6, 12))
        self.assertIsNone(c.commerce.pending("flour", "lu"))
        self.assertEqual((c.markets.balance("lu"), c.markets.spendable("lu")), (90, 18))
        self.assertEqual(c.commerce.board("rice").demand, 6)
        with self.assertRaises(ValueError):
            c.markets.pay("lu", "bo", 19, "Too much")
        with self.assertRaises(ValueError):
            c.districts.open("lu", PublicFund("dock", "clerk"))
        c.background.run()
        self.assertEqual(c.markets.spendable("lu"), 90)
        self.assertEqual(c.commerce.order(row.key).withdrawn, 2)
        self.assertFalse(self.reload().commerce.bids("rice"))

    def test_market_deadline_tracks_a_change_of_local_rate(self):
        c = self.c
        self.plan("want", 1, "lu", SeekGoods("rice", 1, 10, 6))
        self.plan("read", 6, "yu", ReadBoard("rice"))
        self.begin(end=7)
        c.background.run(limit=1)
        c.change_rate("river", 4, "Flood tide")
        c.background.run(limit=1)
        self.assertEqual((c.now, c.commerce.held("lu")), (Fraction(7, 4), 10))
        c.background.run()
        self.assertEqual((c.now, c.commerce.held("lu")), (2, 0))
        self.assertIsNone(self.reload().commerce.pending("rice", "lu"))

    def test_partial_fills_release_the_difference_and_leave_another_order_intact(self):
        c = self.c
        self.plan("stock", 1, "mei", StockStall("meis", "white"))
        self.plan("want", 2, "lu", SeekGoods("rice", 5, 12, 30))
        self.plan("second", 3, "lu", SeekGoods("flour", 3, 10, 30))
        self.plan("trade", 4, "lu", Shop("rice", maximum=3), period=2, through=108)
        self.begin()
        c.background.run()
        order = c.commerce.pending("rice", "lu")
        self.assertEqual((order.bought, order.remaining, order.spent), (4, 1, 40))
        self.assertEqual((c.commerce.held("lu"), c.markets.spendable("lu")), (42, 8))
        self.assertEqual((c.markets.balance("mei"), c.harvest.lot("white").quantity), (40, 0))
        self.assertEqual([r.quantity for r in self.reload().commerce.sales("rice")], [3, 1])

    def test_stock_pressure_review_interval_floor_and_ceiling(self):
        c = self.c
        self.plan("stock", 1, "mei", StockStall("meis", "white"))
        self.plan("demand", 2, "lu", SeekGoods("rice", 5, 18, 30))
        self.plan("early", 3, "mei", Reprice("meis"))
        self.plan("review", 4, "mei", Reprice("meis"), period=3, through=113)
        self.plan("clear", 16, "mei", Reprice("meis", "clear"), period=3, through=122)
        self.begin(22)
        c.background.run()
        self.assertEqual([a.price for a in c.commerce.prices("meis")],
                         [10, 12, 14, 15, 15, 13, 11, 9])
        self.assertIsNone(c.background.history("early")[0].choice.action)
        self.assertEqual(c.markets.balance("mei"), 0)
        self.assertEqual(self.reload().commerce.board("rice").lowest, 9)

    def test_sellers_never_count_their_own_bid_and_cannot_sell_to_themselves(self):
        c = self.c
        c.markets.fund("mei", 300, "Savings")
        self.plan("stock", 1, "mei", StockStall("meis", "white"))
        self.plan("demand", 2, "mei", SeekGoods("rice", 10, 18, 30))
        self.plan("review", 4, "mei", Reprice("meis"), period=3, through=110)
        self.plan("trade", 6, "mei", Shop("rice"))
        self.begin()
        c.background.run()
        self.assertEqual([a.price for a in c.commerce.prices("meis")], [10, 8, 7, 7])
        self.assertFalse(c.commerce.sales("rice"))

    def test_match_only_a_real_live_competitor_and_shop_cheapest_first(self):
        c = self.c
        self.plan("stock", 1, "mei", StockStall("meis", "white"))
        self.plan("other", 2, "bo", StockStall("bos", "red"))
        self.plan("cut", 5, "bo", Reprice("bos", "clear"))
        self.plan("order", 6, "lu", SeekGoods("rice", 5, 12, 30))
        self.plan("take", 7, "lu", Shop("rice", maximum=1, prefer=("meis",)))
        self.plan("match", 8, "mei", Reprice("meis", "match"))
        self.plan("rest", 9, "lu", Shop("rice", prefer=("meis",)))
        self.begin()
        c.background.run()
        self.assertEqual([(s.seller, s.total) for s in c.commerce.sales("rice")],
                         [("bo", 8), ("mei", 32)])
        self.assertIsNone(c.commerce.pending("rice", "lu"))
        self.assertEqual(self.reload().commerce.board("rice").stock, 3)

    def test_a_shared_counter_waits_for_priority_then_rechecks_remaining_goods(self):
        c = self.c
        self.plan("stock", 1, "mei", StockStall("meis", "white"))
        for at, who in enumerate(("lu", "yu"), start=2):
            self.plan(who, at, who, SeekGoods("rice", 4, 10, 30))
            self.plan(who + "-buy", 4, who, Shop("rice"))
        self.begin()
        pause = c.background.run()
        self.assertEqual(pause.reason, "conflict")
        self.assertIn("lot/white", pause.disputed)
        self.assertFalse(c.commerce.sales("rice"))
        c.background.act("yu-buy", reason="Yu has the first ticket")
        c.background.run()
        self.assertEqual([s.buyer for s in self.reload().commerce.sales("rice")], ["yu"])
        self.assertEqual(c.commerce.held("lu"), 40)

    def test_dynamic_contact_makes_real_memories_of_the_specific_seller(self):
        c = self.c
        c.relationships.follow("mei", "lu")
        self.plan("stock", 1, "mei", StockStall("meis", "white"))
        self.plan("order", 2, "lu", SeekGoods("rice", 2, 12, 30))
        self.plan("take", 3, "lu", Shop("rice"))
        self.begin()
        c.background.run()
        self.assertEqual(c.relationships.history("mei", "lu")[0].event, "customer")
        self.assertEqual(self.reload().relationships.history("lu", "mei")[0].subject, "meis")

    def test_protected_seller_keeps_control_without_personal_rejection(self):
        c = self.c
        self.plan("stock", 1, "mei", StockStall("meis", "white"))
        self.plan("order", 2, "lu", SeekGoods("rice", 2, 12, 30))
        c.personality.set("lu", Temperament(("family",)), reason="Provide for the family")
        c.personality.pursue("take", "lu", "dock", (
            Goal("Buy", "family", (Shop("rice"),)),), first=103, reason="Food")
        self.begin()
        c.background.run(limit=2)
        c.background.protect("mei")
        c.background.run()
        self.assertFalse(c.commerce.sales("rice"))
        self.assertFalse(self.reload().personality.memory("lu", "Buy", "setback"))

    def test_report_is_public_and_a_relay_keeps_the_original_timestamp(self):
        c = self.c
        self.plan("want", 1, "lu", SeekGoods("rice", 12, 12, 4))
        self.plan("read", 2, "yu", ReadBoard("rice"))
        self.plan("tell", 7, "yu", Relay("bo", "market/rice", "Yu"))
        self.begin()
        c.background.run()
        view = c.commerce.heard("rice", "bo")
        self.assertEqual((view.when, view.bid, view.at_bid), (1, 12, 7))
        self.assertIsNone(c.commerce.board("rice").bid)
        self.assertIsNone(c.commerce.heard("rice", "pc"))
        self.assertNotIn("lu", view.words(self.rule))
        self.assertEqual(self.reload().commerce.heard("rice", "bo"), view)
        c.tell("bo", "market/rice", "Lu", "That bid was cancelled.")
        self.assertIsNone(c.commerce.heard("rice", "bo"))

    def test_one_lot_one_stall_correct_measure_and_shelf_life(self):
        c = self.c
        c.harvest.reap("wrong", replace(self.rice, unit="bowl"))
        c.commerce.stall("other", "rice", "mei", terms="Side door")
        self.plan("wrong", 1, "mei", StockStall("meis", "wrong"))
        self.plan("stock", 2, "mei", StockStall("meis", "white"))
        self.plan("double", 3, "mei", StockStall("other", "white"))
        self.plan("missing", 4, "bo", StockStall("bos", "future"))
        self.plan("order", 5, "lu", SeekGoods("rice", 2, 12, 30))
        self.plan("take", 23, "lu", Shop("rice"))
        self.begin(24)
        c.background.run(limit=5)
        self.assertEqual(c.commerce.board("rice").stock, 4)
        self.assertEqual(len(c.commerce.prices("meis")), 1)
        c.background.run()
        self.assertFalse(c.commerce.sales("rice"))
        self.assertEqual(c.commerce.board("rice").stock, 0)
        self.assertEqual(self.reload().commerce.account("white").spoiled, 4)

    def test_manual_sales_respect_market_identity_and_unpriced_sources(self):
        c = self.c
        self.plan("stock", 1, "mei", StockStall("meis", "white"))
        self.begin()
        c.background.run(limit=1)
        c.markets.buy("meis", "lu", "mei", 2, share="bought")
        self.assertEqual(c.commerce.board("rice").last, 10)
        self.assertIsNone(c.commerce.account("white").net_cash)
        self.assertEqual(c.commerce.account("bought").break_even, 10)
        c.harvest.reap("new", replace(self.rice, name="Flour"))
        c.services.set("meis", Service("dock", "Flour", 5, provider="mei"), reason="Change")
        c.markets.bind_stock("meis", "new", "Now flour")
        c.markets.buy("meis", "lu", "mei", share="bread")
        self.assertEqual(self.reload().commerce.board("rice").last, 10)
        self.assertEqual(c.commerce.account("bread").cost, 5)
        self.assertFalse(c.commerce.offers("rice"))

    def test_forwarding_part_of_a_purchase_moves_only_its_share_of_cost(self):
        c = self.c
        self.plan("stock", 1, "mei", StockStall("meis", "white"))
        self.plan("order", 2, "lu", SeekGoods("rice", 4, 12, 30))
        self.plan("trade", 3, "lu", Shop("rice"))
        self.plan("leg", 7, "lu", Haul("road", "mill", 3, stock="activity/trade/1",
                  crop="white", quantity=3, fee=2, payee="porter", loss=1))
        self.begin()
        c.background.run()
        source = c.commerce.account("activity/trade/1")
        arrived = self.reload().commerce.account("activity/leg/1")
        self.assertEqual((source.forwarded, source.remaining, source.break_even), (3, 1, 10))
        self.assertEqual((arrived.remaining, arrived.cost, arrived.break_even), (2, 32, 16))
        self.assertEqual(source.cost + arrived.cost, 42)

    def test_data_validation_and_failed_orders_have_no_side_effects(self):
        c = self.c
        before = c.dumps()
        for call in (lambda: c.commerce.open("more", self.rule, source="Same market"),
                     lambda: c.commerce.stall("third", "rice", "mei", minimum=16, terms="No"),
                     lambda: self.plan("elsewhere", 1, "lu", ReadBoard("rice"), place="mill"),
                     lambda: self.plan("wrong", 1, "lu", SeekGoods("rice", 1, 10, 5, outlet="flour")),
                     lambda: self.plan("wrong", 1, "lu", StockStall("meis", "white")),
                     lambda: Shop("rice", minimum=3, maximum=2),
                     lambda: Reprice("bos", "force"),
                     lambda: SeekGoods("rice", True, 2, 2),
                     lambda: replace(self.rule, step=0)):
            with self.assertRaises(ValueError):
                call()
        self.assertEqual(c.dumps(), before)

    def test_smaller_service_capacity_survives_repricing_and_caps_the_sale(self):
        c = self.c
        self.plan("post", 1, "mei", StockStall("meis", "white"))
        self.plan("order", 2, "lu", SeekGoods("rice", 4, 12, 30))
        self.plan("review", 4, "mei", Reprice("meis"))
        self.plan("trade", 5, "lu", Shop("rice"))
        self.begin()
        c.background.run(limit=1)
        service = c.services.quote("meis").service
        c.services.set("meis", replace(service, capacity=2), reason="Two sacks per customer")
        self.assertEqual(c.commerce.board("rice").stock, 2)
        c.background.run()
        self.assertEqual(self.reload().commerce.sales("rice")[0].quantity, 2)
        self.assertEqual(c.commerce.pending("rice", "lu").remaining, 2)

    def test_changed_stall_or_receipt_breaks_replay(self):
        c = self.c
        self.plan("stock", 1, "mei", StockStall("meis", "white"))
        self.plan("order", 2, "lu", SeekGoods("rice", 4, 12, 30))
        self.begin()
        c.background.run()
        for change in ("price", "terms", "receipt", "version"):
            data = json.loads(c.dumps())
            stall = next(e for e in data["events"] if e[:2] == ["commerce", "stall"])
            if change == "version":
                data["format"] = "lw-32"
            elif change == "price":
                stall[6] = 14
            elif change == "terms":
                stall[-1][0][-1] = "Different"
            else:
                next(e for e in data["events"] if e[1:3] == ["act", "order"])[4]["outcome"] = "Free"
            with self.subTest(change=change), self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
