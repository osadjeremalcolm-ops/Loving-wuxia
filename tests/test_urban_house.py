"""Local hours, personal ownership, unspent beans and evidence of a procession."""

import unittest

from living_wuxia import Chronicle, Community, Place, new_campaign
from living_wuxia.sovereign_lands import DAY
from living_wuxia.urban_house import ACTIONS, check, finish, guide, setup
from living_wuxia.urban_streets import Town


class UrbanHouseTests(unittest.TestCase):
    def setUp(self):
        self.c = c = new_campaign(origin="crown", seed=4,
                                  choices=dict(people="eel", coins=100, training="adept"))
        self.t = town = Town("court", "throne", "spring", "fox", "Local", "Jade", "city")
        self.p = town.prefix
        for site in ("inn", "homes", "stage"):
            c.atlas.add_place(town.site(site), Place("sky", site))
        c.people.add_community("throne/citizens", Community("River folk"), reason="District roll.")
        setup(c, town)

    def visit(self, site):
        self.c.atlas.locate("player", self.t.site(site), reason="Arrive in the lane.")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(raw, self.c.dumps())
        return self.c

    def act(self, action, option=""):
        c = self.c
        check(c, self.t, "player", action, option)
        start = c.reading("sky")
        if ACTIONS[action][0]:
            c.advance(ACTIONS[action][0])
        return finish(c, self.t, "player", action, option, "test/" + str(len(c._journal)), start=start)

    def reject(self, action, option=""):
        raw = self.c.dumps()
        with self.assertRaises(ValueError):
            check(self.c, self.t, "player", action, option)
        self.assertEqual(self.c.dumps(), raw)

    def test_one_bowl_one_payment_and_no_recovery_past_capacity(self):
        c, p = self.c, self.p
        self.visit("inn")
        for _ in range(6):
            c.reserves.spend("player", {"stamina": 1}, reason="Carry a bundle.")
        c.atlas.set_budget("player", "walk", 0, reason="Walked the long road.")
        initial = c.reserves.get("player", "stamina").amount
        self.act("meal")
        self.assertEqual(c.markets.balance(p + "/cook"), 2)
        self.assertEqual(c.harvest.available(p + "/pantry"), 31)
        self.assertEqual(c.harvest.balance(p + "/pantry").used, 1)
        self.assertEqual(c.reserves.get("player", "stamina").amount, initial + 4)
        self.assertGreater(c.atlas.budgets("player")["walk"], 0)
        self.act("lodge")
        c = self.replay()
        self.assertEqual(c.markets.balance(p + "/host"), 5)
        self.assertEqual(c.markets.balance("player"), 93)
        pool = c.reserves.get("player", "stamina")
        self.assertEqual(pool.amount, pool.capacity)
        c.harvest.use(p + "/pantry", 31, reason="Serve a wedding party.")
        self.reject("meal")

    def test_closing_time_and_absence_matter_before_committing_to_a_watch(self):
        self.visit("inn")
        c = self.c
        self.reject("meal", "extra")
        self.reject("deed")
        c.advance(22 * 60 - 15 - c.reading("sky"))
        self.reject("meal")
        c.atlas.locate(self.p + "/host", self.t.site("stage"), reason="Join the procession.")
        self.reject("lodge")
        self.assertFalse(any(row.startswith("lodge") for row in guide(c, self.t, "player")))

    def test_property_transfers_without_changing_a_census_or_granting_a_second_sale(self):
        self.visit("homes")
        self.reject("sleep")
        old = self.c.people.person("player").homes
        self.act("deed")
        c = self.replay()
        self.assertEqual(c.people.person("player").homes, old)
        self.assertEqual(c.households.holder(self.p + "/estate", "courtyard title"), "player")
        self.assertEqual(c.atlas.claims(self.t.site("homes"))[self.p + "/title"].holder, "player")
        self.assertEqual(c.markets.balance("player"), 52)
        self.reject("deed")
        self.visit("stage")
        self.reject("sleep")
        self.visit("homes")
        self.act("sleep")
        self.assertEqual(c.markets.balance("player"), 52)
        self.act("resell")
        c = self.replay()
        self.assertEqual(c.markets.balance("player"), 88)
        self.assertEqual(c.markets.balance(self.p + "/landlord"), 12)
        self.reject("resell")
        self.reject("sleep")

    def test_title_conflict_or_insufficient_cash_cannot_remove_a_deed(self):
        self.visit("homes")
        c = self.c
        self.act("deed")
        c.markets.pay(self.p + "/landlord", self.p + "/host", 47, "Settle a private account.")
        self.reject("resell")
        c.atlas.set_claim(self.p + "/title", None, reason="A dispute over the street boundary.")
        self.reject("sleep")
        self.reject("deed")
        self.assertEqual(self.replay().households.holder(self.p + "/estate", "courtyard title"), "player")

    def test_one_table_each_day_and_a_score_after_three_sealed_rounds(self):
        self.visit("stage")
        self.reject("beans", "market2")
        self.c.advance(8 * 60 - self.c.reading("sky"))
        self.reject("beans", "rain3")
        for i, sign in enumerate(("market2", "rain2", "boat1"), 1):
            self.assertIn(f"Round {i}", self.act("beans", sign))
            c = self.replay()
            game = c.games.beans(self.p + "/beans/0/player")
            self.assertEqual(game.rounds, i)
            self.assertEqual(bool(game.winners), i == 3)
        self.assertEqual(sum(game.scores), 12)
        self.assertTrue(c.social.history(self.p + "/player-of-beans", "player"))
        self.reject("beans", "market2")
        c.advance(DAY)
        self.assertIn("Round 1", self.act("beans", "rain1"))

    def test_festival_recurrence_cancellation_and_personal_role(self):
        self.visit("stage")
        self.reject("festival", "drum")
        self.c.advance(22 * 60 + 30 - self.c.reading("sky"))
        self.reject("festival", "cash")
        self.assertIn("slow beat", self.act("festival", "drum"))
        c = self.replay()
        self.assertEqual(c.culture.rite(self.p + "/procession/1020/player").supplied, ("drum",))
        self.assertTrue(c.known("player", "custom/" + self.p + "/custom"))
        c.calendar.cancel(self.p + "/parade", 1020 + 5 * DAY, reason="Bridge repairs.")
        c.advance(1020 + 5 * DAY - c.reading("sky"))
        self.reject("festival", "lantern")
        c.advance(5 * DAY)
        self.assertIn("lantern", self.act("festival", "lantern"))
        self.reject("festival", "drum")
        self.assertEqual(self.replay().social.standing(self.p + "/cantor", "player")["procession"],
                         "lantern")
