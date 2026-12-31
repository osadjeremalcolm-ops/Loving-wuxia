"""Scale III. Named places consume one share of a fixed global surface."""

from dataclasses import replace
from fractions import Fraction as F
import json
import unittest

from living_wuxia import Bearing, Chronicle, LOCAL_CLUSTER, Place, REED_GLOBE, WorldProfile
from living_wuxia.continents import TIERS


class RegionTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky")
        c.cosmos.reed_sky("sky")
        c.surface.measure("sky")
        self.r = c.regions

    def place(self, key, parent=None, world="sky"):
        self.c.atlas.add_place(key, Place(world, key, parent=parent))

    def balance(self, tier):
        return next(b for b in self.r.report("sky") if b.tier.key == tier)

    def test_global_totals_without_creating_places_or_advancing_the_edition(self):
        before = self.c.dumps()
        report = self.r.report("sky")
        self.assertEqual(tuple(b.tier for b in report), TIERS)
        self.assertEqual(sum(b.remaining_km2 for b in report), REED_GLOBE.reference_area_km2)
        for category, percent, count in (("continent", 30, 3600), ("island", 5, None),
                                         ("ocean", 64, 36), ("inland", 1, None)):
            rows = [b for b in report if b.tier.category == category]
            self.assertEqual(sum(b.remaining_km2 for b in rows),
                             REED_GLOBE.reference_area_km2 * percent / 100)
            if count is None:
                self.assertTrue(all(b.remaining_count is None for b in rows))
            else:
                self.assertEqual(sum(b.remaining_count for b in rows), count)
        self.assertEqual([b.tier.average_km2 // 510_000_000 for b in report if b.tier.count],
                         [5000, 1000, 150, 20, 60000, 25000, 5000])
        self.assertEqual(self.c.dumps(), before)
        self.assertEqual(json.loads(before)["format"], "lw-19")

    def test_real_sizes_change_the_average_for_the_unmapped_peers(self):
        self.place("loom")
        self.place("bank", "loom")
        self.place("mirror")
        loom = self.r.register("loom", "major", 61_200_000_000, reason="New coast survey")
        self.r.register("mirror", "lesser", 18_360_000_000, reason="Dated soundings")
        major = self.balance("major")
        self.assertEqual((major.named_count, major.remaining_count), (1, 479))
        self.assertEqual(major.remaining_average_km2, F(480 * 76_500_000_000 - loom.area_km2, 479))
        self.assertEqual(self.r.containing("bank"), loom)
        self.assertIsNone(self.c.atlas.plan("bank", "mirror"))
        self.assertFalse(self.c.known("pilot"))
        self.assertEqual(self.c.now, 0)

    def test_last_ocean_accounts_for_the_exact_remainder(self):
        for name in "abcde":
            self.place(name)
        for name in "abc":
            self.r.register(name, "world-ocean", 30_000_000_000_000, reason="Coastline")
        area = self.balance("world-ocean").remaining_km2
        self.assertEqual(area, 32_400_000_000_000)
        before = self.c.dumps()
        for bad in (area - 1, area + 1):
            with self.assertRaises(ValueError):
                self.r.register("d", "world-ocean", bad, reason="Estimate")
            self.assertEqual(self.c.dumps(), before)
        self.r.register("d", "world-ocean", area, reason="The fourth basin")
        self.assertIsNone(self.balance("world-ocean").remaining_average_km2)
        with self.assertRaises(ValueError):
            self.r.register("e", "world-ocean", 1, reason="Duplicate shore")
        with self.assertRaises(ValueError):
            self.r.revise("d", "world-ocean", area - 1, reason="Unassigned water")
        self.assertEqual(self.balance("world-ocean").remaining_km2, 0)

    def test_island_group_and_revised_survey_preserve_history(self):
        self.place("stair")
        old = self.r.register("stair", "island", 3_800_000, reason="All exposed islands")
        self.c.advance(19)
        area = old.area_km2 + F(1, 2)
        new = self.r.revise("stair", "island", area, reason="Include the last islet")
        self.assertEqual((old.when, new.when), (0, 19))
        self.assertEqual(self.balance("island").named_km2, area)
        self.assertIsNone(self.balance("island").remaining_count)
        restored = Chronicle.loads(self.c.dumps())
        self.assertEqual(restored.regions.history("stair"), (old, new))
        self.assertEqual(restored.regions.report("sky"), self.r.report("sky"))
        self.assertEqual(restored.dumps(), self.c.dumps())

    def test_tier_correction_releases_the_previous_allocation(self):
        self.place("shore")
        self.r.register("shore", "major", 5_000_000_000, reason="Unusual local classification")
        before = self.r.report("sky")
        with self.assertRaises(ValueError):
            self.r.revise("shore", "lesser", 50_000_000_000_000, reason="Spurious area")
        self.assertEqual(self.r.report("sky"), before)
        self.r.revise("shore", "lesser", 5_000_000_000, reason="Comparison of two surveys")
        self.assertEqual(self.balance("major").named_km2, 0)
        self.assertEqual(self.balance("major").remaining_count, 480)
        self.assertEqual(self.balance("lesser").remaining_count, 2999)
        self.assertNotEqual(self.r.report("sky"), before)
        self.assertEqual(Chronicle.loads(self.c.dumps()).regions.report("sky"),
                         self.r.report("sky"))

    def test_no_double_counting_in_either_order_or_after_moving_a_parent(self):
        self.place("ocean")
        self.place("sea", "ocean")
        self.place("atlas")
        self.place("loom", "atlas")
        self.r.register("ocean", "greater-ocean", 12_750_000_000_000, reason="Basin")
        self.r.register("loom", "major", 61_200_000_000, reason="Survey")
        before = self.c.dumps()
        with self.assertRaises(ValueError):
            self.r.register("sea", "lesser-ocean", 24_000_000, reason="Part of this basin")
        with self.assertRaises(ValueError):
            self.r.register("atlas", "greater", 400_000_000_000, reason="Overlapping")
        atlas = self.c.atlas
        with self.assertRaises(ValueError):
            atlas.revise_place("atlas", replace(atlas.place("atlas"), parent="sea"),
                               reason="Indirect overlap")
        self.assertEqual(self.c.dumps(), before)
        self.assertEqual(self.r.containing("sea"), self.r.get("ocean"))
        self.assertIsNone(self.r.containing("atlas"))

    def test_only_surface_positions_can_use_primary_area_in_either_order(self):
        c = self.c
        self.place("isle")
        self.r.register("isle", "island", 12, reason="Island survey")
        for layer in ("sky", "fold", "submerged", "underground"):
            self.place(layer)
            c.surface.pin(layer, Bearing(0, 5), layer=layer, reason="Projected site")
            before = c.dumps()
            with self.assertRaises(ValueError):
                self.r.register(layer, "island", 12, reason="Duplicate area")
            with self.assertRaises(ValueError):
                c.surface.pin("isle", Bearing(0, 5), layer=layer, reason="Wrong layer")
            self.assertEqual(c.dumps(), before)
        c.surface.pin("isle", Bearing(0, 5), reason="Measured on the sea")
        self.place("bay")
        c.surface.pin("bay", Bearing(0, 6), reason="Measured on the coast")
        self.r.register("bay", "island", 10, reason="Shore survey")
        self.assertEqual(self.balance("island").named_km2, 22)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_a_neighbour_with_the_same_radius_has_its_own_geography(self):
        c = self.c
        c.add_world("far")
        c.cosmos.chart("far", WorldProfile("Other", "Ice", "Tides"),
                       cluster=LOCAL_CLUSTER, reason="Keeper's map")
        c.surface.measure("far", REED_GLOBE)
        self.place("other", world="far")
        with self.assertRaises(ValueError):
            self.r.register("other", "island", 4, reason="Coincidence")
        self.assertEqual(self.balance("island").named_count, 0)

    def test_reject_overdrafts_and_malformed_saves(self):
        self.place("shore")
        before = self.c.dumps()
        for bad in (True, 0, -1, 1.5, "30", self.balance("major").remaining_km2):
            with self.assertRaises((ValueError, TypeError)):
                self.r.register("shore", "major", bad, reason="Estimate")
            self.assertEqual(self.c.dumps(), before)
        self.r.register("shore", "major", 75_000_000_000, reason="Soundings")
        data = json.loads(self.c.dumps())
        self.assertEqual(data["format"], "lw-20")
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps({**data, "format": "lw-19"}))
        data["events"][-1][-2] = 1.0
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
