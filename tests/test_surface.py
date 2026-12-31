"""Use a measured world in travel, site assessments, clocks and saved games."""

from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from living_wuxia import Bearing, Chronicle, Globe, REED_GLOBE, SolarReading, WorldProfile, rule_text
from living_wuxia.__main__ import main
from living_wuxia.examples import reed_sky
from living_wuxia.geography import Place, Route
from living_wuxia.interiors import Habitat
from living_wuxia.salt_light import salt_light
from living_wuxia.veins import Vein


def cli(*options):
    with patch("sys.argv", ["lw", *options]), redirect_stdout(StringIO()) as out:
        main()
        return out.getvalue()


class SurveyTests(unittest.TestCase):
    def setUp(self):
        self.c = reed_sky(cosmology=True)
        self.a = self.c.atlas
        self.s = self.c.surface
        self.fly = dict(modes=("flight",), speeds={"flight": 40})

    def place(self, key, position, layer="surface", world="sky", elevation=0):
        self.a.add_place(key, Place(world, key, elevation=elevation))
        self.s.pin(key, position, layer=layer, reason="Observatory")

    def test_keep_willowwake_at_human_scale(self):
        self.assertEqual(self.s.distance("willowwake", "white-ox"), F(3, 5))
        self.assertEqual(self.s.distance("willowwake", "quay"), 20)
        self.c.advance(360)
        for key, km, elapsed, opts in (("boat", 30, 240, {"modes": ("boat",)}),
                                       ("south-road", 26, 390, {}),
                                       ("flight", 20, 30, self.fly),
                                       ("ferry", F(3, 5), 15, {"modes": ("ferry",)})):
            with self.subTest(key=key):
                edge = self.a.route(key)
                self.assertEqual(edge.distance, km)
                trip = self.a.plan(edge.origin, edge.destination, allowed_routes=(key,), **opts)
                self.assertEqual(trip.arrival, 360 + elapsed)

    def test_survey_changes_live_flight_but_does_not_teach_the_courier(self):
        c, a, s = self.c, self.a, self.s
        a.locate("Yu", "willowwake", reason="A letter for the quay")
        a.set_budget("Yu", "flight", 33, reason="Before the sword cools")
        a.report("Yu", "flight", "Cousin's chart")
        old = a.plan("willowwake", "quay", actor="Yu", **self.fly)
        s.resurvey("quay", Bearing(0, REED_GLOBE.longitude_span(22)), reason="Far landing")
        self.assertEqual(a.plan("willowwake", "quay", observer="Yu", **self.fly).arrival, 30)
        self.assertEqual([a.route(k).distance for k in ("flight", "flight-return",
                         "south-road", "boat")], [22, 22, 26, 30])
        saved = c.dumps()
        with self.assertRaises(ValueError):
            a.travel("Yu", old.legs[0], speeds=self.fly["speeds"])
        self.assertEqual(c.dumps(), saved)
        new = a.plan("willowwake", "quay", actor="Yu", **self.fly)
        self.assertEqual(new.arrival, 33)
        a.travel("Yu", new.legs[0], speeds=self.fly["speeds"])
        self.assertEqual((a.position("Yu"), c.now, a.budgets("Yu")["flight"]), ("quay", 33, 0))
        clone = Chronicle.loads(c.dumps())
        self.assertEqual(len(clone.surface.history("quay")), 2)
        self.assertEqual(clone.atlas.route("flight-return").distance, 22)
        self.assertEqual(clone.dumps(), c.dumps())

    def test_resurvey_fails_atomically_and_an_authored_detour_stays_fixed(self):
        self.a.add_course("other", "quay", "white-ox", mode="flight", reason="Pilot")
        saved = self.c.dumps()
        with self.assertRaises(ValueError):
            self.s.resurvey("quay", Bearing(0, 0), reason="Same landing as the origin")
        self.assertEqual(self.c.dumps(), saved)
        clone = Chronicle.loads(saved)
        self.assertEqual(clone.atlas.route("other"), self.a.route("other"))
        self.a.revise_route("flight", Route("willowwake", "quay", mode="flight", distance=29),
                            reason="Detour over the toll barrier")
        clone = Chronicle.loads(self.c.dumps())
        clone.surface.resurvey("quay", Bearing(0, REED_GLOBE.longitude_span(21)), reason="Pilot")
        self.assertEqual(clone.atlas.route("flight").distance, 29)
        self.assertEqual(clone.atlas.route("flight-return").distance, 21)

    def test_measuring_a_distant_shore_does_not_open_a_route(self):
        self.place("east", Bearing(0, 90))
        a, c = self.a, self.c
        endpoints = ("willowwake", "east")
        self.assertIsNone(a.plan(*endpoints, **self.fly))
        course = a.add_course("long arc", *endpoints, mode="flight", capacity=2,
                              requires=("piloted",), reason="East wind in season")
        self.assertEqual(course.distance, F(10007543398, 1000))
        self.assertIsNone(a.plan(*endpoints, **self.fly))
        opts = dict(**self.fly, tags=("piloted",))
        self.assertIsNone(a.plan(*reversed(endpoints), **opts))
        self.assertIsNone(a.plan(*endpoints, **opts, load=3))
        self.assertIsNone(a.plan(*endpoints, **opts, limits={"flight": 1440}))
        self.assertEqual(a.plan(*endpoints, **opts).arrival, course.distance * F(3, 2))
        a.set_route_conditions("long arc", closed=True, reason="Season ended")
        self.assertIsNone(a.plan(*endpoints, **opts))
        self.assertEqual(c.now, 0)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_elapsed_local_time_feeds_the_same_veins_and_budgets(self):
        c, a = self.c, self.a
        c.change_rate("sky", 3, "Three local minutes per reference minute")
        a.add_vein("spring", "quay", Vein(15, 20, 1, 3))
        a.set_draw("spring", {"distillery": 2}, reason="A winter batch")
        a.locate("Shu", "willowwake", reason="A pilot")
        a.set_budget("Shu", "flight", 30, reason="Full tank")
        leg = a.plan("willowwake", "quay", actor="Shu", **self.fly).legs[0]
        a.travel("Shu", leg, speeds=self.fly["speeds"])
        self.assertEqual((c.now, c.reading("sky"), a.budgets("Shu")["flight"]), (10, 30, 0))
        self.assertEqual(a.delivered("spring"), {"distillery": 45})
        self.assertEqual(a.vein("spring").reserve, 0)

    def test_local_habitat_and_general_law_can_diverge(self):
        check = dict(needs=("breathable air", "1 g"), laws=("Return of a Pulse",))
        self.assertFalse(self.c.interiors.assess("quay", **check).missing)
        self.c.interiors.habitat("quay", Habitat(conditions=("1 g",)), reason="Kiln smoke")
        self.assertEqual(self.c.interiors.assess("quay", **check).missing, ("breathable air",))
        self.assertFalse(self.c.interiors.assess("white-ox", **check).missing)

    def test_cross_world_and_layer_boundaries(self):
        c = self.c
        c.add_world("moon", parent="sky")
        c.cosmos.chart("moon", WorldProfile("Moon", "Lost", "Tides"),
                       parent="sky", reason="Keeper's record")
        with self.assertRaises(ValueError):
            self.s.measure("moon")
        self.s.measure("moon", Globe(1000, 2000, 200, F(1, 3)))
        self.place("rim", Bearing(0, 0), world="moon")
        with self.assertRaises(ValueError):
            self.s.distance("quay", "rim")
        for layer in ("fold", "submerged", "underground", "sky"):
            self.place(layer, Bearing(0, 0), layer)
            self.assertEqual(self.s.distance("willowwake", layer), 0)
            with self.assertRaises(ValueError):
                self.a.add_course("leak", layer, "quay", mode="flight", reason="A guess")
        with self.assertRaises(ValueError):
            self.s.sight("sky", "fold", eye_m=1)
        self.assertEqual(Chronicle.loads(c.dumps()).surface.globe("moon").gravity_g, F(1, 3))

    def test_solar_projection_has_its_own_date_and_never_changes_the_clock(self):
        self.place("east", Bearing(0, 90))
        self.place("west", Bearing(0, -90))
        self.assertEqual(self.s.solar("west"), SolarReading(-1, 365, 1080))
        self.c.advance(1440 * 365 - 360)
        before = self.c.dumps()
        self.assertEqual(self.s.solar("east"), SolarReading(1, 1, 0))
        self.assertEqual(self.s.solar("willowwake"), SolarReading(0, 365, 1080))
        self.assertEqual(self.c.dumps(), before)

    def test_sight_requires_a_common_datum_and_no_obstruction(self):
        with self.assertRaises(ValueError):
            self.s.sight("willowwake", "quay", eye_m=2)
        c = salt_light()
        sites = ("salt-steps", "mirror-pan")
        self.assertTrue(c.surface.sight(*sites, eye_m=2, target_m=1, clarity_km=240).possible)
        self.assertFalse(c.surface.sight(*sites, eye_m=2, target_m=1, blocked=True).possible)
        with self.assertRaises(TypeError):
            c.surface.sight(*sites, eye_m=2, blocked=1)

    def test_explicit_adoption_on_old_map_and_invalid_editions(self):
        c = reed_sky()
        c.cosmos.reed_sky("sky")
        old = c.dumps()
        self.assertEqual(json.loads(old)["format"], "lw-18")
        c = Chronicle.loads(old)
        self.assertEqual(c.dumps(), old)
        c.surface.measure("sky")
        data = json.loads(c.dumps())
        self.assertEqual(data["format"], "lw-19")
        data["format"] = "lw-18"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        data["format"] = "lw-19"
        del data["events"][-1][-1]["gravity_g"]
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        with self.assertRaises(ValueError):
            c.surface.measure("sky")

    def test_cli_reference_and_private_opening(self):
        with patch.object(Chronicle, "__init__", side_effect=AssertionError):
            output = cli("--surface", "scale")
        for value in ("6,371,000", "12,742,000", "510,000,000,000,000", "151.445", "356.959"):
            self.assertIn(value, output)
            self.assertIn(value, rule_text("S2"))
        with TemporaryDirectory() as folder:
            file = str(Path(folder) / "private")
            with self.assertRaises(SystemExit), redirect_stderr(StringIO()):
                cli("--surface", "scale", "--save", file)
            self.assertFalse(Path(file).exists())
            opening = cli("--surface", "--save", file)
            self.assertIn("spear final", opening)
            self.assertNotIn("shutter", opening)
            self.assertEqual(cli("--resume", file), opening.split("Verified private journal")[0])
