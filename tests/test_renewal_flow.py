"""A restoration belongs to one body, its real source and the clocks it used."""

from fractions import Fraction as F
from unittest import TestCase

from living_wuxia import Ability, Body, Chronicle, Habitat, Interior, Pace, Person, Place, Turning, Vein
from living_wuxia.six_harvests import garden

SECOND = F(1, 60)


def bank(rank=11, full=False):
    c = Chronicle()
    c.add_world("sky")
    c.atlas.add_place("pier", Place("sky", "Tide bank"))
    c.people.add_person("yu", Person("Yu"), Body("Human"), place="pier")
    c.progression.establish("yu", rank, basis="Crossed unaided")
    c.energy.adopt("yu", evidence="New foundation", full=full)
    return c


def spring(c, speed=2, capacity=1000, rate=4):
    c.add_world("lake", speed, parent="sky")
    c.atlas.add_place("east", Place("lake", "Spring"))
    c.interiors.found("lake", Interior("east", "Rocks", "Tides"), founder="yu", reason="Dawn")
    c.inner_worlds.survey("lake", 100, plots={"east": 2}, evidence="Two banks")
    c.interiors.habitat("east", Habitat(conditions=("mist",)), reason="Wind")
    c.renewal_flow.found("rain", "east", per_km2=rate, capacity=capacity,
                         needs=("mist",), evidence="Tested at the wheel")


def start(c, seconds):
    c.intervals.begin("wait", "yu", c.reading("sky") + SECOND * seconds,
                      activity="Tide", limits="Short watch", interrupt_for="A bell")


