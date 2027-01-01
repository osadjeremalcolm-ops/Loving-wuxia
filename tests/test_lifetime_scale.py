"""Scale IX. Age is exposure, an attainment needs evidence, and testimony has a source."""

from fractions import Fraction
import unittest

from living_wuxia import Body, Chronicle, Person, Place, realm
from living_wuxia.lifetime_scale import (
    LIFE_SCALES, SOCIAL_AGES, SPECIES_LIFESPANS, WITNESSES, assess_lifetime,
    life_report, life_scale, social_age,
)


YEAR = 365 * 24 * 60


def clerk(age=21, *, year_minutes=YEAR, rank=0):
    c = Chronicle()
    c.add_world("loom")
    c.add_world("west", Fraction(1, 73), parent="loom")
    c.atlas.add_place("court", Place("west", "Sheltered rooms"))
    c.atlas.add_place("ferry", Place("loom", "Ferry"))
    c.people.add_person("yi", Person("Clerk Yi"), Body("Human"), place="court")
    c.longevity.register("yi", age, year_minutes=year_minutes, reason="Clerk's register")
    if rank is not None:
        c.progression.establish("yi", rank, basis="Initial examination")
    return c


class ReferenceTests(unittest.TestCase):
    def test_life_tables_follow_established_realms(self):
        self.assertEqual(len(LIFE_SCALES), 31)
        self.assertEqual(life_scale(0).lifespan, (70, 90))
        for rank in range(1, 31):
            row = life_scale(rank)
            self.assertEqual(row.rank, rank)
            self.assertEqual(row, life_scale(realm(rank).name))
            if rank <= 18:
                self.assertEqual(row.lifespan, realm(rank).age_band)
            else:
                self.assertIsInstance(row.lifespan, str)
            a, b, d = row.attainment
            self.assertGreater(a, b)
            self.assertGreater(b, d)
            self.assertTrue(row.obstacle)
        self.assertEqual(life_scale(11).lifespan, (2_000, 3_000))
        self.assertEqual(life_scale(17).lifespan, (2_200_000, 3_600_000))
        self.assertIn("ageing", life_scale(19).lifespan)
        self.assertEqual(life_scale(11).attainment, (600, 300, 120))
        self.assertIsNone(life_scale(0).progression)
        self.assertIsNone(life_scale(0).differences(41))
        for bad in (-1, True, False, 31, 1.5, None):
            with self.assertRaises(ValueError):
                life_scale(bad)

    def test_work_and_attainment_age_are_distinct(self):
        self.assertEqual(life_scale(1).progression, (Fraction(180, 365), 5))
        self.assertEqual(life_scale(16).progression, (3_000, 60_000))
        self.assertEqual(life_scale(19).attainment, (30_000_000, 10_000_000, 2_000_000))
        self.assertEqual(life_scale(4).differences(32), (16, 20, 25))
        with self.assertRaises(ValueError):
            life_scale(1).differences(-1)

    def test_species_and_social_comparisons_are_optional(self):
        self.assertEqual(len(SPECIES_LIFESPANS), 25)
        self.assertEqual(SPECIES_LIFESPANS["Lantern whale"], (100_000, 10_000_000))
        self.assertIn("maintenance", SPECIES_LIFESPANS["Constructed intelligent being"])
        self.assertEqual(len(SOCIAL_AGES), 14)
        self.assertEqual(social_age(9), ())
        self.assertEqual(len(social_age(20)), 2)
        self.assertEqual(len(social_age(Fraction(81, 4))), 1)
        self.assertIn("primordial", social_age(10**16)[0])
        with self.assertRaises(TypeError):
            social_age(True)

    def test_witness_comparisons_use_the_opening_anniversaries(self):
        self.assertEqual([w.years_ago for w in WITNESSES],
                         [50, 61, 234, 1466, 2190, 3040, 42000, 180000, 740000,
                          3_800_000, 210_000_000])
        self.assertEqual([w.rank for w in WITNESSES], [0, 0, 5, 10, 11, 12, 15, 16, 17, 18, 19])
        self.assertEqual(WITNESSES[4].name, "Domain Formation")


