"""Live charter leases, finite commissions, damage, arrears and voluntary surrender."""

import unittest

from living_wuxia import Chronicle, new_campaign
from living_wuxia.sect_estate import arrears, facilities, raze, territory


def play(c, actions):
    for token in actions.split():
        way, _, option = token.partition(":")
        c.exploration.go(way, option=option)
        if c.turns.current():
            raise AssertionError((token, c.scenes.inspect()))


def pause(c):
    c.scenes.pause("player", "You review the leases.", location="Teaching compound")


class EstateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c = new_campaign(origin="crown", choices=dict(people="eel", coins=100,
                         standing="merchant", training="adept"), seed=4)
        c.exploration.go("low", seed="kelp")
        play(c, "city streets bazaar terrace compound rest convene found:sect")
        cls.initial = c.dumps()

    def setUp(self):
        self.c = Chronicle.loads(self.initial)
        self.town, = self.c.urban.history()
        self.banner = self.town.prefix + "/banner"

    def reject(self, path):
        before = self.c.dumps()
        with self.assertRaises(ValueError):
            play(self.c, path)
        self.assertEqual(self.c.dumps(), before)

    def replay(self):
        original = self.c.dumps()
        self.c = Chronicle.loads(original)
        self.assertEqual(self.c.dumps(), original)

    def test_plot_and_fittings_are_separate_and_each_order_has_a_buyer(self):
        c, s = self.c, self.banner
        self.reject("raise:field")
        self.assertEqual(c.markets.balance(s), 20)
        play(c, "annex:garden raise:field")
        self.reject("annex:garden")
        self.reject("raise:field")
        self.assertEqual(c.markets.balance(s), 11)
        self.assertEqual(territory(c, s), ("court", "garden"))
        self.assertEqual(facilities(c, s), ("field",))
        self.assertIn("Supply fresh", c.districts.history(s + "/works/field")[0].uses[0])
        play(c, "wait:1440 " * 9)
        self.assertEqual(c.markets.balance(s), 11 + 8 * (4 - 3))
        self.assertEqual(c.markets.balance(s + "/orders"), 72 - 8 * 4)
        self.assertEqual(len(c.background.history(s + "/rent")), 8)
        raze(c, s, "garden", reason="Broken upstream sluice.")
        pause(c)
        self.assertEqual(facilities(c, s), ())
        play(c, "annex:garden")
        self.assertEqual(facilities(c, s), ())
        play(c, "raise:field")
        self.assertEqual(len(c.districts.history(s + "/works/field")), 2)
        self.replay()

    def test_two_missed_rents_close_a_rival_but_the_player_can_recover(self):
        c, s = self.c, self.banner
        rival = self.town.prefix + "/ember"
        raze(c, rival, "ridge", reason="Flooded clay beds.")
        pause(c)
        play(c, "raise:yard raise:vault")
        for office in (s, rival):
            c.markets.pay(office, "flood relief", c.markets.balance(office), "Emergency grants.")
        pause(c)
        play(c, "wait:1440")
        self.assertTrue(c.institutions.active(rival))
        self.assertEqual(arrears(c, s), 1)
        self.assertFalse(facilities(c, s))
        self.reject("exercise")
        self.reject("tend")
        play(c, "wait:1440")
        self.assertFalse(c.institutions.active(rival))
        self.assertFalse(c.institutions.members(rival))
        self.assertEqual(c.admissions.vacancies(rival + "/intake"), 0)
        self.assertFalse(territory(c, rival))
        self.assertEqual(arrears(c, rival), 4)
        self.assertTrue(c.institutions.active(s))
        self.assertEqual(arrears(c, s), 2)
        play(c, "endow:8 tend")
        self.assertEqual(c.markets.balance(s), 6)
        self.assertEqual(arrears(c, s), 0)
        self.assertEqual(facilities(c, s), ("yard", "vault"))
        self.replay()

    def test_supported_practice_needs_a_second_day_and_grants_no_realm(self):
        c, s = self.c, self.banner
        rank = c.progression.get("player").current
        self.reject("exercise")
        play(c, "raise:yard exercise")
        self.assertEqual(c.martial.mastery("player", s + "/beams"), "Novice")
        self.reject("exercise")
        play(c, "wait:1440 exercise")
        self.assertEqual(c.martial.mastery("player", s + "/beams"), "Familiar")
        self.assertEqual(c.progression.get("player").current, rank)
        self.reject("exercise")
        self.replay()

    def test_no_gifts_by_typo_and_no_dissolution_without_exact_name(self):
        c, s = self.c, self.banner
        for bad in ("endow:-2", "endow:0", "endow:999999", "endow:x/1", "endow:2.5",
                    "annex:court", "disband", "disband:yes"):
            self.reject(bad)
        play(c, "raise:yard")
        name = c.institutions.get(s).name
        c.exploration.go("disband", option=name)
        self.assertIsNone(c.turns.current())
        self.assertFalse(c.institutions.active(s))
        self.assertFalse(territory(c, s))
        self.assertFalse(facilities(c, s))
        self.assertEqual(c.markets.balance(s + "/relief"), 15)
        self.reject("endow:10")
        play(c, "wait:1440")
        self.assertFalse(arrears(c, s))
        self.replay()


    def test_rival_invests_only_with_a_surplus_and_an_actual_build_period(self):
        c, s = self.c, self.banner
        jade = self.town.prefix + "/jade"
        play(c, "endow:30 " + "wait:1440 " * 5)
        banner_balance = c.markets.balance(s)
        first = c.intervals.next_at(jade + "/rent")
        play(c, "wait:" + str(int(first - c.reading("sky"))))
        self.assertIsNone(c.districts.history(jade + "/works/vault")[-1].finished)
        self.assertEqual(c.markets.balance(jade + "/crew"), 6)
        self.assertNotIn("vault", facilities(c, jade))
        self.replay()
        c = self.c
        play(c, "wait:44")
        self.assertNotIn("vault", facilities(c, jade))
        play(c, "wait:1")
        self.assertIn("vault", facilities(c, jade))
        self.assertEqual(c.markets.balance(s), banner_balance - 2)
        self.assertFalse(c.districts.history(s + "/works/vault"))
        self.replay()
