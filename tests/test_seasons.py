"""Turnings during paid time and the unpowered remainder of a wheel's run."""

from fractions import Fraction
import unittest

from living_wuxia import Chronicle, Turning, sustain_rate
from living_wuxia.seasons import wheel_of_seasons


def run_wheel(c, fallback=1):
    return sustain_rate(c, "fields", 10, body="sleeper", reserve="summer",
                        per_minute=1, fallback=fallback, reason="Tend the wheel.")


class WheelInterruptions(unittest.TestCase):
    def test_preflight_rejects_either_part_without_spending_or_changing_clocks(self):
        for charge, fallback, world, at in (
            (20, 1, "fields", 150),  # Fully funded
            (2, 1, "fields", 150),
            (2, 1, "fields", 200),   # Exhaustion, with eight minutes left
            (2, 1, "fields", 205),
            (2, 1, "coast", 9),
            (0, 1, "fields", 5),
            (2, 200, "fields", 1500),  # Faster after exhaustion
        ):
            with self.subTest(charge=charge, fallback=fallback, world=world, at=at):
                c = wheel_of_seasons(charge)
                c.intervals.schedule("rain", Turning(world, at, "Rain", "Close the wheel?"))
                before = c.dumps()
                with self.assertRaisesRegex(ValueError, "intervening event"):
                    run_wheel(c, fallback)
                self.assertEqual(c.dumps(), before)

    def test_nested_clocks_use_both_rates_and_allow_a_tie_at_the_end(self):
        c = wheel_of_seasons(2)
        c.change_rate("coast", Fraction(3, 2), "The tide turns.")
        c.add_world("barn", Fraction(1, 2), parent="fields", reading=6)
        c.add_world("loft", 3, parent="barn", reading=15)
        # The fields see 300 paid minutes and 12 more. The loft reaches 483.
        c.intervals.schedule("bird", Turning("loft", 482, "Sparrow", "Open the window?"))
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "intervening event"):
            run_wheel(c)
        self.assertEqual(c.dumps(), before)
        c.intervals.withdraw("bird", reason="The bird flew off.")
        c.intervals.schedule("bell", Turning("loft", 483, "Bell", "Begin work?"))
        c.intervals.schedule("rain", Turning("fields", 313, "Rain", "Close the wheel?"))
        self.assertEqual(run_wheel(c), 2)
        self.assertEqual((c.now, c.reading("fields"), c.reading("loft")), (10, 312, 483))
        self.assertEqual(c.intervals.due(), ("bell",))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_a_separate_run_cannot_take_time_from_a_delegated_activity(self):
        for charge in (0, 2, 20):
            with self.subTest(charge=charge):
                c = wheel_of_seasons(charge)
                c.people.set_state("sleeper", "active", reason="The retreat ended.")
                c.intervals.begin("watch", "sleeper", 15, activity="Watch the tide.",
                                  limits="Stay on shore.", interrupt_for="Rain")
                before = c.dumps()
                with self.assertRaisesRegex(ValueError, "current interval"):
                    run_wheel(c)
                self.assertEqual(c.dumps(), before)
