"""End-to-end creation through real time, reserves and local rights."""
import unittest

from living_wuxia import Chronicle, start_world
from living_wuxia.estates import Installation
from living_wuxia.fabrication import Recipe
from living_wuxia.harvest import Crop


class FabricationTests(unittest.TestCase):
    def setUp(self):
        c = self.c = start_world(seed=42, blueprint={
            "people": "human", "rank": 3, "family": {"kind": "none"},
            "qi": 0, "qi_capacity": 15, "coins": 100})
        c.estates.establish("yard", "player", "home", buildings=tuple(
            Installation(bench, 1, 5) for bench in ("furnace", "library", "forge", "workshop")))
        c.harvest.reap("reed", Crop("Iron reed", "stems", "home", "player", 1, 20,
                                    "grower", "worker", "player", "No claim", "Own crop"))
        self.f = c.fabrication

    def start(self, key, kind, *, qty=1, **kw):
        return self.f.begin(key, "yard", "player", Recipe(kind, key, "Ground static", **kw),
                            inputs={"reed": qty}, evidence="Clean cut, straight grain.",
                            skill=5, material=5)

    def complete(self, key, kind, **kw):
        self.c.advance(self.start(key, kind, **kw).duration)
        return self.f.finish(key)

    def replay(self):
        data = self.c.dumps()
        copy = Chronicle.loads(data)
        self.assertEqual(data, copy.dumps())
        return copy

    def test_charged_batches_and_toxicity(self):
        c, f = self.c, self.f
        job = self.start("dew", "pill", qty=3, potency=3, duration=30)
        self.assertEqual(c.harvest.available("reed"), 17)
        old = c.dumps()
        with self.assertRaises(ValueError):
            f.finish("dew")
        with self.assertRaises(ValueError):
            self.start("second", "pill")
        with self.assertRaises(ValueError):
            self.start("spear", "weapon")
        self.assertEqual(old, c.dumps())
        c.advance(job.duration)
        f.finish("dew")
        f.dose("dew", "player")
        self.assertEqual(c.reserves.get("player", "qi").amount, 5)
        self.assertEqual(f.factor("dew", "player", "practise").amount, 2)
        with self.assertRaises(ValueError):
            f.dose("dew", "player")
        f.dose("dew", "player", risked=True)
        self.assertEqual(c.creation.batch("dew").remaining, 1)
        self.assertEqual(c.reserves.get("player", "qi").amount, 5)
        self.assertEqual(self.replay().fabrication.factor("dew", "player", "practise").amount, -2)
        with self.assertRaises(ValueError):
            c.endurance.require("player", "refine")
        c.advance(30)
        with self.assertRaises(ValueError):
            f.factor("dew", "player", "practise")

    def test_weapons_and_tools(self):
        c, f = self.c, self.f
        self.complete("lance", "weapon", action="parry", release=1)
        with self.assertRaises(ValueError):
            f.use("lance", "player", "parry", target="wire", result="held")
        c.reserves.recover("player", "qi", 1, reason="Rest")
        term = f.use("lance", "player", "parry", target="wire", result="held")
        self.assertEqual(term.amount, 2)
        self.assertEqual(c.reserves.get("player", "qi").amount, 0)
        self.assertEqual(c.creation.link("lance").charges, 14)
        self.complete("bellows", "tool", action="furnace")
        job = f.begin("pearl", "yard", "player", Recipe("pill", "Pearl", "Return qi"),
                      inputs={"reed": 1}, evidence="Steady", skill=2, material=3, tool="bellows")
        self.assertEqual(job.quality, 4)
        self.assertEqual(self.replay().creation.link("bellows").charges, 14)

    def test_study_then_demonstrate(self):
        c, f = self.c, self.f
        self.complete("step", "technique", accuracy=2, action="slip", release=1)
        self.assertNotIn("step", c.arts.repertoire("player"))
        lesson = f.study("trial", "step", "player", observation="Hooked foot", meaning="Turn in")
        c.advance(lesson.duration)
        with self.assertRaises(ValueError):
            f.demonstrate("trial", succeeded=True, evidence="Skipped the string")
        f.demonstrate("trial", succeeded=True, evidence="Skipped the string",
                      correction="Mirror the missing left foot")
        self.assertEqual(c.martial.mastery("player", "step"), "Novice")
        c.reserves.recover("player", "qi", 1, reason="Rest")
        c.arts.invoke("dodge", "step", "player", target="line", result="Crossed")
        self.assertEqual(self.replay().reserves.get("player", "qi").amount, 0)

    def test_failure_loses_input_and_time(self):
        job = self.f.begin("ash", "yard", "player", Recipe("pill", "Ash", "Clear", difficulty=5),
                           inputs={"reed": 2}, evidence="Choked fire", skill=1, material=1, heat=-2)
        self.c.advance(job.duration)
        self.assertEqual(self.f.finish("ash").state, "failed")
        self.assertEqual(self.replay().harvest.available("reed"), 18)
        with self.assertRaises(KeyError):
            self.c.creation.batch("ash")

    def test_spirit_fire_demands_actual_delivery(self):
        c, f = self.c, self.f
        c.husbandry.link("yard", reason="Survey")
        job = self.start("flame", "pill", fuel=1)
        c.advance(job.duration)
        data = c.dumps()
        with self.assertRaises(ValueError):
            f.finish("flame")
        self.assertEqual(data, c.dumps())
        c.husbandry.allocate("yard", {"furnace": 1}, reason="Open the inlet")
        c.advance(2)
        before = c.husbandry.available("yard", "furnace")
        f.finish("flame")
        self.assertEqual(self.replay().husbandry.available("yard", "furnace"), before - 1)

    def test_transfer_manual_and_respect_cost_and_access(self):
        c, f = self.c, self.f
        self.complete("diagram", "manual", action="brace")
        c.atlas.locate("carrier", "home", reason="At the teacher's door")
        c.economy.open("shop", "home", reason="Village fair")
        with self.assertRaises(ValueError):
            f.study("lesson", "diagram", "carrier", observation="Diagram", meaning="Shift left")
        f.sell("diagram", "carrier", "shop", reason="Defaced copy", price=5)
        lesson = f.study("lesson", "diagram", "carrier", observation="Diagram",
                         meaning="Shift left", fee=3)
        c.advance(lesson.duration)
        f.demonstrate("lesson", evidence="Lost footing", succeeded=False)
        self.assertNotIn("diagram", c.arts.repertoire("carrier"))
        self.assertEqual(self.replay().markets.balance("player"), 108)