class LifeTests(unittest.TestCase):
    def test_the_clerk_can_survive_the_closure_without_cultivation(self):
        c = clerk()
        c.advance(2_190 * YEAR)
        before = c.dumps()
        report = life_report(c, "yi", species="Human")
        self.assertEqual((report.age, report.mind_years, report.active_years), (51, 30, 30))
        self.assertEqual((report.scale.rank, report.reference_tenure), (0, 2_190))
        self.assertEqual(report.species_lifespan, (70, 90))
        self.assertIsNone(report.forecast)
        self.assertEqual(c.known("yi"), ())
        self.assertEqual(before, c.dumps())
        assess_lifetime(c, "yi", 80, reason="The clerk's health has held.")
        self.assertEqual(life_report(c, "yi").reference_remaining, 29 * 73)
        c.change_rate("west", 2, "A second door opens")
        report = life_report(c, "yi")
        self.assertEqual(report.age, 51)
        self.assertEqual(report.reference_remaining, Fraction(29, 2))
        self.assertEqual(life_report(Chronicle.loads(c.dumps()), "yi"), report)

    def test_renewal_retains_age_and_persistent_loss(self):
        c = clerk(152, rank=4)
        assess_lifetime(c, "yi", 190, loss=20, reason="A channel was torn.")
        self.assertEqual(c.longevity.forecast("yi").remaining, 18)
        assess_lifetime(c, "yi", 245, reason="A stable foundation despite the scar.")
        self.assertEqual(c.longevity.forecast("yi").remaining, 73)
        c.advance(74 * 73 * YEAR)
        report = life_report(c, "yi")
        self.assertEqual(report.forecast.overrun, 1)
        self.assertEqual(report.reference_remaining, 0)
        self.assertEqual(c.people.experience("yi").state, "active")
        self.assertEqual(report.scale.rank, 4)

    def test_reassessment_keeps_the_existing_decline_on_its_clock(self):
        c = clerk(rank=19)
        assess_lifetime(c, "yi", None, depends_on="The silver mirror",
                        reason="The mirror survives.", decline="Tarnish", horizon=3)
        c.advance(73 * YEAR)
        assess_lifetime(c, "yi", None, reason="The back of the mirror is intact.")
        prior = c.longevity.forecast("yi")
        self.assertEqual(prior.remaining, 2)
        self.assertEqual(prior.renewal.depends_on, "The silver mirror")
        assess_lifetime(c, "yi", None, decline="", reason="The stain was ordinary soot.")
        self.assertIsNone(life_report(c, "yi").reference_remaining)
        self.assertIsNone(c.longevity.forecast("yi").remaining)

    def test_registered_units_and_independent_mind_do_not_change_the_benchmarks(self):
        c = clerk(age=42, year_minutes=YEAR // 2)
        c.people.attach("yi", "shell", Body("Fox"), place="ferry", reason="A loan")
        c.longevity.register("shell", 90, reason="The fox register")
        c.people.set_clock_body("yi", "shell", reason="Listening at the ferry")
        c.people.set_state("yi", "dormant", reason="Deep sleep")
        c.advance(73 * YEAR)
        c.people.set_state("yi", "active", reason="Festival")
        c.advance(73 * YEAR)
        assess_lifetime(c, "yi", 81, loss=2, reason="New appraisal")
        report = life_report(c, "yi")
        self.assertEqual((report.age, report.mind_years, report.active_years), (23, 146, 73))
        self.assertEqual(report.forecast.age, 46)
        self.assertEqual(report.forecast.remaining, 112)
        self.assertEqual(report.reference_remaining, 56 * 73)
        self.assertEqual(life_report(c, "shell", species="Fox").age, 236)
        self.assertIsNone(life_report(c, "shell").species_lifespan)
        c.people.lose_body("shell", reason="The loan ends")
        self.assertIsNone(life_report(c, "shell").scale)

    def test_revision_preserves_tenure_and_regression_preserves_peak(self):
        c = clerk(220, rank=5)
        c.advance(30 * YEAR)
        c.progression.change("yi", "damage", basis="Fracture", reason="Flood")
        c.advance(YEAR)
        self.assertEqual(life_report(c, "yi").reference_tenure, 31)
        c.progression.change("yi", "regression", basis="Lost seed", reason="Flood",
                             functions=(), surviving=4)
        report = life_report(c, "yi")
        self.assertEqual((report.scale.rank, report.highest, report.reference_tenure), (4, 5, 0))
        self.assertIsNone(report.forecast)

    def test_no_unearned_rank_and_no_forecast_change_after_invalid_assessment(self):
        c = clerk(rank=None)
        self.assertIsNone(life_report(c, "yi").scale)
        before = c.dumps()
        for kw in ({"total": True}, {"total": 0.5}, {"total": 40, "loss": 41},
                   {"total": 60, "horizon": 7}, {"total": -1}):
            with self.assertRaises((TypeError, ValueError)):
                assess_lifetime(c, "yi", reason="Uncertain", **kw)
        self.assertEqual(c.dumps(), before)
        c.people.set_state("yi", "ended", reason="The river rose")
        after = c.dumps()
        with self.assertRaises(ValueError):
            assess_lifetime(c, "yi", 150, reason="A wrong name")
        self.assertEqual(c.dumps(), after)
