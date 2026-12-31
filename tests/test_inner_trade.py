"""Scale VII. A crop has to ripen, be divided, cross and be collected."""

from dataclasses import replace
from fractions import Fraction
import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.gates import Gate
from living_wuxia.inner_trade import InnerFarm, export, forecast, pick
from living_wuxia.interiors import Habitat
from living_wuxia.moon_pears import moon_pears
from living_wuxia.routes import Passage


class InnerTradeTest(unittest.TestCase):
    def setUp(self):
        self.c = c = moon_pears()
        c.change_rate("spring", 6, "The root spirits have unblocked the spring")
        crop = replace(c.harvest.crop("pears"), name="Winter rice", per_bed=10,
                       owed="Fifty for the village and ten for planting", shelf_life=None)
        self.farm = InnerFarm("rice", crop, 120, 50, 10)
        self.lift("grain", first_opening=30, period=30, opening_duration=1)

    def lift(self, key, *, capacity=12, unit="basket", **times):
        self.c.link(key, Passage("spring", "sky", **times))
        self.c.gates.open(key, Gate("orchard", "quay", ("cargo",), capacity, unit),
                          reason="The families leased a separate lift")

    def test_six_harvests_four_lifts_and_a_replay(self):
        c, f = self.c, self.farm
        before = c.dumps()
        plan = forecast(c, f, "grain", 120)
        self.assertEqual((plan.ratio, plan.cycles, plan.gross, plan.residents, plan.seed),
                         (6, 6, 480, 300, 60))
        self.assertEqual((plan.surplus, plan.openings, plan.exported, plan.remaining),
                         (120, 4, 48, 72))
        self.assertEqual(before, c.dumps())
        stock = []
        for minute in (20, 30, 40, 60, 80, 90, 100, 120):
            c.advance(minute - c.now)
            if not minute % 20:
                lot = pick(c, f, evidence="Bei and Yi count the sealed baskets",
                           resident_keeper="aunt", seed_keeper="root")
                stock.append(lot)
                self.assertEqual(c.harvest.lot(lot + " residents").holder, "aunt")
                self.assertEqual(c.harvest.lot(lot + " seed").quantity, 10)
            if not minute % 30:
                key = f"lift {minute}"
                export(c, f, stock[-1], key, 12, gate="grain", recipient="buyer",
                       evidence="Yi countersigns the loading list")
                self.assertEqual(c.harvest.receive(key).quantity, 12)
        self.assertEqual(sum(c.harvest.available(lot) for lot in stock), plan.remaining)
        self.assertEqual(sum(c.harvest.balance(lot).total for lot in stock), plan.gross)
        self.assertFalse(c.known("tang", "rice"))
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(c.dumps(), restored.dumps())
        with self.assertRaises(ValueError):
            pick(restored, f, evidence="Try to count the same picking twice")
        self.assertEqual(c.dumps(), restored.dumps())

    def test_no_backfill_and_no_pick_without_a_real_site_or_local_custody(self):
        c, f = self.c, self.farm
        with self.assertRaises(ValueError):
            pick(c, f, evidence="Still flowering")
        c.advance(20 * 10**16)
        before = c.dumps()
        outside = replace(f, crop=replace(f.crop, place="quay", holder="buyer"))
        with self.assertRaises(KeyError):
            pick(c, outside, evidence="The quay is outside")
        wet = replace(f, needs=("flowing water",), laws=("returning rain",))
        with self.assertRaises(ValueError):
            forecast(c, wet, "grain", 120)
        with self.assertRaises(ValueError):
            pick(c, wet, evidence="The spring went dry")
        with self.assertRaises(ValueError):
            pick(c, f, evidence="The keeper is outside", seed_keeper="buyer")
        with self.assertRaises(ValueError):
            pick(c, f, evidence=" ")
        self.assertEqual(before, c.dumps())
        c.interiors.habitat("orchard", Habitat(("flowing water",), ("returning rain",)),
                            reason="The roots have opened the channel")
        lot = pick(c, wet, evidence="This morning's count")
        self.assertEqual(c.harvest.available(lot), 20)
        self.assertEqual(forecast(c, wet, "grain", 120).cycles, 6)

    def test_failed_exports_leave_local_shares_and_spent_stock_untouched(self):
        c, f = self.c, self.farm
        c.advance(20)
        lot = pick(c, f, evidence="The granary seals are intact")

        def send(source, key="load", quantity=12, **options):
            export(c, f, source, key, quantity, gate="grain", recipient="buyer",
                   evidence="The keeper releases this surplus", **options)

        before = c.dumps()
        with self.assertRaises(ValueError):
            send(lot)
        self.assertEqual(c.dumps(), before)
        c.advance(10)
        before = c.dumps()
        for source in (lot + " seed", lot + " residents"):
            with self.assertRaises(ValueError):
                send(source, quantity=1)
        self.assertEqual(c.dumps(), before)
        send(lot, loss=2)
        self.assertEqual(c.harvest.receive("load").quantity, 10)
        self.assertEqual(c.harvest.balance(lot).lost, 2)
        c.advance(30)
        before = c.dumps()
        with self.assertRaises(ValueError):
            send(lot, key="double", quantity=9)
        with self.assertRaises(ValueError):
            c.harvest.receive("load")
        self.assertEqual(c.dumps(), before)

    def test_early_windows_cannot_ship_late_crops_or_reuse_taken_space(self):
        c, f = self.c, self.farm
        self.lift("early", first_opening=0, period=2, opening_duration=1)
        self.assertEqual(forecast(c, f, "early", 20).exported, 12)
        self.lift("closed-at-ripening", opening_duration=20, capacity=None)
        self.assertEqual(forecast(c, f, "closed-at-ripening", 120).exported, 0)
        self.lift("shared", opening_duration=30)
        c.gates.transfer("shared", 5, unit="basket", cargo="Winter cloth", reason="Prior order")
        self.assertEqual(forecast(c, f, "shared", 120).exported, 7)
        self.lift("wrong-unit", unit="box")
        self.assertEqual(forecast(c, f, "wrong-unit", 120).exported, 0)
        c.gates.close("grain", reason="Winter repairs")
        self.assertEqual(forecast(c, f, "grain", 120).openings, 0)

    def test_ripe_on_the_local_clock_fresh_on_arrival(self):
        c, f = self.c, self.farm
        fresh = replace(f, crop=replace(f.crop, shelf_life=60))
        self.lift("slow", first_opening=30, period=30, opening_duration=1, transit_duration=1)
        # Ripenings at 20 and 80 expire at 30 and 90. The last lift lands at 121.
        self.assertEqual(forecast(c, fresh, "slow", 120).exported, 12)
        brief = replace(f, crop=replace(f.crop, shelf_life=1))
        self.assertEqual(forecast(c, brief, "slow", 120).exported, 0)
        self.assertEqual(forecast(c, fresh, "slow", 121).exported, 24)
        self.assertEqual(forecast(c, fresh, "slow", 120 * 10**12 + 1).exported, 24 * 10**12)
        c.advance(10)
        c.change_rate("sky", 2, "The coastal clock runs fast")
        c.change_rate("spring", Fraction(3, 2), "The wheel slips")
        self.assertEqual(forecast(c, f, "grain", 40).cycles, 1)
        self.assertEqual(forecast(c, f, "grain", Fraction(399, 10)).cycles, 0)
        c.advance(20)
        self.assertEqual(c.harvest.lot(pick(c, f, evidence="Now ripe")).quantity, 20)

    def test_competing_calendars_and_unsustainable_counts(self):
        c, f = self.c, self.farm
        self.lift("shift", first_opening=20, period=30, opening_duration=1, capacity=30)
        # At 20 and 50 each lift finds only one batch. At 80 the queue starts.
        self.assertEqual(forecast(c, f, "shift", 110).exported, 100)
        self.assertEqual(forecast(c, f, "shift", 120 * 10**18).exported, 120 * 10**18 - 20)
        for changes in (dict(residents=71), dict(seed=True), dict(season=0),
                        dict(first_local=-1), dict(km2_per_bed=0.1)):
            with self.assertRaises((ValueError, TypeError)):
                replace(f, **changes)
        self.assertEqual(forecast(c, replace(f, seed=30), "grain", 120).exported, 0)