class RenewalTests(TestCase):
    def reload(self, c):
        r = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(c.dumps(), r.dumps())
        for key in c.renewal_flow._springs:
            self.assertEqual(c.renewal_flow.spring(key), r.renewal_flow.spring(key))
        for key in c.renewal_flow._history:
            self.assertEqual(c.renewal_flow.history(key), r.renewal_flow.history(key))
            self.assertEqual(c.reserves.history(key, "qi"), r.reserves.history(key, "qi"))
        return r

    def test_one_supported_cycle_uses_body_time_from_meridian_opening_upwards(self):
        for rank in range(2, 31):
            with self.subTest(rank=rank):
                c = bank(rank)
                base = c.energy.profile("yu").regeneration_per_second
                c.advance(SECOND)
                self.assertEqual(c.reserves.get("yu", "qi").amount, 0)
                c.renewal_flow.connect("yu", evidence="Continuous breath")
                c.advance(SECOND)
                c.change_rate("sky", 3, reason="Spring")
                c.advance(SECOND / 2)
                self.assertEqual(c.reserves.get("yu", "qi").amount, base * F(5, 2))
                c.renewal_flow.disconnect("yu", reason="Storm")
                c.advance(SECOND)
                self.assertEqual(c.reserves.get("yu", "qi").amount, base * F(5, 2))
                self.assertEqual(c.renewal_flow.last_disconnect("yu"), SECOND * F(5, 2))
                self.reload(c)

    def test_real_vein_delivery_cannot_feed_a_second_refinement(self):
        c = bank()
        c.atlas.add_vein("tide", "pier", Vein(400, 400, 0, 40))
        c.atlas.set_draw("tide", {"east": 40}, reason="Daily ration")
        c.advance(1)
        c.reserves.from_vein("yu", "bowl", "tide", "east", 40)
        c.atlas.set_draw("tide", {}, reason="Close")
        c.renewal_flow.connect("yu", lot="bowl", efficiency=F(3, 4), evidence="Strain salt")
        with self.assertRaises(ValueError):
            c.renewal_flow.connect("yu", evidence="Use twice")
        self.assertEqual(c.renewal_flow.recovery("yu", 1), 30)
        self.assertEqual(c.reserves.remaining("yu", "bowl"), 40)
        c.advance(SECOND)
        self.assertEqual(c.reserves.get("yu", "qi").amount, 30)
        self.assertEqual(c.reserves.remaining("yu", "bowl"), 0)
        with self.assertRaises(ValueError):
            c.reserves.from_vein("yu", "another", "tide", "east", 1)
        with self.assertRaises(ValueError):
            c.reserves.refine("yu", "bowl", "qi", 1, method="Again")
        self.reload(c)

    def test_withdraw_only_what_fits_then_pay_through_a_full_store(self):
        c = bank(full=True)
        c.reserves.spend("yu", {"qi": 4}, reason="Start")
        c.reserves.intake("yu", "pill", 100, source="Feast")
        c.renewal_flow.connect("yu", lot="pill", evidence="Digest")
        c.advance(SECOND)
        self.assertEqual(c.reserves.remaining("yu", "pill"), 96)
        start(c, 4)
        p = Pace("yu", "qi", SECOND, draw=12)
        preview = c.endurance.preview(p)
        self.assertEqual(preview.flows[0].restored, 48)
        self.assertEqual(c.endurance.step("walk", p, reason="Walk"), preview)
        self.assertEqual(c.reserves.remaining("yu", "pill"), 48)
        self.assertEqual(c.energy.profile("yu").amount, c.energy.profile("yu").capacity)
        self.reload(c)

    def test_inner_plot_production_has_storage_loss_and_a_real_clock(self):
        c = bank()
        spring(c, capacity=23)
        w = c.renewal_flow
        self.assertEqual(w.production("rain"), 10)
        c.advance(2 * SECOND)
        s = w.spring("rain")
        self.assertEqual((s.produced, s.stock, s.overflow), (40, 23, 17))
        c.change_rate("lake", 4, reason="New moon")
        w.connect("yu", spring="rain", evidence="Lotus roots")
        c.advance(SECOND)
        s = w.spring("rain")
        self.assertEqual((s.produced, s.drawn, s.stock), (80, 63, 0))
        self.assertEqual(c.reserves.get("yu", "qi").amount, 63)
        c.inner_worlds.survey("lake", 100, plots={"east": 1}, evidence="Erosion")
        c.advance(SECOND)
        self.assertEqual(c.reserves.get("yu", "qi").amount, 83)
        c.interiors.habitat("east", Habitat(), reason="Dry season")
        c.advance(SECOND)
        self.assertEqual(c.reserves.get("yu", "qi").amount, 83)
        c.interiors.habitat("east", Habitat(conditions=("mist",)), reason="Rain")
        c.interiors.release("lake", support="Independent", reason="Free")
        c.advance(SECOND)
        self.assertEqual(c.reserves.get("yu", "qi").amount, 83)
        self.assertTrue(w.status("yu").issue)
        s = w.spring("rain")
        self.assertEqual(s.produced, s.drawn + s.stock + s.overflow)
        self.reload(c)

    def test_step_stops_on_exact_finite_exhaustion_across_clocks(self):
        c = bank()
        spring(c, capacity=20)
        w = c.renewal_flow
        c.advance(SECOND)
        c.reserves.recover("yu", "qi", 10, reason="Tea")
        w.connect("yu", spring="rain", evidence="Lotus")
        start(c, 30)
        p = Pace("yu", "qi", SECOND, draw=25)
        preview = c.endurance.preview(p)
        # Twenty banked, ten in the body, twenty produced per exterior second.
        self.assertEqual(preview.boundary.duration, 6 * SECOND)
        self.assertEqual(preview.flows[0].restored, 140)
        self.assertEqual(c.endurance.step("effort", p, reason="Race"), preview)
        self.assertEqual(w.spring("rain").drawn, 140)
        self.assertEqual(c.reserves.get("yu", "qi").amount, 0)
        self.assertEqual(preview.depleted, (("yu", "qi"),))
        with self.assertRaises(ValueError):
            c.endurance.step("again", p, reason="Past empty")
        self.reload(c)

    def test_real_interruptions_and_injuries_do_not_create_retroactive_income(self):
        c = bank()
        c.renewal_flow.connect("yu", evidence="Open")
        base = c.energy.profile("yu").regeneration_per_second
        c.intervals.schedule("bell", Turning("sky", SECOND, "Bell", "Turn?"))
        with self.assertRaises(ValueError):
            c.advance(2 * SECOND)
        start(c, 10)
        point = c.intervals.step()
        self.assertEqual(point.due, ("bell",))
        c.intervals.resolve("bell", "Wound", interrupt="Treat it")
        c.integrity.harm("yu", "cut", losses={"meridians": 20}, evidence="Strike", site="Back")
        self.assertLess(c.renewal_flow.status("yu").rate, base)
        c.intervals.resume("Continue")
        c.intervals.step(until=2 * SECOND)
        c.integrity.harm("yu", "burn", losses={"meridians": 15}, blocked=("refine",),
                         evidence="Fire", site="Chest")
        self.assertTrue(c.renewal_flow.status("yu").issue)
        before = c.reserves.get("yu", "qi").amount
        self.assertEqual(before, base * F(9, 5))
        c.intervals.step()
        self.assertEqual(c.reserves.get("yu", "qi").amount, before)
        self.reload(c)

    def test_farm_and_core_depend_on_measured_terrain_and_existing_plantings(self):
        c = garden()
        c.renewal_flow.found("dew", "beds", per_km2=10, capacity=100, evidence="Roots",
                             farm="moonwort")
        self.assertEqual(c.renewal_flow.production("dew"), 1)
        c.advance(SECOND)
        self.assertEqual(c.renewal_flow.spring("dew").stock, 6)
        c.inner_worlds.uproot("moonwort", evidence="Flood")
        c.advance(SECOND)
        self.assertEqual(c.renewal_flow.spring("dew").stock, 6)
        self.reload(c)

    def test_one_method_and_one_plot_at_a_time_with_no_backdating(self):
        c = bank()
        spring(c)
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.renewal_flow.found("second", "east", per_km2=1, capacity=10, evidence="Overlap")
        with self.assertRaises(ValueError):
            c.renewal_flow.connect("yu", efficiency=F(3, 2), evidence="Multiply")
        with self.assertRaises(KeyError):
            c.renewal_flow.connect("yu", lot="gone", evidence="No lot")
        self.assertEqual(c.dumps(), before)
        c.renewal_flow.connect("yu", evidence="Breath")
        start(c, 1)
        with self.assertRaises(ValueError):
            c.endurance.preview(Pace("yu", "qi", SECOND, draw=1, restore=1))
        with self.assertRaises(ValueError):
            c.endurance.preview(Pace("yu", "qi", SECOND / 2, draw=c.energy.profile("yu").outlet))

    def test_a_world_core_wound_and_an_attending_spirit_change_production(self):
        c = bank()
        spring(c)
        c.people.add_person("ling", Person("Ling"), Body("Spirit"), place="east")
        c.interiors.revise("lake", Interior("east", "Rocks", "Tides", spirits=("ling",)),
                           reason="Ling woke")
        self.assertEqual(c.renewal_flow.production("rain"), 12)
        c.renewal_flow.connect("yu", spring="rain", evidence="On the bank")
        c.advance(SECOND)
        c.integrity.harm("yu", "scar", site="core", losses={"inner_world": 50},
                         evidence="Lost the southern half")
        self.assertEqual(c.renewal_flow.production("rain"), 6)
        self.assertIn("6 raw qi", " ".join(c.renewal_flow.brief("yu")))
        c.advance(SECOND)
        self.assertEqual(c.reserves.get("yu", "qi").amount, 36)
        self.reload(c)

    def test_steady_recovery_and_effort_equal_under_different_time_slices(self):
        for pieces in (1, 3, 12):
            c = bank(full=True)
            c.renewal_flow.connect("yu", evidence="Free breath")
            start(c, 12)
            exert = Pace("yu", "qi", SECOND, draw=2_000_000)
            for i in range(1, pieces + 1):
                c.endurance.step(str(i), exert, reason="Sprint", until=12 * SECOND * i / pieces)
            self.assertEqual(c.reserves.get("yu", "qi").amount, 10**12 - 18_000_000)
            self.assertEqual(sum(move.received for move in c.renewal_flow.history("yu")), 6_000_000)
            self.reload(c)

    def test_a_bound_technique_in_an_old_form_cannot_feed_a_new_one(self):
        c = bank()
        c.renewal_flow.connect("yu", evidence="Human rhythm")
        c.people.change_form("yu", Body("Dragon"), reason="Awakening")
        self.assertTrue(c.renewal_flow.status("yu").issue)
        c.advance(SECOND)
        self.assertEqual(c.reserves.get("yu", "qi").amount, 0)
        c.renewal_flow.disconnect("yu", reason="Shed the old breath")
        c.renewal_flow.connect("yu", evidence="Dragon rhythm")
        c.advance(SECOND)
        self.assertGreater(c.reserves.get("yu", "qi").amount, 0)
        self.reload(c)

    def test_regression_and_sealing_stop_a_draw_without_losing_unspent_inputs(self):
        c = bank()
        c.reserves.intake("yu", "stone", 100, source="Cache")
        c.renewal_flow.connect("yu", lot="stone", evidence="Current")
        c.progression.influence("cold", "yu", "seal", ("recover",), source="Winter")
        c.advance(SECOND)
        self.assertEqual(c.reserves.remaining("yu", "stone"), 100)
        c.progression.end("cold", reason="Thaw")
        c.progression.change("yu", "regression", surviving=1, basis="Retained grip",
                             functions=(), reason="Shattered foundation")
        c.advance(SECOND)
        self.assertEqual(c.reserves.get("yu", "qi").amount, 0)
        self.assertEqual(c.reserves.remaining("yu", "stone"), 100)
        self.assertIn("regression", c.renewal_flow.status("yu").issue)
        self.reload(c)

    def test_paid_refinement_interrupts_passive_absorption_until_it_settles(self):
        c = bank()
        c.people.add_person("mei", Person("Mei"), Body("Human"), place="pier")
        c.progression.establish("mei", 3, basis="Clinic")
        c.energy.adopt("mei", evidence="Full")
        c.arts.define("brew", Ability("Tea", "Clinic", "heal", "Patient", "Infuse",
                      "Pay two", "One minute", "Interrupted", "Practice"), costs={"qi": 2})
        c.arts.learn("mei", "brew", evidence="Doctor")
        c.integrity.replenishment("brew", "qi", amount=4, yielded=3, duration=1,
                                  evidence="Decoction")
        c.reserves.intake("yu", "cup", 10, source="Ten units")
        c.renewal_flow.connect("yu", lot="cup", evidence="Steam")
        c.integrity.begin("pour", "mei", "yu", art="brew", lot="cup", evidence="Infusion")
        c.advance(1)
        self.assertEqual(c.reserves.get("yu", "qi").amount, 0)
        self.assertEqual(c.reserves.remaining("yu", "cup"), 10)
        c.integrity.finish("pour", evidence="Infused")
        self.assertEqual(c.reserves.get("yu", "qi").amount, 3)
        c.advance(SECOND)
        self.assertEqual(c.reserves.remaining("yu", "cup"), 0)
        self.assertEqual(c.reserves.get("yu", "qi").amount, 9)
        self.assertEqual(c.reserves.get("mei", "qi").amount, 998)
        self.reload(c)

    def test_an_actual_exchange_only_credits_the_two_seconds_that_elapsed(self):
        from living_wuxia import Fighter, Move, Reserve
        from living_wuxia.combat_moves import response
        c = bank()
        c.people.add_person("mei", Person("Mei"), Body("Human"), place="pier")
        c.progression.establish("mei", 11, basis="Trial")
        for body in ("yu", "mei"):
            c.reserves.set(body, "stamina", Reserve(120, 120, 12), reason="Fresh")
        c.combat.open("pass", (Fighter("mei"), Fighter("yu", 500)), purpose="Test",
                      sparring=True)
        c.renewal_flow.connect("yu", evidence="Keep the breath")
        c.combat.preview("pass", "mei", "yu", Move("Probe"), reply=response("hold"),
                         elapsed_ms=2000)
        self.assertEqual(c.renewal_flow.history("yu"), ())
        outcome = c.combat.resolve("bow", "pass", "mei", "yu", Move("Probe"),
                                   reply=response("hold"), elapsed_ms=2000)
        self.assertEqual(outcome.reason, "complete")
        self.assertEqual(c.reading("sky"), 2 * SECOND)
        self.assertEqual(c.reserves.get("yu", "qi").amount, 1_000_000)
        self.assertEqual(len(c.renewal_flow.history("yu")), 1)
        self.reload(c)
