"""Test the one d20 at every boundary, including save and retry boundaries."""

import json
import unittest
from fractions import Fraction
from unittest.mock import patch

from living_wuxia import Chronicle, OUTCOMES, Score
from living_wuxia.rulings import Factor, odds
from living_wuxia.expressions import guest_house


class ComparisonTests(unittest.TestCase):
    def unchanged(self, c, operation, *args, **kwargs):
        before = c.dumps()
        with self.assertRaises((ValueError, TypeError, KeyError)):
            operation(*args, **kwargs)
        self.assertEqual(before, c.dumps())

    def replay(self, c):
        data = c.dumps()
        result = Chronicle.loads(data)
        self.assertEqual(data, result.dumps())
        return result

    def latch(self, c, key="pin", **options):
        fields = dict(scale="Spare pin in hand", stake="The shutter may jam.",
                      partial="Closed but stiff", danger="The spare pin can bend",
                      terms=(Factor("skill", 2, "Repairs her own shutters"),
                             Factor("preparation", 1, "Checked the fit on a spare")),
                      difficulty=13, obstacle="Cramped fitting")
        return c.rulings.frame(key, "Mei", "Repair the latch", **dict(fields, **options))

    def test_score_bounds_are_specific_to_this_optional_method(self):
        limits = (("attribute", -2, 3), ("skill", 0, 4), ("technique", -2, 2),
                  ("equipment", -2, 2), ("circumstances", -4, 4),
                  ("preparation", 0, 3), ("experience", 0, 2))
        for term, lo, hi in limits:
            for n in (lo, 0, hi):
                self.assertEqual(Factor(term, n, "Evidence").amount, n)
            for n in (lo - 1, hi + 1, 0.0, True, -0.1):
                with self.assertRaises(ValueError):
                    Factor(term, n, "Evidence")
        for term, reason in (("level", "Rank"), ("", "Proof"), ("skill", " ")):
            with self.assertRaises(ValueError):
                Factor(term, 1, reason)
        self.assertEqual(Score(4, 5, 0, 0, 0, 0, 0).total, 9)

    def test_missing_stakes_or_mixed_targets_cannot_commit(self):
        c = Chronicle()
        for field in ("scale", "stake", "partial", "danger", "obstacle"):
            self.unchanged(c, self.latch, c, **{field: " "})
        for values in (dict(opponent="Bo"), dict(difficulty=True), dict(difficulty=0),
                       dict(defence=(Factor("skill", 1, "Trained"),)), dict(difficulty=None),
                       dict(opponent="Mei", difficulty=None, obstacle=None), dict(terms=(2,))):
            self.unchanged(c, self.latch, c, **values)

    def test_same_effect_cannot_be_booked_twice(self):
        c = Chronicle()
        wet = Factor("equipment", -1, "Wet grip")
        mud = Factor("circumstances", 1, " WET   grip ")
        self.unchanged(c, self.latch, c, terms=(wet, mud))
        self.unchanged(c, self.latch, c, terms=(wet, Factor("equipment", 2, "Wrist loop")))
        self.unchanged(c, self.latch, c, terms=(wet,), obstacle="Wet grip")
        self.unchanged(c, self.latch, c, terms=(wet,), difficulty=None, obstacle=None,
                       opponent="Tu", defence=(mud,))

    def test_peers_can_have_identical_evidence_without_granting_either_an_edge(self):
        c = Chronicle()
        equal = (Factor("skill", 2, "Independent staff practice"),)
        q = self.latch(c, difficulty=None, obstacle=None, opponent="Tu",
                       terms=equal, defence=equal)
        self.assertEqual(q.threshold, 11)
        self.assertEqual(q.odds.full, Fraction(1, 2))
        self.replay(c)

    def test_private_fit_and_one_point_miss(self):
        c = Chronicle()
        q = self.latch(c)
        self.assertEqual(q.score, Score(0, 2, 0, 0, 0, 1, 0))
        self.assertEqual((q.target, q.threshold), (13, 10))
        self.assertEqual((q.odds.full, q.odds.at_least_partial),
                         (Fraction(11, 20), Fraction(7, 10)))
        d = self.replay(c)
        self.assertEqual(q, d.rulings.attempt("pin"))
        r = d.rulings.draw("pin", face=9)
        self.assertEqual((r.score, r.margin, r.outcome, r.success),
                         (12, -1, "Partial Success", False))
        self.assertEqual(d.rulings.settle("pin", q.partial), q.partial)
        self.assertEqual(self.replay(d).rulings.consequence("pin"), q.partial)
        self.assertEqual(d.now, 0)
        self.assertFalse(d.known("Mei"))

    def test_staff_point_is_separate_from_concession_or_harm(self):
        c = Chronicle()
        factors = [Factor("attribute", 1, "Quick hands"), Factor("skill", 2, "Staff work"),
                   Factor("technique", 1, "A hook around the guard"),
                   Factor("equipment", -1, "Slippery grip")]
        q = c.rulings.frame("cord", "Bo", "Touch the cord", scale="Staff in reach",
                            stake="A single point", partial="The guard opens",
                            danger="Bo loses the point", terms=factors, opponent="Lan",
                            defence=(Factor("skill", 3, "Expert guard"),
                                     Factor("experience", 2, "Knows this opening")))
        factors.clear()
        self.assertEqual((q.score.total, q.target), (3, 16))
        r = c.rulings.draw("cord", face=13)
        self.assertEqual((r.success, r.margin), (True, 0))
        self.assertEqual(c.rulings.explain("cord"), "A single point")
        exact = c.rulings.explain("cord", exact=True)
        for evidence in ("Lan", "Knows this opening", "Target 16", "d20 13", "Margin +0"):
            self.assertIn(evidence, exact)
        self.unchanged(c, c.rulings.explain, "cord", exact="no")
        self.assertFalse(c.known("Bo"))
        self.assertFalse(c.known("Lan"))
        self.unchanged(c, c.rulings.consequence, "cord")
        self.assertEqual(self.replay(c).rulings.result("cord"), r)

    def test_six_bands_on_equal_opposition(self):
        c = Chronicle()
        for n in range(1, 21):
            q = self.latch(c, str(n), difficulty=None, obstacle=None,
                           opponent="Han", terms=(),
                           follows=str(n - 1) if n > 1 else None,
                           changed="Fresh test fixture" if n > 1 else None)
            self.assertEqual(q.threshold, 11)
            row = c.rulings.draw(str(n), face=n)
            self.assertEqual(row.success, n >= 11)
            self.assertEqual(row.outcome, OUTCOMES[sum(n >= t for t in (2, 8, 11, 16, 20))])
        self.replay(c)

    def test_faces_are_neither_automatic_wins_nor_losses(self):
        c = Chronicle()
        self.latch(c, difficulty=4)
        self.assertTrue(c.rulings.draw("pin", face=1).success)
        d = Chronicle()
        self.latch(d, difficulty=25)
        row = d.rulings.draw("pin", face=20)
        self.assertFalse(row.success)
        self.assertEqual(row.outcome, "Partial Success")
        e = Chronicle()
        self.unchanged(e, self.latch, e, difficulty=33)

    def test_exact_probabilities_including_impossible_bands(self):
        for threshold, counts in ((11, (1, 6, 3, 5, 4, 1)), (6, (0, 2, 3, 5, 4, 6)),
                                  (16, (6, 6, 3, 5, 0, 0)), (22, (12, 6, 2, 0, 0, 0))):
            self.assertEqual(odds(threshold).counts, counts)
        for t in range(-30, 51):
            distribution = odds(t)
            self.assertEqual(sum(distribution.counts), 20)
            self.assertEqual(distribution.full, Fraction(min(20, max(0, 21 - t)), 20))
            self.assertEqual(distribution.at_least_partial, Fraction(min(20, max(0, 24 - t)), 20))
        self.assertEqual(odds(6).all_full(4), Fraction(81, 256))
        self.assertEqual(odds(16).any_full(4), Fraction(175, 256))
        for trial in (0, -1, True, 2.5):
            with self.assertRaises(ValueError):
                odds(11).any_full(trial)
        for invalid in (False, 1.0):
            with self.assertRaises(TypeError):
                odds(invalid)

    def test_direct_inability_and_routine_favour_have_no_face(self):
        c = Chronicle()
        no = c.rulings.direct("file", "Tu", "Get the book now", possible=False,
                              basis="The only key went home with the archivist.")
        yes = c.rulings.direct("ask", "Tu", "Get an introduction", basis="A willing cousin")
        for r in (no, yes):
            self.assertEqual((r.check, r.score, r.margin, r.face), (None,) * 4)
            self.assertEqual(r.source, "direct")
        self.assertEqual((no.success, yes.success), (False, True))
        self.unchanged(c, c.rulings.draw, "file", face=20)
        self.unchanged(c, c.rulings.draw, "ask")
        self.unchanged(c, c.rulings.direct, "bad", "Tu", "Try again", possible=1, basis="X")
        self.assertEqual(self.replay(c).rulings.result("file"), no)

    def test_no_second_draw_or_double_settlement(self):
        c = Chronicle()
        self.latch(c)
        self.unchanged(c, c.rulings.settle, "pin", "An outcome before the draw")
        for n in (0, -1, 21, 2.0, True, "17"):
            self.unchanged(c, c.rulings.draw, "pin", face=n)
        with patch("living_wuxia.rulings.randbelow", return_value=19) as source:
            row = c.rulings.draw("pin")
            self.assertEqual((row.source, row.face), ("engine", 20))
            d = self.replay(c)
            self.unchanged(d, d.rulings.draw, "pin")
            self.unchanged(d, d.rulings.withdraw, "pin", reason="Poor luck")
            source.assert_called_once_with(20)
        self.unchanged(c, self.latch, c)
        self.unchanged(c, c.rulings.direct, "pin", "Ng", "Another goal", basis="Fact")
        c.rulings.settle("pin", "The handle turns.")
        self.unchanged(c, c.rulings.settle, "pin", "It breaks.")

    def test_identical_question_needs_a_changed_circumstance_under_a_new_key(self):
        c = Chronicle()
        self.latch(c)
        self.unchanged(c, self.latch, c, "b", follows="pin", changed="Another try")
        c.rulings.draw("pin", face=5)
        for kw in ({}, dict(follows="pin"), dict(changed="New pin"),
                   dict(follows="pin", changed=""), dict(follows="other", changed="New pin")):
            self.unchanged(c, self.latch, c, "b", **kw)
        self.unchanged(c, c.rulings.direct, "c", "Mei", "REPAIR   The latch", basis="Please")
        self.latch(c, "b", follows="pin", changed="New pin", terms=())
        c.rulings.draw("b", face=15)
        self.assertEqual(self.replay(c).rulings.retry_basis("b"), ("pin", "New pin"))

    def test_conditions_can_change_before_a_face_is_supplied(self):
        c = Chronicle()
        self.latch(c)
        c.advance(Fraction(1, 7))
        self.unchanged(c, c.rulings.draw, "pin", face=17)
        c.rulings.withdraw("pin", reason="The shutter fell off.")
        d = self.replay(c)
        self.assertEqual(d.rulings.withdrawal("pin"), (Fraction(1, 7), "The shutter fell off."))
        self.unchanged(d, d.rulings.draw, "pin", face=17)
        d.rulings.direct("fell", "Mei", "Repair the latch", possible=False,
                         basis="There is no shutter left.", follows="pin", changed="It fell.")
        self.replay(d)

    def test_invalid_draw_never_asks_for_fresh_randomness_on_load(self):
        c = Chronicle()
        self.latch(c)
        c.rulings.draw("pin", face=7)
        with patch("living_wuxia.rulings.randbelow", side_effect=AssertionError):
            for i, value in ((3, None), (3, 0), (3, True), (3, 27), (4, "lost")):
                raw = json.loads(c.dumps())
                raw["events"][-1][i] = value
                with self.assertRaises(ValueError):
                    Chronicle.loads(json.dumps(raw))
            raw = json.loads(c.dumps())
            raw["format"] = "lw-16"
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(raw))
            raw = json.loads(c.dumps())
            raw["events"].append(raw["events"][-1])
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(raw))

    def test_replay_rechecks_the_original_comparison(self):
        c = Chronicle()
        self.latch(c)
        c.rulings.draw("pin", face=9)
        for field, invalid in ((5, ""), (9, {}), (10, -1), (11, None), (12, "Yun"),
                               (13, [{"term": "skill", "amount": 3, "reason": "Extra"}])):
            raw = json.loads(c.dumps())
            raw["events"][0][field] = invalid
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(raw))
        raw = json.loads(c.dumps())
        raw["events"][0][9][0]["amount"] = 5
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(raw))

    def test_the_same_comparison_can_resolve_a_phase_nine_overlap(self):
        c = guest_house()
        c.rulings.frame("wick", "Han", "Light the wick", scale="Turn reaches the table",
                        stake="The stair needs a lamp.", partial="One wick lights",
                        danger="Both stay dark", difficulty=13, obstacle="A passing sleeve")
        result = c.rulings.draw("wick", face=12)
        ruling = c.laws.rule("lamp", ("knot", "turn"), place="room", question=result.goal,
                             basis=result.basis, check=result.check, stopped=("turn",),
                             decision="Only the near wick catches.")
        c.rulings.settle("wick", ruling.decision)
        d = self.replay(c)
        self.assertEqual(d.laws.get("lamp").check, d.rulings.result("wick").check)
        self.assertEqual(d.arts.in_force("room"), ("knot",))
        self.assertFalse(d.known("Han"))
