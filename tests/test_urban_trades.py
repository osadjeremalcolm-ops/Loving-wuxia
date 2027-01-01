"""Financed bidding, one physical stone and testimony about a specific counter."""

import unittest

from living_wuxia import Body, Chronicle, Person, Place, Reserve
from living_wuxia.urban_streets import Town
from living_wuxia.urban_trades import ACTIONS, check, finish, guide, setup


class UrbanTradeTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky", reading=1140)
        self.t = t = Town("hub", "state", "spring", "crane", "Valley", "Jade", "city")
        self.p = t.prefix
        c.atlas.add_place("hub", Place("sky", "First City"))
        for key in ("auction", "watch", "alley"):
            c.atlas.add_place(t.site(key), Place("sky", key, parent=t.hub))
        c.people.add_person("guest", Person("Visitor", languages=(t.language,)),
                            Body("Human", senses=("sight",)), place=t.site("auction"))
        c.reserves.set("guest", "stamina", Reserve(2, 8, 1), reason="Weariness.")
        c.markets.fund("guest", 20, "Travel purse.")
        setup(c, t)

    def go(self, site):
        self.c.atlas.locate("guest", self.t.site(site), reason="A walk.")

    def replay(self):
        raw = self.c.dumps()
        result = self.c = Chronicle.loads(raw)
        self.assertEqual(raw, result.dumps())
        return result

    def act(self, action, option=""):
        c = self.c
        check(c, self.t, "guest", action, option)
        start = c.reading("sky")
        if length := ACTIONS[action][0]:
            c.advance(length)
        return finish(c, self.t, "guest", action, option, f"test/{len(c._journal)}", start=start)

    def rejected(self, action, option=""):
        raw = self.c.dumps()
        with self.assertRaises(ValueError):
            self.act(action, option)
        self.assertEqual(raw, self.c.dumps())

    def test_escrow_revision_refund_and_net_settlement(self):
        c, p = self.c, self.p
        lot = p + "/stone"
        self.assertEqual(c.markets.balance(p + "/rival"), c.markets.bids(lot)[0].amount - 1)
        for option in ("", "12.4", "one", "1", "21"):
            self.rejected("bid", option)
        self.act("bid", "9")
        self.rejected("bid", "9")
        self.act("bid", "12")
        self.assertEqual(c.markets.balance("guest"), 18)
        self.act("retract")
        self.assertEqual(c.markets.balance("guest"), 20)
        self.rejected("retract")
        self.act("bid", "20")
        c = self.replay()
        self.act("hammer")
        self.assertEqual(c.markets.balance("guest"), 0)
        self.assertEqual(c.markets.balance(p + "/miner"), 19)
        self.assertEqual(c.markets.balance(p + "/auctioneer"), 1)
        self.assertEqual(c.markets.ware(lot).owner, "guest")
        self.assertFalse(c.markets.bids(lot))
        self.rejected("hammer")
        self.rejected("bid", "21")
        pulses = c.markets.ware(lot).stone.charge
        self.act("infuse")
        self.assertEqual(c.reserves.get("guest", "stamina").amount, 6)
        self.assertEqual(c.markets.ware(lot).stone.charge, pulses - 1)
        self.act("infuse")
        self.assertEqual(c.reserves.get("guest", "stamina").amount, 8)
        self.rejected("infuse")
        self.replay()

    def test_current_funds_and_actual_attendance(self):
        c, p = self.c, self.p
        self.act("bid", "20")
        c.markets.pay("guest", "other", 1, "A late bill.")
        self.rejected("hammer")
        self.act("retract")
        c.atlas.locate(p + "/rival", "hub", reason="A call for help.")
        self.rejected("hammer")
        c.atlas.locate(p + "/rival", self.t.site("auction"), reason="Returned.")
        self.assertIn("physician", self.act("hammer"))
        self.rejected("infuse")
        self.assertEqual(c.markets.balance("guest"), 19)
        self.replay()

    def test_one_counters_proof_survives_erasure_and_real_sales_are_refunded(self):
        c, p = self.c, self.p
        self.go("alley")
        before = c.dumps()
        public = " ".join(guide(c, self.t, "guest"))
        self.assertIn("shadow", public)
        self.assertNotIn("single-use", public)
        self.assertEqual(c.dumps(), before)
        self.go("watch")
        c.tell("guest", p + "/seals", "A stranger", c.traces.get(p + "/seal").sign.detail)
        self.rejected("report")
        self.go("alley")
        self.act("shadow")
        self.act("shadow")
        self.assertEqual(c.markets.balance("guest"), 16)
        self.assertEqual(c.commerce.account(p + "/incense").receipts, 4)
        self.assertIn("single-use", self.act("witness"))
        self.assertEqual(c.now, 30)
        self.rejected("witness")
        c.traces.erase(p + "/seal", reason="The shutters were sold.")
        c = self.replay()
        self.go("watch")
        self.assertIn("4 copper", self.act("report"))
        self.assertEqual(c.markets.balance("guest"), 20)
        self.assertEqual(c.justice.due(p + "/case"), 0)
        self.assertEqual(c.justice.exhibit(p + "/case", "sheets").recipient, p + "/bailiff")
        self.assertEqual(c.social.standing(p + "/bailiff", "guest")["testimony"], "Reliable about seals")
        self.rejected("report")
        self.go("alley")
        self.rejected("shadow")
        self.assertFalse(self.replay().services.quote(p + "/night-sale").possible)

    def test_shortfall_remains_a_debt_and_only_a_real_sale_counts(self):
        c, p = self.c, self.p
        self.go("alley")
        self.act("shadow")
        offer = c.services.quote(p + "/night-sale").service
        c.markets.pay("guest", p + "/fence", 3, f"1 × {offer.what} at {offer.place}")
        c.markets.pay(p + "/fence", "other", 4, "Old guild debt.")
        self.act("witness")
        self.go("watch")
        self.act("report")
        self.assertEqual(c.justice.decisions(p + "/case")[0].award, 2)
        self.assertEqual(c.justice.due(p + "/case"), 1)
        self.assertEqual(self.replay().markets.balance("guest"), 16)

    def test_different_venues_and_finite_supplies(self):
        c, p = self.c, self.p
        self.rejected("witness")
        self.rejected("shadow")
        self.go("alley")
        self.rejected("bid", "12")
        self.rejected("shadow", "1")
        total = c.harvest.available(p + "/incense")
        for _ in range(total):
            self.act("shadow")
        self.rejected("shadow")
        self.assertNotIn("shadow ·", " ".join(guide(c, self.t, "guest")))
        self.assertEqual(self.replay().markets.balance("guest"), 20 - 2 * total)

    def test_a_non_buyer_can_report_but_collects_no_money(self):
        c, p = self.c, self.p
        self.go("alley")
        self.act("witness")
        self.go("watch")
        self.act("report")
        self.assertEqual(c.markets.balance("guest"), 20)
        self.assertEqual(c.justice.decisions(p + "/case")[0].award, 0)
        self.assertTrue(c.justice.actions(p + "/case")[0].performed)
        self.assertFalse(self.replay().services.quote(p + "/night-sale").possible)

    def test_closed_counters_and_a_former_officer(self):
        c, p = self.c, self.p
        c.advance(301)
        self.rejected("hammer")
        self.go("alley")
        self.rejected("shadow")
        self.act("witness")
        self.go("watch")
        who = p + "/bailiff"
        c.institutions.leave(p + "/precinct", who, "founder", by=who, reason="Retirement.")
        self.rejected("report")
        self.assertFalse(self.replay().justice.related(p + "/seal"))
