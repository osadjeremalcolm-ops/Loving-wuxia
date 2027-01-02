"""Design promises, present usability and actual expenditure are different checks."""

from dataclasses import replace
from fractions import Fraction as F
from unittest import TestCase

from living_wuxia import Chronicle, CombatMethod, ProtectiveArt
from living_wuxia.invention_balance import assess_design, suggest_modifiers
from living_wuxia.pathcraft import Chapter, specialisation
from tests.test_pathcraft import ARC, art, learn, method
from tests.test_renewal_flow import bank


class InventionBalanceTests(TestCase):
    def test_proportions_bounded_drawbacks_and_rounding(self):
        for grade in range(1, 45):
            base = specialisation(grade)
            self.assertEqual(suggest_modifiers(grade, {"control": 1}), {"control": base})
            terms = suggest_modifiers(grade, {"output": 1, "control": 1},
                                      drawbacks={"density": -50})
            self.assertEqual(terms["output"] + terms["control"], base + base // 4)
            self.assertEqual(terms["density"], -50)
            self.assertEqual(dict(terms, density=-99), suggest_modifiers(
                grade, {"control": 1, "output": 1}, drawbacks={"density": -99}))
        self.assertEqual(suggest_modifiers(24, {"control": 2, "density": 1},
                                           drawbacks={"output": -20}),
                         {"control": 73, "density": 37, "output": -20})
        self.assertEqual(suggest_modifiers(44, {"output": 10000, "density": 1},
                                           drawbacks={"control": -99}),
                         {"output": 1500, "density": 375, "control": -99})
        self.assertEqual(suggest_modifiers(1, {"output": 999, "control": 1}),
                         {"output": 4, "control": 1})

    def test_invalid_design_terms(self):
        for weights, losses in (({}, {}), ({"sword": 5}, {}), ({"control": 0}, {}),
                                ({"control": True}, {}), ({"control": 1}, {"control": -1}),
                                ({"control": 1}, {"output": 2}), ({"control": 1}, {"output": -100}),
                                ({"control": 1}, {"unknown": -1})):
            with self.assertRaises(ValueError):
                suggest_modifiers(5, weights, drawbacks=losses)
        with self.assertRaises(ValueError):
            suggest_modifiers(1, dict.fromkeys(
                ("density", "absorption", "control", "circulation", "output", "renewal"), 1))

    def test_no_double_finish_and_no_simulated_spend(self):
        c = bank(full=True)
        d = method(c, modifiers=suggest_modifiers(25, {"control": 1}, drawbacks={"output": -20}),
                   quality=5)
        before = c.dumps()
        result = assess_design(c, d)
        self.assertEqual((result.cost, result.budget, result.credit, result.excess), (88, 88, 8, 0))
        self.assertEqual(c.dumps(), before)
        learn(c, "lake", chapter=11)
        base = c.energy.profile("yu")
        live = c.pathcraft.switch("yu", "lake", evidence="Held the second loop")
        self.assertEqual(live.control, base.control * (1 + F(88, 100) * F(13, 10)))
        self.assertEqual(live.outlet, base.outlet * F(4, 5))
        r = Chronicle.loads(c.dumps())
        self.assertEqual(assess_design(r, r.pathcraft.get("lake")), result)

    def test_stacked_promises_and_replaced_versions(self):
        c = bank()
        d = method(c, modifiers={"dantian": 80, "control": 80, "output": -50})
        result = assess_design(c, d)
        self.assertEqual((result.cost, result.budget, result.excess), (160, 100, 6))
        with self.assertRaises(ValueError):
            assess_design(c, replace(d, grade=44))

    def test_passive_breadth_and_active_burst(self):
        c = bank()
        p = c.pathcraft
        for quality in range(1, 6):
            d = p.technique(str(quality), "yu", replace(ARC, action="protect"),
                            grade=23, quality=quality, tags=("defence",), evidence="Iron ram",
                            ward=ProtectiveArt(("blunt", "slash")))
            result = assess_design(c, d)
            self.assertEqual((result.cost, result.excess), (5, 0))
            stronger = p.technique("strong" + str(quality), "yu", replace(ARC, action="protect"),
                                   grade=23, quality=quality, tags=("defence",), evidence="Counterweight",
                                   ward=ProtectiveArt(("blunt", "slash"), efficiency=175))
            self.assertEqual(assess_design(c, stronger).cost, 8)
        d = p.technique("wide", "yu", replace(ARC, action="protect"),
                        grade=23, tags=("defence",), evidence="Iron ram",
                        ward=ProtectiveArt(("blunt", "slash", "pierce"), efficiency=175, limit=20))
        self.assertGreater(assess_design(c, d).excess, 0)
        strike = p.technique("burst", "yu", replace(ARC, area=True), grade=1, tags=("attack",),
                             evidence="The flood", combat=CombatMethod(force=6, guard=6, area=1000),
                             scaling=("fixed",), rank=2)
        result = assess_design(c, strike)
        self.assertEqual(result.excess, 12)
        self.assertTrue(any("Area" in note for note in result.notes))

    def test_domain_prices_remain_with_the_energy_owner(self):
        c = bank()
        d = c.pathcraft.technique("bell", "yu", replace(ARC, action="sustain", area=True),
                                  grade=1, tags=("pulse",), evidence="Steady ring",
                                  tier="domain", seconds=60)
        before = c.energy.price("yu", "bell")
        report = assess_design(c, d)
        self.assertGreater(report.excess, 0)
        self.assertTrue(any("60 seconds" in line for line in report.notes))
        self.assertEqual(c.energy.price("yu", "bell"), before)

    def test_pupil_rank_changes_scalable_reach_but_preserves_fixed_rank(self):
        c = bank(11)
        def technique(key, **terms):
            return c.pathcraft.technique(key, "yu", ARC, grade=3, tags=("hook",),
                                         evidence="At the landing", **terms,
                                         combat=CombatMethod(force=2, reach=50))
        d = technique("ripple")
        self.assertEqual(assess_design(c, d).excess, 0)
        self.assertGreater(assess_design(c, d, rank=2).excess, 0)
        fixed = technique("anchor", rank=2, scaling=("fixed",))
        self.assertEqual(assess_design(c, d, rank=2), assess_design(c, fixed, rank=11))
        with self.assertRaises(ValueError):
            assess_design(c, d, rank=True)

    def test_all_realm_grade_pairs_include_vital_and_authority_forms(self):
        for rank in range(1, 31):
            c = bank(rank)
            for grade in range(1, 45):
                key = str(grade)
                d = c.pathcraft.method("loop" + key, "yu", "Loop", grade=grade,
                                       tags=("water",), evidence="The tide turned",
                                       route="Back along the bank",
                                       chapters=(Chapter(rank, "Draw", "Hold", "Flood"),),
                                       modifiers=suggest_modifiers(grade, {"output": 1, "control": 1}))
                self.assertEqual(assess_design(c, d).excess, 0)
                self.assertEqual(assess_design(c, art(c, key, grade=grade)).excess, 0)
