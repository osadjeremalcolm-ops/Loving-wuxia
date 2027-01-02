"""A working slot belongs to one actual bank for the duration of a project."""

from dataclasses import replace
import unittest

from living_wuxia import Chronicle, Crop, Installation
from living_wuxia.architecture import Plan
from living_wuxia.fabrication import Recipe
from tests.test_spiritual_resources import port


class WingFabricationTests(unittest.TestCase):
    def setUp(self):
        self.c = c = port()
        self.f = c.fabrication
        c.estates.establish("hall", "yu", "pier", buildings=(Installation("furnace", 1, 5),))
        c.architecture.district("hall", area=500, load=500, terrain=("cloud",),
                                 rights="Guild site", evidence="Deed")
        self.plan = Plan("High kiln", "furnace", 1, 25, 2, 10, (("floor", "tile", 1),))
        c.harvest.reap("reed", Crop("Dew", "pearls", "pier", "yu", 1, 20,
                                     "yu", "yu", "yu", "No claim", "Own crop"))

    def add(self, key="east", **changes):
        self.c.architecture.survey(key, "hall", replace(self.plan, **changes),
                                   condition=100, evidence="Raised after survey")

    def start(self, key, who, grade=7):
        return self.f.begin(key, "hall", who, Recipe("pill", key, "Hearing", grade=grade),
                            inputs={"reed": 1}, skill=5, material=5, evidence="Fire lit")

    def reject(self, method, *args):
        before = self.c.dumps()
        with self.assertRaises(ValueError):
            method(*args)
        self.assertEqual(self.c.dumps(), before)

    def replay(self):
        copy = Chronicle.loads(self.c.dumps())
        self.assertEqual(self.c.dumps(), copy.dumps())
        return copy

    def test_high_grade_cannot_borrow_better_quality_or_use_low_grade_fallback(self):
        self.add()
        c, f = self.c, self.f
        first = self.start("cloud", "yu")
        self.assertEqual((first.bank, first.bench_quality, first.quality), ("@wing/east", 2, 4))
        self.reject(self.start, "sun", "mei")
        second = self.start("sun", "mei", 1)
        self.assertEqual((second.bank, second.bench_quality), ("furnace", 5))
        self.assertEqual(f._vacant("hall", "furnace"), 0)
        c.advance(max(first.duration, second.duration))
        f.finish("cloud")
        self.assertEqual(c.estates._unit("hall", "furnace").condition, 100)
        self.assertEqual(c.architecture.status("east").condition, 99)
        f.finish("sun")
        self.assertEqual(self.replay().estates._unit("hall", "furnace").condition, 99)

    def test_damage_cannot_transfer_an_active_firing_to_another_free_bank(self):
        self.add()
        c, f = self.c, self.f
        job = self.start("mist", "yu")
        self.add("better", quality=5)
        c.advance(job.duration)
        c.architecture.damage("east", 55, evidence="Crack")
        self.reject(f.finish, "mist")
        self.assertEqual(f._vacant("hall", "furnace"), 2)
        f.abandon("mist", reason="Cold ashes")
        self.assertEqual(self.replay().fabrication._vacant("hall", "furnace"), 3)

    def test_closed_bank_reserves_its_own_slots_on_reopening(self):
        self.add(slots=2)
        c, f = self.c, self.f
        a = self.start("mist", "yu")
        b = self.start("wind", "mei")
        self.assertEqual((a.slot, b.slot), (0, 1))
        c.advance(max(a.duration, b.duration))
        c.architecture.operate("east", by="yu", closed="Smoke", evidence="Shift fled")
        self.assertEqual(f._vacant("hall", "furnace"), 1)
        self.reject(f.finish, "mist")
        c.architecture.operate("east", by="yu", evidence="Safe again")
        self.assertEqual(f._vacant("hall", "furnace"), 1)
        f.finish("mist")
        # Wear reduced this two-slot bank to one. The other job lost its own slot.
        self.reject(f.finish, "wind")
        self.assertEqual(self.replay().fabrication.inspect("wind").slot, 1)

    def test_named_only_workshop_wears_without_a_matching_legacy_service(self):
        self.add(service="forge", quality=5)
        f = self.f
        job = f.begin("blade", "hall", "yu", Recipe("weapon", "Blade", "Strike"),
                      inputs={"reed": 1}, skill=3, evidence="Mounted")
        self.c.advance(job.duration)
        f.finish("blade")
        self.assertEqual(self.replay().architecture.status("east").condition, 99)


if __name__ == "__main__":
    unittest.main()
