"""From continental measurements to a single ladder in a changing wind."""

from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from fractions import Fraction as F
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from living_wuxia import (Bearing, Body, Chronicle, Globe, Interior, Person, Place, Route,
                          WorldProfile, terrain_bands)
from living_wuxia.__main__ import main
from living_wuxia.examples import reed_sky
from living_wuxia.landforms import AREAL, LINEAR


def cli(*options):
    with patch("sys.argv", ["lw", *options]), redirect_stdout(StringIO()) as out:
        main()
        return out.getvalue()


class TerrainTests(unittest.TestCase):
    def setUp(self):
        self.c = reed_sky(cosmology=True)
        self.t = self.c.terrain
        self.a = self.c.atlas

    def climb(self, **options):
        return self.a.plan("sea-stage", "reed-table", modes=("climb",),
                           speeds={"climb": F(3, 5)}, **options)

    def rise(self, metres):
        self.a.revise_place("reed-table", replace(self.a.place("reed-table"), elevation=metres),
                            reason="A rising current")

    def test_detail_is_nested_without_counting_a_sea_or_cavern_as_a_continent(self):
        c = self.c
        self.assertEqual(c.regions.containing("willowwake").place, "long-loom")
        self.assertEqual(c.regions.containing("underpaint").place, "rain-mirror")
        self.assertEqual(c.regions.get("ember-stair").area_km2, 3_800_000)
        self.assertEqual(sum(b.named_count for b in c.regions.report("sky")), 3)
        self.assertIsNone(c.regions.containing("sea-stage"))
        self.assertEqual(self.t.get("orchard-sea", "area").exact, 24_000_000)
        self.assertEqual(self.t.get("willowwake", "channel").exact, F(3, 5))
        self.assertEqual(self.t.get("nine-bends", "length").bands("river"), ("Continental river",))
        self.assertEqual(self.t.get("western-range", "length").bands("range"),
                         ("Continental range",))
        self.assertEqual(self.t.get("rain-mirror", "habitable below").minutes_at(1000),
                         (120_000_000, 240_000_000))
        self.assertEqual(self.a.place("apricot").elevation, -60)
        self.assertEqual(self.a.place("underpaint").elevation, -240)
        self.assertEqual(self.a.route("lift").duration, 12)
        self.assertIsNone(self.a.plan("willowwake", "mirror-pier", modes=("walk", "sail"),
                                      tags=("pilot",), speeds={"sail": 40}))

    def test_uncertain_estimates_do_not_grant_routes_or_collapse_to_midpoints(self):
        before = self.c.dumps()
        narrows = self.t.get("orchard-sea", "narrows")
        self.assertEqual(narrows.minutes_at(40), (900, 1800))
        with self.assertRaises(ValueError):
            _ = narrows.exact
        with self.assertRaises(ValueError):
            narrows.bands("lake")
        with self.assertRaises(ValueError):
            self.t.get("tables", "inhabited islands").minutes_at(1)
        self.assertEqual(self.c.dumps(), before)
        self.c.advance(15)
        self.t.measure("orchard-sea", "narrows", 630, 1180, reason="New soundings")
        newer = Chronicle.loads(self.c.dumps())
        entries = newer.terrain.history("orchard-sea", "narrows")
        self.assertEqual(entries[0], narrows)
        self.assertEqual(entries[1].when, 15)
        self.assertEqual(newer.atlas.route("orchard-out").distance, 960)
        self.assertEqual(newer.dumps(), self.c.dumps())

    def test_taller_climb_changes_time_and_can_strand_an_old_plan(self):
        a, c = self.a, self.c
        a.locate("Wu", "sea-stage", reason="Boarding")
        a.report("Wu", "ladder", "Last night's inspection")
        a.set_budget("Wu", "climb", 10, reason="Arm strength")
        old = self.climb(actor="Wu")
        self.assertEqual(old.arrival, 8)
        self.assertIsNone(self.climb(load=2))
        self.rise(100)
        self.assertEqual(self.climb(actor="Wu").arrival, 10)
        self.assertEqual(self.climb(observer="Wu").arrival, 8)
        before = c.dumps()
        with self.assertRaises(ValueError):
            a.travel("Wu", old.legs[0], speeds={"climb": F(3, 5)})
        self.assertEqual(c.dumps(), before)
        a.travel("Wu", self.climb(actor="Wu").legs[0], speeds={"climb": F(3, 5)})
        self.assertEqual((a.position("Wu"), a.budgets("Wu")["climb"], c.now), ("reed-table", 0, 10))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_dynamic_closure_respects_weather_reports_and_horizontal_drift(self):
        c, a = self.c, self.a
        start = c.surface.point("reed-table").position
        a.report("Pi", "ladder", "Low tide")
        self.rise(101)
        self.assertIsNone(self.climb())
        self.assertEqual(self.climb(observer="Pi").arrival, 8)
        self.rise(90)
        self.assertEqual(self.climb().arrival, 9)
        c.surface.resurvey("reed-table", Bearing(0, 1), reason="Seasonal drift")
        self.assertIsNone(self.climb())
        c = Chronicle.loads(c.dumps())
        self.assertTrue(c.atlas.conditions("ladder").closed)
        c.atlas.set_route_conditions("ladder", closed=True, reason="Storm")
        c.surface.resurvey("reed-table", start, reason="Mooring")
        self.assertTrue(c.atlas.conditions("ladder").closed)
        c.atlas.set_route_conditions("ladder", reason="Calm")
        self.assertFalse(c.atlas.conditions("ladder").closed)
        self.assertEqual(c.atlas.route("ladder").distance, F(9, 100))

    def test_vertical_routes_require_same_projection_and_a_known_nonzero_height(self):
        a = self.a
        saved = self.c.dumps()
        for dest in ("loom-pier", "willowwake", "sea-stage"):
            with self.assertRaises(ValueError):
                self.t.vertical("bad", "sea-stage", dest, mode="lift", reach_m=100, reason="Test")
        for elevation in (0, None, -80):
            with self.assertRaises(ValueError):
                self.rise(elevation)
        self.assertEqual(self.c.dumps(), saved)
        self.t.vertical("return", "reed-table", "sea-stage", mode="lift", reach_m=100,
                        departures=(10,), period=30, capacity=2, requires=("crew",), reason="Trial")
        a.revise_route("ladder", Route("sea-stage", "reed-table", duration=20), reason="Wind road")
        self.rise(150)
        a = Chronicle.loads(self.c.dumps()).atlas
        self.assertTrue(a.conditions("return").closed)
        self.assertFalse(a.conditions("ladder").closed)
        self.assertEqual(a.route("ladder").duration, 20)

    def test_floating_aggregate_and_conflicting_survey_owners(self):
        c = self.c
        with self.assertRaises(ValueError):
            c.regions.register("tables", "island", 3000, reason="Counting a shadow")
        c.atlas.add_place("high", Place("sky", "High pier", elevation=100))
        pos = c.surface.point("sea-stage").position
        c.surface.pin("high", pos, reason="A second landing")
        self.t.vertical("plumb", "sea-stage", "high", mode="climb", reach_m=120, reason="Ladder")
        shift = c.surface.globe("sky").longitude_span(F(1, 10))
        c.surface.resurvey("high", Bearing(0, pos.longitude + shift), reason="A new position")
        with self.assertRaises(ValueError):
            c.surface.follow("plumb", reason="Mistaken coincidence")
        c.surface.resurvey("high", pos, reason="Return to the original pier")
        self.assertFalse(c.atlas.conditions("plumb").closed)

    def test_depth_and_altitude_use_different_scales(self):
        self.assertEqual(self.t.stratum("bell-reef"), "Continental shelf")
        self.assertEqual(self.t.stratum("reed-table"), "Lower sky")
        self.rise(12_000)
        self.assertEqual(self.t.stratum("reed-table"), "Cloud territories")
        with self.assertRaises(ValueError):
            self.t.stratum("sea-stage")
        dive = self.a.plan("sea-stage", "bell-reef", modes=("dive",), speeds={"dive": 3})
        self.assertEqual(dive.arrival, 6)
        self.assertIsNone(self.a.plan("bell-reef", "sea-stage", modes=("dive",), speeds={"dive": 3}))

    def test_lost_world_does_not_break_travel_in_other_worlds(self):
        c = self.c
        c.people.add_person("li", Person("Li"), Body("human"), place="willowwake")
        c.add_world("fruit")
        c.atlas.add_place("Fruit", Place("fruit", "Orchard"))
        c.interiors.found("fruit", Interior("Fruit", "Skin", "Li's breath"),
                          founder="li", reason="A seed")
        c.cosmos.chart("fruit", WorldProfile("Fruit", "Inner World", "Sap"),
                       parent="sky", reason="Seed")
        c.surface.measure("fruit", Globe(500))
        for site, height in (("fruit-ground", 0), ("fruit-tree", 30)):
            self.a.add_place(site, Place("fruit", site, elevation=height))
            c.surface.pin(site, Bearing(0, 0), reason="Same stem")
        self.t.vertical("stem", "fruit-ground", "fruit-tree", mode="climb", reach_m=40,
                        reason="Rope")
        c.interiors.destroy("fruit", survivors=(), losses=("Tree",), effects=("No shade",),
                            reason="Rot")
        c = Chronicle.loads(c.dumps())
        self.assertTrue(c.atlas.conditions("stem").closed)
        self.assertEqual(c.atlas.plan("willowwake", "quay").arrival, 390)

    def test_malformed_values_and_forged_vertical_length_are_rejected(self):
        saved = self.c.dumps()
        for args, kw in ((("bad", -1), {}), (("bad", True), {}), (("bad", 3, 1), {}),
                         (("bad", F(1, 2)), {"unit": "count"}), (("bad", 2), {"unit": "x"}),
                         (("area", 28), {})):
            with self.assertRaises((ValueError, TypeError)):
                self.t.measure("orchard-sea", *args, reason="Check", **kw)
        self.assertEqual(self.c.dumps(), saved)
        data = json.loads(saved)
        event = next(e for e in data["events"] if e[:2] == ["terrain", "vertical"])
        event[3]["distance"] = "1/10"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_bands_are_descriptive_and_keep_overlaps(self):
        self.assertEqual(terrain_bands("river", 60), ("Stream", "Local river"))
        self.assertEqual(terrain_bands("sky", 10), ("Cloud territories",))
        self.assertEqual(terrain_bands("submerged", 2, 10), ("Upper ocean", "Middle ocean"))
        self.assertEqual(terrain_bands("underground", F(1, 2)), ("Upper underground",))
        self.assertEqual(terrain_bands("forest", 5_000_000_000), ("Primordial forest",))
        self.assertEqual(terrain_bands("floating", F(1, 200)), ("Platform",))
        for key, bands in {**LINEAR, **AREAL}.items():
            for band in bands:
                self.assertIn(band.name, terrain_bands(key, band.low))

    def test_cli_private_reference_and_public_scene_save(self):
        with patch.object(Chronicle, "__init__", side_effect=AssertionError):
            chart = cli("--terrain", "scale")
            for value in ("3,600 continents", "36 oceans", "326,400,000,000,000 km²"):
                self.assertIn(value, chart)
            self.assertIn("Primordial abyss", cli("--terrain", "submerged"))
        with TemporaryDirectory() as folder:
            file = str(Path(folder) / "voyage")
            with self.assertRaises(SystemExit), redirect_stderr(StringIO()):
                cli("--terrain", "sky", "--save", file)
            self.assertFalse(Path(file).exists())
            opening = cli("--terrain", "--save", file)
            self.assertNotIn("apprentices", opening)
            self.assertEqual(opening.split("Verified private journal")[0], cli("--resume", file))
            self.assertIn("960 km", cli("--resume", file, "--recall", "course"))
