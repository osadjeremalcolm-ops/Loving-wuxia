"""Trade advances, real bidding limits and a single physical original."""

from dataclasses import replace
import json
import unittest

from living_wuxia import Body, Chronicle, Listing, Person, Place, Routine, TradeNote, Ware
from living_wuxia.background import Ambition, Overture, Respond
from living_wuxia.background_finance import Consign, Hammer, OfferBid, Repay, RetractBid, ReturnLot
from living_wuxia.personality import Goal, Temperament


class FinanceTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("harbour")
        c.add_world("palace", 2, reading=100)
        for key in ("hall", "jetty"):
            c.atlas.add_place(key, Place("harbour", key))
        for name in ("owner", "agent", "lu", "yu", "pc"):
            c.people.add_person(name, Person(name.title()), Body("Human", senses=("hearing",)),
                                place="hall")
        c.markets.register("blade", Ware("Reed", "New", "hall", "owner", "owner"), "Forged")
        c.markets.fund("agent", 12, "Expenses")
        c.markets.fund("lu", 60, "Savings")
        c.markets.fund("yu", 80, "Savings")
        self.listing = Consign("blade", "owner", "pact", 30, 3, 10, expenses=5,
                               supplier="polisher", keep=7)
        self.offer = OfferBid("blade", "agent", 40, 50, "Sealed slip")
        self.hammer = Hammer("blade", "lu")

    def plan(self, key, at, who, action, **options):
        self.c.background.plan(key, Ambition(who, "hall", key, (action,)), first=at,
                               reason="Trade at the fair.", **options)

    def begin(self):
        self.c.intervals.begin("noon", "pc", 30, activity="Watch", limits="Stay here",
                               interrupt_for="A request")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def consent(self):
        c = self.c
        c.social.propose("pact", "owner", ("owner", "agent"), self.listing.terms)
        c.social.answer("pact", "owner", "accept")
        c.social.answer("pact", "agent", "accept")

    def auction(self):
        self.c.markets.consign("blade", Listing("agent", 30, 3, "Sale", deposit=10))

    def test_loan_uses_its_own_clock_acknowledged_assignment_and_optional_partial_payments(self):
        c = self.c
        c.markets.advance("rent", TradeNote("yu", "lu", 20, 24, "palace", 110,
                                           "Winter rent", loan=True))
        self.plan("early", 4, "lu", Repay("rent", "yu"))
        self.plan("first", 5, "lu", Repay("rent", "yu", ceiling=9, partial=True))
        self.plan("old", 6, "lu", Repay("rent", "yu"))
        self.plan("new", 7, "lu", Repay("rent", "owner"), period=1, through=8)
        self.begin()
        c.background.run(limit=2)
        self.assertEqual(c.markets.outstanding("rent"), 15)
        self.assertEqual(c.markets.balance("yu"), 69)
        c.markets.assign("rent", "owner", "Acknowledged by Lu.")
        c = self.replay()
        c.background.run()
        self.assertEqual(c.markets.balance("owner"), 15)
        self.assertEqual(c.markets.balance("lu"), 56)
        self.assertEqual(c.background.history("old")[0].stalled, 1)
        self.assertEqual(c.background.history("new")[-1].successes, 1)
        self.assertFalse(self.replay().markets.due_now("rent"))

    def test_purchase_advance_counts_once_and_keeps_cash_for_food(self):
        c = self.c
        c.markets.advance("lamps", TradeNote("yu", "owner", 30, 60, "harbour", 3,
                                            "Deposit toward lamps"))
        action = Repay("lamps", "owner", keep=35)
        self.plan("all", 3, "yu", action)
        self.plan("part", 4, "yu", replace(action, partial=True), period=1, through=5)
        self.begin()
        c.background.run()
        self.assertEqual(c.markets.balance("owner"), 45)
        self.assertEqual(c.markets.balance("yu"), 35)
        self.assertEqual(c.background.history("all")[0].stalled, 1)
        self.assertEqual(self.replay().markets.outstanding("lamps"), 15)

    def test_missing_recipient_and_protected_purse_cannot_be_substituted(self):
        c = self.c
        c.markets.advance("ink", TradeNote("yu", "owner", 20, 40, "harbour", 1, "Order"))
        with self.assertRaises(ValueError):
            self.plan("wrong", 3, "lu", Repay("ink", "owner"))
        c.atlas.locate("owner", "jetty", reason="Ferry")
        self.plan("right", 3, "yu", Repay("ink", "owner"))
        self.plan("pc", 5, "yu", Repay("ink", "pc"))
        self.begin()
        c.background.run(limit=1)
        c.markets.assign("ink", "pc", "Yu accepts the new holder.")
        c.background.run()
        self.assertEqual(c.markets.balance("pc"), 0)
        self.assertEqual(c.markets.outstanding("ink"), 20)

    def test_two_independent_decisions_can_authorise_an_auction_before_bidding(self):
        c = self.c
        sell = replace(self.listing, agreement="activity/ask/1")
        self.plan("ask", 1, "owner", Overture("agent", "sale", sell.terms, "Owner"))
        self.plan("agree", 2, "agent", Respond("owner", "sale", "accept", "Agreed.", "Agent",
                                               terms=sell.terms))
        self.plan("hand", 3, "agent", sell)
        self.plan("one", 5, "lu", self.offer)
        self.plan("two", 6, "yu", replace(self.offer, amount=37))
        self.plan("pay", 8, "agent", self.hammer)
        self.begin()
        c.background.run(limit=5)
        self.assertEqual(c.markets.balance("lu"), 50)
        self.assertEqual(c.markets.balance("yu"), 70)
        self.assertEqual(c.markets.balance("agent"), 7)
        self.assertEqual(c.markets.balance("polisher"), 5)
        self.assertEqual(c.markets.ware("blade").holder, "agent")
        self.assertEqual(c.markets.ware("blade").owner, "owner")
        c = self.replay()
        c.background.run()
        self.assertEqual(c.markets.ware("blade").holder, "lu")
        self.assertEqual(c.markets.ware("blade").owner, "lu")
        self.assertFalse(c.markets.listing("blade") or c.markets.bids("blade"))
        self.assertEqual([c.markets.balance(p) for p in ("lu", "yu", "owner", "agent", "polisher")],
                         [20, 80, 32, 15, 5])
        self.assertFalse(self.replay().known("pc"))

    def test_changed_fee_silent_counterparty_and_withdrawal_block_custody(self):
        c = self.c
        self.plan("silent", 1, "agent", self.listing)
        self.plan("terms", 3, "agent", replace(self.listing, fee=4))
        self.plan("changed", 4, "agent", self.listing)
        self.begin()
        c.background.run(limit=1)
        self.consent()
        c.background.run(limit=1)
        c.social.answer("pact", "owner", "withdraw")
        c.background.run()
        self.assertEqual(c.markets.ware("blade").holder, "owner")
        self.assertEqual(c.markets.balance("agent"), 12)
        self.assertFalse(self.replay().markets.listing("blade"))

    def test_unsold_returns_all_deposits_leaves_costs_and_consumes_consent_once(self):
        c = self.c
        self.consent()
        self.plan("start", 1, "agent", self.listing)
        self.plan("low", 3, "lu", replace(self.offer, amount=20))
        self.plan("refused", 4, "agent", self.hammer)
        self.plan("back", 5, "agent", ReturnLot("blade", "owner"))
        self.plan("again", 6, "agent", self.listing)
        self.begin()
        c.background.run()
        self.assertEqual(c.markets.ware("blade").holder, "owner")
        self.assertFalse(c.markets.bids("blade"))
        self.assertEqual(c.markets.balance("agent"), 7)
        self.assertEqual(c.markets.balance("lu"), 60)
        self.assertFalse(self.replay().markets.listing("blade"))

    def test_revision_uses_one_deposit_retraction_returns_it_only_once(self):
        self.auction()
        c = self.c
        self.plan("one", 2, "lu", self.offer)
        self.plan("same", 3, "lu", self.offer)
        self.plan("up", 4, "lu", replace(self.offer, amount=60, limit=75))
        self.plan("out", 5, "lu", RetractBid("blade", "agent"), period=2, through=7)
        self.begin()
        c.background.run(limit=3)
        self.assertEqual(c.background.history("same")[0].stalled, 1)
        self.assertEqual(c.markets.balance("lu"), 50)
        self.assertEqual(c.markets.bids("blade")[0].amount, 60)
        c = self.replay()
        c.background.run()
        self.assertEqual(c.markets.balance("lu"), 60)
        self.assertEqual(c.background.history("out")[-1].successes, 1)
        self.assertFalse(self.replay().markets.bids("blade"))

    def test_tied_bids_need_a_resolution_and_a_low_bid_never_wins_by_order(self):
        self.auction()
        c = self.c
        self.plan("one", 2, "lu", self.offer)
        self.plan("two", 3, "yu", self.offer)
        self.plan("tie", 4, "agent", self.hammer)
        self.plan("too-high", 5, "agent", ReturnLot("blade", "owner"))
        self.plan("better", 6, "yu", replace(self.offer, amount=41))
        self.plan("low", 7, "agent", self.hammer)
        self.plan("high", 8, "agent", Hammer("blade", "yu"))
        self.begin()
        c.background.run()
        for key in ("tie", "too-high", "low"):
            self.assertEqual(c.background.history(key)[0].stalled, 1)
        self.assertEqual(c.markets.balance("yu"), 39)
        self.assertEqual(c.markets.balance("lu"), 60)
        self.assertEqual(self.replay().markets.ware("blade").owner, "yu")

    def test_bid_cannot_overdraw_now_or_at_collection(self):
        self.auction()
        c = self.c
        with self.assertRaises(ValueError):
            replace(self.offer, amount=51)
        self.plan("rich", 2, "lu", replace(self.offer, amount=61, limit=80))
        self.plan("real", 3, "lu", self.offer)
        self.plan("take", 5, "agent", self.hammer)
        self.begin()
        c.background.run(limit=2)
        self.assertEqual(c.background.history("rich")[0].stalled, 1)
        c.markets.pay("lu", "dock", 30, "Repairs")
        c.background.run()
        self.assertEqual(c.markets.ware("blade").owner, "owner")
        self.assertEqual(c.markets.balance("lu"), 20)
        self.assertEqual(len(self.replay().markets.bids("blade")), 1)

    def test_player_deposit_is_not_released_by_an_autonomous_close(self):
        self.auction()
        c = self.c
        c.markets.fund("pc", 20, "Allowance")
        c.markets.bid("blade", "pc", 20, 20, "Slip")
        self.plan("one", 2, "lu", self.offer)
        c.personality.set("agent", Temperament(("work",)), reason="Auctioneer.")
        c.personality.pursue("accept", "agent", "hall", (
            Goal("Sell", "work", (self.hammer,)),), first=4, reason="Settle the auction.")
        self.begin()
        c.background.run()
        self.assertEqual(c.markets.balance("pc"), 10)
        self.assertEqual(len(c.markets.bids("blade")), 2)
        self.assertFalse(c.personality.history("accept")[0].setbacks)
        self.assertFalse(self.replay().known("pc"))

    def test_original_and_deposits_are_contested_when_hammer_and_retraction_coincide(self):
        self.auction()
        c = self.c
        self.plan("one", 1, "lu", self.offer)
        self.plan("leave", 4, "lu", RetractBid("blade", "agent"))
        self.plan("sell", 4, "agent", self.hammer)
        self.begin()
        batch = c.background.run()
        self.assertEqual(batch.reason, "conflict")
        self.assertIn("ware/blade", batch.disputed)
        self.assertIn("account/lu", batch.disputed)
        c = self.replay()
        c.background.act("leave", reason="The slip was returned before the bell.")
        c.background.run()
        self.assertEqual(c.markets.ware("blade").owner, "owner")
        self.assertEqual(c.markets.balance("lu"), 60)
        self.assertFalse(self.replay().markets.bids("blade"))

    def test_a_conflicting_duty_or_absent_auctioneer_prevents_a_bid(self):
        self.auction()
        c = self.c
        c.calendar.add("gate", Routine("harbour", "Gate duty", 1, 3, participants=("agent",)))
        self.plan("one", 2, "lu", self.offer)
        self.plan("two", 6, "lu", self.offer)
        self.begin()
        c.background.run(limit=1)
        c.atlas.locate("agent", "jetty", reason="Board ferry")
        c.background.run()
        self.assertFalse(c.markets.bids("blade"))
        self.assertEqual(c.markets.balance("lu"), 60)

    def test_tampering_with_a_bid_receipt_is_detected(self):
        self.auction()
        self.plan("one", 1, "lu", self.offer)
        self.begin()
        self.c.background.run()
        record = json.loads(self.c.dumps())
        event = next(e for e in record["events"] if e[1:3] == ["act", "one"])
        bid = next(e for e in event[-1] if e[:2] == ["market", "bid"])
        bid[4] += 1
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(record))

    def test_withdrawing_after_a_bid_preserves_deposit_until_retraction(self):
        c = self.c
        self.consent()
        self.plan("hand", 1, "agent", self.listing)
        self.plan("one", 3, "lu", self.offer)
        self.plan("new", 5, "yu", self.offer)
        self.plan("accept", 6, "agent", self.hammer)
        self.plan("out", 8, "lu", RetractBid("blade", "agent"))
        self.plan("back", 9, "agent", ReturnLot("blade", "owner"))
        self.begin()
        c.background.run(limit=2)
        c.social.answer("pact", "owner", "withdraw")
        c = self.replay()
        c.background.run(limit=2)
        self.assertEqual(c.markets.ware("blade").holder, "agent")
        self.assertEqual(c.background.history("new")[0].stalled, 1)
        self.assertEqual(c.background.history("accept")[0].stalled, 1)
        self.assertEqual(c.markets.balance("lu"), 50)
        self.assertEqual(c.markets.balance("yu"), 80)
        c.background.run()
        self.assertEqual(c.markets.balance("lu"), 60)
        self.assertEqual(c.markets.ware("blade").holder, "owner")
        self.assertFalse(self.replay().markets.listing("blade"))
