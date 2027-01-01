"""Scale VII. Measured land, nested clocks and the people able to change them."""

from dataclasses import replace
from fractions import Fraction as F
import json
import unittest

from living_wuxia import (Body, Chronicle, Count, Demonstration, Injury, Interior, LOCAL_CLUSTER,
                          Pace, Person, Place, Reserve, WorldProfile)
from living_wuxia.inner_trade import forecast, pick
from living_wuxia.six_harvests import FARM, SEASON, garden


class InnerWorldTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky")
        c.cosmos.reed_sky("sky")
        c.atlas.add_place("mill", Place("sky", "Mill"))
        self.keeper("mei", 8)
        self.found("lake", "mei")
        self.worlds = c.inner_worlds

    def keeper(self, who, rank, place="mill"):
        c = self.c
        c.people.add_person(who, Person(who), Body("Spirit" if place != "mill" else "Human"),
                            place=place)
        c.progression.establish(who, rank, basis="The wheel turns", functions=("wind",))
        c.reserves.set(who, "qi", Reserve(8, 8, 3), reason="Full spring")

    def found(self, world, founder, parent="sky", reading=0):
        c = self.c
        c.add_world(world, parent=parent, reading=reading)
        c.atlas.add_place(world, Place(world, "Water's edge"))
        c.interiors.found(world, Interior(world, "Stone wall", "Rain wheel"),
                          founder=founder, reason="First rain")
        c.cosmos.chart(world, WorldProfile(world, "Spring", "Rain wheel"),
                       parent=parent, reason="A new shore")

    def wind(self, world, rate, body="mei", **kw):
        args = dict(function="wind", costs={"qi": 1}, support="The mill feeds the wheel")
        self.worlds.retime(world, rate, body=body, **{**args, **kw})

    def reject(self, action, *args, **kw):
        before = self.c.dumps()
        with self.assertRaises((ValueError, KeyError, TypeError)):
            action(*args, **kw)
        self.assertEqual(self.c.dumps(), before)

    def replay(self):
        raw = self.c.dumps()
        copy = Chronicle.loads(raw)
        self.assertEqual(copy.dumps(), raw)
        return copy

    def test_borrowed_working_and_seed_require_a_lasting_sixth_realm(self):
        c, w = self.c, self.worlds
        self.keeper("lin", 5)
        self.found("well", "lin")
        c.progression.influence("loan", "lin", "aid", ("hold the well",), source="Mei")
        self.reject(w.survey, "sky", 1, evidence="Only a clock and a map")
        self.reject(w.survey, "well", 1, evidence="Borrowed")
        self.reject(self.wind, "well", 2, "lin")
        self.assertEqual(json.loads(c.dumps())["format"], "lw-18")
        c.progression.offer("rain", "lin", "Water rises", kind="natural")
        c.progression.resolve("rain", "success", Demonstration(
            "Walls stay after Mei leaves", "Lin", "independent", retained="Stone basin"),
            changes="Water stays between storms")
        first = w.survey("well", F(1, 10_000), evidence="Ten metres each side")
        self.assertEqual((first.rank, first.plots, first.free_km2), (6, (), F(1, 10_000)))
        self.assertEqual(w.plot("well", "well"), 0)
        report = self.replay().inner_worlds.report("well", exterior="sky")
        self.assertEqual(report.extent, "within")
        self.assertIsNone(report.residents)
        self.assertFalse(c.known("mei"))

    def test_exact_plots_carry_forward_until_explicit_redistribution(self):
        c, w = self.c, self.worlds
        c.atlas.add_place("dock", Place("lake", "Dock"))
        for area in (0, -1, True, 0.25):
            self.reject(w.survey, "lake", area, evidence="Unusable measurement")
        first = w.survey("lake", 1, plots={"lake": F(2, 3), "dock": F(1, 3)}, evidence="Low tide")
        self.assertEqual(first.free_km2, 0)
        for plots in (None, [], {"mill": 1}, {"dock": 0}, {"lake": F(1, 2), " lake ": F(1, 4)},
                      {"dock": True}, {"dock": 0.25}, {"dock": F(1, 2), "lake": F(1, 2)}):
            with self.subTest(plots=plots):
                self.reject(w.survey, "lake", F(3, 4), plots=plots, evidence="High tide")
        self.assertEqual(w.history("lake"), (first,))
        c.advance(4)
        second = w.survey("lake", 2, evidence="New breakwater")
        self.assertEqual((second.plots, second.free_km2, second.local), (first.plots, 1, 4))
        third = w.survey("lake", F(2, 3), plots={"lake": F(2, 3)}, evidence="Dock lost")
        self.assertEqual(w.plot("lake", "dock"), 0)
        cleared = w.survey("lake", 1, plots={}, evidence="Return to open water")
        self.assertEqual(cleared.free_km2, 1)
        self.assertEqual(self.replay().inner_worlds.history("lake"), (first, second, third, cleared))

    def test_a_farm_needs_land_on_its_own_site_at_the_time_of_picking(self):
        c = garden()
        w = c.inner_worlds
        self.assertEqual(w.report("garden", exterior="sky").residents, Count(2400))
        self.assertEqual(w.plot("garden", "beds"), FARM.km2_per_bed * FARM.crop.beds)
        self.assertEqual(forecast(c, FARM, "bough", SEASON).cycles, 6)
        c.advance(SEASON // 6)
        w.survey("garden", 360, plots={"beds": F(79, 1000)}, evidence="A bank caves in")
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "plot"):
            forecast(c, FARM, "bough", SEASON)
        with self.assertRaisesRegex(ValueError, "plot"):
            pick(c, FARM, evidence="Counted")
        self.assertEqual(c.dumps(), before)
        w.survey("garden", 360, plots={"beds": F(8, 100)}, evidence="Upper bed added")
        self.assertTrue(pick(c, FARM, evidence="Eight beds confirmed"))

    def test_a_second_creation_keeps_its_own_basis_after_release_and_resurvey(self):
        c, w = self.c, self.worlds
        self.found("pool", "mei")
        w.survey("lake", 100, evidence="Lake register")
        c.interiors.release("lake", support="Stored rain", reason="Loose key")
        self.reject(w.survey, "pool", 100, evidence="Double entry")
        self.reject(w.survey, "pool", 100, branch=" ", evidence="Missing support")
        first = w.survey("pool", 100, branch="Independent wheel", evidence="New wheel")
        second = w.survey("pool", 200, evidence="Flood")
        self.reject(w.survey, "pool", 200, branch="Rewritten", evidence="Correction")
        self.assertEqual(first.branch, second.branch)
        self.assertEqual(self.replay().inner_worlds.history("pool"), (first, second))
        self.assertEqual(w.get("lake").area_km2, 100)

    def test_comparisons_do_not_cap_a_demonstrated_reach_or_guarantee_one(self):
        c, w = self.c, self.worlds
        w.survey("lake", 100_001, evidence="Second shore reached")
        self.wind("lake", 11)
        report = w.report("lake", exterior="sky")
        self.assertEqual((report.extent, report.pace), ("above", "above"))
        self.keeper("rong", 17)
        self.found("drop", "rong")
        w.survey("drop", 1, evidence="Only a drop survived")
        small = self.replay().inner_worlds.report("drop", exterior="sky")
        self.assertEqual((small.extent, small.pace), ("individual", "individual"))
        self.assertEqual((small.survey.area_km2, small.rate, small.residents), (1, 1, None))

    def test_nested_rates_multiply_from_the_change_only(self):
        c, w = self.c, self.worlds
        self.keeper("yun", 8)
        self.found("pool", "yun", parent="lake", reading=5)
        w.survey("lake", 100, evidence="Lake")
        w.survey("pool", 101, evidence="Pool")
        self.wind("lake", 3)
        self.wind("pool", 10, "yun")
        c.advance(4)
        first = w.report("pool", exterior="sky")
        self.assertEqual((first.parent_clock, first.rate, first.relative_rate), ("lake", 10, 30))
        self.assertEqual((first.pace, first.local_since_survey), ("exceptional", 120))
        self.assertEqual(w.report("pool", exterior="lake").relative_rate, 10)
        self.assertEqual(w.report("lake", exterior="sky").pace, "within")
        self.wind("lake", F(1, 2))
        self.assertEqual((c.now, c.reading("lake"), c.reading("pool")), (4, 12, 125))
        c.advance(2)
        self.assertEqual((c.reading("lake"), c.reading("pool")), (13, 135))
        later = self.replay().inner_worlds.report("pool", exterior="sky")
        self.assertEqual((later.relative_rate, later.local_since_survey), (5, 130))
        self.assertEqual(w.report("lake", exterior="sky").pace, "below")

    def test_loss_of_parent_and_independent_placement_keep_the_original_clock(self):
        c, w = self.c, self.worlds
        self.keeper("yun", 8)
        self.found("pool", "yun", parent="lake")
        origin = w.survey("pool", 200, evidence="Pool register")
        c.interiors.destroy("lake", survivors=(), losses=("Wheel",),
                            effects=("No more rain",), reason="Breach")
        self.assertTrue(c.interiors.active("pool"))
        self.assertFalse(w.report("pool", exterior="sky").supported)
        self.reject(w.survey, "pool", 100, evidence="Unconfirmed")
        self.reject(self.wind, "pool", 2, "yun")
        self.assertEqual(c.reserves.get("yun", "qi").amount, 8)
        c.interiors.release("pool", support="New well", reason="Keep the water")
        self.assertFalse(c.cosmos.supported("pool"))
        c.cosmos.revise("pool", replace(c.cosmos.get("pool").profile, support="New well"),
                        cluster=LOCAL_CLUSTER, reason="Independent spring")
        self.assertIn("pool", c.cosmos.members(LOCAL_CLUSTER))
        restored = w.survey("pool", 201, evidence="New spring")
        self.reject(self.wind, "pool", 2, "yun")
        report = self.replay().inner_worlds.report("pool", exterior="sky")
        self.assertEqual((report.supported, report.parent_clock), (True, "lake"))
        self.assertEqual(w.history("pool"), (origin, restored))
        c.interiors.destroy("pool", survivors=(), losses=("Well",), effects=("Dry",), reason="Dust")
        self.reject(w.survey, "pool", 1, evidence="Ruins")
        self.assertFalse(self.replay().inner_worlds.report("pool", exterior="sky").supported)

    def test_only_dependent_lifting_and_continuous_effort_need_their_support(self):
        c = self.c
        self.found("pool", "mei", parent="lake")
        self.keeper("yun", 8, "pool")
        c.power.calibrate("lift", "yun", "reinforced", function="wind",
                          costs={"qi": 1}, basis="The wheel lifted a cart", support_world="pool")
        c.power.calibrate("hands", "yun", "lift", basis="Yun can carry a bucket unaided")
        c.interiors.destroy("lake", survivors=(), losses=("Wheel",),
                            effects=("No more rain",), reason="Breach")
        self.assertTrue(c.interiors.active("pool"))
        self.assertFalse(c.cosmos.supported("pool"))
        self.reject(c.power.exert, "cart", "lift", 5, result="Moved")
        c.power.exert("bucket", "hands", 2, result="Carried water to the shelter")
        c.intervals.begin("work", "mei", 1, activity="Wind", limits="One turn",
                          interrupt_for="A break in the wheel")
        pace = Pace("yun", "qi", per=1, draw=1, uses=("wind",), support_world="pool")
        self.reject(c.endurance.step, "turn", pace, reason="Wind")
        self.assertTrue(c.endurance.preview(Pace("yun", "qi", 1, draw=1)).boundary.duration)
        self.assertEqual(c.reserves.get("yun", "qi").amount, 8)
        self.assertEqual(c.now, 0)
        c.cosmos.revise("pool", c.cosmos.get("pool").profile, parent="sky", reason="New rain")
        c.endurance.step("turn", pace, reason="Wind")
        c.intervals.end("The cart moves.")
        c.power.exert("cart", "lift", 5, result="Moved")
        self.assertEqual(self.replay().reserves.get("yun", "qi").amount, 6)

    def test_keeper_stranded_inside_a_different_unsupported_world(self):
        c, w = self.c, self.worlds
        self.found("pool", "mei", parent="lake")
        self.keeper("yun", 8, "pool")
        self.found("stream", "yun")
        w.survey("stream", 200, evidence="Spring map")
        c.interiors.destroy("lake", survivors=(), losses=("Wheel",),
                            effects=("No more rain",), reason="Breach")
        self.assertTrue(c.cosmos.supported("stream"))
        self.assertFalse(c.cosmos.supported("pool"))
        self.reject(self.wind, "stream", 2, "yun")
        self.assertEqual(c.reserves.get("yun", "qi").amount, 8)
        c.cosmos.revise("pool", c.cosmos.get("pool").profile, parent="sky", reason="New rain")
        self.wind("stream", 2, "yun")
        self.assertEqual(self.replay().ratio("sky", "stream"), 2)

    def test_spirit_needs_a_local_body_and_succession_changes_authority(self):
        c, w = self.c, self.worlds
        self.keeper("moon", 9, "lake")
        self.keeper("heir", 6)
        w.survey("lake", 120, evidence="Measured by Mei")
        self.reject(self.wind, "lake", 2, "moon")
        profile = replace(c.interiors.get("lake").profile, spirits=("moon", "heir"))
        c.interiors.revise("lake", profile, reason="Two spirits identified")
        self.reject(self.wind, "lake", 2, "heir")
        c.interiors.release("lake", support="Moon", reason="Keeper retires")
        self.reject(self.wind, "lake", 2)
        self.wind("lake", 2, "moon")
        c.interiors.entrust("lake", "heir", support="Tide", access="New key",
                            claim="Family", consent="Accepted", reason="Investiture")
        self.wind("lake", 3, "heir")
        self.reject(self.wind, "lake", 4)
        report = self.replay().inner_worlds.report("lake", exterior="sky")
        self.assertEqual((report.interior.host, report.survey.founder, report.scale.rank),
                         ("heir", "mei", 8))
        self.assertEqual([c.reserves.get(k, "qi").amount for k in ("mei", "heir", "moon")],
                         [8, 7, 7])

    def test_retiming_failures_are_atomic_and_a_success_costs_once(self):
        c, w = self.c, self.worlds
        self.reject(self.wind, "lake", 2)
        w.survey("lake", 200, evidence="Tide")
        c.reserves.set("mei", "life", Reserve(1, 1, 1, innate=True), reason="One winter")
        costs = {"qi": F(3, 2), "life": 1}
        for rate in (True, 1.5, -1, 0, 1):
            self.reject(self.wind, "lake", rate)
        for bad in ({}, {"qi": 0}, {"qi": 4}, {"qi": 9}, {"qi": 1, "unknown": 1}, costs):
            self.reject(self.wind, "lake", 2, costs=bad)
        self.reject(self.wind, "lake", 2, support=" ")
        c.progression.influence("pin", "mei", "seal", ("wind",), source="Closed pin", duration=2)
        self.reject(self.wind, "lake", 2)
        c.advance(2)
        injury = Injury("Wrist", "Swelling", "Fall", "Cannot turn", "Tear", "Rest", "Dawn",
                        blocked=("wind",))
        c.endurance.injure("mei", "sprain", injury, evidence="Swelling")
        self.reject(self.wind, "lake", 2)
        c.endurance.reassess("mei", "sprain", None, evidence="Full rotation")
        self.assertEqual((c.ratio("sky", "lake"), c.reserves.get("mei", "qi").amount), (1, 8))
        self.wind("lake", F(7, 3), costs=costs, consequence="A winter lost")
        copy = self.replay()
        self.assertEqual(copy.ratio("sky", "lake"), F(7, 3))
        self.assertEqual(copy.reserves.get("mei", "qi").amount, F(13, 2))
        self.assertEqual(copy.reserves.get("mei", "life").amount, 0)
        self.assertEqual(copy.reserves.history("mei", "life")[-1].consequence, "A winter lost")

    def test_replay_rejects_downgrade_impossible_land_and_unpaid_work(self):
        self.worlds.survey("lake", 3, plots={"lake": 2}, evidence="Drought")
        self.wind("lake", 3)
        raw = self.c.dumps()
        data = json.loads(raw)
        self.assertEqual(data["format"], "lw-24")
        data["format"] = "lw-23"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        for index, field, forged in ((-2, 3, "1"), (-2, 4, {"lake": 2}), (-1, 3, "0"),
                                     (-1, 6, {}), (-1, 6, {"qi": "4"}), (-1, 1, "skip")):
            data = json.loads(raw)
            data["events"][index][field] = forged
            with self.subTest(field=field, forged=forged), self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
        self.assertEqual(self.c.dumps(), raw)
