"""Scale VII. Distinguish comparisons and projections from observed worlds."""

from dataclasses import FrozenInstanceError
from fractions import Fraction as F
import unittest

from living_wuxia.census import Count
from living_wuxia.examples import reed_sky
from living_wuxia.inner_scale import (
    INHABITED_TOTAL, INNER_RESIDENTS, INNER_SCALES, PRIMARY_TOTAL, PRIMARY_WORLDS,
    estimate_inner_worlds, inner_scale,
)
from living_wuxia.realm_map import REED_SKY
from living_wuxia.realms import REALMS


class InnerScaleTests(unittest.TestCase):
    def test_all_common_names_and_qualitative_extremes(self):
        self.assertEqual(len(INNER_SCALES), len(REALMS))
        for step in REALMS:
            row = inner_scale(step.name)
            self.assertIs(row, inner_scale(step.rank))
            self.assertEqual(row.rank, step.rank)
            self.assertTrue(row.guidance)
            if step.rank < 6 or step.rank > 16:
                self.assertIsNone(row.area_km2)
                self.assertIsNone(row.ordinary_rate)
                self.assertIsNone(row.exceptional_rate)
                self.assertIsNone(row.residents)
        for invalid in (0, True, 7.0, "7", "Seed", 31):
            with self.assertRaises(ValueError):
                inner_scale(invalid)
        with self.assertRaises(FrozenInstanceError):
            inner_scale(7).residents = (0, 0)

    def test_first_courtyard_through_world_lord(self):
        formation = inner_scale(6)
        self.assertEqual(formation.area_km2, (F(100, 1_000_000), 1))
        self.assertIsNone(formation.residents)
        self.assertIn("handful", formation.guidance)
        self.assertEqual(inner_scale(7).residents, (10, 2_000))
        self.assertEqual(inner_scale(9).area_km2, (10_000, 10_000_000))
        self.assertEqual(inner_scale(15).residents, (10**11, 10**14))
        self.assertEqual(inner_scale(16).area_km2, (10**13, 10**15))
        self.assertEqual(inner_scale(16).residents, (10**12, 10**15))
        for row, normal, rare in zip(
            INNER_SCALES[5:16],
            (1, 2, 3, 5, 10, 20, 50, 100, 250, 1_000, 10_000),
            (2, 5, 10, 25, 100, 250, 500, 1_000, 5_000, 10_000, 100_000),
            strict=True,
        ):
            self.assertTrue(all(isinstance(x, F) for x in row.area_km2))
            self.assertLess(*row.area_km2)
            self.assertEqual(row.ordinary_rate, (1, normal))
            self.assertEqual(row.exceptional_rate, rare)
            if row.rank >= 7:
                self.assertLess(*row.residents)

    def test_opening_roll_and_primary_worlds_only(self):
        self.assertEqual(tuple(r.rank for r in PRIMARY_WORLDS), tuple(range(6, 17)))
        self.assertEqual(tuple(r.primary for r in PRIMARY_WORLDS), REED_SKY[5:15] + (9,))
        self.assertEqual(tuple(r.share for r in PRIMARY_WORLDS), (
            F(1, 10_000), F(1, 200), F(1, 50), F(1, 20), F(1, 10), F(3, 20),
            F(1, 4), F(1, 3), F(1, 2), F(4, 9), F(1, 3),
        ))
        self.assertEqual((PRIMARY_TOTAL, INHABITED_TOTAL, INNER_RESIDENTS),
                         (6_000_000_000, 10_875_957, 199_717_683_840_000))
        c = reed_sky(cosmology=True)
        before = c.dumps()
        sky = estimate_inner_worlds(c.practitioners.current("reed-sky"))
        self.assertEqual(sky.primary, Count(PRIMARY_TOTAL))
        self.assertEqual(sky.inhabited, (INHABITED_TOTAL,) * 2)
        self.assertEqual(sky.residents, (INNER_RESIDENTS,) * 2)
        reach = estimate_inner_worlds(c.practitioners.current("middle-reach"))
        self.assertEqual(reach.primary, Count(2))
        self.assertEqual(reach.inhabited, (F(1, 5_000),) * 2)
        self.assertEqual(reach.residents, (F(1, 625),) * 2)
        town = estimate_inner_worlds(c.practitioners.current("willowwake"))
        self.assertEqual(town.primary, Count(0))
        self.assertEqual(town.residents, (0, 0))
        self.assertEqual(c.dumps(), before)

    def test_uncertain_threshold_shifts_hosts_between_bands(self):
        c = reed_sky(cosmology=True)
        # One hundred hosts altogether. Each is in either rank 15 or rank 16+.
        row = c.standards.count("willowwake", [100] * 15 + [Count(0, 100)],
                                source="Visiting surveyors disagree on the upper rank")
        result = estimate_inner_worlds(row)
        self.assertEqual(result.primary, Count(100))
        self.assertEqual(result.inhabited, (F(100, 3), F(400, 9)))
        self.assertEqual(result.residents,
                         (F(400, 9) * 5 * 10**12, F(100, 3) * 40 * 10**12))
        # Historical twenty-rank and extended rolls share the single 16+ projection.
        for highest in (20, 30):
            top = c.standards.count("willowwake", [3] * highest,
                                    source=f"Three residents at rank {highest}")
            self.assertEqual(top.at(highest), Count(3))
            self.assertEqual(estimate_inner_worlds(top).residents, (40 * 10**12,) * 2)
