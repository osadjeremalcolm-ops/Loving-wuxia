"""Pacing can bring forward a review. Time alone cannot prove a crossing."""

from fractions import Fraction
from unittest import TestCase

from living_wuxia import Body, Chronicle, Demonstration, Person, Place, new_campaign
from living_wuxia.era_scale import YEAR
from living_wuxia.lifetime_scale import assess_lifetime


def _tuner(rank, *, age=40, year=YEAR, rate=1):
    c = Chronicle()
    c.add_world("reed")
    c.add_world("bell", rate, parent="reed")
    c.atlas.add_place("shop", Place("bell", "The tuner’s shop"))
    c.people.add_person("yi", Person("Yi"), Body("Human"), place="shop")
    c.progression.establish("yi", rank, basis="The tune survives the bell.")
    if age is not None:
        c.longevity.register("yi", age, year_minutes=year, reason="Household register")
    return c


class LifetimeBalanceTests(TestCase):
    def test_three_historical_paths_do_not_grant_a_single_realm(self):
        c = _tuner(0, age=16)
        before = c.dumps()
        study = c.lifetime_balance
        self.assertEqual(study.project("yi")[0].years, (Fraction(180, 365),) * 3)
        path = study.project("yi", first=0)
        self.assertEqual([p.rank for p in path], list(range(1, 31)))
        self.assertEqual(path[0].ages, (16, 16, 16))
        self.assertEqual(path[3].years, (9, 7, 4))
        self.assertEqual(path[18].ages, (30_000_009, 10_000_011, 2_000_013))
        for row in path:
            self.assertIsNone(row.review_due)
            self.assertEqual(row.years, row.reference_years)
        self.assertEqual(path[-1].ages, (1_000_000_000_009, 300_000_000_011, 50_000_000_013))
        self.assertEqual(before, c.dumps())

    def test_actual_prognosis_accounts_for_loss_and_clock_rate(self):
        c = _tuner(3, age=304, year=YEAR // 2, rate=2)
        assess_lifetime(c, "yi", 190, loss=34, reason="Persistent wound")
        review = c.lifetime_balance.review("yi")
        row = review.path[0]
        self.assertEqual(review.life.age, 152)
        self.assertEqual(row.years, (4, 3, 2))
        self.assertEqual(row.ages, (156, 155, 154))
        self.assertEqual(row.reference_years, (2, Fraction(3, 2), 1))
        self.assertEqual(row.review_due, (True, False, False))
        self.assertIn("4 y of body time · 2 y of reference time", review.render())
        loaded = Chronicle.loads(c.dumps())
        c.change_rate("bell", Fraction(1, 3), "The bell cracks")
        self.assertEqual(c.lifetime_balance.project("yi")[0].reference_years, (12, 9, 6))
        self.assertEqual(review, loaded.lifetime_balance.review("yi"))

    def test_decline_wins_over_an_illustrative_lifespan_and_does_not_end_a_life(self):
        c = _tuner(3)
        assess_lifetime(c, "yi", 190, decline="Cracked return", horizon=2, reason="Review")
        study = c.lifetime_balance
        self.assertEqual(study.project("yi")[0].review_due, (True, True, True))
        c.advance(5 * YEAR)
        self.assertIn("Reassess now", study.review("yi").render())
        self.assertEqual(c.progression.get("yi").rank, 3)
        self.assertNotEqual(c.people.experience("yi").state, "ended")

    def test_return_and_setback_retain_the_live_problem(self):
        c = _tuner(5)
        c.progression.change("yi", "regression", surviving=3, functions=(),
                             basis="The store held.", reason="A broken seal")
        c.training.begin("ring", "yi", "Hold a tune", target=4, steps=("strike", "release"))
        c.advance(10)
        c.training.record("ring", "Ring a bell", spent=7, completed=("strike",),
                          retained=("timing",), conditions="A dry yard")
        c.training.setback("ring", steps=("strike",), cause="Loose clapper")
        c.training.block("ring", "The bell is stuck", cause="Wet rope")
        c.progression.offer("once", "yi", "Call", course="ring", kind="natural")
        c.progression.resolve("once", "partial", Demonstration(
            "Held one note", "The bell", "uncertain", "timing"), changes="The note lasts longer")
        c.progression.offer("twice", "yi", "Call again", course="ring", kind="natural")
        before = c.dumps()
        review = c.lifetime_balance.review("yi", "ring")
        self.assertEqual(review.target.rank, 4)
        self.assertEqual([row.returning for row in review.path[:3]], [True, True, False])
        for part in ("regression", "Loose clapper", "Wet rope", "7 active minutes",
                     "strike, release", "timing", "partial", "twice"):
            self.assertIn(part, review.render())
        self.assertEqual(before, c.dumps())

    def test_no_age_or_renewal_is_invented(self):
        c = _tuner(2, age=None)
        self.assertIn("age unrecorded", c.lifetime_balance.review("yi").render())
        with self.assertRaises(ValueError):
            c.lifetime_balance.project("yi")
        c.longevity.register("yi", 500, reason="Long-lived family")
        assess_lifetime(c, "yi", None, depends_on="An old oath", reason="Examination")
        report = c.lifetime_balance.review("yi")
        self.assertIsNone(report.path[0].review_due)
        self.assertIn("An old oath", report.render())

    def test_reviewed_xi_lifespan_stops_even_a_different_local_calendar(self):
        c = _tuner(11, age=1_200, year=YEAR // 2, rate=2)
        review = c.lifetime_balance.review("yi")
        self.assertEqual(review.life.age, 600)
        self.assertEqual(review.life.review_in, (1_400, 2_400))
        self.assertIn("2,000–3,000 years from birth", review.render())
        self.assertIsNone(c.longevity.forecast("yi"))
        c.lifetime_balance.adopt("yi", reason="A healthy covenant on both banks.")
        self.assertEqual(c.longevity.forecast("yi").renewal.total, 5_000)
        self.assertEqual(c.lifetime_balance.review("yi").life.reference_remaining, 950)
        c.history.begin_years("wait", "yi", 2_500, activity="Maintain the bell",
                              limits="Remain in the workshop", interrupt_for="A crack")
        plan = c.history.review(watch=("yi",), proceed=True)
        self.assertEqual(plan.reassess, ("yi",))
        self.assertEqual(c.now, 950 * YEAR)
        self.assertEqual(c.lifetime_balance.review("yi").life.age, 2_500)
        self.assertEqual(c.people.experience("yi").state, "active")
        r = Chronicle.loads(c.dumps())
        self.assertEqual(r.lifetime_balance.review("yi"), c.lifetime_balance.review("yi"))

    def test_regression_prompts_review_and_existing_harm_is_retained(self):
        c = _tuner(11, age=1_700)
        assess_lifetime(c, "yi", 2_500, loss=140, reason="An old injury")
        c.progression.change("yi", "regression", surviving=10, functions=(),
                             basis="Severed boundary", reason="Storm")
        report = c.lifetime_balance.review("yi")
        self.assertEqual(report.life.review_in, (0, 0))
        self.assertIn("Past the comparison", report.render())
        self.assertEqual(report.life.reference_remaining, 660)
        c.lifetime_balance.adopt("yi", point="high", reason="The bond no longer renews him")
        estimate = c.longevity.forecast("yi")
        self.assertEqual((estimate.renewal.loss, estimate.overrun), (140, 340))
        self.assertEqual(c.people.experience("yi").state, "active")

    def test_open_renewal_requires_a_basis_at_every_immortal_rank(self):
        for rank in range(19, 31):
            c = _tuner(rank, age=10)
            before = c.dumps()
            for bad in ({}, {"depends_on": "   "}, {"point": "high", "depends_on": "seal"}):
                with self.assertRaises(ValueError):
                    c.lifetime_balance.adopt("yi", reason="At the sanctuary", **bad)
            self.assertEqual(before, c.dumps())
            c.lifetime_balance.adopt("yi", reason="Inspected at dawn", depends_on="Ferry seal")
            review = c.lifetime_balance.review("yi")
            self.assertIn("Continuity review", review.render())
            self.assertIn("Ferry seal", review.render())
            self.assertIsNone(review.life.reference_remaining)
            _, high = review.life.review_in
            c.advance(high * YEAR)
            self.assertEqual(c.lifetime_balance.review("yi").life.review_in, (0, 0))
            self.assertIsNone(c.longevity.forecast("yi").remaining)
            self.assertEqual(c.people.experience("yi").state, "active")

    def test_upper_realms_keep_their_distinct_meanings(self):
        for rank in range(31):
            c = _tuner(rank)
            review = c.lifetime_balance.review("yi")
            self.assertEqual(len(review.path), 30 - rank)
            self.assertTrue(review.render())
        self.assertIsNone(review.target)
        self.assertIn("Summit", review.render())
        self.assertIn("exceptional moment", _tuner(19).lifetime_balance.review("yi").render())

    def test_opening_has_no_assigned_realm_and_private_aptitude_stays_private(self):
        c = new_campaign(choices={"training": "untrained", "talent": "Regional prodigy"}, seed=4)
        before = c.dumps()
        report = c.lifetime_balance.review(c.scenes.body(), "foundation")
        self.assertEqual(report.target.rank, 1)
        self.assertIn("no assigned realm", report.render())
        self.assertIn("Regional prodigy", report.render())
        self.assertNotIn("Regional prodigy", c.panels.folio())
        self.assertEqual(before, c.dumps())

    def test_reject_another_persons_course_and_invalid_first_intervals(self):
        c = _tuner(0)
        c.people.add_person("bo", Person("Bo"), Body("Human"), place="shop")
        c.training.begin("rope", "bo", "Twist the rope")
        with self.assertRaises(ValueError):
            c.lifetime_balance.review("yi", "rope")
        for first in (-1, False, 1.5):
            with self.assertRaises((ValueError, TypeError)):
                c.lifetime_balance.project("yi", first=first)
        with self.assertRaises(ValueError):
            _tuner(1).lifetime_balance.project("yi", first=0)

    def test_two_bodies_share_attainment_without_sharing_age(self):
        c = _tuner(3, age=36, rate=3)
        c.atlas.add_place("bank", Place("reed", "Lower bank"))
        c.people.attach("yi", "shell", Body("Fox"), place="bank", reason="A loan")
        c.longevity.register("shell", 12, reason="Keeper of the bank")
        c.advance(2 * YEAR)
        shell = c.lifetime_balance.review("shell")
        self.assertEqual(shell.life.age, 14)
        self.assertEqual(shell.life.mind_years, 6)
        self.assertEqual(shell.path[0].ages, (18, 17, 16))
        original = c.lifetime_balance.review("yi")
        self.assertEqual(original.life.age, 42)
        self.assertEqual(original.path[0].reference_years.practitioner, Fraction(4, 3))
        c.people.lose_body("shell", reason="The loan ended")
        with self.assertRaises(ValueError):
            c.lifetime_balance.project("shell")
        c.people.set_state("yi", "ended", reason="No surviving return")
        with self.assertRaises(ValueError):
            c.lifetime_balance.review("yi")
