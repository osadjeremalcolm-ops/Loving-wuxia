"""Scale V. The local surveys stay nested, and threshold counts overlap."""

from fractions import Fraction as F
import unittest

from living_wuxia.census import Census, Count
from living_wuxia.chronicle import Chronicle
from living_wuxia.demography import WORLD_TOTAL
from living_wuxia.geography import Place
from living_wuxia.realm_map import (
    CENTRES, HEAVENLY_DOMAIN, LONG_LOOM, MARTIAL_SPLIT, MIDDLE_REACH,
    MIN_CONTINENTS_WITHOUT, PREVALENCE, REED_SKY, cultivation_estimate, rarity,
)
from living_wuxia.realms import REALMS


def survey(residents, thresholds, *, visitors=0):
    c = Chronicle()
    c.add_world("sky", 1)
    c.atlas.add_place("reach", Place("sky", "Reed Reach"))
    c.censuses.record("bank", "reach", Census(residents, day_visitors=visitors),
                      boundary="East bank", meaning="Residents", source="Dock survey")
    return c.standards.count("bank", thresholds, source="Families and teachers")


class RealmMapTests(unittest.TestCase):
    def test_thresholds_and_enclosing_territories(self):
        for rows in (MIDDLE_REACH, LONG_LOOM, REED_SKY):
            self.assertEqual(len(rows), len(REALMS))
            self.assertTrue(all(type(n) is int and n >= 0 for n in rows))
        for reach, loom, world in zip(MIDDLE_REACH, LONG_LOOM, REED_SKY):
            self.assertLessEqual(reach, loom)
            self.assertLessEqual(loom, world)
        self.assertEqual(sum(MIDDLE_REACH), 24_000)
        self.assertEqual(sum(LONG_LOOM), 36_000_000_000)
        self.assertEqual(LONG_LOOM[11:14], (10, 1, 0))
        thresholds = tuple(sum(REED_SKY[r.rank - 1:]) for r in REALMS)
        self.assertEqual(thresholds, (
            120_000_000_000_000, 30_000_000_000_000, 6_000_000_000_000,
            600_000_000_000, 60_000_000_000, 6_000_000_000, 1_200_000_000,
            240_000_000, 24_000_000, 1_200_000, 240_000, 36_000, 3_600, 360,
            36, 9, 2, 1, 0, 0,
        ) + (0,) * 10)
        self.assertEqual(F(sum(REED_SKY[:2]), sum(REED_SKY)), F(95, 100))
        world = survey(WORLD_TOTAL, thresholds)
        self.assertEqual(rarity(world, "Dao Lord"), (F(1, WORLD_TOTAL),) * 2)
        self.assertEqual(rarity(world, 17, or_higher=True), (F(2, WORLD_TOTAL),) * 2)
        self.assertEqual(rarity(world, 19, or_higher=True), (0, 0))

    def test_martial_overlap_and_heavenly_concentration(self):
        self.assertEqual(sum(MARTIAL_SPLIT.values()), WORLD_TOTAL)
        self.assertEqual(MARTIAL_SPLIT["both"], 48_000_000_000_000)
        self.assertEqual(MARTIAL_SPLIT["martial only"] + MARTIAL_SPLIT["both"],
                         144_000_000_000_000)
        self.assertEqual(MARTIAL_SPLIT["cultivation only"] + MARTIAL_SPLIT["both"],
                         sum(REED_SKY))
        self.assertEqual(sum(HEAVENLY_DOMAIN.values()), sum(REED_SKY[12:]))
        self.assertEqual(HEAVENLY_DOMAIN["centres"], 8 * CENTRES)
        self.assertEqual(MIN_CONTINENTS_WITHOUT, 2_700)
        for table in (MARTIAL_SPLIT, PREVALENCE, HEAVENLY_DOMAIN):
            with self.assertRaises(TypeError):
                table["more"] = 1

    def test_estimates_keep_small_groups_and_ranges(self):
        self.assertEqual(len(PREVALENCE), 10)
        self.assertEqual(cultivation_estimate("spiritually depleted", 4_200), Count(0, 5))
        self.assertEqual(cultivation_estimate("isolated mortal", 10**24), Count(10**21, 10**22))
        self.assertEqual(cultivation_estimate("established mixed kingdoms", Count(1_000, 2_000)),
                         Count(50, 300))
        self.assertEqual(cultivation_estimate("dedicated cultivation sects", 300), Count(270, 300))
        for group in PREVALENCE:
            self.assertEqual(cultivation_estimate(group, 0), Count(0))
        for invalid in (True, 42.5, -1):
            with self.assertRaises((ValueError, TypeError)):
                cultivation_estimate("spiritually depleted", invalid)
        with self.assertRaises(KeyError):
            cultivation_estimate("invented country", 600)

    def test_rarity_uses_usual_residents_and_independent_bounds(self):
        d = survey(Count(100, 200), (Count(10, 12), Count(1, 4)), visitors=500)
        self.assertEqual(rarity(d, 1), (F(6, 200), F(11, 100)))
        self.assertEqual(rarity(d, 1, or_higher=True), (F(10, 200), F(12, 100)))
        self.assertIsNone(rarity(survey(Count(0, 10), (0,)), 2))
        with self.assertRaises(TypeError):
            rarity(d, 2, or_higher="no")
        with self.assertRaises(ValueError):
            rarity(d, True)
