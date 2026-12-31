"""Scale IX.1–6. Keep uncertain dates, exact calendars and nested rolls distinct."""

from fractions import Fraction
import unittest

from living_wuxia.census import Count
from living_wuxia.era_scale import (
    AGES, AGE_NOTES, ANCHORS, ANCIENT_CIVILISATIONS, CAMPAIGN_YEAR, COSMIC_YEARS, DAY, ERAS,
    GOLDEN_POPULATION, GOLDEN_THRESHOLDS, TIME_UNITS, WORLD_LIFETIMES, YEAR, ReedDate,
    era_at, era_candidates, golden_comparison, reed_date, reed_minutes,
)
from living_wuxia.examples import reed_sky


class ReedCalendarTests(unittest.TestCase):
    def test_all_days_cross_the_festival_without_inserting_a_thirteenth_month(self):
        second = TIME_UNITS["Second"]
        self.assertEqual(second, Fraction(1, 60))
        self.assertEqual(12 * TIME_UNITS["Standard month"] + 5 * DAY, YEAR)
        for day in range(365):
            last = (day + 1) * DAY - second
            date = reed_date(last)
            self.assertEqual(date.year, 51)
            self.assertEqual(date.month, day // 30 + 1 if day < 360 else None)
            self.assertEqual(date.day, day % 30 + 1)
            self.assertEqual(date.minute, DAY - second)
            self.assertEqual(reed_minutes(date), last)
        self.assertEqual(reed_date(YEAR), ReedDate(52, 1, 1))

    def test_exact_inverse_over_ancient_and_future_years_without_year_zero(self):
        self.assertEqual(reed_date(-1, first_year=1), ReedDate(-1, None, 5, DAY - 1))
        self.assertEqual(reed_date(YEAR, first_year=-1), ReedDate(1, 1, 1))
        self.assertEqual(reed_minutes(ReedDate(1, 1, 1)), -50 * YEAR)
        for first in (1, -1, -11, 51):
            for years in (-AGES["Reed Sky"], -51, -1, 0, 1, 51, 10**20):
                for extra in (-1, 0, Fraction(1, 7)):
                    offset = years * YEAR + extra
                    date = reed_date(offset, first_year=first)
                    self.assertEqual(reed_minutes(date, first_year=first), offset)

    def test_invalid_dates_and_inexact_offsets(self):
        for args in ((0, 1, 1), (51, 1, 0), (51, 2, 31), (51, 0, 1), (51, 13, 1),
                     (51, None, 6), (51, 1, 1, -1), (51, None, 3, DAY), (51, True, 1),
                     (True, 1, 1), (51, None, True), (51, 1, 1, 0.5)):
            with self.assertRaises((ValueError, TypeError)):
                ReedDate(*args)
        for method in (reed_date, era_at, era_candidates):
            for invalid in (True, 1.2, "1"):
                with self.assertRaises(TypeError):
                    method(invalid)
        with self.assertRaises(ValueError):
            reed_date(0, first_year=0)
        with self.assertRaises(TypeError):
            reed_minutes(51)


class AgeComparisonTests(unittest.TestCase):
    def test_comparisons_keep_unknowns_and_exact_large_values(self):
        self.assertIsNone(AGES["Unformed Expanse"])
        self.assertIsNone(AGES["Many Shores"])
        self.assertEqual(AGES["Oldest surviving multiverses"], 10**20)
        self.assertEqual(AGE_NOTES["Oldest surviving universes"], "At least")
        self.assertEqual(AGES["Reed Sky's universe"], 12_800_000_000_000)
        self.assertEqual(ANCIENT_CIVILISATIONS, Count(100_000_000, 500_000_000))
        self.assertEqual(len(WORLD_LIFETIMES), 13)
        self.assertEqual(WORLD_LIFETIMES["Self-renewing existence"], "Potentially indefinite")
        self.assertEqual(tuple(COSMIC_YEARS.values()), tuple(10**n for n in range(4, 11)))
        self.assertEqual(AGES["Reed Sky"] * YEAR, TIME_UNITS["Great Kalpa"]
                         + 8 * TIME_UNITS["Kalpa"] + 6 * TIME_UNITS["Lesser Kalpa"])

    def test_each_boundary_and_the_instant_before_it(self):
        self.assertEqual(len(ERAS), 24)
        self.assertEqual(len({row.name for row in ERAS}), 24)
        self.assertEqual(era_candidates(AGES["Reed Sky"] + 1), ())
        for i, row in enumerate(ERAS):
            self.assertEqual(era_at(row.years_ago), row)
            self.assertEqual(era_at(row.years_ago + Fraction(1, YEAR)),
                             ERAS[i - 1] if i else None)
        self.assertEqual(era_at(3_800_000).name, "The Great Golden Age")
        self.assertEqual(era_at(1_600_000).name, "The Breaking of the Great Inheritances")
        self.assertEqual(era_at(-100), ERAS[-1])

    def test_uncertain_dawn_keeps_both_histories(self):
        self.assertEqual(era_candidates(101), ERAS[-2:-1])
        self.assertEqual(era_candidates(100), ERAS[-2:])
        self.assertEqual(era_candidates(31), ERAS[-2:])
        self.assertEqual(era_candidates(30), ERAS[-1:])
        self.assertEqual(era_at(61, dawn=61), ERAS[-1])
        self.assertEqual(era_at(61, dawn=60), ERAS[-2])
        for invalid in (29, 101, True, 44.5):
            with self.assertRaises((ValueError, TypeError)):
                era_at(61, dawn=invalid)

    def test_local_milestones_agree_with_phase_one(self):
        self.assertEqual(CAMPAIGN_YEAR, 51)
        for name, year in (("Ash Rains", -11), ("Public crossings close", -9),
                           ("Last public Court connection", -2140), ("Reciprocal passes", -3),
                           ("Treaty of Open Ferries", 1), ("First public review", 4)):
            self.assertEqual(reed_date(-ANCHORS[name] * YEAR), ReedDate(year, 1, 1))
        self.assertEqual(ANCHORS["Last public Court connection"] -
                         ANCHORS["Last great lift stationary"], 207)
        self.assertEqual(ANCHORS["Last public Court connection"] // 73, 30)
        self.assertEqual(ANCHORS["War of Empty Roofs"] - ANCHORS["Last public Court connection"], 850)

    def test_golden_peak_uses_thresholds_and_never_replaces_the_live_census(self):
        c = reed_sky(cosmology=True)
        before = c.dumps()
        current = golden_comparison(c.practitioners.current("reed-sky"))
        self.assertEqual(current, golden_comparison())
        self.assertEqual(GOLDEN_POPULATION, Count(4 * 10**15, 6 * 10**15))
        by_rank = {row.rank: row for row in current}
        self.assertEqual(by_rank[1].present, Count(120 * 10**12))
        for rank, factor in ((6, 30), (8, 50), (10, 100)):
            self.assertEqual(by_rank[rank].peak, Count(by_rank[rank].present.low * factor))
        self.assertEqual(by_rank[19].present, Count(0))
        self.assertEqual(by_rank[19].peak, Count(1, 3))
        self.assertIsNone(by_rank[20].peak)
        self.assertNotIn(2, GOLDEN_THRESHOLDS)
        local = golden_comparison(c.practitioners.current("willowwake"))
        self.assertEqual(local[0].present, Count(360))
        self.assertEqual(local[0].peak, by_rank[1].peak)
        self.assertEqual(before, c.dumps())
