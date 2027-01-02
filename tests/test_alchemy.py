"""Measured production through native premises, patients and continuous clocks."""
from dataclasses import replace
from fractions import Fraction
from math import ceil
import unittest

from living_wuxia import Chronicle, Crop
from living_wuxia.alchemy import Formula, Ingredient, Portion
from living_wuxia.energy_scale import energy_scale
from living_wuxia.fabrication import Recipe
from living_wuxia.grades import grade
from living_wuxia.longevity import Renewal
from living_wuxia.reserves import Reserve
from living_wuxia.spiritual_resources import standard
from tests.test_spiritual_resources import port, school


class AlchemyTests(unittest.TestCase):
    def setUp(self):
        self.c = c = port()
        school(c)
        self.a = c.alchemy
        self.grow("reed", 32, "light")
        self.grow("pearl", 4, "dew")
        self.one = Formula("Cloud dew", "pill", 13, 11, (Portion("heart", "light"),),
                           "aid", "listen", amount=3, action="listen", minutes=10)

    def grow(self, name, n, prop, **other):
        self.c.harvest.reap(name, Crop(name, "stems", "pier", "yu", 1, n,
                                      "grower", "worker", "yu", "No claim", "Own crop"))
        profile = Ingredient(16, (prop,), quality=5, **{"purity": 10_000, **other})
        self.a.appraise(name, profile, evidence="Mature dew")

    def produce(self, key, formula, count=2, **terms):
        c = self.c
        self.a.define(key, formula, evidence="Copied recipe")
        lots = terms.pop("lots", {"heart": "reed"})
        job = self.a.brew(key, key, "hall", "yu", lots=lots, skill=5, portions=count,
                          evidence="Workshop record", **terms)
        c.advance(job.duration)
        if job.recipe.infused:
            c.advance(max(1000, ceil(job.recipe.fuel * job.input_portions /
                                     standard(formula.realm).renewal_per_minute)))
        return c.fabrication.finish(key)

    def replay(self):
        c = Chronicle.loads(self.c.dumps(compact=True))
        self.assertEqual(c.dumps(), self.c.dumps())
        return c

    def reject(self, method, *args, **options):
        previous = self.c.dumps()
        with self.assertRaises((ValueError, KeyError)):
            method(*args, **options)
        self.assertEqual(previous, self.c.dumps())

    def test_relative_grades_and_thirty_realm_assays(self):
        for i in range(1, 45):
            f = replace(self.one, grade=i, realm=grade(i).realms[1])
            self.a.define(f"grade-{i}", f, evidence="Regional variant")
        for realm in range(1, 31):
            f = replace(self.one, grade=standard(realm).grade * 4, realm=realm,
                        operation="restore", target="stamina" if realm == 1 else "qi", amount=100)
            self.a.define(f"realm-{realm}", f, evidence="Graded method")
        self.assertEqual(self.replay().alchemy.formula("realm-30"), f)
        self.reject(replace, f, grade=43 - 3)
        self.reject(replace, f, realm=1)
        self.reject(replace, f, target="innate")

    def test_real_recovery_at_every_realm_with_every_grade_in_a_working_station(self):
        for index in range(1, 45):
            # Cover 30 real cultivation levels as well as all 44 divisions.
            rank = 1 + (index - 1) * 29 // 43
            with self.subTest(grade=index, rank=rank):
                self.c = c = port(rank=rank, customer=rank)
                self.a = c.alchemy
                scale = standard(rank)
                school(c, rank=rank, grade=grade(index).major)
                c.harvest.reap("reed", Crop("reed", "stems", "pier", "yu", 1, 2,
                                             "grower", "worker", "yu", "No claim", "Own crop"))
                self.a.appraise("reed", Ingredient(index, ("light",)), evidence="Trial")
                if rank == 1:
                    c.reserves.set("mei", "stamina", Reserve(1, 4, 1), reason="Travel fatigue")
                else:
                    c.husbandry.allocate("hall", {"furnace": scale.renewal_per_minute},
                                         reason="Assign inflow")
                f = replace(self.one, grade=index, realm=rank, operation="restore",
                            target="stamina" if rank == 1 else "qi", amount=100)
                self.produce("medicine", f, count=1)
                d = self.a.use("medicine", "mei", evidence="Trial")
                self.assertGreater(d.delivered, 0)
                self.assertEqual(self.replay().alchemy.dose(d.key), d)

    def test_ratios_are_order_independent_retain_excess_and_provenance(self):
        a, c = self.a, self.c
        c.harvest.allocate("reed", "cut", 12, holder="yu", reason="On the bench")
        self.reject(a.appraise, "cut", Ingredient(44, ("gold",)), evidence="Duplicate")
        f = replace(self.one, parts=(Portion("heart", "light", 2), Portion("binder", "dew")))
        self.a.define("draft", f, evidence="Trial")
        self.reject(a.brew, "A", "draft", "hall", "yu", lots={"heart": "cut", "binder": "cut"},
                    skill=5, evidence="Swapped")
        self.reject(a.brew, "A", "draft", "hall", "yu", lots={"heart": "pearl", "binder": "cut"},
                    skill=5, evidence="Swapped")
        self.assertNotIn("A", a)
        job = self.produce("b", f, None, lots={"binder": "pearl", "heart": "cut"})
        self.assertEqual((job.yield_count, c.harvest.available("cut"), c.harvest.available("pearl")),
                         (4, 4, 0))
        self.assertEqual(c.creation.batch("b").remaining, 4)
        self.assertEqual(self.replay().alchemy.firing("b").portions, 4)

    def test_simple_firings_are_also_order_independent(self):
        c = self.c
        for i, lots in enumerate(({"reed": 4, "pearl": 1}, {"pearl": 1, "reed": 4})):
            k = str(i)
            job = c.fabrication.begin(k, "hall", "yu", Recipe("pill", k, "Sight"),
                                      inputs=lots, skill=5, evidence="Straight blend")
            self.assertEqual(job.yield_count, 1)
            c.advance(job.duration)
            c.fabrication.finish(k)
        self.replay()

    def test_paid_qi_releases_use_the_actual_spring_and_do_not_bank_pulses(self):
        a, c = self.a, self.c
        c.husbandry.allocate("hall", {"furnace": 200_000_000}, reason="Dispensary")
        f = replace(self.one, operation="restore", target="qi", amount=100, veins=9,
                    threshold=40, interval=2, duration=20, onset=1, cloud="Long cloud")
        job = self.produce("return", f)
        self.assertEqual(job.recipe.fuel, 2 * (energy_scale(11).capacity // 100))
        self.assertGreater(job.potency, 10**10)
        d = a.use("return", "mei", evidence="After the crossing")
        self.assertFalse(a.pending("mei"))
        self.reject(a.settle, d.key, evidence="No onset yet")
        c.advance(1)
        for i in range(9):
            self.assertEqual(len(a.pending("mei")), 1)
            pulse = a.settle(d.key, evidence="At the bell")
            self.assertEqual(pulse.delivered, Fraction((i + 1) * job.potency, 9))
            self.reject(a.settle, d.key, evidence="Too soon")
            c.advance(2)
        self.assertEqual(c.energy.profile("mei").amount, job.potency)
        self.assertTrue(self.replay().alchemy.dose(d.key).spent)
        d = a.use("return", "yu", evidence="Full reserve")
        c.advance(3)
        self.reject(a.settle, d.key, evidence="Still full")
        c.advance(30)
        self.assertFalse(a.pending("yu"))
        self.assertEqual(self.replay().creation.batch("return").remaining, 0)

    def test_specific_remedy_preserves_other_layers_scars_and_other_incidents(self):
        c, a = self.c, self.a
        c.integrity.harm("mei", "blade", losses={"physical": 3, "spirit": 10}, site="Arm",
                         evidence="Wave cut")
        c.integrity.harm("mei", "voice", losses={"spirit": 2}, site="Ear", evidence="Chime")
        c.integrity.prescribe("mei", "blade", function="untwine", evidence="Foreign intent")
        f = replace(self.one, operation="repair", target="spirit", amount=6)
        self.produce("wash", f)
        self.reject(a.use, "wash", "mei", incident="blade", evidence="Wrong function")
        self.produce("riddle", replace(f, counter="untwine", parent="wash"))
        d = a.use("riddle", "mei", incident="blade", evidence="Found the knot")
        self.assertEqual(d.delivered, 10)
        self.assertEqual(c.integrity.losses("mei", "blade"), {"physical": 3})
        self.assertEqual(self.replay().integrity.losses("mei", "voice"), {"spirit": 2})

    def test_spiritual_poison_targets_one_function_and_named_antidote(self):
        c, a = self.c, self.a
        self.produce("shade", replace(self.one, operation="poison", target="moon shade"))
        self.produce("sun", replace(self.one, operation="antidote", target="moon shade"))
        d = a.use("shade", "mei", evidence="Shadow entered the mirror")
        self.assertTrue(c.progression.sealed("mei", "listen"))
        self.reject(a.use, "sun", "yu", incident=d.key, evidence="Wrong victim")
        self.assertTrue(self.replay().progression.sealed("mei", "listen"))
        a.use("sun", "mei", incident=d.key, evidence="Dawn in the mirror")
        self.assertFalse(c.progression.sealed("mei", "listen"))
        self.assertFalse(self.replay().integrity.losses("mei", d.key))

    def test_seal_expiry_remembers_the_exact_reference_minute_after_clock_changes(self):
        c = self.c
        c.progression.influence("lesson", "mei", "aid", ("listen",), source="The ferry guild")
        self.produce("shade", replace(self.one, operation="poison", target="moon shade"))
        self.a.use("shade", "mei", evidence="Shadow in the mirror")
        c.advance(20)
        c.change_rate("sky", 4, "Summer sky")
        expiry = c.now + 10
        c.advance(20)
        c.change_rate("sky", 2, "Late autumn")
        self.assertEqual(self.replay().progression.available_since("mei", "listen"), expiry)

    def test_finite_single_use_treasure_expires_on_local_clock_and_cannot_raise_rank(self):
        a, c = self.a, self.c
        f = replace(self.one, kind="treasure", operation="treasure", target="ferry moon")
        self.produce("moon", f, count=1)
        c.fabrication.dose("moon", "mei")
        self.assertIn("ferry moon", c.progression.available("mei"))
        self.reject(c.fabrication.dose, "moon", "mei")
        self.assertEqual(c.progression.available_until("mei", "ferry moon"), c.now + 60)
        c.change_rate("sky", 3, "Early monsoon")
        self.assertEqual(c.progression.available_until("mei", "ferry moon"), c.now + 20)
        c.advance(20)
        self.assertNotIn("ferry moon", c.progression.available("mei"))
        self.assertEqual(self.replay().progression.get("mei").rank, 11)

    def test_meals_can_coexist_with_unrelated_aids_but_hazards_burn_real_stock(self):
        a, c = self.a, self.c
        self.produce("meal", replace(self.one, kind="meal", operation="restore", target="stamina"))
        self.produce("wine", replace(self.one, kind="wine", mature_after=10, shelf_life=40))
        c.reserves.set("mei", "stamina", Reserve(1, 4, 1), reason="Travel fatigue")
        self.reject(a.use, "wine", "mei", evidence="Green")
        c.advance(10)
        a.use("meal", "mei", evidence="Shared supper")
        self.assertEqual(c.reserves.get("mei", "stamina").amount, 4)
        self.reject(c.creation.serve, "wine", "mei", outcome="Skip check")
        a.use("wine", "mei", evidence="Scent of rain")
        self.assertEqual(c.fabrication.factor("wine", "mei", "listen").amount, 2)
        self.reject(a.use, "wine", "mei", evidence="Repeat")
        a.use("wine", "mei", evidence="Overindulgence", risked=True)
        self.reject(c.endurance.require, "mei", "refine")
        self.assertEqual(self.replay().fabrication.factor("wine", "mei", "listen").amount, -2)
        c.advance(60)
        self.reject(c.fabrication.factor, "wine", "mei", "listen")

    def test_named_kitchen_uses_its_own_service_and_sale_retains_expiry(self):
        c, a = self.c, self.a
        from living_wuxia.architecture import Plan
        c.architecture.district("hall", area=50, load=30, rights="Tenancy", terrain=(),
                                evidence="Survey")
        c.architecture.survey("oven", "hall", Plan("Moon rings", "kitchen", 1, 16, 5, 3,
                              (("vault", "tile", 2),)), condition=100, evidence="Standing oven")
        f = replace(self.one, kind="meal", station="kitchen", grade=16, shelf_life=10)
        self.produce("soup", f, count=4)
        self.assertEqual(c.architecture.status("oven").condition, 99)
        a.use("soup", "yu", evidence="Cook's portion")
        b = c.creation.batch("soup")
        c.markets.fund("mei", 10**8, "Clinic account")
        price = c.fabrication.sell("soup", "mei", "quay", reason="Bought for the road")
        self.assertGreater(price, 0)
        self.assertEqual(c.creation.batch("soup"), b)
        self.assertEqual(c.economy.history("quay", "pill")[-1].quantity, 3)
        c.advance(10)
        self.reject(a.use, "soup", "mei", evidence="Stale")
        self.assertEqual(self.replay().creation.batch("soup").remaining, 3)

    def test_delayed_borrowed_function_has_finite_local_duration(self):
        c, a = self.c, self.a
        self.produce("dew", replace(self.one, operation="breakthrough", target="moon gate",
                                    onset=3, duration=11))
        d = a.use("dew", "mei", evidence="Sat under the tree")
        self.assertNotIn("moon gate", c.progression.available("mei"))
        c.advance(5)
        a.settle(d.key, evidence="The cloud turns")
        self.assertIn("moon gate", self.replay().progression.available("mei"))
        c.advance(9)
        self.assertNotIn("moon gate", c.progression.available("mei"))

    def test_residue_lasts_after_benefit_and_rejected_work_does_not_reserve_the_key(self):
        c, a = self.c, self.a
        self.grow("moon", 4, "light", purity=7500)
        f = replace(self.one, duration=2, residue=30, flame="mirror", tribulation="canopy")
        a.define("m", f, evidence="Scrap")
        args = dict(lots={"heart": "moon"}, evidence="Workshop trial", skill=5, flame="mirror")
        self.reject(a.brew, "q", "m", "hall", "yu", **args)
        self.reject(a.brew, "q", "m", "hall", "yu", **{**args, "skill": 0}, survived="Mist")
        self.assertNotIn("q", a)
        job = a.brew("q", "m", "hall", "yu", **args, survived="Held under the bell")
        c.advance(job.duration)
        c.fabrication.finish("q")
        for _ in range(2):
            a.use("q", "mei", evidence="An echo")
            c.advance(2)
        self.assertEqual(a.residue("mei"), 5000)
        self.reject(a.use, "q", "mei", evidence="Accumulated")
        c.advance(30)
        self.assertEqual(self.replay().alchemy.residue("mei"), 0)

    def test_only_one_lasting_gain_and_real_prognosis(self):
        c, a = self.c, self.a
        c.longevity.register("mei", 600, reason="Archive")
        c.longevity.revise("mei", Renewal(2500, loss=10), reason="Old oath")
        self.produce("fruit", replace(self.one, kind="fruit", operation="longevity", target="dew"))
        a.use("fruit", "mei", evidence="Rare crop")
        self.assertEqual(c.longevity.forecast("mei").renewal, Renewal(2505, loss=10))
        c.advance(60)
        self.reject(a.use, "fruit", "mei", evidence="Again")
        self.produce("peach", replace(self.one, kind="fruit", operation="enhancement",
                                       target="hear echoes"))
        a.use("peach", "mei", evidence="Spirit marked")
        self.assertIn("hear echoes", self.replay().progression.available("mei"))
        self.assertEqual(c.progression.get("mei").rank, 11)


if __name__ == "__main__":
    unittest.main()
