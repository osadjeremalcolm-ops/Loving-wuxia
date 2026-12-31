"""Scale VI. Carry, transit and initial reaction retain their actual units."""

from dataclasses import FrozenInstanceError
from fractions import Fraction as F
import unittest

from living_wuxia.kinetics import KINETICS, kinetics, reaction_window, transit_minutes
from living_wuxia.realms import REALMS


class KineticsTests(unittest.TestCase):
    def test_profiles_follow_the_canonical_realms(self):
        for r, row in zip(REALMS, KINETICS, strict=True):
            self.assertEqual(row.rank, r.rank)
            self.assertIs(kinetics(r.rank), row)
            self.assertIs(kinetics(r.name), row)
            self.assertTrue(row.flight.strip())
            if r.rank >= 17:
                self.assertTrue(row.guidance.strip())
                self.assertEqual((row.lift_kg, row.reinforced_kg, row.sustained_kmh,
                                  row.burst_kmh, row.reaction_us), (None,) * 5)
        self.assertIn("World Lord", kinetics("Dao Lord").guidance)
        with self.assertRaises(FrozenInstanceError):
            kinetics(2).burst_kmh = 3
        for invalid in (0, 21, "Sovereign", False, 1.0, F(1)):
            with self.assertRaises(ValueError):
                kinetics(invalid)

    def test_lifting_bands_stay_in_whole_kilograms(self):
        start = kinetics(1)
        self.assertEqual((start.lift_kg, start.reinforced_kg), ((300, 500), (500, 800)))
        self.assertEqual(kinetics(2).lift_kg, (800, 1_500))
        self.assertEqual(kinetics(4).reinforced_kg, (40_000, 100_000))
        self.assertEqual(kinetics(10).lift_kg, (30_000_000, 100_000_000))
        self.assertEqual(kinetics(16).reinforced_kg, (10**14, 10**15))
        for row in KINETICS[:16]:
            values = (*row.lift_kg, *row.reinforced_kg)
            self.assertTrue(all(type(n) is int and n > 0 for n in values))
            self.assertEqual(sorted(values), list(values))

    def test_distinct_sustained_burst_and_reaction_scales(self):
        self.assertEqual(tuple(r.sustained_kmh for r in KINETICS[:16]), (
            12, 22, 36, 80, 180, 400, 900, 2_000, 4_000, 8_000, 16_000, 36_000,
            80_000, 180_000, 400_000, 1_000_000))
        self.assertEqual([r.burst_kmh for r in KINETICS[:2]], [55, 100])
        self.assertTrue(all(r.burst_kmh == 5 * r.sustained_kmh for r in KINETICS[2:16]))
        self.assertEqual(tuple(r.reaction_us for r in KINETICS[:16]), (
            90_000, 50_000, 25_000, 12_000, 5_000, 2_000, 800, 400, 180, 80,
            40, 20, 8, 4, 2, F(4, 5)))

    def test_exact_local_minutes_and_microsecond_windows(self):
        self.assertEqual(transit_minutes(20_000, kinetics(4).sustained_kmh), 15)
        self.assertEqual(transit_minutes(F(1, 3), F(3, 2)), F(1, 75))
        self.assertIsInstance(transit_minutes(0, 1), F)
        row = kinetics(3)
        self.assertEqual(reaction_window(1, row.burst_kmh, row.reaction_us), -5_000)
        self.assertEqual(reaction_window(F(5, 4), row.burst_kmh, row.reaction_us), 0)
        self.assertEqual(reaction_window(1, 180, 25_000, warning_us=5_001), 1)
        lord = kinetics(16)
        self.assertEqual(reaction_window(1, lord.burst_kmh, lord.reaction_us), F(-2, 25))
        self.assertEqual(reaction_window(0, 180, 0, warning_us=F(1, 2)), F(1, 2))

    def test_impossible_units_are_rejected(self):
        for n in (True, False, 0.1, "1", -1, F(-1, 2), None):
            for args, warning in (((n, 1, 1), 0), ((1, n, 1), 0),
                                  ((1, 1, n), 0), ((1, 1, 1), n)):
                with self.subTest(args=args, warning=warning), self.assertRaises((TypeError, ValueError)):
                    reaction_window(*args, warning_us=warning)
        with self.assertRaises(ValueError):
            transit_minutes(0, 0)
