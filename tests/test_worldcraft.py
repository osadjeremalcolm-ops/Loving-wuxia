"""A paid opening in a tested core, followed through custody, interruption and replay."""

from fractions import Fraction as F
import unittest

from living_wuxia import Chronicle, Crop
from living_wuxia.creation import Design, Material, Finish
from living_wuxia.reserves import Reserve
from living_wuxia.studio import Blueprint, Requirement
from tests.test_spiritual_resources import port


class WorldcraftTests(unittest.TestCase):
    def setUp(self):
        self.setup_world(11)

    def setup_world(self, rank):
        c = self.c = port(rank=rank)
        c.reserves.set("yu", "stamina", Reserve(20, 20, 5), reason="Ready")
        c.harvest.reap("reed", Crop("Reed", "stem", "pier", "yu", 1, 12, "yu", "yu", "yu",
                                     "Free of claims", "Owned"))
        self.args = dict(name="Third Reflection", boundary="A ring of grey reeds",
                         support="A pearl suspended above the root", area_km2=1,
                         plots={"haven": F(1, 2), "well": F(1, 3)}, rate=F(3, 2),
                         costs={"stamina": F(3, 2)}, evidence="The tide turned inside the pearl")

    def make(self, key="pearl", grade=16, proof=True):
        c = self.c
        d = Design("A portable sea", "yu", ("contain a tide",), "Inversion", "Reed knot")
        spec = Blueprint(grade, 11, (Requirement("cord", 1),))
        c.studio.draft(key, "yu", d, spec, evidence="Sketch")
        c.creation.apply(key, "reed", 1, Material("Stiff", "Rings", "Snap", "cord", "Ash"))
        c.studio.finish(key, quality=3, result="A woven pearl", evidence="Joint closed")
        if proof:
            c.creation.test(key, "Salt tide", met=("contain a tide",), evidence="No leakage")

    def reject(self, method, *args, **kwargs):
        before = self.c.dumps()
        with self.assertRaises((ValueError, TypeError, KeyError)):
            method(*args, **kwargs)
        self.assertEqual(before, self.c.dumps())

    def replay(self):
        copy = Chronicle.loads(self.c.dumps(compact=True))
        self.assertEqual(copy.dumps(), self.c.dumps())
        return copy

    def test_each_grade_and_realm_can_have_a_sponsored_world_without_promoting_its_creator(self):
        for grade in range(1, 45):
            rank = 1 + (grade - 1) * 29 // 43
            with self.subTest(rank=rank, grade=grade):
                self.setup_world(rank)
                self.make(grade=grade)
                c = self.c
                receipt = c.worldcraft.found("lake", "yu", "pearl", **self.args)
                self.assertEqual((receipt.grade, receipt.rank), (grade, rank))
                self.assertEqual(c.progression.get("yu").rank, rank)
                self.assertEqual(c.reserves.get("yu", "stamina").amount, F(37, 2))
                self.assertEqual(c.creation.link(receipt.seat).charges, 0)
                self.assertEqual(c.creation.supports("pearl"), (receipt.seat,))
                c.advance(4)
                r = self.replay()
                self.assertEqual(r.worldcraft.get("lake"), receipt)
                self.assertEqual(r.reading("lake"), 6)
                report = r.inner_worlds.report("lake", exterior="sky")
                self.assertTrue(report.supported)
                self.assertEqual(report.survey.free_km2, F(1, 6))
                self.assertEqual(r.atlas.position("yu"), "pier")
                self.assertFalse(r._routes)
                self.assertTrue(tuple(r.worldcraft.brief("lake")))

    def test_preflight_is_atomic_even_when_the_last_plot_or_payment_is_wrong(self):
        c = self.c
        self.make(proof=False)
        self.reject(c.worldcraft.found, "lake", "yu", "pearl", **self.args)
        c.creation.test("pearl", "Salt tide", met=("contain a tide",), evidence="Held")
        for change in ({"costs": {"stamina": 0}}, {"costs": {"stamina": 6}},
                       {"plots": {"a": 1, "b": 1}}, {"plots": {"a": 1, "pier": 1}},
                       {"plots": {"a": F(1, 2), " a ": F(1, 2)}}, {"rate": 0},
                       {"arrival": "absent"}, {"support": " "}):
            self.reject(c.worldcraft.found, "lake", "yu", "pearl", **{**self.args, **change})
            self.assertNotIn("lake", c._clocks)
            self.assertFalse(c.creation.supports("pearl"))
        self.reject(c.worldcraft.found, "lake", "mei", "pearl", **self.args)
        c.worldcraft.found("lake", "yu", "pearl", **self.args)
        self.reject(c.worldcraft.found, "other", "yu", "pearl", **{
            **self.args, "plots": {"another": 1}, "branch": "A second basin"})
        self.assertEqual(self.replay().worldcraft.core("lake"), "pearl")

    def test_move_to_sound_support_and_loss_apply_to_descendants(self):
        c = self.c
        self.make()
        self.make("smaller", grade=15)
        self.make("larger", grade=17)
        receipt = c.worldcraft.found("lake", "yu", "pearl", **self.args)
        self.reject(c.creation.move, receipt.seat, "pearl", "smaller", reason="Does not fit")
        c.creation.move(receipt.seat, "pearl", "larger", reason="Another shore")
        self.assertEqual(c.worldcraft.core("lake"), "larger")
        self.reject(c.worldcraft.found, "other", "yu", "pearl", **{
            **self.args, "plots": {"another": 1}, "branch": "One spent core"})
        c.add_world("mist", parent="lake")
        c.cosmos.chart("mist", c.cosmos.get("lake").profile, parent="lake", reason="Spray")
        self.assertTrue(c.cosmos.supported("mist"))
        c.creation.refit("larger", "yu", Finish("Open", "Cut", 2, "Earth"),
                         sever=(receipt.seat,), reason="Removed cord")
        self.assertFalse(c.cosmos.supported("lake"))
        self.assertFalse(c.cosmos.supported("mist"))
        self.reject(c.inner_worlds.survey, "lake", 5, evidence="No support")
        self.assertFalse(self.replay().cosmos.supported("mist"))
        c.interiors.release("lake", support="Self-sustaining tides", dependencies=(),
                            reason="New spring verified")
        self.assertTrue(self.replay().cosmos.supported("mist"))

    def test_second_world_requires_its_own_support_and_retiming_pays_again(self):
        self.make()
        self.make("other")
        c = self.c
        c.worldcraft.found("lake", "yu", "pearl", **self.args)
        args = {**self.args, "plots": {"haven 2": 1}, "costs": {"qi": 4}}
        self.reject(c.worldcraft.found, "sea", "yu", "other", **args)
        start = c.energy.profile("yu").amount
        c.worldcraft.found("sea", "yu", "other", **args, branch="Different river")
        c.progression.influence("wind", "yu", "aid", ("wind",), source="Crew")
        c.inner_worlds.retime("sea", 2, body="yu", function="wind", costs={"qi": 1},
                              support="The first crew")
        c.advance(2)
        self.assertEqual(c.energy.profile("yu").amount, start - 5)
        self.assertEqual(self.replay().reading("sea"), 4)


if __name__ == "__main__":
    unittest.main()
