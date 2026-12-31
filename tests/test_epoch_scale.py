"""Scale IX. Distinguish clocks, lineages, actual events and estimates."""

from dataclasses import replace
from fractions import Fraction
import unittest

from living_wuxia import Chronicle, Place, Turning
from living_wuxia.cohorts import GENERATIONS, TALENT
from living_wuxia.epoch_scale import (
    EPOCH_SCALES, GENERATION_LENGTHS, INNER_YEARS, GenerationWindow,
    epoch_scale, inner_span, institution_span,
)
from living_wuxia.era_scale import YEAR
from living_wuxia.institutions import STANDINGS
from living_wuxia.returning_tide import returning_tide
from living_wuxia.six_harvests import garden


class EpochScaleTests(unittest.TestCase):
    def test_comparisons_preserve_range_overlap_and_open_language(self):
        self.assertEqual([s.name for s in EPOCH_SCALES["schools"][2:]], list(STANDINGS))
        self.assertEqual(set(GENERATION_LENGTHS), set(GENERATIONS))
        self.assertEqual(sum(map(len, EPOCH_SCALES.values())), 109)
        for category, rows in EPOCH_SCALES.items():
            for row in rows:
                self.assertIs(epoch_scale(category, row.name), row)
                self.assertTrue(row.duration)
                if row.years is None:
                    self.assertIsNone(row.cycles(10**20))
                    self.assertEqual(row.compare(4), "individual")
                    continue
                low, high = row.years
                self.assertEqual(row.compare(low - 1), "shorter")
                self.assertEqual(row.compare(low), "within")
                self.assertEqual(row.compare(high), "within")
                self.assertEqual(row.compare(high + 1), "longer")
        with self.assertRaises(KeyError):
            epoch_scale("wars", "Mortal dynasty")

    def test_duration_recurrence_and_fractional_comparisons(self):
        self.assertEqual(epoch_scale("conditions", "Golden generation").years, (50, 500))
        self.assertEqual(epoch_scale("generations", "Individual sect").years, (200, 2_000))
        self.assertEqual(epoch_scale("generations", "Reed Sky-wide").cycles(500_000),
                         (Fraction(1, 20), 1))
        self.assertEqual(epoch_scale("events", "Major beast tide").cycles(50), (Fraction(1, 10), 5))
        self.assertEqual(epoch_scale("geology", "Formation of mountain ranges").years,
                         (1_000_000, 500_000_000))
        self.assertIsNone(epoch_scale("families", "Primordial lineage").years)
        for bad in (False, -1, 1.5):
            with self.assertRaises((TypeError, ValueError)):
                epoch_scale("states", "Mortal dynasty").cycles(bad)

    def test_charter_survives_reform_but_stops_at_formal_dissolution(self):
        c = returning_tide()
        school = c.institutions.get("tide")
        self.assertEqual(institution_span(c, "tide"), 0)
        c.advance(YEAR)
        c.institutions.revise("tide", school, by="zhu", action="reform",
                              effects=("New entrants vote",), reason="Flood year")
        c.change_rate("sky", 2, reason="New calendar")
        c.advance(YEAR // 2)
        self.assertEqual(institution_span(c, "tide", earlier_years=500), Fraction(1003, 2))
        self.assertEqual(institution_span(c, "tide", world="sky", earlier_years=500), 502)
        c.institutions.revise("tide", school, by="zhu", action="dissolve",
                              effects=("The boatmen found new schools",), reason="Decision")
        c.advance(YEAR)
        saved = Chronicle.loads(c.dumps())
        self.assertEqual(institution_span(saved, "tide"), Fraction(3, 2))
        self.assertEqual(institution_span(saved, "tide", world="sky"), 2)
        with self.assertRaises(ValueError):
            institution_span(c, "tide", earlier_years=-1)
        with self.assertRaises(ValueError):
            institution_span(c, "tide", year_minutes=0)


class InnerYearsTests(unittest.TestCase):
    def test_examples_and_nested_projection_with_different_years(self):
        self.assertEqual([inside for _, _, inside in INNER_YEARS],
                         [2, 50, 500, 5_000, 50_000, 250_000, 10**7, 10**9, 10**10])
        c = garden()
        before = c.dumps()
        span = inner_span(c, "shoot", 100, exterior="sky")
        self.assertEqual((span.relative_rate, span.projected_years, span.until_review),
                         (12, 1200, 1200))
        self.assertEqual(inner_span(c, "shoot", 1, exterior="garden",
                                    outer_year_minutes=120, year_minutes=360).projected_years,
                         Fraction(2, 3))
        for params in (dict(outer_years=True), dict(outer_years=-1),
                       dict(year_minutes=0), dict(exterior="shoot")):
            with self.assertRaises((TypeError, ValueError)):
                inner_span(c, "shoot", **dict({"exterior": "sky", "outer_years": 1}, **params))
        self.assertEqual(c.dumps(), before)

    def test_retiming_never_rewrites_accumulated_local_years(self):
        c = garden()
        c.advance(YEAR)
        c.change_rate("garden", 2, reason="The spring weakens")
        c.advance(2 * YEAR)
        span = inner_span(c, "shoot", 1, exterior="sky")
        self.assertEqual(span.since_survey, 20)
        self.assertEqual(span.projected_years, 4)
        self.assertEqual(inner_span(Chronicle.loads(c.dumps()), "shoot", 1, exterior="sky"), span)
        c.interiors.destroy("shoot", survivors=(), losses=("Root island",),
                            effects=("No route",), reason="The shoot withers")
        with self.assertRaises(ValueError):
            inner_span(c, "shoot", 1, exterior="sky")

    def test_questions_on_either_clock_and_delegation_cap(self):
        c = garden()
        c.intervals.schedule("shore", Turning("sky", YEAR, "Storm", "Who controls the dike?"))
        c.intervals.schedule("tree", Turning("shoot", 12 * YEAR, "Vow", "Who will answer?"))
        span = inner_span(c, "shoot", 100, exterior="sky")
        self.assertEqual((span.until_review, span.due), (12, ("shore", "tree")))
        c.intervals.begin("work", "lan", 3 * YEAR, activity="Tend the garden",
                          limits="No exports", interrupt_for="War")
        shorter = inner_span(c, "shoot", 100, exterior="sky")
        self.assertEqual((shorter.until_review, shorter.due), (6, ()))
        self.assertEqual(c.now, 0)
        c.intervals.step()
        self.assertEqual(inner_span(c, "shoot", 100, exterior="sky").until_review, 0)


class GenerationTests(unittest.TestCase):
    def setUp(self):
        self.c = c = garden()
        c.atlas.add_place("pier", Place("garden", "Water gate", parent="beds"))
        c.atlas.add_place("west", Place("garden", "Western bank"))
        self.window = GenerationWindow("beds", 6, 18, "Carp return", "golden", "Genius", 5)

    def test_only_affected_district_and_observed_dates_contribute(self):
        c, window = self.c, self.window
        self.assertEqual(window.project(c, 10_000)["Genius"], 1)
        c.advance(1)
        self.assertEqual(window.project(c, 10_000, site="pier")["Genius"], 5)
        self.assertEqual(window.project(c, 10_000, site="west")["Genius"], 1)
        self.assertEqual(window.project(c, 10_000)["Exceptional talent"], 10)
        c.change_rate("garden", 3, reason="Shorter seasons")
        c.advance(4)
        self.assertEqual(window.project(c, 10_000), TALENT.project(10_000))
        self.assertEqual(window.project(c, 10_000, at=6)["Genius"], 5)
        self.assertEqual(window.project(c, 10_000, at=Fraction(35, 2))["Genius"], 5)

    def test_existing_draw_records_its_source_without_regrading_or_publicity(self):
        c, window = self.c, self.window
        c.advance(2)
        c.lives.begin("mei", "Terrace divers", concept="A pearl seeker")
        args = dict(field="skill", pool="First divers", site="pier")
        table = window.weigh(c, "mei", **args)
        self.assertIn("Carp return", table.basis)
        self.assertIn("pier at local minute 12", table.basis)
        self.assertEqual(table.weights, TALENT.weights(generation="golden", threshold="Genius",
                                                     factor=5))
        c.lives.draw("mei", "skill", ticket=1)
        c.advance(30)
        before = c.dumps()
        with self.assertRaises(ValueError):
            window.weigh(c, "mei", **args)
        self.assertEqual(c.dumps(), before)
        self.assertEqual(Chronicle.loads(before).lives.table("mei", "skill"), table)
        self.assertEqual(c.known("lan"), ())

    def test_historical_generation_follows_old_local_boundary_after_parent_moves(self):
        c, w = self.c, self.window
        c.atlas.add_place("stall", Place("garden", "Bait stall", parent="pier"))
        c.history.document("carp", w)
        c.advance(1)  # Six minutes have passed in the garden.
        c.change_rate("garden", 3, reason="Winter")
        c.advance(2)
        c.atlas.revise_place("pier", replace(c.atlas.place("pier"), parent="west"),
                             reason="The Western bank takes over the floating pier.")
        c.advance(1)
        for book in (c, Chronicle.loads(c.dumps())):
            self.assertTrue(book.atlas.contains("west", "stall"))
            before = Fraction(23, 2)
            self.assertEqual(book.atlas.areas_at("stall", before), ("stall", "pier", "beds"))
            self.assertEqual(book.history.generations("stall", at=before), ("carp",))
            self.assertEqual(book.history.generations("stall", at=12), ())
            self.assertEqual(w.project(book, 10_000, site="stall", at=before)["Genius"], 5)
            self.assertEqual(w.project(book, 10_000, site="stall", at=12)["Genius"], 1)
        c.lives.begin("mei", "Diving school", concept="An apprentice")
        table = w.weigh(c, "mei", field="skill", pool="Divers", site="stall", at=before)
        self.assertIn("Carp return", table.basis)
        self.assertEqual(Chronicle.loads(c.dumps()).lives.table("mei", "skill"), table)

    def test_late_site_cannot_supply_an_earlier_cohort(self):
        c, w = self.c, self.window
        c.history.document("carp", w)
        c.advance(2)
        c.atlas.add_place("jetty", Place("garden", "New dock", parent="beds"))
        self.assertEqual(c.history.generations("jetty", at=12), ("carp",))
        before = c.dumps()
        for at in (0, 9, 13):
            with self.assertRaises(ValueError):
                c.history.generations("jetty", at=at)
            with self.assertRaises(ValueError):
                w.project(c, 10_000, site="jetty", at=at)
        self.assertEqual(c.dumps(), before)

    def test_incoherent_dates_places_and_factors_leave_no_record(self):
        c, window = self.c, self.window
        before = c.dumps()
        for changes in (dict(start=18), dict(cause=""), dict(generation="unknown"),
                        dict(factor=12), dict(factor=True), dict(start=-1)):
            with self.assertRaises((TypeError, ValueError)):
                replace(window, **changes)
        for options in (dict(at=1), dict(site="willowwake")):
            with self.assertRaises(ValueError):
                window.project(c, 10, **options)
        self.assertEqual(c.dumps(), before)
