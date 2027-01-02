"""A finite intake, one sitting, and one reserve credit under an active method."""

from fractions import Fraction as F
from unittest import TestCase

from living_wuxia import Chapter, Chronicle, Reserve, Vein
from living_wuxia.method_refining import check_work, quote, refine
from living_wuxia.routines import Routine
from tests.test_pathcraft import art, learn, method
from tests.test_renewal_flow import bank


def school(rank=11, *, quality=3, absorb=0):
    c = bank(rank, full=True)
    if rank == 1:
        c.reserves.set("yu", "stamina", Reserve(100, 100, 10), reason="Rested")
    method(c, n=rank, quality=quality, modifiers={"absorption": absorb} if absorb else None)
    learn(c, "lake", chapter=rank)
    c.pathcraft.switch("yu", "lake", evidence="Closed loop")
    c.pathcraft.course("yard", "yu", "lake", chapter=rank)
    if rank > 1:
        c.reserves.spend("yu", {"qi": c.energy.profile("yu").outlet}, reason="Morning drill")
    return c


def finish(c, amount, course="yard"):
    return refine(c, "yu", "cup", amount, course=course, evidence="Ran a full cycle")


class RefiningTests(TestCase):
    def test_actual_vein_is_charged_once_and_work_never_awards_a_crossing(self):
        c, raw = school(), 720_000_000
        c.atlas.add_vein("tide", "pier", Vein(raw, raw, 0, raw))
        c.atlas.set_draw("tide", {"east": raw}, reason="Allocated")
        c.advance(1)
        c.reserves.from_vein("yu", "cup", "tide", "east", raw)
        before = c.dumps()
        plan = quote(c, "yu", "cup", raw)
        self.assertEqual((plan.minutes, plan.raw_per_second), (3, 4_000_000))
        self.assertGreater(plan.yielded, 0)
        self.assertLess(plan.yielded, raw)
        self.assertEqual(c.dumps(), before)
        c.advance(2)
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "uninterrupted"):
            finish(c, raw)
        self.assertEqual(c.dumps(), before)
        c.change_rate("sky", 2, reason="Fast water")
        c.advance(F(1, 2))
        prior = c.energy.profile("yu").amount
        row = finish(c, raw)
        self.assertEqual((row.delta, row.consumed, row.lot), (plan.yielded, raw, "cup"))
        self.assertEqual(c.energy.profile("yu").amount, prior + plan.yielded)
        self.assertEqual(c.reserves.remaining("yu", "cup"), 0)
        self.assertEqual(c.training.get("yard").spent, 3)
        self.assertEqual(c.training.get("yard").completed, ())
        self.assertEqual(c.progression.get("yu").rank, 11)
        after = c.dumps()
        with self.assertRaises(ValueError):
            c.reserves.from_vein("yu", "more", "tide", "east", 1)
        with self.assertRaises(ValueError):
            finish(c, 1)
        self.assertEqual(c.dumps(), after)
        self.assertEqual(Chronicle.loads(c.dumps(compact=True)).dumps(), after)

    def test_quality_affects_retention_and_absorption_changes_speed_once(self):
        plans = []
        for quality, absorb in ((1, 0), (5, 0), (3, 0), (3, 100)):
            c = school(quality=quality, absorb=absorb)
            c.reserves.intake("yu", "cup", 960_000_000, source="A measured stone")
            plans.append(quote(c, "yu", "cup", 960_000_000))
        low, high, ordinary, swift = plans
        self.assertLess(low.yielded, high.yielded)
        self.assertEqual(swift.yielded, ordinary.yielded)
        self.assertEqual((ordinary.minutes, swift.minutes), (4, 2))
        self.assertEqual(swift.raw_per_second, 2 * ordinary.raw_per_second)

    def test_no_innate_qi_at_realm_one_and_exact_fractions_through_realm_thirty(self):
        for rank in range(1, 31):
            with self.subTest(rank=rank):
                c = school(rank)
                c.reserves.intake("yu", "cup", F(1, 3), source="Trace")
                c.advance(1)
                if rank == 1:
                    before = c.dumps()
                    with self.assertRaisesRegex(ValueError, "circulation"):
                        finish(c, F(1, 3))
                    self.assertEqual(c.dumps(), before)
                    continue
                plan = quote(c, "yu", "cup", F(1, 3))
                change = finish(c, F(1, 3))
                self.assertEqual(change.delta, plan.conversion / 3)
                self.assertTrue(0 < change.delta < F(1, 3))
                self.assertEqual(c.reserves.remaining("yu", "cup"), 0)

    def test_oversized_batch_wrong_course_and_double_booking_make_no_changes(self):
        c = school()
        c.pathcraft.course("duplicate", "yu", "lake", chapter=11)
        c.training.begin("music", "yu", "Tune the bell")
        c.reserves.intake("yu", "cup", 10**12, source="Ancient stone")
        c.advance(4)
        before = c.dumps()
        for volume, course in ((1, "music"), (10**12, "yard"), (0, "yard")):
            with self.assertRaises(ValueError):
                finish(c, volume, course)
            self.assertEqual(c.dumps(), before)
        finish(c, 1)
        # Older unallocated hours cannot pay for two uses of the same recent sitting.
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "overlap"):
            finish(c, 1, "duplicate")
        self.assertEqual(c.dumps(), before)
        c.advance(1)
        finish(c, 1, "duplicate")
        self.assertEqual(c.reserves.remaining("yu", "cup"), 10**12 - 2)

    def test_changed_method_blocker_and_occupied_windows(self):
        c = school()
        c.reserves.intake("yu", "cup", 100, source="Chamber")
        c.advance(2)
        c.pathcraft.switch("yu", "lake", bridge="Reconnect", evidence="A fresh return")
        with self.assertRaisesRegex(ValueError, "uninterrupted"):
            finish(c, 1)
        c.training.block("yard", "Knot", cause="Twisted")
        c.advance(1)
        with self.assertRaisesRegex(ValueError, "unblocked"):
            finish(c, 1)
        c.training.resolve("yard", "Knot", reason="Unwound")
        with self.assertRaisesRegex(ValueError, "uninterrupted"):
            finish(c, 1)
        c.calendar.add("watch", Routine("sky", "Watch", 3, 1, participants=("yu",)))
        c.advance(1)
        with self.assertRaisesRegex(ValueError, "overlap"):
            check_work(c, "yu", "yard", 1)
        c.advance(1)
        c.pathcraft.practice("yu", "lake", chapter=11, level="Mastered",
                             evidence="Greater precision")
        with self.assertRaisesRegex(ValueError, "uninterrupted"):
            finish(c, 1)
        c.advance(1)
        finish(c, 1)

    def test_continuous_recovery_and_seals_cannot_supply_an_extra_sitting(self):
        c = school()
        c.reserves.intake("yu", "cup", 10**9, source="Chamber")
        c.renewal_flow.connect("yu", lot="cup", evidence="Seated recovery")
        c.advance(1)
        with self.assertRaisesRegex(ValueError, "disconnect"):
            finish(c, 1)
        c.renewal_flow.disconnect("yu", reason="Change method")
        with self.assertRaisesRegex(ValueError, "uninterrupted"):
            finish(c, 1)
        c.advance(1)
        c.progression.influence("chain", "yu", "seal", ("absorb",), source="Bell")
        with self.assertRaisesRegex(ValueError, "sealed"):
            finish(c, 1)
        c.advance(1)
        c.progression.end("chain", reason="Bell broken")
        with self.assertRaisesRegex(ValueError, "uninterrupted"):
            finish(c, 1)
        c.advance(1)
        finish(c, 1)

    def test_temporary_supports_and_withdrawn_arts_interrupt_the_sitting(self):
        c = bank(full=True)
        p = c.pathcraft
        art(c)
        learn(c, "hook")
        c.progression.influence("lamp", "yu", "aid", ("blue sight",), source="Lantern")
        p.method("light", "yu", "Using the Lamp", grade=24, tags=("sight",),
                 evidence="Rubbing", route="Lower field",
                 chapters=(Chapter(11, "Draw", "Steady", "Burn",
                                   requires=("blue sight",), techniques=("hook",)),))
        learn(c, "light", chapter=11)
        p.switch("yu", "light", evidence="Bright")
        p.course("yard", "yu", "light", chapter=11)
        c.reserves.intake("yu", "cup", 10, source="Dew")
        c.advance(1)
        c.arts.retire("yu", "hook", reason="Changed approach")
        with self.assertRaisesRegex(ValueError, "supporting technique"):
            finish(c, 1)
        c.arts.learn("yu", "hook", evidence="Recovered the exercise")
        with self.assertRaisesRegex(ValueError, "uninterrupted"):
            finish(c, 1)
        c.advance(1)
        c.progression.end("lamp", reason="Faded")
        with self.assertRaises(ValueError):
            finish(c, 1)
        c.advance(1)
        c.progression.influence("new", "yu", "aid", ("blue sight",), source="Fresh lantern")
        with self.assertRaisesRegex(ValueError, "uninterrupted"):
            finish(c, 1)
        c.advance(1)
        finish(c, 1)
        self.assertEqual(c.reserves.remaining("yu", "cup"), 9)
