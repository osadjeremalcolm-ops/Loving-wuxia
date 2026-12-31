"""Scale IV. Different views of the same people and overlapping local descriptions."""

from fractions import Fraction as F
import unittest

from living_wuxia.census import Census, Count
from living_wuxia.continents import TIERS
from living_wuxia.demography import (
    CONTINENT_TOTALS, HABITATS, LAND_AREA_KM2, LAND_BANDS, LAND_DENSITY, LAND_RESIDENTS,
    PEOPLES, POLITIES, SETTLEMENT_TYPES, SETTLEMENTS, WORLD_TOTAL, apportion, polity_bands,
    settlement_bands,
)


class DemographyTests(unittest.TestCase):
    def test_primary_categories_are_alternative_accounts(self):
        trillion = 10**12
        self.assertEqual(WORLD_TOTAL, 1200 * trillion)
        for table in (HABITATS, PEOPLES, SETTLEMENT_TYPES):
            self.assertEqual(sum(table.values()), WORLD_TOTAL)
            self.assertEqual(apportion(WORLD_TOTAL, table), table)
            with self.assertRaises(TypeError):
                table["extra"] = 100
        self.assertEqual(tuple(HABITATS.values()), tuple(n * trillion for n in (720, 120, 240, 96, 24)))
        self.assertEqual(PEOPLES["human"], 360 * trillion)
        self.assertEqual(PEOPLES["unresolved"], 36 * trillion)
        self.assertEqual(SETTLEMENT_TYPES["village"], 540 * trillion)
        self.assertEqual(SETTLEMENT_TYPES["capital"], 24 * trillion)
        self.assertEqual(sum(CONTINENT_TOTALS.values()), HABITATS["continental"])
        self.assertEqual({t.key: CONTINENT_TOTALS[t.key] // t.count
                          for t in TIERS if t.category == "continent"},
                         {"primordial": 7_500_000_000_000, "greater": 2_500_000_000_000,
                          "major": 450_000_000_000, "lesser": 48_000_000_000})

    def test_land_density_uses_only_continents_and_islands(self):
        self.assertEqual((LAND_AREA_KM2, LAND_RESIDENTS), (178_500_000_000_000, 840_000_000_000_000))
        self.assertEqual(LAND_DENSITY, F(80, 17))
        self.assertEqual(sum(r.area_km2 for r in LAND_BANDS), LAND_AREA_KM2)
        self.assertEqual(sum(r.residents for r in LAND_BANDS), LAND_RESIDENTS)
        dense, rural, frontier, wild = LAND_BANDS
        self.assertEqual((dense.area_km2 + rural.area_km2) * 4, LAND_AREA_KM2)
        self.assertEqual((dense.residents + rural.residents) * 100, LAND_RESIDENTS * 97)
        self.assertEqual([r.density for r in LAND_BANDS], [40, F(2320, 289), F(8, 17), F(4, 85)])
        self.assertGreater(frontier.residents, wild.residents)

    def test_largest_remainders_preserve_exact_totals_and_stable_ties(self):
        self.assertEqual(apportion(2, {"b": 1, "a": 1, "c": 1}), {"b": 1, "a": 1, "c": 0})
        self.assertEqual(apportion(Count(5), {"a": F(1, 2), "b": 1, "c": 0}), {"a": 2, "b": 3, "c": 0})
        for n in (0, 1, 13, 4200, 240_000, 10**30 + 1):
            result = apportion(n)
            self.assertEqual(sum(result.values()), n)
            for group, count in result.items():
                self.assertIs(type(count), int)
                self.assertLess(abs(count - F(n * PEOPLES[group], WORLD_TOTAL)), 1)

    def test_reject_ambiguous_scenarios_and_invalid_weights(self):
        for count in (Count(300, 450), -3, True, 2.5):
            with self.assertRaises((ValueError, TypeError)):
                apportion(count)
        for weights in ({}, {"a": 0}, {"a": -1}, {"a": 1.0}, {"a": True}, {" ": 2},
                        {"a": 1, " a": 2}, [("a", 1)]):
            with self.assertRaises((ValueError, TypeError)):
                apportion(4200, weights)

    def test_settlement_size_preserves_overlaps_and_does_not_choose_government(self):
        town = Census(4200, 160, 900, 1100)
        self.assertEqual(settlement_bands(town.residents), ("Large village", "Small town"))
        self.assertEqual(settlement_bands(Count(199, 801)),
                         ("Hamlet", "Small village", "Established village"))
        self.assertEqual(settlement_bands(50_000), ("Established town", "Large town", "Small city"))
        self.assertEqual(settlement_bands(90_000), ("Large town", "Small city"))
        self.assertEqual(settlement_bands(29), ())
        self.assertEqual(settlement_bands(50_000_000_001), ("Exceptional ancient capital",))
        self.assertEqual(len(SETTLEMENTS), 17)
        for b in SETTLEMENTS:
            self.assertIn(b.name, settlement_bands(b.low))
            self.assertIn(b.name, settlement_bands(b.high or b.reference_high))

    def test_joint_area_and_population_comparisons(self):
        self.assertEqual(polity_bands(75_000), ("Small lordship", "City-state"))
        self.assertEqual(polity_bands(75_000, 1000), ("Small lordship", "City-state"))
        self.assertEqual(polity_bands(75_000, F(1999, 2)), ("Small lordship",))
        self.assertEqual(polity_bands(Count(1_000_000, 11_000_000), 300_000),
                         ("Principality", "Small kingdom", "Established kingdom"))
        self.assertEqual(polity_bands(30_000_000, 500), ())
        self.assertEqual(polity_bands(5_000_000_000_001), ("Supercontinental civilisation",))
        self.assertEqual(len(POLITIES), 12)
        for b in POLITIES:
            self.assertIn(b.name, polity_bands(b.low, b.min_km2))
            self.assertIn(b.name, polity_bands(b.high or b.reference_high, b.max_km2))
        for bad in (0, -1, True, 75.0):
            with self.assertRaises((TypeError, ValueError)):
                polity_bands(100, bad)
