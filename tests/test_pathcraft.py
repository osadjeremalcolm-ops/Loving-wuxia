"""One real repertoire, one energy balance and one crossing record."""

from dataclasses import replace
from fractions import Fraction as F
from unittest import TestCase

from living_wuxia import (Ability, Chronicle, CombatMethod, Demonstration, ProtectiveArt,
                          Reserve, energy_scale)
from living_wuxia.combat_expression import Release
from living_wuxia.grades import finish_factors
from living_wuxia.pathcraft import Chapter, specialisation
from tests.test_dao import loom
from tests.test_enduring_combat import river
from tests.test_energy import ford
from tests.test_protection import strike
from tests.test_renewal_flow import bank


ARC = Ability("River hook", "Watching the reed bend", "strike", "A descending staff",
              "Pull the staff wide", "One breath", "A beat", "Drop the staff",
              "Take the return blow from either side")


def learn(c, key, who="yu", chapter=0, level="Expert"):
    c.pathcraft.trial(who, key, "functional", chapter=chapter, evidence="Turned against a weight")
    c.pathcraft.practice(who, key, chapter=chapter, evidence="Repeated in crosswind", level=level)


def method(c, key="lake", n=11, **terms):
    row = Chapter(n, "Draw the tide", "Hold past ebb", "Backwash")
    return c.pathcraft.method(key, "yu", key.title(), grade=25, tags=("water",),
                              evidence="Tide marks on the temple", chapters=(row,),
                              route=terms.pop("route", "low"), **terms)


def art(c, key="hook", **terms):
    return c.pathcraft.technique(key, "yu", ARC, grade=terms.pop("grade", 22),
                                 tags=("control", "staff"), evidence="Bridge duel",
                                 combat=CombatMethod(force=2, reach=2, activation=100), **terms)


