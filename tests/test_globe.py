"""Scale II. Check spherical geometry against arcs with known central angles."""

from fractions import Fraction as F
from math import pi
import unittest

from living_wuxia.surface import Bearing, REED_GLOBE


class ReedGlobeTests(unittest.TestCase):
    def test_surface_scale_and_the_local_calendar(self):
        g = REED_GLOBE
        self.assertEqual((g.surface_earths, g.volume_earths), (10**6, 10**9))
        self.assertEqual((g.radius_km, g.diameter_km), (6_371_000, 12_742_000))
        self.assertAlmostEqual(g.circumference_km, 2 * pi * g.radius_km, delta=0.001)
        self.assertAlmostEqual(g.area_km2, 4 * pi * g.radius_km**2, delta=1)
        self.assertEqual(g.reference_area_km2, 510_000_000_000_000)
        self.assertEqual(g.gravity_g, 1)
        self.assertEqual((g.day_minutes, g.year_days), (1440, 365))

    def assertArc(self, a, b, degrees):
        expected = F(round(6_371_000_000 * pi * degrees / 180), 1000)
        for start, end in ((a, b), (b, a)):
            distance = REED_GLOBE.distance(start, end)
            self.assertIsInstance(distance, F)
            self.assertEqual(distance, expected)

    def test_longitude_seam_and_identical_points(self):
        self.assertArc(Bearing(0, 179), Bearing(0, -179), 2)
        self.assertArc(Bearing(-53, -180), Bearing(-53, 180), 0)
        self.assertArc(Bearing(21, -17), Bearing(21, -17), 0)

    def test_shortest_path_can_go_over_a_pole(self):
        self.assertArc(Bearing(90, 99), Bearing(90, -71), 0)
        self.assertArc(Bearing(-90, 180), Bearing(90, 90), 180)
        self.assertArc(Bearing(60, -90), Bearing(60, 90), 60)
        # Both points at 45 degrees north, a quarter turn apart in longitude.
        # Their unit vectors have dot product 1/2, giving an arc of 60 degrees.
        self.assertArc(Bearing(45, 0), Bearing(45, 90), 60)

    def test_rounding_near_half_a_metre_is_independent_of_direction(self):
        g = REED_GLOBE
        a = Bearing(0, 0)
        b = Bearing(g.longitude_span(F(708, 10000)), g.longitude_span(F(531, 10000)))
        self.assertEqual(g.distance(a, b), g.distance(b, a))

    def test_nearby_and_nearly_antipodal_sites_keep_the_last_metre(self):
        small = F(1, 100_000_000)
        start = Bearing(23, 45)
        self.assertArc(start, Bearing(23 + small, 45), small)
        self.assertArc(start, Bearing(-23, -135), 180)
        self.assertArc(start, Bearing(-23 + small, -135), 180 - small)

    def test_equatorial_measurement_round_trips_from_ferry_to_ocean(self):
        for km in (0, F(1, 1000), F(3, 5), 20, 240, 960, 20_015_086):
            with self.subTest(km=km):
                span = REED_GLOBE.longitude_span(km)
                self.assertIsInstance(span, F)
                self.assertGreaterEqual(span, 0)
                self.assertLessEqual(span, 180)
                self.assertEqual(REED_GLOBE.distance(Bearing(0, 0), Bearing(0, span)), km)

    def test_horizon_is_the_surface_arc_to_the_point_of_tangency(self):
        # The reference triangle has hypotenuse R + h and adjacent side R.
        # At a thousand kilometres high the tangent itself is over 11 km longer.
        for height_m, arc_m in ((0, 0), (F(9, 5), 151_445), (10, 356_959),
                                (1000, 3_569_594), (1_000_000, 112_873_086)):
            with self.subTest(height_m=height_m):
                horizon = REED_GLOBE.horizon(height_m)
                self.assertIsInstance(horizon, F)
                self.assertEqual(horizon, F(arc_m, 1000))

    def test_out_of_bounds_and_inexact_inputs_are_rejected(self):
        for lat, lon in ((91, 0), (-91, 0), (0, 181), (0, -181), (True, 0),
                         (0, False), (1.0, 0), (0, "1"), (90 + F(1, 10**20), 0)):
            with self.subTest(coords=(lat, lon)), self.assertRaises((TypeError, ValueError)):
                Bearing(lat, lon)
        for measure in (REED_GLOBE.horizon, REED_GLOBE.longitude_span):
            for value in (-1, True, 0.1, "0"):
                with self.subTest(method=measure.__name__, value=value):
                    with self.assertRaises((TypeError, ValueError)):
                        measure(value)
        with self.assertRaises(ValueError):
            REED_GLOBE.longitude_span(20_015_087)
        with self.assertRaises(TypeError):
            REED_GLOBE.distance(Bearing(0, 0), (0, 1))
