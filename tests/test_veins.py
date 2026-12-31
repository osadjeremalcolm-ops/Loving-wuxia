"""Local resource accounting for a spirit vein under simultaneous demands."""

from dataclasses import FrozenInstanceError
from fractions import Fraction
from itertools import product
import unittest

from living_wuxia.veins import Vein, VeinFlow


class VeinTests(unittest.TestCase):
    def test_teacup_hollow_shared_draw_depletes_the_seam(self):
        seam = Vein(reserve=8, capacity=10, renewal=2, outlet=9)
        self.assertEqual(seam.advance(6, {"floor": 2}).vein, seam)
        result = seam.advance(6, {"floor": 2, "baths": 4})
        self.assertIsInstance(result, VeinFlow)
        self.assertEqual(result.shortage_at, 2)
        self.assertEqual(result.delivered, {"floor": Fraction(20, 3), "baths": Fraction(40, 3)})
        self.assertEqual(result.vein, Vein(0, 10, 2, 9))
        self.assertEqual(result.overflow, 0)
        self.assertEqual(result.vein.advance(6, {}).vein.reserve, 10)

    def test_outlet_can_limit_delivery_even_while_overflowing(self):
        seam = Vein(3, 5, 10, 4)
        result = seam.advance(3, {"east": 7, "west": 1, "idle": 0})
        self.assertEqual(result.shortage_at, 0)
        self.assertEqual(result.delivered, {"east": Fraction(21, 2), "west": Fraction(3, 2), "idle": 0})
        self.assertEqual(result.overflow, 16)
        self.assertEqual(result.vein.reserve, 5)

    def test_renewal_flows_through_zero_storage(self):
        seam = Vein(0, 0, 3, 5)
        self.assertEqual(seam.advance(2, {"pit": 2}), (seam, {"pit": 4}, 2, None))
        self.assertEqual(seam.advance(2, {"pit": 4}), (seam, {"pit": 6}, 0, 0))
        self.assertEqual(seam.advance(2, {"pit": 3}), (seam, {"pit": 6}, 0, None))

    def test_closed_outlet_and_unused_vein(self):
        seam = Vein(0, 3, 2, 0)
        self.assertEqual(seam.advance(4, {"pit": 7}), (Vein(3, 3, 2, 0), {"pit": 0}, 5, 0))
        self.assertEqual(seam.advance(4, {}), (Vein(3, 3, 2, 0), {}, 5, None))
        self.assertEqual(seam.advance(1, {"pit": 0}), (Vein(2, 3, 2, 0), {"pit": 0}, 0, None))
        self.assertEqual(seam.advance(0, {"pit": 7}), (seam, {"pit": 0}, 0, None))

    def test_depletion_exactly_at_end_and_first_instant_after(self):
        seam = Vein(Fraction(2, 7), 1, Fraction(1, 3), 1)
        end = Fraction(3, 7)
        served = seam.advance(end, {"a": 1})
        self.assertEqual(served.delivered["a"], end)
        self.assertIsNone(served.shortage_at)
        self.assertEqual(served.vein.reserve, 0)
        tiny = Fraction(1, 10**30)
        self.assertEqual(served.vein.advance(tiny, {"a": 1}).shortage_at, 0)
        longer = seam.advance(end + tiny, {"a": 1})
        self.assertEqual(longer.shortage_at, end)
        self.assertEqual(longer.delivered["a"], end + tiny / 3)

    def test_immutable_exact_results_and_order_independence(self):
        seam = Vein(2, 5, 0, 1)
        demands = {"b": 3, "a": 6}
        result = seam.advance(5, demands)
        self.assertEqual(result, seam.advance(5, dict(reversed(demands.items()))))
        demands.clear()
        self.assertEqual(result.delivered, {"a": Fraction(4, 3), "b": Fraction(2, 3)})
        for value in (seam.reserve, seam.capacity, seam.renewal, seam.outlet,
                      result.overflow, result.shortage_at, *result.delivered.values()):
            self.assertIsInstance(value, Fraction)
        with self.assertRaises(TypeError):
            result.delivered["b"] = 10
        with self.assertRaises(FrozenInstanceError):
            result.vein.reserve = 4
        self.assertEqual(seam.reserve, 2)

    def test_conservation_and_split_invariance(self):
        demands = {"a": Fraction(2, 3), "b": Fraction(4, 3)}
        span = Fraction(7, 2)
        for reserve, renewal, outlet in product((0, 1, 3), (0, 1, 2, 5), (0, 1, 2, 3)):
            seam = Vein(reserve, 3, renewal, outlet)
            whole = seam.advance(span, demands)
            with self.subTest(seam=seam):
                total = sum(whole.delivered.values())
                self.assertEqual(reserve + renewal * span,
                                 whole.vein.reserve + whole.overflow + total)
                self.assertLessEqual(total, outlet * span)
                self.assertEqual(whole.delivered["a"] * 2, whole.delivered["b"])
                self.assertEqual(whole.shortage_at is None, total == 2 * span)
                for cut in (0, Fraction(1, 3), 1, 3, span):
                    first = seam.advance(cut, demands)
                    last = first.vein.advance(span - cut, demands)
                    self.assertEqual(whole.vein, last.vein)
                    self.assertEqual(whole.overflow, first.overflow + last.overflow)
                    for key in demands:
                        self.assertEqual(whole.delivered[key],
                                         first.delivered[key] + last.delivered[key])
                    when = first.shortage_at
                    if when is None and last.shortage_at is not None:
                        when = cut + last.shortage_at
                    self.assertEqual(whole.shortage_at, when)

    def test_input_validation_even_at_zero_duration(self):
        with self.assertRaises(ValueError):
            Vein(2, 1, 1, 1)
        seam = Vein(0, 1, 1, 1)
        for bad in (True, False, 1.0, "2", None, -1, Fraction(-1, 5)):
            error = ValueError if type(bad) in (int, Fraction) else TypeError
            for field in ("reserve", "capacity", "renewal", "outlet"):
                fields = dict(reserve=0, capacity=1, renewal=1, outlet=1)
                fields[field] = bad
                with self.subTest(field=field, bad=bad), self.assertRaises(error):
                    Vein(**fields)
            with self.assertRaises(error):
                seam.advance(bad, {})
            with self.assertRaises(error):
                seam.advance(0, {"pit": bad})
        with self.assertRaises(TypeError):
            seam.advance(0, [("pit", 2)])
        with self.assertRaises(TypeError):
            seam.advance(0, {5: 1})
        with self.assertRaises(ValueError):
            seam.advance(0, {" ": 1})
