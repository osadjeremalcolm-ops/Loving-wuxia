"""The scale distinguishes geometric coverage, perception and actual access."""

from dataclasses import FrozenInstanceError
from fractions import Fraction as F
import unittest

from living_wuxia.realms import REALMS
from living_wuxia.reach import REACH, ReachCheck, reach


class ReachTests(unittest.TestCase):
    def test_all_realms_have_discrete_defensive_and_destructive_scales(self):
        self.assertEqual(len(REACH), len(REALMS))
        for item, r in zip(REACH, REALMS):
            self.assertEqual(item.rank, r.rank)
            self.assertIs(reach(r.rank), item)
            self.assertIs(reach(r.name), item)
            for kind in ("attack", "impact", "detail", "detection", "domain", "prepared"):
                pair = item.band(kind)
                if pair is not None:
                    low, high = pair
                    self.assertTrue(type(low) is int and type(high) is int)
                    self.assertTrue(0 <= low <= high)
            self.assertTrue(all((item.strike, item.defence, item.exceptional,
                                 item.authority, item.guidance)))
        with self.assertRaises(FrozenInstanceError):
            reach(2).detection_m = 0

    def test_broad_impact_neither_aims_nor_establishes_a_link(self):
        self.assertEqual(reach(11).impact_m, (200_000, 500_000))
        self.assertEqual(reach(11).assess("impact", 500_001).at_high, "outside")
        self.assertEqual(reach(11).assess("attack", 500_001).at_low, "full")
        self.assertGreater(reach(30).impact_m[0], reach(29).impact_m[0])
        self.assertIsNone(reach(30).attack_m)

    def test_a_tremor_can_register_beyond_the_reach_of_a_directed_technique(self):
        r = reach("Qi Gathering")
        self.assertEqual(r.band("detection"), (500, 500))
        self.assertEqual(r.assess("detection", 500).at_low, "full")
        self.assertEqual(r.assess("detail", 500).at_high, "outside")
        self.assertEqual(r.assess("attack", 100).at_high, "outside")
        self.assertEqual(r.assess("attack", 2).at_low, "full")
        self.assertEqual(r.assess("attack", 11), ReachCheck(11, 11, "outside", "full"))
        self.assertEqual(reach(8).band("detail"), (100_000, 500_000))
        self.assertEqual(reach(9).band("attack"), (200_000, 1_000_000))
        self.assertEqual(reach(10).band("detail"), (2_000_000, 10_000_000))
        self.assertEqual(reach(13).detection_m, 5_000_000_000)
        self.assertEqual(reach(15).attack_m, (2_000_000_000, 10_000_000_000))

    def test_the_rim_of_a_field_can_cut_through_a_target(self):
        r = reach("Foundation Establishment")
        self.assertEqual(r.band("domain"), (5, 30))
        self.assertEqual(r.band("prepared"), (100, 500))
        self.assertEqual(r.assess("domain", 29, radius_m=2),
                         ReachCheck(27, 31, "outside", "partial"))
        self.assertEqual(r.assess("prepared", 29, radius_m=2).at_low, "full")
        self.assertEqual(r.assess("domain", F(9, 2), radius_m=F(1, 2)),
                         ReachCheck(4, 5, "full", "full"))
        self.assertEqual(r.assess("domain", 6, radius_m=1).at_low, "partial")
        self.assertEqual(r.assess("domain", 2, radius_m=6),
                         ReachCheck(0, 8, "partial", "full"))
        self.assertEqual(reach(13).prepared_m, (200_000_000, 2_000_000_000))
        self.assertEqual(reach(15).domain_m, (20_000_000, 200_000_000))

    def test_qualitative_cases_need_evidence_and_an_individual_art_can_differ(self):
        self.assertEqual(reach(1).assess("attack", 0).at_high, "full")
        self.assertEqual(reach(1).assess("attack", F(1, 3)).at_high, "outside")
        for rank, kind in ((1, "detail"), (3, "domain"), (9, "detection"),
                           (14, "prepared"), (16, "attack"), (20, "detail")):
            check = reach(rank).assess(kind, 3)
            self.assertEqual(check, ReachCheck(3, 3, "unknown", "unknown"))
            self.assertEqual(reach(rank).assess(kind, 3, limit_m=3).at_low, "full")
        self.assertEqual(reach(3).assess("attack", 51, limit_m=52).at_low, "full")
        self.assertEqual(reach(3).assess("attack", 5, limit_m=0).at_high, "outside")
        self.assertEqual(reach(3).attack_m, (10, 50))

    def test_reject_invalid_axes_or_inexact_and_negative_lengths(self):
        for kind in ("strength", "ATTACK", None, []):
            with self.assertRaises(ValueError):
                reach(3).assess(kind, 5, limit_m=1)
        for n in (True, 0.1, -1, F(-1, 4), "2"):
            for field in ("distance_m", "radius_m", "limit_m"):
                with self.assertRaises((TypeError, ValueError)):
                    reach(3).assess("attack", **{"distance_m": 1, field: n})
