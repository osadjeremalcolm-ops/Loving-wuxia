from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia import Chronicle, Count, Habitat, WORLD_TOTAL, estimate_inner_worlds
from living_wuxia.inner_trade import export, forecast, pick
from living_wuxia.six_harvests import (FARM, SEASON, fill_order, garden, mend_bank,
                                       six_harvests)


def project(c, key="hold"):
    return c.arts.invoke(key, "screen", "xu", target="Willowwake landing",
                         result="The ferry steps hold.")


class SixHarvestsTests(unittest.TestCase):
    def test_elapsed_lives_and_separate_cultivator_rolls(self):
        c = six_harvests()
        report = c.inner_worlds.report("garden", exterior="sky")
        self.assertEqual((report.pace, report.extent), ("exceptional", "within"))
        self.assertEqual(report.residents, Count(2400))
        island = c.inner_worlds.report("shoot", exterior="sky")
        self.assertEqual(island.survey.founder, "ya")
        self.assertEqual((island.rate, island.relative_rate), (2, 12))
        self.assertEqual(island.local_since_survey, 12 * SEASON)
        self.assertIsNone(island.residents)
        self.assertEqual(c.cosmos.ancestors("shoot"), ("garden", "sky"))
        self.assertFalse(c.cosmos.crossings("sky", "shoot", mode="body"))
        self.assertEqual(c.population.report("reed-sky").residents, Count(WORLD_TOTAL))
        self.assertEqual(estimate_inner_worlds(c.practitioners.current("gardens")).primary,
                         Count(1))
        self.assertEqual(c.longevity.exposure("lan").elapsed, 6 * SEASON)
        self.assertEqual(c.longevity.exposure("xu").elapsed, SEASON)
        self.assertEqual(c.reserves.get("xu", "qi").amount, 5)
        self.assertEqual(c.known("xu", "bank"), ())
        self.assertIn("roots", c.scenes.inspect(topic="bank"))

    def test_forecast_is_playable_and_both_decisions_survive(self):
        c = garden()
        initial = c.dumps()
        plan = forecast(c, FARM, "bough", SEASON)
        self.assertEqual((plan.cycles, plan.openings, plan.gross, plan.residents, plan.seed,
                          plan.surplus, plan.exported, plan.remaining),
                         (6, 4, 480, 300, 60, 120, 48, 72))
        self.assertEqual(c.dumps(), initial)
        c = six_harvests()
        sources = [f"moonwort @ {i * SEASON}" for i in range(1, 7)]
        self.assertEqual(sum(c.harvest.available(k) for k in sources), 84)
        self.assertEqual(sum(c.harvest.available(k) for k in sources
                             if c.harvest.lot(k).preparation), 64)
        self.assertIsNone(c.harvest.lot(sources[-1]).preparation)
        self.assertEqual(sum(c.harvest.balance(k).used for k in sources), 360)
        for decision in (fill_order, mend_bank):
            d = Chronicle.loads(c.dumps())
            decision(d)
            self.assertEqual(d.harvest.available(sources[-1]), 8)
            if decision is fill_order:
                self.assertEqual(d.harvest.receive("lift-4").quantity, 12)
                self.assertEqual(sum(d.harvest.available(k) for k in sources), plan.remaining)
                self.assertEqual(len(d.gates.history("bough")), 4)
            else:
                self.assertEqual(d.harvest.lot("bank-roots").holder, "ya")
                self.assertEqual(len(d.gates.history("bough")), 3)
            self.assertEqual(Chronicle.loads(d.dumps()).dumps(), d.dumps())
        self.assertEqual(c.harvest.available(sources[-1]), 20)

    def test_turning_down_wheel_changes_ripenings_but_leaves_passages_alone(self):
        c = garden()
        c.inner_worlds.retime("garden", 1, body="xu", function="turn the spring",
                              costs={"qi": 1}, support="The crews pin the wheel.")
        plan = forecast(c, FARM, "bough", SEASON)
        self.assertEqual((plan.cycles, plan.openings, plan.exported), (1, 4, 12))
        self.assertEqual(c.reserves.get("xu", "qi").amount, 4)

    def test_projecting_terrain_competes_with_freight_and_ends_at_closing(self):
        c = garden()
        before = c.dumps()
        with self.assertRaises(ValueError):
            project(c)
        self.assertEqual(c.dumps(), before)
        c = six_harvests()
        project(c)
        self.assertEqual(c.reserves.get("xu", "qi").amount, 3)
        self.assertTrue(c.arts.active("hold"))
        self.assertEqual(c.gates.preview("bough", "cargo", 11, unit="basket").entry, c.now)
        self.assertGreater(c.gates.preview("bough", "cargo", 12, unit="basket").entry, c.now)
        c.advance(1)
        self.assertFalse(c.arts.active("hold"))
        self.assertFalse(Chronicle.loads(c.dumps()).arts.active("hold"))

    def test_terrain_or_water_loss_interrupts_existing_work_until_recast(self):
        for damage in ("water", "land"):
            c = six_harvests()
            project(c)
            if damage == "water":
                c.interiors.habitat("beds", Habitat(), reason="The spring runs dry.")
            else:
                c.inner_worlds.survey("garden", 360, plots={"beds": Fraction(7, 100)},
                                      evidence="One hectare is under water.")
            self.assertFalse(c.arts.active("hold"))
            self.assertTrue(c.inner_worlds.missing("screen"))
            before = c.dumps()
            with self.assertRaises(ValueError):
                project(c, "second")
            self.assertEqual(c.dumps(), before)
            c.interiors.habitat("beds", Habitat(conditions=("spring water",)),
                                reason="The wheel turns.")
            c.inner_worlds.survey("garden", 360, plots={"beds": Fraction(8, 100)},
                                  evidence="The bed has been restored.")
            self.assertFalse(c.arts.active("hold"))
            project(c, "second")
            d = Chronicle.loads(c.dumps())
            self.assertFalse(d.arts.active("hold"))
            self.assertTrue(d.arts.active("second"))
            self.assertEqual(d.dumps(), c.dumps())

    def test_binding_requires_a_real_footprint_and_replays_under_checks(self):
        c = garden()
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.inner_worlds.bind("screen", 1, evidence="A second attempt")
        self.assertEqual(c.dumps(), before)
        data = json.loads(before)
        event = next(e for e in data["events"] if e[:2] == ["inner", "bind"])
        event[3] = "1"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_measured_plantings_survive_a_handover_and_cannot_share_the_same_ground(self):
        c = Chronicle.loads(garden().dumps())
        self.assertEqual(c.inner_worlds.farm("moonwort"), FARM)
        before = c.dumps()
        for other in (FARM, replace(FARM, key="second"), replace(FARM, km2_per_bed=None)):
            with self.assertRaises(ValueError):
                c.inner_worlds.plant(other, evidence="A second claim")
        with self.assertRaises(ValueError):
            forecast(c, replace(FARM, residents=0), "bough", SEASON)
        self.assertEqual(c.dumps(), before)
        c.advance(SEASON // 6)
        source = pick(c, FARM, evidence="The first cutting")
        c.inner_worlds.uproot("moonwort", evidence="The gardeners change the crop.")
        new = replace(FARM, key="rice", crop=replace(FARM.crop, name="Rice",
                      weight=Fraction(3, 2), shelf_life=SEASON))
        c.inner_worlds.plant(new, evidence="The next season belongs to rice.")
        d = Chronicle.loads(c.dumps())
        self.assertEqual(d.inner_worlds.farm("rice"), new)
        self.assertEqual(d.dumps(), c.dumps())
        with self.assertRaises(ValueError):
            forecast(d, FARM, "bough", SEASON)
        d.advance(SEASON // 4 - d.now)
        export(d, FARM, source, "old-crop", 12, gate="bough", recipient="min",
               evidence="Last year's stock")
        self.assertEqual(d.harvest.receive("old-crop").quantity, 12)
