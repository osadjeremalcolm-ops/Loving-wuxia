"""Warm Ford's two levies draw real portions and leave separate rolls."""

import unittest

from living_wuxia import Body, Chronicle, Crop, DAY, Person, Place, Store, YEAR
from living_wuxia.ford_war import WarYear, campaign


def ford():
    c = Chronicle()
    c.add_world("sky")
    c.atlas.add_place("ford", Place("sky", "Warm Ford"))
    for body in ("steward", "tutor"):
        c.people.add_person(body, Person(body), Body("Human"), place="ford")
    return c


def harvest(c, year, portions):
    c.harvest.reap(str(year), Crop("Millet", "daily portion", "ford", "steward", 1, portions,
                                  "Ford", "Farmers", "Ford", "Levy", "Steward"))


def serve(c, year):
    return campaign(c, year, grain=str(year), steward="steward", tutor="tutor")


class FordWarTests(unittest.TestCase):
    def test_locked_stores_supply_no_days_even_with_ample_stock(self):
        c = ford()
        harvest(c, 53, 1500)
        c.harvest.set_store("loft", Store("ford", "Dry"), reason="After harvest")
        c.harvest.stow("53", "loft", reason="Carry the grain upstairs")
        c.harvest.set_store("loft", Store("ford", "Dry", locked=True), reason="Seal the door")
        self.assertEqual(serve(c, 53), WarYear(0, 4, True, 36))
        self.assertEqual(c.harvest.lot("53").quantity, 1500)

    def test_whole_days_only_and_an_actual_commitment(self):
        c = ford()
        harvest(c, 53, 639)
        self.assertEqual(serve(c, 53), WarYear(600, 2, True, 38))
        self.assertEqual(c.harvest.available("53"), 39)
        self.assertEqual(c.now, 0)
        self.assertTrue(c.forces.busy("tutor", "sky", 0, DAY))
        self.assertFalse(c.forces.busy("tutor", "sky", 30 * DAY, YEAR))
        before = c.dumps()
        with self.assertRaises(ValueError):
            serve(c, 53)
        self.assertEqual(c.dumps(), before)
        c = Chronicle.loads(before)
        c.advance(YEAR)
        harvest(c, 54, 2500)
        self.assertEqual(serve(c, 54), WarYear(38 * 32, 0, False, 38))
        self.assertEqual(c.forces.tally("ford-53").dead, 2)

    def test_separate_rolls_and_no_second_count_of_the_dead(self):
        c = ford()
        for start, stop in ((53, 57), (145, 150)):
            key = f"ford-{start}"
            deaths = 0
            for year in range(start, stop + 1):
                c.advance(year * YEAR - c.now)
                harvest(c, year, 600 if start == 53 else 2500)
                result = serve(c, year)
                deaths += result.dead
                self.assertEqual(result.closed, start == 53)
                self.assertEqual(result.ready + deaths, 40)
                self.assertEqual(c.forces.tally(key).dead, deaths)
                self.assertEqual(c.now, year * YEAR)
            self.assertEqual(c.forces.tally(key).discharged, 40 - deaths)
            self.assertEqual(len(c.forces.history(key)), stop - start + 1)
        self.assertTrue(c.forces.roll("ford-53").keys().isdisjoint(c.forces.roll("ford-145")))
        self.assertEqual(len(c.forces.duties("tutor")), 11)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_unavailable_tutor_does_not_open_a_levy_or_spend_grain(self):
        c = ford()
        harvest(c, 53, 1600)
        c.forces.engage("tutor", "Guard the well.", authority="Town", willing=True, until=DAY)
        before = c.dumps()
        with self.assertRaises(ValueError):
            serve(c, 53)
        self.assertEqual(c.dumps(), before)
