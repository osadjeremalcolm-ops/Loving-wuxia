"""Schedule checks for Phase I passages, independent of local clock rates."""

from dataclasses import FrozenInstanceError
from fractions import Fraction
import unittest

from living_wuxia.routes import Passage, PassagePreview, minutes


class PassageTests(unittest.TestCase):
    def test_always_open_and_delayed_start(self):
        gate = Passage("Coast", "Kiln")
        self.assertEqual(gate.preview(0), (0, 0))
        self.assertEqual(gate.preview(9), (9, 9))
        road = Passage("Kiln", "Shore", first_opening=20, transit_duration=5)
        self.assertEqual(road.preview(3), (20, 25))
        self.assertEqual(road.preview(20), (20, 25))
        self.assertEqual(road.preview(100), (100, 105))

    def test_single_opening_limits_entry_only(self):
        gate = Passage("Coast", "Kiln", 5, opening_duration=1, transit_duration=10)
        self.assertEqual(gate.preview(0), (5, 15))
        self.assertEqual(gate.preview(5), (5, 15))
        self.assertEqual(gate.preview(Fraction(11, 2)), (Fraction(11, 2), Fraction(31, 2)))
        self.assertIsNone(gate.preview(6))
        self.assertIsNone(gate.preview(100))

    def test_repeating_window_never_repeats_before_first_opening(self):
        gate = Passage("Coast", "Kiln", 30, 12, 2, 3)
        for at, expected in (
            (6, 30), (29, 30), (30, 30), (31, 31), (32, 42),
            (41, 42), (42, 42), (43, 43), (44, 54),
        ):
            with self.subTest(at=at):
                self.assertEqual(gate.preview(at), (expected, expected + 3))

    def test_contiguous_windows_have_no_gap_at_boundary(self):
        gate = Passage("Coast", "Kiln", 3, 5, 5)
        self.assertEqual(gate.preview(8), (8, 8))
        self.assertEqual(gate.preview(9), (9, 9))

    def test_narrow_window_far_in_future_stays_exact(self):
        first, period = Fraction(2, 7), Fraction(7, 3)
        width, transit = Fraction(1, 100_000), Fraction(1, 11)
        gate = Passage("Coast", "Kiln", first, period, width, transit)
        opening = first + 10**30 * period
        just_inside = opening + width / 2
        self.assertEqual(gate.preview(just_inside), (just_inside, just_inside + transit))
        result = gate.preview(opening + width)
        self.assertIsInstance(result, PassagePreview)
        self.assertEqual(result.entry, opening + period)
        self.assertEqual(result.arrival, opening + period + transit)

    def test_reverse_passage_has_separate_schedule(self):
        out = Passage("Coast", "Kiln", transit_duration=3)
        back = Passage("Kiln", "Coast", first_opening=10, transit_duration=1)
        self.assertNotEqual(out, back)
        self.assertEqual(back.preview(out.preview(2).arrival), (10, 11))

    def test_preview_never_reserves_or_consumes_a_route(self):
        road = Passage("Coast", "Kiln", opening_duration=1, payload_limit="Scent only")
        self.assertIsNone(road.preview(2))
        first = road.preview(0)
        self.assertEqual(first, road.preview(0))
        self.assertIsInstance(first.entry, Fraction)
        self.assertIsInstance(first.arrival, Fraction)
        self.assertEqual(road.payload_limit, "Scent only")
        with self.assertRaises(FrozenInstanceError):
            road.period = 10

    def test_invalid_windows_and_times(self):
        for options in (
            {"first_opening": -1}, {"transit_duration": Fraction(-1, 2)},
            {"opening_duration": 0}, {"opening_duration": -2},
            {"period": -3, "opening_duration": 1},
            {"period": 0, "opening_duration": 1},
            {"period": 2}, {"period": 2, "opening_duration": 3},
        ):
            with self.subTest(options=options), self.assertRaises(ValueError):
                Passage("Coast", "Kiln", **options)
        with self.assertRaises(ValueError):
            Passage("Coast", "Kiln").preview(-1)

    def test_reject_inexact_values_and_booleans_even_at_zero(self):
        for invalid in (True, False, 0.0, 1.5, "3"):
            for field in ("first_opening", "period", "opening_duration", "transit_duration"):
                with self.subTest(field=field, invalid=invalid), self.assertRaises(TypeError):
                    Passage("Coast", "Kiln", **{field: invalid})
            with self.subTest(at=invalid), self.assertRaises(TypeError):
                Passage("Coast", "Kiln").preview(invalid)

    def test_text_fields(self):
        self.assertEqual(Passage(" A ", "B"), Passage("A", "B"))
        for args in [(" ", "B"), ("A", ""), ("A", " A ")]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                Passage(*args)
        with self.assertRaises(ValueError):
            Passage("A", "B", payload_limit=" ")
        with self.assertRaises(TypeError):
            Passage(None, "B")
        with self.assertRaises(TypeError):
            Passage("A", "B", payload_limit=5)

    def test_shared_reference_minutes(self):
        self.assertIsInstance(minutes(0), Fraction)
        self.assertEqual(minutes(Fraction(2, 3), positive=True), Fraction(2, 3))
        with self.assertRaisesRegex(ValueError, "period"):
            minutes(0, "period", positive=True)
        with self.assertRaises(TypeError):
            minutes(False)
