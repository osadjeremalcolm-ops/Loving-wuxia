"""A craft, a district post and an oral history at Warm Ford."""

import unittest

from living_wuxia import Chronicle, Crop, Place, YEAR, life_report
from living_wuxia.ford_house import DUTY, HOUSE, ORIGIN, SEAL, house, stewards


class FordHouseTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky", 2)
        c.atlas.add_place("ford", Place("sky", "Warm Ford"))
        c.advance(23)
        self.first = house(c, 0)

    def year(self, year):
        c = self.c
        c.advance(YEAR // 2)
        before = c.now
        keeper = house(c, year)
        self.assertEqual(c.now, before)
        self.assertEqual(c.people.specialists(DUTY, present="ford", available=True), {keeper})
        self.assertTrue(c.households.can_act(HOUSE, SEAL, keeper, place="ford"))
        self.assertEqual(stewards(c)[-1], keeper)
        return keeper

    def test_apprentice_lives_alongside_parent_before_succeeding(self):
        c = self.c
        child = c.households.kin(HOUSE, self.first)[0].person
        self.assertEqual(c.longevity.exposure(child).age, 0)
        for year in range(1, 30):
            self.assertEqual(self.year(year), self.first)
        self.assertFalse(c.people.practice(child, DUTY).qualified)
        self.assertEqual(self.year(30), child)
        self.assertEqual(c.longevity.exposure(child).age, 30)
        self.assertEqual(c.longevity.exposure(self.first).age, 60)
        self.assertEqual(len(c.people.present("ford")), 3)
        self.assertFalse(c.people.practice(self.first, DUTY).available)
        before = c.dumps()
        for year in (30, 31):
            with self.assertRaises(ValueError):
                house(c, year)
        self.assertEqual(c.dumps(), before)

    def test_replay_keeps_mortality_and_separates_hearsay_from_memory(self):
        for year in range(1, 241):
            keeper = self.year(year)
            if year == 127:
                self.c = Chronicle.loads(self.c.dumps())
        c = Chronicle.loads(self.c.dumps())
        roll = stewards(c)
        self.assertEqual(len(set(roll)), 9)
        self.assertEqual(c.people.present("ford"), set(roll[-2:]))
        self.assertEqual([life_report(c, who).age for who in roll],
                         [74, 83, 78, 71, 87, 76, 82, 60, 30])
        for who in roll:
            self.assertEqual(c.progression.get(who).rank, 0)
            self.assertEqual(c.history.memories(f"{who}-appointment", who)[0].age, 30)
        self.assertTrue(all(c.souls.get(who).state == "gone" for who in roll[:-2]))
        self.assertGreater(c.longevity.forecast(roll[0]).remaining, 0)
        self.assertGreater(c.longevity.forecast(roll[1]).overrun, 0)
        self.assertEqual(c.history.years_since(ORIGIN), 240)
        self.assertTrue(c.history.memories(ORIGIN, self.first))
        self.assertFalse(c.history.memories(ORIGIN, keeper))
        account, = c.known(keeper, ORIGIN)
        self.assertEqual(account.source, c.people.person(roll[-2]).name)
        self.assertNotEqual(account.statement, c.fact(ORIGIN))
        c.harvest.reap("millet", Crop("Millet", "sack", "ford", keeper, 1, 2,
                                      "Tenants", "Tenants", "Ford", "Market", "Lan"))
        self.assertEqual(c.harvest.lot("millet").holder, keeper)
