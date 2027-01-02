"""One real firing, one expenditure and separate product and personal outcomes."""
from dataclasses import replace
import unittest

from living_wuxia import Chronicle, Crop
from living_wuxia.alchemy import Formula, Ingredient, Portion
from living_wuxia.fabrication import Recipe
from living_wuxia.grades import grade
from living_wuxia.reserves import Reserve
from tests.test_spiritual_resources import port, school


class FireTests(unittest.TestCase):
    def setUp(self):
        self.setup_hearth()

    def setup_hearth(self, index=13, rank=11):
        self.c = c = port(rank, rank)
        school(c, rank=rank, grade=grade(index).major)
        c.harvest.reap("reed", Crop("Reed", "stems", "pier", "yu", 1, 30,
                                    "grower", "worker", "yu", "No claim", "Own crop"))
        c.alchemy.appraise("reed", Ingredient(index, ("dew",)), evidence="Examined")
        f = Formula("Two Seasons", "pill", index, rank, (Portion("heart", "dew"),),
                    "aid", "listen", amount=1, minutes=10, flame="blue")
        c.alchemy.define("seasons", f, evidence="An apprentice copied the verse")
        c.alchemy.define("hard", replace(f, difficulty=5), evidence="Difficult variant")
        c.cultivation.begin("yu", path="Soul-fire alchemy", evidence="Returning Ember Scripture")
        self.s = c.flames

    def kindle(self, key="coal", body="yu", **kw):
        args = dict(name="Winter flame", origin="A coal from the southern kiln",
                    grade=13, traits=("blue",), evidence="Survived three nights outside")
        return self.s.kindle(key, body, **{**args, **kw})

    def start(self, key="batch", formula="seasons", **kw):
        args = dict(lots={"heart": "reed"}, skill=3, evidence="A split temperature",
                    portions=2, cultivate=True, soul_fire="coal")
        return self.c.alchemy.brew(key, formula, "hall", "yu", **{**args, **kw})

    def fire(self, key, **kw):
        self.c.advance(self.start(key, **kw).duration)
        return self.c.fabrication.finish(key)

    def reject(self, call, *args, **kw):
        before = self.c.dumps()
        with self.assertRaises((KeyError, ValueError)):
            call(*args, **kw)
        self.assertEqual(before, self.c.dumps())

    def replay(self):
        copy = Chronicle.loads(self.c.dumps(compact=True))
        self.assertEqual(copy.dumps(), self.c.dumps())
        self.assertEqual(copy.cultivation.contributions("yu"), self.c.cultivation.contributions("yu"))
        return copy

    def test_paid_maker_one_source_one_history(self):
        c = self.c
        self.kindle(control=2, heat=2)
        qty = c.energy.profile("yu").amount
        self.reject(c.cultivation.work, "yu", "job/batch", evidence="Not started", minutes=400)
        self.reject(self.start, control=2)
        self.reject(self.start, heat=-1)
        job = self.start()
        bill = self.s.firing("batch")
        self.assertEqual((bill.heat, bill.control, job.quality), (2, 2, 5))
        self.assertEqual(qty - c.energy.profile("yu").amount, bill.cost)
        self.assertEqual(c.harvest.available("reed"), 28)
        self.reject(c.fabrication.finish, "batch")
        self.assertFalse(c.cultivation.contributions("yu"))
        self.assertEqual(self.replay().flames.firing("batch"), bill)
        c.advance(job.duration)
        self.s.condition("coal", "sealed", evidence="The rival makes contact")
        self.reject(c.fabrication.finish, "batch")
        self.s.condition("coal", "active", evidence="The seal releases")
        self.reject(c.fabrication.finish, "batch", faculty="Dual heat")
        c.fabrication.finish("batch", faculty="Dual heat", evidence="Frost survives the rising steam")
        entry, = c.cultivation.contributions("yu")
        self.assertEqual((entry.minutes, entry.retained, entry.independent),
                         (job.duration, "Dual heat", True))
        self.assertGreater(entry.refinement, 0)
        self.assertEqual(c.creation.batch("batch").remaining, job.yield_count)
        self.reject(c.fabrication.finish, "batch")
        self.reject(c.cultivation.work, "yu", "job/batch", evidence="Again", minutes=400)
        self.assertEqual(self.replay().flames.history("coal"), self.s.history("coal"))

    def test_fire_belongs_to_someone_else(self):
        c = self.c
        self.reject(self.kindle, sentient=True)
        self.kindle(body="mei", sentient=True, agreed=True)
        self.reject(self.start)
        self.reject(self.s.lend, "coal", "yu", evidence="No consent")
        self.s.lend("coal", "yu", evidence="Two firings permitted", agreed=True)
        self.s.condition("coal", "withheld", evidence="The flame wants to sleep")
        self.reject(self.start)
        self.s.condition("coal", "active", evidence="Morning")
        c.advance(self.start().duration)
        self.reject(c.fabrication.finish, "batch", faculty="Stolen ability", evidence="The loan")
        c.fabrication.finish("batch")
        self.assertFalse(c.cultivation.contributions("yu")[0].independent)
        self.s.lend("coal", evidence="Given back")
        self.reject(self.s.evolve, "coal", "batch", "deepen", evidence="Borrowed")
        self.reject(self.start, "next")
        self.replay()

    def test_spoiled_medicine_and_clean_or_damaged_return(self):
        c = self.c
        self.kindle(heat=-2, control=-2)
        c.advance(self.start(formula="hard", skill=1).duration)
        self.reject(c.fabrication.finish, "batch", returned=True)
        job = c.fabrication.finish("batch", returned=True, faculty="Hold the branch",
                                   evidence="Retrieved both tongues before the dew burned")
        self.assertEqual(job.state, "failed")
        self.assertEqual(c.cultivation.contributions("yu")[0].retained, "Hold the branch")
        self.assertEqual(self.s.get("coal").taint, 0)
        self.assertEqual(self.fire("second", formula="hard", skill=1).state, "failed")
        self.assertEqual(self.s.get("coal").taint, 25)
        self.assertFalse(c.cultivation.contributions("yu")[-1].independent)
        self.assertEqual(c.harvest.available("reed"), 26)
        self.reject(self.s.evolve, "coal", "second", "deepen", evidence="Nothing returned")
        amount = c.energy.profile("yu").amount
        self.s.repair("coal", evidence="Purge the ash")
        self.assertLess(c.energy.profile("yu").amount, amount)
        self.assertEqual(self.replay().flames.get("coal").taint, 0)

    def test_deepen_divide_assimilate_transform_and_extinguish(self):
        s = self.s
        root = self.kindle(heat=1)
        self.fire("a")
        s.evolve("coal", "a", "deepen", evidence="A second pulse after the bell")
        self.assertEqual(s.get("coal").control, 1)
        self.reject(s.evolve, "coal", "a", "deepen", evidence="Duplicate")
        self.fire("b")
        s.evolve("coal", "b", "divide", other="child", name="Ash", evidence="Two true returns")
        self.assertEqual(s.get("child").tolerance + s.get("coal").tolerance, root.tolerance)
        self.fire("c")
        self.kindle("gift", traits=("ice",), sentient=True, agreed=True)
        self.reject(s.evolve, "coal", "c", "assimilate", other="gift", evidence="No")
        s.evolve("coal", "c", "assimilate", other="gift", agreed=True, evidence="A willing union")
        self.assertEqual(s.get("gift").state, "extinguished")
        self.assertIn("ice", s.get("coal").traits)
        self.fire("d")
        s.evolve("coal", "d", "transform", name="Cold star", traits=("ice",),
                 evidence="The parent cools completely")
        self.assertEqual(s.get("coal").heat, -1)
        self.reject(self.start, "e")
        self.assertEqual(self.fire("e", soul_fire="child").state, "finished")
        self.assertEqual(self.replay().flames.get("child").parent, "coal")

    def test_grade_condition_trait_and_transaction_limits(self):
        c = self.c
        self.kindle("secret", requires=("missing",))
        self.reject(self.start, soul_fire="secret")
        self.kindle(grade=9, tolerance=2)
        self.fire("first", cultivate=False)
        self.assertFalse(c.cultivation.contributions("yu"))
        self.assertEqual(self.s.firing("first").heat, -1)
        self.reject(self.start, "second")
        self.reject(self.start, "second", soul_fire="", flame="Winter flame")
        self.assertEqual(c.harvest.available("reed"), 28)
        self.replay()

    def test_routine_grade_and_fit_are_different(self):
        self.kindle(grade=12, control=2, heat=1)
        self.fire("first")
        self.fire("again")
        self.reject(self.s.evolve, "coal", "first", "reassess", other="first", evidence="Repeat")
        self.s.evolve("coal", "first", "reassess", other="again", evidence="Second assay")
        self.assertEqual(self.s.get("coal").grade, 13)
        self.reject(self.s.evolve, "coal", "again", "deepen", evidence="Spent")
        self.kindle("hot", grade=44, heat=2, control=-1)
        self.fire("scorch", soul_fire="hot")
        self.assertEqual(self.replay().flames.firing("scorch").heat, -2)

    def test_tool_and_fire_share_the_maker_release(self):
        c = self.c
        self.kindle()
        r = Recipe("tool", "Intake ring", "Draw heat", action="furnace",
                   release=int(c.energy.profile("yu").outlet))
        c.advance(c.fabrication.begin("ring", "hall", "yu", r, inputs={"reed": 1},
                                      evidence="Finely turned", skill=5).duration)
        c.fabrication.finish("ring")
        charges = c.creation.link("ring").charges
        self.reject(self.start, tool="ring")
        self.assertEqual(c.creation.link("ring").charges, charges)
        self.assertEqual(c.harvest.available("reed"), 29)
        self.assertNotIn("batch", c.alchemy)
        self.assertEqual(self.replay().flames.get("coal").strain, 0)

    def test_opt_in_non_flame_work_and_abandonment(self):
        c = self.c
        make = c.fabrication.begin
        r = Recipe("tool", "Dew scale", "Compare distilled weights")
        terms = dict(inputs={"reed": 1}, evidence="Counterweights", skill=3)
        self.reject(make, "trial", "hall", "yu", r, **terms, soul_fire="unknown")
        job = make("trial", "hall", "yu", r, **terms, cultivate=True)
        c.advance(job.duration)
        c.fabrication.finish("trial")
        self.assertEqual(c.cultivation.contributions("yu")[0].minutes, job.duration)
        self.kindle()
        amount = c.energy.profile("yu").amount
        self.start()
        c.fabrication.abandon("batch", reason="Flood")
        self.assertLess(c.energy.profile("yu").amount, amount)
        self.assertEqual(len(c.cultivation.contributions("yu")), 1)
        self.assertFalse(self.replay().flames.firing("batch").returned)

    def test_every_grade_and_realm(self):
        for i in range(1, 45):
            rank = 1 + (i - 1) * 29 // 43
            with self.subTest(grade=i, rank=rank):
                self.setup_hearth(i, rank)
                self.kindle(grade=i)
                if rank == 1:
                    self.c.reserves.set("yu", "stamina", Reserve(5, 5, 3), reason="Rested")
                self.fire("ash")
                receipt = self.s.firing("ash")
                self.assertEqual(receipt.pool, "stamina" if rank == 1 else "qi")
                self.assertGreater(receipt.cost, 0)
                self.assertEqual(self.replay().flames.firing("ash"), receipt)
