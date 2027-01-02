"""Live invention, independent transmission, and replay of the same research decisions."""

import json
from dataclasses import replace
from fractions import Fraction as F
from unittest import TestCase

from living_wuxia import Body, Chapter, Chronicle, Person, Reserve
from tests.test_pathcraft import ARC, art, learn, method
from tests.test_renewal_flow import bank


def pupil(c):
    c.people.add_person("bo", Person("Bo"), Body("Human"), place="pier")
    c.progression.establish("bo", 11, basis="At the pass")
    c.energy.adopt("bo", evidence="Ready")


class InventionTests(TestCase):
    def replay(self, c):
        r = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(c.dumps(), r.dumps())
        self.assertEqual(c.invention._results, r.invention._results)
        self.assertEqual(c.pathcraft._trials, r.pathcraft._trials)
        return r

    def test_creation_preview_grid_and_attainment_pressure(self):
        for rank in range(1, 31):
            c = bank(rank, full=True)
            c.reserves.set("yu", "stamina", Reserve(120, 120, 20), reason="Fresh")
            p = c.pathcraft
            for g in range(1, 45):
                name = str(g)
                p.method(name, "yu", name, grade=g, route="Tide", tags=("cold",),
                         weights={"control": 2, "renewal": 1}, evidence="Two boats",
                         chapters=(Chapter(rank, "Spread", "Hold", "Spill"),))
                art(c, "art" + name, grade=g)
                for key, ch in ((name, rank), ("art" + name, 0)):
                    q = c.invention.plan("yu", key, chapter=ch)
                    self.assertGreater(q.minutes, 0)
                    self.assertGreater(dict(q.costs)["stamina" if rank == 1 else "qi"], 0)
                    self.assertEqual(q.stage, "prototype")
                    self.assertEqual(q.originality, "independent")
                    self.assertFalse(p.history(key))
                    if rank == 1 and g == 44:
                        self.assertEqual(q.chance, 0)
                    if rank == 30 and g == 44:
                        self.assertGreater(q.chance, 0)

    def test_real_attempts_partial_changed_retries_no_free_mastery_or_rerolls(self):
        c = bank(full=True)
        p, i = c.pathcraft, c.invention
        art(c, complexity=4)
        p.course("yard", "yu", "hook")
        def settle(k, **options):
            return i.attempt(k, "yu", "hook", course="yard", evidence="Change the angle", **options)
        q = i.plan("yu", "hook")
        initial = c.energy.profile("yu").amount
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "minutes"):
            settle("early", face=20)
        self.assertEqual(c.dumps(), before)
        c.advance(q.minutes)
        first = settle("first", face=q.threshold - 1)
        self.assertEqual(first.outcome, "partial")
        self.assertFalse(first.trial.success)
        self.assertEqual(c.energy.profile("yu").amount, initial - dict(q.costs)["qi"])
        with self.assertRaises(ValueError):
            p.practice("yu", "hook", evidence="Saw it")
        second = i.plan("yu", "hook")
        self.assertEqual(second.threshold, q.threshold - 2)
        self.assertLess(second.minutes, q.minutes)
        c.advance(second.minutes)
        before = c.dumps()
        for args in (dict(face=20), dict(face=21, changed="Step back")):
            with self.assertRaises(ValueError):
                settle("second", **args)
            self.assertEqual(c.dumps(), before)
        settle("second", face=20, changed="Step back")
        self.assertEqual(c.rulings.retry_basis("second"), ("first", "Step back"))
        q3 = i.plan("yu", "hook")
        self.assertEqual(q3.stage, "functional")
        c.advance(q3.minutes)
        settle("third", face=20)
        self.assertFalse(c.arts.assess("hook", "yu").possible)
        p.practice("yu", "hook", evidence="Changed grip and repeated")
        self.assertTrue(c.arts.assess("hook", "yu").possible)
        self.assertEqual(c.training.get("yard").spent, q.minutes + second.minutes + q3.minutes)
        self.replay(c)
        data = json.loads(c.dumps())
        self.assertEqual(data["format"], "lw-58")
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(dict(data, format="lw-57")))
        row = next(e for e in data["events"] if e[0] == "invention")
        row[4]["face"] = None
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_real_time_shared_by_courses_and_gm_breakthrough(self):
        c = bank(full=True)
        p, i = c.pathcraft, c.invention
        method(c, complexity=5)
        art(c)
        p.course("first", "yu", "lake", chapter=11)
        p.course("second", "yu", "hook")
        c.change_rate("sky", 3, reason="Three seasons in a day")
        ordinary = i.plan("yu", "lake", chapter=11)
        detail = dict(chapter=11, insight="The ebb leaves the inner ring intact")
        plan = i.plan("yu", "lake", **detail)
        self.assertLess(plan.minutes, ordinary.minutes)
        self.assertEqual(plan.stage, "functional")
        c.advance(F(plan.minutes, 3))
        i.attempt("dawn", "yu", "lake", course="first", face=20, evidence="Dry shore", **detail)
        self.assertEqual(c.training.available("second"), 0)
        self.assertEqual(p.proof("lake"), (11, (), ()))
        p.practice("yu", "lake", chapter=11, level="Skilled", evidence="Changed tide")
        p.switch("yu", "lake", evidence="Opened")
        self.assertEqual(c.energy.profile("yu").control, F(9, 5))
        self.replay(c)

    def test_originality_checks_only_known_demonstrated_sources_and_specific_chapters(self):
        c = bank(full=True)
        p, i = c.pathcraft, c.invention
        pupil(c)
        method(c)
        method(c, "alias")
        self.assertEqual(i.plan("yu", "lake", chapter=11).originality, "independent")
        learn(c, "lake", chapter=11)
        self.assertEqual(i.plan("yu", "alias", chapter=11).originality, "same design")
        method(c, "eddy", route="reversed", parents=("lake",), origin="derivation")
        self.assertEqual(i.plan("yu", "eddy", chapter=11).originality, "adaptation")
        p.method("private", "bo", "Lock", grade=25, tags=("cold",), route="low",
                 evidence="Old stones", chapters=p.get("lake").chapters)
        self.assertEqual(i.plan("bo", "private", chapter=11).originality, "independent")
        p.method("leak", "bo", "Latch", grade=25, tags=("cold",), route="north",
                 evidence="Old stones", chapters=p.get("lake").chapters, parents=("lake",))
        with self.assertRaisesRegex(ValueError, "access"):
            i.plan("bo", "leak", chapter=11)
        p.teach("yu", "bo", "lake", chapter=11, evidence="Show the return")
        q = i.plan("bo", "lake", chapter=11)
        self.assertEqual((q.originality, q.stage), ("transmission", "functional"))
        p.course("river", "bo", "lake", chapter=11)
        c.advance(q.minutes)
        i.attempt("pupil", "bo", "lake", course="river", chapter=11, evidence="Tide", face=20)
        self.assertFalse(p.proof("lake")[2])
        p.practice("bo", "lake", chapter=11, evidence="High tide")
        self.assertEqual(p.proof("lake")[2], (11,))
        self.replay(c)

    def test_overreach_sealed_supports_and_context(self):
        c = bank(full=True)
        p, i = c.pathcraft, c.invention
        method(c, modifiers={"control": 85}, complexity=2)
        self.assertEqual(i.plan("yu", "lake", chapter=11).chance, 0)
        self.assertGreater(i.plan("yu", "lake", chapter=11,
                                  justification="A one-way spillway").chance, 0)
        p.technique("pin", "yu", replace(ARC, requires=("sunlight",)), grade=22,
                    tags=("snare",), evidence="Long shadow", method="lake")
        with self.assertRaisesRegex(ValueError, "incompatible"):
            i.plan("yu", "pin", insight="A new angle")
        learn(c, "lake", chapter=11)
        p.switch("yu", "lake", evidence="Morning")
        self.assertIn("sunlight", i.plan("yu", "pin").blockers)
        self.assertFalse(i.plan("yu", "pin", conditions=("sunlight",)).blockers)
        self.assertFalse(c.arts.assess("pin", "yu", conditions=("sunlight",)).possible)
        c.progression.influence("cut", "yu", "seal", ("lake",), source="Muted")
        with self.assertRaises(ValueError):
            i.plan("yu", "pin", conditions=("sunlight",))
        self.replay(c)

    def test_stamina_only_realm_and_automatic_trial(self):
        c = bank(1, full=True)
        c.reserves.set("yu", "stamina", Reserve(120, 120, 20), reason="Fresh")
        art(c, grade=1)
        c.pathcraft.course("first", "yu", "hook")
        plan = c.invention.plan("yu", "hook")
        c.advance(plan.minutes)
        trial = c.pathcraft.trial("yu", "hook", "prototype", evidence="Dry staff", course="first")
        self.assertEqual(trial.costs, plan.costs)
        self.assertEqual(c.reserves.get("yu", "stamina").amount, 120 - dict(plan.costs)["stamina"])
        self.replay(c)

    def test_too_little_qi_blocked_course_and_failures_never_spend_twice(self):
        c = bank(full=True)
        i, p = c.invention, c.pathcraft
        art(c, tier="signature")
        p.course("yard", "yu", "hook")
        q = i.plan("yu", "hook")
        c.advance(q.minutes)
        c.training.block("yard", "sprain", cause="Slipped")
        def attempt(event, **options):
            return i.attempt(event, "yu", "hook", course="yard", evidence="Try the catch",
                             face=1, **options)
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "unblocked"):
            attempt("miss")
        self.assertEqual(before, c.dumps())
        c.training.resolve("yard", "sprain", reason="Recovered")
        first = attempt("miss")
        self.assertEqual(first.outcome, "failure")
        retry = i.plan("yu", "hook")
        self.assertEqual(retry.threshold, q.threshold - 1)
        c.advance(retry.minutes)
        attempt("miss-again", changed="Delay the catch")
        c.advance(q.minutes)
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "correction"):
            attempt("repeat", changed="  Delay  THE catch ")
        self.assertEqual(before, c.dumps())
        self.replay(c)
        poor = bank(full=False)
        art(poor)
        self.assertTrue(poor.invention.plan("yu", "hook").blockers)
        self.assertEqual(poor.invention.plan("yu", "hook").chance, 0)

    def test_fusion_extension_and_no_free_reproduction(self):
        c = bank(full=True)
        p, i = c.pathcraft, c.invention
        method(c)
        method(c, "whorl", route="spiral")
        learn(c, "lake", chapter=11)
        learn(c, "whorl", chapter=11)
        method(c, "twin", route="linked", origin="fusion", parents=("whorl", "lake"))
        q = i.plan("yu", "twin", chapter=11)
        self.assertEqual((q.originality, set(q.sources)), ("synthesis", {"lake", "whorl"}))
        p.extend("tidal", "twin", "yu", evidence="Two moons",
                 chapters=(Chapter(12, "Separate", "Move", "Burst"),),
                 weights={"control": 1, "output": 1})
        self.assertEqual(dict(p.get("tidal").modifiers), {"control": 40, "output": 40})
        self.assertEqual(i.plan("yu", "tidal", chapter=12).stage, "prototype")
        self.assertEqual(p.proof("tidal"), (12, (), ()))
        self.assertTrue(any("active minutes" in s for s in p.brief("yu")))
        self.replay(c)

    def test_certain_test_uses_no_die_and_no_grade_exception_can_buy_a_seal(self):
        c = bank(30, full=True)
        p, i = c.pathcraft, c.invention
        art(c, grade=1, complexity=1)
        p.course("line", "yu", "hook")
        details = dict(insight="Saw the whole cycle", circumstances=4,
                       reason="A willing partner repeats a familiar movement in still water")
        q = i.plan("yu", "hook", **details)
        self.assertEqual(q.chance, 1)
        c.advance(q.minutes)
        with self.assertRaisesRegex(ValueError, "no die"):
            i.attempt("still", "yu", "hook", evidence="Reproduce", course="line", face=10, **details)
        result = i.attempt("still", "yu", "hook", evidence="Reproduce", course="line", **details)
        self.assertIsNone(result.face)
        self.assertEqual(c.rulings.result("still").outcome, "Certain")
        self.assertNotIn("hook", c.arts.repertoire("yu"))
        c.progression.influence("seal", "yu", "seal", ("hook",), source="Tied arms")
        self.assertIn("sealed technique", i.plan("yu", "hook", **details).blockers)
        self.replay(c)
