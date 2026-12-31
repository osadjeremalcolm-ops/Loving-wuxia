"""XVII.11–12, 20. Counts are evidence with a date and a meaning."""

import json
import unittest
from fractions import Fraction

from living_wuxia.bell_returns import MEASURE, RHYTHMS, bell_returns, season
from living_wuxia.census import Census, Change, Count
from living_wuxia.chronicle import Chronicle
from living_wuxia.forked_reed import CIRCUITS, forked_reed
from living_wuxia.heron_register import heron_register
from living_wuxia.low_anchors import estimate, low_anchors
from living_wuxia.standards import Repetition, practice_season, school_capacity, work_forecast


class Evidence(unittest.TestCase):
    def check_replay(self, c):
        saved = c.dumps()
        self.assertEqual(json.loads(saved)["format"], "lw-17")
        other = Chronicle.loads(saved)
        self.assertEqual(other.dumps(), saved)
        return other

    def rejected(self, c, f, *args, **kwargs):
        before = c.dumps()
        with self.assertRaises((KeyError, TypeError, ValueError)):
            f(*args, **kwargs)
        self.assertEqual(c.dumps(), before)

    def test_pauses_recover_on_both_sides_of_the_clock(self):
        for opening in (forked_reed, bell_returns, heron_register, low_anchors):
            c = opening()
            before = c.scenes.resume()
            self.assertEqual(self.check_replay(c).scenes.resume(), before)
            old = json.loads(c.dumps())
            old["format"] = "lw-16"
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(old))

    def test_same_numerator_two_different_meanings(self):
        c = forked_reed()
        s = c.standards
        text = c.dumps()
        physical, display = s.report("boats"), s.report("steadiness")
        self.assertEqual((physical.progress, physical.fraction, physical.missing),
                         (6, Fraction(1, 2), CIRCUITS[6:]))
        self.assertEqual((display.progress, display.fraction), (9, Fraction(3, 4)))
        self.assertEqual(c.channels.openings("apprentice").independent, CIRCUITS[:6])
        self.assertEqual(c.progression.get("apprentice").rank, 2)
        self.assertEqual(c.training.get("tide").spent, 48)
        for key in ("boats", "steadiness"):
            old, reason = s.assessments(key)[0]
            self.assertEqual(old.fraction, Fraction(3, 4))
            self.assertEqual(old.standard.target, 8)
            self.assertEqual(reason, s.history(key)[1].source)
            self.assertEqual(old.when, s.history(key)[1].when)
        self.assertEqual(c.dumps(), text)

    def test_exact_display_carry_and_fresh_measurements(self):
        c = forked_reed()
        s = c.standards
        self.assertEqual(s.revise("steadiness", 7, reason="Seven marks").progress,
                         Fraction(21, 4))
        self.rejected(c, s.mark, "steadiness", 6, source="Nothing happened.")
        c.advance(2)
        c.training.record("tide", "An extra sweep.", conditions="Still.", spent=2)
        self.rejected(c, s.mark, "steadiness", 8, source="Out of range")
        s.mark("steadiness", Fraction(11, 2), source="The new wake")
        self.rejected(c, s.mark, "steadiness", 6, source="Same sweep.")
        self.assertEqual(s.revise("steadiness", 14, reason="Halves").progress, 11)
        self.assertEqual(self.check_replay(c).standards.readings("steadiness"),
                         s.readings("steadiness"))
        self.assertEqual(c.training.get("tide").completed, CIRCUITS[:6])

    def test_earlier_pass_remains_on_record_after_reform_and_loss(self):
        c = forked_reed()
        s = c.standards
        s.named("first", "tide", source="A narrow post", steps=CIRCUITS[:6])
        self.assertTrue(s.assess("first", reason="Eligible then.").met)
        c.advance(1)
        s.revise("first", CIRCUITS[2:9], reason="A different watch.")
        c.training.setback("tide", cause="An unreliable grip.", steps=("Reed",))
        self.assertEqual(s.report("first").missing, ("Reed", *CIRCUITS[6:9]))
        self.assertEqual(s.report("boats").progress, 5)
        self.assertEqual(s.report("steadiness").progress, 9)
        old = self.check_replay(c).standards.assessments("first")
        self.assertTrue(old[0][0].met)
        self.assertEqual(old[0][0].when + 1, old[1][0].when)
        self.assertEqual(c.training.get("tide").steps, CIRCUITS)

    def test_new_requirements_need_real_work_and_no_implicit_promotion(self):
        c = forked_reed()
        c.advance(45)
        c.training.record("tide", "Finish the boat song.", conditions="Calm", spent=45,
                          completed=CIRCUITS[6:])
        self.assertTrue(self.check_replay(c).standards.report("boats").met)
        self.assertEqual(c.progression.get("apprentice").rank, 2)
        self.assertEqual(c.channels.openings("apprentice").total, 6)

    def test_revisions_must_declare_the_right_units(self):
        c = forked_reed()
        for key, target in (("boats", 12), ("boats", []), ("boats", ["a", " a "]),
                            ("boats", CIRCUITS), ("steadiness", False), ("steadiness", -1),
                            ("steadiness", 0), ("steadiness", ["A"]), ("steadiness", 1.0)):
            self.rejected(c, c.standards.revise, key, target, reason="Revised.")
        self.rejected(c, c.standards.named, "fresh", "tide", source="?", steps=("Unknown",))
        self.rejected(c, c.standards.named, "boats", "tide", source="?")
        self.assertEqual(c.training.get("tide").steps, CIRCUITS)

    def test_same_work_effect_on_two_tests(self):
        c = bell_returns()
        s = c.standards
        personal, formal = s.report("home"), s.report("yard")
        self.assertEqual((personal.attempts, personal.held, personal.tested), (12, 9, RHYTHMS))
        self.assertEqual((formal.progress, formal.longest, formal.current), (4, 4, 3))
        self.rejected(c, s.revise, "yard", 4, reason="Saw the result.")
        self.rejected(c, s.observe, "bell", MEASURE, [Repetition("single", True)],
                      source="Same work.")
        c.advance(4)
        c.training.record("bell", "One more.", spent=4, conditions="Same line.")
        s.observe("bell", MEASURE, [Repetition("single", True)], source="Chalk.")
        self.assertTrue(s.report("home").met)
        self.assertFalse(s.report("yard").met)
        self.assertEqual(s.report("yard").current, 1)
        self.assertEqual(c.training.get("bell").spent, 28)
        self.assertEqual(self.check_replay(c).standards.report("yard"), s.report("yard"))

    def test_an_unbroken_run_can_span_reports_by_agreement(self):
        c = bell_returns()
        c.advance(14)
        c.training.record("bell", "Same run", spent=14, conditions="On the line")
        c.standards.observe("bell", MEASURE, [Repetition("single", True)] * 7
                            + [Repetition("double", False)], source="Nie", continue_run=True)
        r = self.check_replay(c).standards.report("yard")
        self.assertTrue(r.met)
        self.assertEqual((r.longest, r.current), (10, 0))

    def test_rhythms_must_be_in_the_same_run_for_a_streak(self):
        c = bell_returns()
        s = c.standards
        s.test("duet", "bell", MEASURE, target=2, source="Changed call", consecutive=True,
               rhythms=("single", "late"))
        self.assertEqual(s.report("duet").attempts, 0)
        c.advance(5)
        c.training.record("bell", "Duet", spent=5, conditions="In pairs.")
        reps = [Repetition("single", True)] * 2 + [Repetition("late", False),
                                                   Repetition("late", True)]
        s.observe("bell", MEASURE, reps, source="Audience")
        r = s.report("duet")
        self.assertEqual((r.fraction, r.demonstrated), (1, ("single", "late")))
        self.assertFalse(r.met)
        self.assertEqual(len(s.series("bell", MEASURE)), 2)

    def test_attempted_rhythm_without_a_controlled_return(self):
        c = bell_returns()
        s = c.standards
        s.test("jump", "bell", MEASURE, target=1, source="Agreed", rhythms=("late",))
        self.rejected(c, s.observe, "bell", "Other", [Repetition("late", True)], source="Nie")
        c.advance(6)
        c.training.record("bell", "Jump", spent=6, conditions="Hard floor.")
        s.observe("bell", MEASURE, [Repetition("late", False),
                                    Repetition("single", True)], source="Drum")
        report = s.report("jump")
        self.assertFalse(report.met)
        self.assertEqual(report.missing, ("late",))
        self.assertEqual(report.tested, ("late", "single"))

    def test_cancelled_work_does_not_count_or_carry_a_streak(self):
        c = bell_returns()
        s = c.standards
        reps = [Repetition("single", True)]
        c.training.record("bell", "Cancelled", spent=0, conditions="Storm", interruption="Rain")
        self.rejected(c, s.observe, "bell", MEASURE, reps, source="Rain")
        c.advance(2)
        c.training.record("bell", "Again", spent=2, conditions="Dry")
        self.rejected(c, s.observe, "bell", MEASURE, reps, source="Sun", continue_run=True)
        with self.assertRaises(TypeError):
            Repetition("single", 1)

    def test_underwater_work_forces_a_new_assumption(self):
        c = low_anchors()
        original = c.dumps()
        r = estimate(c, rate=4, conditions="Dry bank.")
        self.assertEqual((r.remaining, r.effort, r.working_days), (24, 6, 6))
        self.assertIsNone(estimate(c, rate=0, conditions="Flooded").working_days)
        self.assertEqual(c.training.blockers("ward"), ("Flooded sockets",))
        self.assertEqual(c.training.get("ward").spent, 1080)
        self.assertEqual(c.standards.report("tested").progress, 0)
        self.assertEqual(c.harvest.available("roots"), 24)
        self.assertEqual(c.dumps(), original)

    def test_conditional_rates_and_supply(self):
        slow = work_forecast(9, 2, rate=Fraction(3, 2), supply=7, conditions="With guide.")
        self.assertEqual((slow.effort, slow.working_days), (Fraction(14, 3), 5))
        short = work_forecast(9, 2, rate=2, supply=6, conditions="One root spoilt.")
        self.assertEqual((short.shortfall, short.effort), (1, None))
        self.assertEqual(work_forecast(9, 9, rate=0, supply=0, conditions="Done").effort, 0)
        with self.assertRaises(ValueError):
            work_forecast(9, 10, rate=1, supply=1, conditions="?")

    def test_calendar_and_material_capacity_overlap(self):
        c = bell_returns()
        original = c.dumps()
        t = season(c)
        self.assertEqual((len(t.available), len(t.meetings), t.charged_limit), (48, 8, 20))
        days = (*t.meetings, *(n for n in range(13, 27) if n % 6))
        self.assertEqual(len(t.plan(lessons=t.meetings, charged=days)), 28)
        self.assertEqual(len(t.plan(lessons=t.meetings)), 40)
        self.assertEqual(original, c.dumps())
        c.harvest.use("pods", 3, reason="Spoiled in a shower.")
        c.calendar.cancel("lessons", 18 * 1440 + 420, reason="Nie is travelling.")
        new = season(self.check_replay(c))
        self.assertEqual((len(new.meetings), new.charged_limit), (7, 17))

    def test_refuse_false_seasons(self):
        for args in ({"teacher": (0,)}, {"teacher": (3, 3)}, {"unavailable": (7,)},
                     {"unavailable": (False,)}, {"materials": -1}):
            with self.assertRaises(ValueError):
                practice_season(6, **args)
        t = practice_season(6, teacher=(2,), materials=1, unavailable=(1,))
        for args in ({"charged": (1,)}, {"lessons": (3,)}, {"charged": (2, 4)},
                     {"charged": (2, 2)}):
            with self.assertRaises(ValueError):
                t.plan(**args)

    def test_residents_at_each_realm(self):
        c = self.check_replay(heron_register())
        d = c.standards.current("dykes")
        self.assertEqual([d.at(i).low for i in range(1, 7)], [900, 228, 54, 14, 3, 1])
        self.assertEqual(d.at_least("Inner Seed"), Count(4))
        self.assertEqual(d.between(1, 20) + d.others, Count(12000))
        self.assertEqual(d.others, Count(10800))
        self.assertEqual(d.census.totals.midday, Count(12800))
        self.assertEqual(d.at(20), Count(0))
        self.assertNotIn("honours", [a.subject for a in c.known("clerk")])

    def test_interval_bounds_and_new_census(self):
        c = heron_register()
        c.censuses.project("dykes", Change(settled=10), source="Returned households.")
        with self.assertRaises(ValueError):
            c.standards.current("dykes")
        d = c.standards.count("dykes", (Count(1200, 1210), Count(300, 310), 72),
                              source="Third band and above left except for seventy-two at three.")
        self.assertEqual(d.at(1), Count(890, 910))
        self.assertEqual(d.at(2), Count(228, 238))
        self.assertEqual(d.between(1, 2), Count(1128, 1138))
        self.assertEqual(d.others, Count(10800, 10810))
        self.assertEqual(self.check_replay(c).standards.distributions("dykes")[0].edition, 1)

    def test_invalid_counts_and_extra_realms(self):
        c = heron_register()
        for vector in ((), (0,) * 21, (False,), (1, 2), (Count(8, 10), Count(7, 9)),
                       (12001,), (-1,), (3.0,)):
            self.rejected(c, c.standards.count, "dykes", vector, source="Rumour")
        self.rejected(c, c.standards.count, "Elsewhere", [0], source="Another office")
        d = c.standards.count("dykes", [1] * 20, source="A very different return.")
        self.assertEqual(d.at("Transcendent Realm"), Count(1))
        with self.assertRaises(ValueError):
            d.between(5, 2)

    def test_school_constraints_use_distinct_populations(self):
        c = school_capacity([(30, 0)] * 10, beds=60)
        self.assertEqual((c.attending, c.lodging_shortfall, c.meal_shortfall), (300, 240, None))
        rows = school_capacity([(30, 3)] * 10, beds=60, commuters=210, meals=260,
                               teaching_places=200)
        self.assertEqual((rows.lodging_shortfall, rows.meal_shortfall, rows.teaching_shortfall),
                         (0, 10, 70))
        for cohorts in ([(8, 9)], [(2, 0), (3, -1)], [(True, 0)]):
            with self.assertRaises(ValueError):
                school_capacity(cohorts, beds=1)
        with self.assertRaises(ValueError):
            school_capacity([(3, 0)], beds=1, commuters=4)

    def test_bad_journal_entries_cannot_fabricate_evidence(self):
        for scene, event, pos, invalid in (
            (heron_register, "count", 3, [[8, None]]),
            (bell_returns, "observe", 4, [["late", 1]]),
            (forked_reed, "scale", 5, 6),
            (forked_reed, "revise", 3, ["Tern", "Tern"]),
        ):
            data = json.loads(scene().dumps())
            row = next(e for e in data["events"] if e[:2] == ["standard", event])
            row[pos] = invalid
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
