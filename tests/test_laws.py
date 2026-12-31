"""Overlaps, local exceptions and the keeper's single recorded resolution."""

import json
from unittest import TestCase
from unittest.mock import patch

from living_wuxia import Chronicle, Contest, OUTCOMES, Score
from living_wuxia.expressions import guest_house


class RulingsTests(TestCase):
    def setUp(self):
        self.c = guest_house()
        self.score = Score(3, 4, 1, 1, -2, 2, 1)
        self.cuts = [-6, -2, 0, 3, 7]
        self.issue = dict(place="room", question="Can the two lights part?",
                          basis="The ward concerns wounds to guests.",
                          decision="Both continue.", aftermath=("A second lamp is lit.",))

    def test_distinct_objects_can_coexist_inside_the_same_house(self):
        c = self.c
        old = c.known("guest")
        r = c.laws.rule("light", ("knot", "turn"), **self.issue)
        self.assertIsNone(r.check)
        self.assertEqual(c.arts.in_force("house"), ("knot",))
        self.assertEqual(c.arts.in_force("room"), ("knot", "turn"))
        self.assertEqual(c.laws.precedents("supper"), (r,))
        self.assertEqual(c.known("guest"), old)
        c.laws.rule("shadow", ("knot", "turn"), place="room", question="Can Han finish?",
                    basis="The guest's sleeve blots out the light.",
                    decision="Han cannot see the wick.", stopped=("turn",))
        self.assertFalse(c.arts.active("turn"))
        self.assertTrue(c.arts.active("knot"))
        self.assertEqual(Chronicle.loads(c.dumps()).laws.get("light"), r)

    def test_rejection_never_interrupts_a_working_or_replays_a_question(self):
        c = self.c
        c.laws.rule("lamp", ("turn", "knot"), **self.issue)
        before = c.dumps()
        for key, works, changes in (
            ("lamp", ("turn", "knot"), {}),
            ("roof", ("turn", "knot"), dict(place="roof")),
            ("fake", ("turn", "turn"), {}),
            ("unknown", ("turn", "knot"), dict(stopped=("turn", "third"))),
        ):
            with self.assertRaises(ValueError):
                c.laws.rule(key, works, **dict(self.issue, **changes))
            self.assertEqual(before, c.dumps())
        c.people.attend("guard", ())
        with self.assertRaises(ValueError):
            c.laws.rule("missing", ("turn", "knot"), **self.issue)

    def test_six_outcomes_use_the_chosen_scale_without_a_realm_bonus(self):
        self.assertEqual(self.score.total, 10)
        for draw, outcome in zip((-7, -6, -2, 0, 3, 7), OUTCOMES):
            trial = Contest(self.score, 10, self.cuts, 7, draw)
            self.assertEqual(trial.margin, draw)
            self.assertEqual(trial.outcome, outcome)
        with self.assertRaises(ValueError):
            Contest(self.score, 10, self.cuts, 1, 2)
        with self.assertRaises(ValueError):
            Contest(self.score, 10, (0, 1, 2, 3, 3), 1, 0)
        with self.assertRaises(TypeError):
            Contest(self.score, True, self.cuts, 1, 1)

    def test_loading_a_contest_never_rolls_again(self):
        with patch("living_wuxia.laws.randint", return_value=-1) as draw:
            check = Contest.roll(self.score, 10, self.cuts, spread=2)
            self.c.laws.rule("wick", ("knot", "turn"), check=check, **self.issue)
            self.cuts.clear()
            raw = self.c.dumps()
            again = Chronicle.loads(raw)
            draw.assert_called_once_with(-2, 2)
            self.assertEqual(again.laws.get("wick").check.outcome, "Partial Success")
            self.assertEqual(again.dumps(), raw)
            invalid = json.loads(raw)
            invalid["events"][-1][-1]["draw"] = 6
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(invalid))
