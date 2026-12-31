"""Aggregate population, attendance and projections under uncertain observations."""

from dataclasses import FrozenInstanceError, asdict, fields
from fractions import Fraction
import unittest

from living_wuxia.census import Census, Change, Count


class CensusTests(unittest.TestCase):
    def test_willowwake_during_fair_and_next_year(self):
        fair = Census(4200, absent=160, overnight_guests=900, day_visitors=1100)
        self.assertEqual(fair.overnight, Count(4940))
        self.assertEqual(fair.midday, Count(6040))
        year = Change(births=113, deaths=81, settled=96, left=142, returned=160)
        self.assertEqual(fair.project(year), Census(4186))
        self.assertEqual(fair.midday, Count(6040))

    def test_returns_leave_usual_residence_unchanged(self):
        previous = Census(45, 8, 20, 12)
        self.assertEqual(previous.project(Change()), Census(45, 8))
        new = previous.project(Change(returned=6, newly_absent=4, overnight_guests=3,
                                      day_visitors=8))
        self.assertEqual(new, Census(45, 6, 3, 8))
        self.assertEqual(new.overnight, Count(42))
        self.assertEqual(new.midday, Count(50))

    def test_red_roof_workers_who_move_while_absent(self):
        home = Census(12, 12).project(Change(returned=4, left=8, absent_removed=8))
        gallery = Census(0, overnight_guests=12).project(Change(settled=5))
        coast = Census(0).project(Change(settled=3))
        self.assertEqual(home, Census(4))
        self.assertEqual(gallery, Census(5))
        self.assertEqual(coast, Census(3))
        self.assertEqual(home.midday + gallery.midday + coast.midday, Count(12))

    def test_guides_and_apprentices_are_different_populations(self):
        guides = Census(24, absent=15)
        self.assertEqual(guides.overnight, Count(9))
        qualified = guides.project(Change(returned=15, administrative_added=1,
                                           day_visitors=3))
        travelling = qualified.project(Change(administrative_removed=2))
        self.assertEqual(qualified.residents, Count(25))
        self.assertEqual(qualified.midday, Count(28))
        self.assertEqual(travelling.residents, Count(23))

    def test_awakenings_separate_from_births_and_register_changes(self):
        previous = Census(12)
        change = Change(awakenings=3, births=2, administrative_added=9,
                        administrative_removed=4)
        self.assertEqual(previous.project(change), Census(22))
        self.assertEqual(change.awakenings, Count(3))
        self.assertEqual(change.births, Count(2))
        self.assertEqual(change.settled, Count(0))
        self.assertEqual(change.left, Count(0))

    def test_independent_bounds_use_extreme_combinations(self):
        previous = Census(Count(100, 110), Count(10, 15), Count(1, 7), Count(0, 8))
        self.assertEqual(previous.overnight, Count(86, 107))
        self.assertEqual(previous.midday, Count(86, 115))
        next_count = previous.project(Change(
            births=Count(5, 8), awakenings=1, settled=Count(4, 6),
            deaths=Count(2, 3), left=Count(3, 7), administrative_added=Count(0, 2),
            administrative_removed=1, returned=Count(1, 3), absent_removed=2,
            newly_absent=Count(0, 4), overnight_guests=Count(2, 5), day_visitors=1,
        ))
        self.assertEqual(next_count, Census(Count(99, 121), Count(5, 16), Count(2, 5), 1))
        self.assertEqual(next_count.midday, Count(86, 122))

    def test_empty_population_and_all_departures(self):
        self.assertEqual(Census(0, 0, 5, 2).midday, Count(7))
        self.assertEqual(Census(5, 2).project(Change(deaths=2, left=3, absent_removed=2)),
                         Census(0))

    def test_invalid_bounds_and_non_integer_inputs(self):
        for args in ((-1,), (3, 2), (0, -3)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                Count(*args)
        for bad in (False, True, 3.0, "2", Fraction(3), (1, 2)):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    Count(bad)
                with self.assertRaises(TypeError):
                    Count(0, bad)
        for record in (Census(5), Change()):
            for field in fields(record):
                for bad in (False, None, 1.0, -1):
                    args = {"residents": 5} if isinstance(record, Census) else {}
                    args[field.name] = bad
                    with self.subTest(args=args), self.assertRaises((TypeError, ValueError)):
                        type(record)(**args)

    def test_invalid_projections_do_not_mutate_records(self):
        for residents, absent in ((1, 2), (Count(10, 20), Count(5, 11))):
            with self.assertRaises(ValueError):
                Census(residents, absent)
        with self.assertRaises(ValueError):
            Change(deaths=Count(1, 3), absent_removed=2)
        previous = Census(10, Count(3, 5))
        for change in (
            Change(returned=Count(2, 4)),
            Change(returned=2, deaths=2, absent_removed=2),
            Change(newly_absent=6),
            Change(left=6),
            Change(left=6, administrative_added=5),
            Change(deaths=11, administrative_added=10),
            Change(administrative_removed=11),
            Change(returned=4, newly_absent=4),
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                previous.project(change)
            self.assertEqual(previous, Census(10, Count(3, 5)))
        with self.assertRaises(TypeError):
            previous.project({"returned": 3})

    def test_normalization_immutability_and_lossless_record_shape(self):
        self.assertEqual(Count(0), Count(0, 0))
        self.assertEqual(Count(10**50) + Count(1), Count(10**50 + 1))
        for record in (Census(40, Count(2, 4)), Change(awakenings=1, returned=Count(1, 2))):
            data = asdict(record)
            self.assertEqual(record, type(record)(**{k: Count(**v) for k, v in data.items()}))
            with self.assertRaises(FrozenInstanceError):
                setattr(record, fields(record)[0].name, Count(1))
            with self.assertRaises(FrozenInstanceError):
                getattr(record, fields(record)[0].name).low = 5