class PathcraftTests(TestCase):
    def replay(self, c):
        r = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(c.dumps(), r.dumps())
        for table in ("_designs", "_lessons", "_copies", "_practice", "_trials", "_running"):
            self.assertEqual(getattr(r.pathcraft, table), getattr(c.pathcraft, table))
        self.assertEqual(c.energy.profile("yu"), r.energy.profile("yu"))
        return r

    def test_all_grades_all_realms_paid_releases_and_chapters(self):
        self.assertEqual((specialisation(1), specialisation(44)), (5, 1500))
        for n in range(1, 31):
            c = bank(n, full=True)
            c.reserves.set("yu", "stamina", Reserve(120, 120, 20), reason="Rested")
            method(c, n=n, modifiers={"dantian": 100, "output": -20})
            learn(c, "lake", chapter=n)
            profile = c.pathcraft.switch("yu", "lake", evidence="One completed circuit")
            self.assertEqual(profile.capacity, 2 * energy_scale(n).capacity)
            pool = "qi" if n > 1 else "stamina"
            for grade in range(1, 45):
                with self.subTest(rank=n, grade=grade):
                    key, quality = str(grade), 1 + grade % 5
                    art(c, key, grade=grade, quality=quality, method="lake")
                    learn(c, key)
                    before = c.reserves.get("yu", pool).amount
                    expected = (energy_scale(n).ordinary if n > 1 else 1) * finish_factors(quality)[2]
                    if before < expected:
                        self.assertFalse(c.arts.assess(key, "yu").possible)
                        continue
                    view = c.methods.commit("use" + key, "yu", "strike", art=key,
                                            target="Post", result="Bent")
                    self.assertEqual(dict(view.costs)[pool], expected)
                    self.assertEqual(c.reserves.get("yu", pool).amount, before - expected)
            if n in (1, 2, 11, 30):
                self.replay(c)

    def test_trial_spends_real_time_and_stores_and_cannot_buy_mastery(self):
        c = bank(full=True)
        p = c.pathcraft
        art(c, complexity=7)
        p.course("yard", "yu", "hook")
        before = c.dumps()
        with self.assertRaises(ValueError):
            p.trial("yu", "hook", "prototype", course="yard", spent=20,
                    costs={"qi": 5}, evidence="Frost on the staff")
        self.assertEqual(c.dumps(), before)
        c.advance(30)
        p.trial("yu", "hook", "prototype", success=False, course="yard", spent=20,
                costs={"qi": 5}, evidence="Frost on the staff")
        self.assertEqual(c.training.get("yard").spent, 20)
        self.assertEqual(c.energy.profile("yu").amount, 10**12 - 5)
        self.assertFalse(c.arts.assess("hook", "yu").possible)
        with self.assertRaises(ValueError):
            p.practice("yu", "hook", evidence="Bought the staff")
        learn(c, "hook", level="Novice")
        first = c.methods.ready("yu", "strike", art="hook")
        p.practice("yu", "hook", evidence="Moved before the gust", level="Transcendent")
        later = c.methods.ready("yu", "strike", art="hook")
        self.assertLess(later.activation, first.activation)
        self.assertGreater(later.force, first.force)
        self.assertGreater(later.technique, first.technique)
        self.assertTrue(any("Frost" in t.evidence and not t.success for t in p.history("hook")))
        self.replay(c)

    def test_dao_and_evolution_retain_prior_forms_and_pay_once(self):
        c = loom()
        p = c.pathcraft
        art(c)
        art(c, "return", scaling=("fixed",), rank=4)
        learn(c, "hook")
        learn(c, "return")
        self.assertEqual(c.energy.price("yu", "return").rank, 4)
        p.technique("knotted", "yu", replace(ARC, path="thread"), grade=39, tags=("sword",),
                    evidence="The two weights drew taut", origin="fusion", parents=("hook", "return"),
                    scaling=("dao", "evolution"), dao={"stage": 4, "strike": 1}, tier="major")
        p.trial("yu", "knotted", "functional", evidence="Held for one breath")
        with self.assertRaises(ValueError):
            p.practice("yu", "knotted", evidence="Imitation only")
        c.dao.establish("yu", "thread", 4, evidence="Kept the line taut")
        p.practice("yu", "knotted", evidence="Tension lasted past release")
        self.assertEqual(p.branches("return"), ("knotted",))
        self.assertEqual(c.arts.lineage("knotted"), ("hook", "knotted"))
        self.assertEqual(c.arts.repertoire("yu"), ("hook", "return", "knotted"))
        quote = c.energy.price("yu", "knotted")
        self.assertEqual(quote.base, 10**9)
        self.assertLess(quote.total, quote.base)
        c.arts.invoke("one", "knotted", "yu", target="Loom", result="Held", duration=0)
        self.assertEqual(c.energy.profile("yu").amount, 10**12 - quote.total)
        self.replay(c)

    def test_copy_reproduction_and_manual_accuracy_are_separate_from_grade(self):
        c = ford()
        p = c.pathcraft
        art(c, quality=5)
        learn(c, "hook")
        p.copy("leaf", "yu", "hook", evidence="Damp rubbing", accuracy=1, omission="Last turn")
        p.study("bo", "leaf", evidence="Read by the fire")
        self.assertGreater(p.study_minutes("bo", "hook"), p.study_minutes("yu", "hook"))
        self.assertFalse(c.arts.assess("hook", "bo").possible)
        with self.assertRaises(ValueError):
            learn(c, "hook", "bo", level="Skilled")
        p.teach("yu", "bo", "hook", evidence="Saw the turn at the ford")
        p.practice("bo", "hook", evidence="Hooked a spear", level="Skilled")
        self.assertEqual(p.proof("hook"), (0, (0,), (0,)))
        self.assertEqual(p.get("hook").quality, 5)
        self.assertNotIn("control", p.guidance("bo").questions)
        self.replay(c)

    def test_conversion_loss_no_stacking_seals_and_retained_refinement(self):
        c = bank(full=True)
        p = c.pathcraft
        method(c, modifiers={"dantian": 100, "output": -20, "renewal": 40})
        method(c, "drum", modifiers={"dantian": -20, "output": 100, "renewal": 80})
        for k in ("lake", "drum"):
            learn(c, k, chapter=11)
        base = c.energy.profile("yu")
        lake = p.switch("yu", "lake", evidence="Slow breath")
        self.assertEqual(lake.outlet, base.outlet * F(4, 5))
        self.assertLess(lake.amount, base.amount)
        before = c.dumps()
        with self.assertRaises(ValueError):
            p.switch("yu", "drum", parallel=("lake",), bridge="Absent", evidence="Shared route")
        self.assertEqual(c.dumps(), before)
        both = p.switch("yu", "drum", integrated=("lake",), bridge="Stagger returns", evidence="One")
        self.assertEqual(both.regeneration_per_second, base.regeneration_per_second * F(9, 5))
        drum = p.switch("yu", "drum", bridge="Drain slowly", evidence="Only thunder")
        self.assertEqual(drum.amount, F(4, 5) * base.capacity)
        self.assertEqual(drum.outlet, 2 * base.outlet)
        art(c, method="drum")
        learn(c, "hook")
        c.progression.influence("mute", "yu", "seal", ("drum",), source="Iron bell")
        self.assertEqual(p.active("yu"), ())
        self.assertFalse(c.arts.assess("hook", "yu").possible)
        self.assertEqual(c.energy.profile("yu").outlet, base.outlet)
        c.progression.end("mute", reason="Rang clear")
        self.assertTrue(c.arts.assess("hook", "yu").possible)
        after = p.switch("yu", bridge="Quiet", evidence="Rest")
        self.assertEqual(after.capacity, base.capacity)
        self.assertLess(after.amount, drum.amount)
        self.replay(c)

    def test_missing_leaf_extension_next_crossing_seal_and_replay(self):
        c = bank(full=True)
        p = c.pathcraft
        method(c, reach=20)
        learn(c, "lake", chapter=11)
        p.switch("yu", "lake", evidence="A winter of practice")
        with self.assertRaisesRegex(ValueError, "absent"):
            p.offer("gate", "yu", "lake")
        row = Chapter(12, "Lead the tide out", "A ship floats outside", "Flood",
                      functions=("moor a boat",))
        p.extend("outer", "lake", "yu", evidence="The water held", chapters=(row,))
        self.assertEqual(len(p.get("lake").chapters), 1)
        for n in (11, 12):
            learn(c, "outer", chapter=n)
        self.assertEqual(p.proof("outer"), (20, (11,), ()))
        p.switch("yu", "outer", bridge="Kept the low return", evidence="Tide beyond")
        p.offer("gate", "yu", "outer")
        c.progression.answer("gate", "yu", "accept")
        c.progression.influence("mute", "yu", "seal", ("outer",), source="A chain")
        proof = Demonstration("Ship did float", "Pier master", "independent", "Water holds")
        with self.assertRaises(ValueError):
            c.progression.resolve("gate", "success", proof, changes="Floats away from shore")
        c.progression.end("mute", reason="Broke the chain")
        c.progression.resolve("gate", "success", proof, changes="Floats away from shore")
        self.assertIn("moor a boat", c.progression.available("yu"))
        self.assertEqual(p.proof("outer"), (20, (11, 12), ()))
        self.replay(c)

    def test_real_impact_ward_and_invalid_combo_roll_back(self):
        c = river(15)
        p = c.pathcraft
        before = c.dumps()
        with self.assertRaises(KeyError):
            art(c, release=Release(working="absent"))
        self.assertEqual(c.dumps(), before)
        art(c, release=Release(produces="breath"))
        learn(c, "hook")
        p.technique("bell", "bo", replace(ARC, action="protect"), grade=30, tags=("bell",),
                    evidence="Caught the weight", ward=ProtectiveArt(("blunt",)))
        learn(c, "bell", "bo")
        base = c.energy.profile("bo").amount
        c.protection.attune("bo", "bell", evidence="Meet the hook")
        self.assertEqual(c.energy.profile("bo").amount, base)
        self.assertEqual(strike(c, art="hook").interception.art, "bell")
        self.assertGreater(base, c.energy.profile("bo").amount)
        self.assertEqual(c.expressions.prepared("river", "yu", "breath"), 1)
        self.replay(c)
