"""Living costs, ability provenance and campaign decisions across the whole ladder."""
from dataclasses import replace
from fractions import Fraction as F
from unittest import TestCase

from living_wuxia import (Ability, Body, Channel, Chronicle, CombatMethod, Constitution,
                          Demonstration, Fighter, Move, Person, Place, Renewal, Reserve,
                          energy_scale, start_world, verify_campaign)
from living_wuxia.combat_moves import response
from living_wuxia.reach import reach
from tests.test_renewal_flow import bank, start


def teach(c, name="cut", tier="ordinary", *, method=None, **settings):
    c.arts.define(name, Ability(name, "Reed bank", "strike", "Water", "Divert",
                                "Draw qi", "One pass", "Return", "Practice", area=True))
    c.arts.learn("yu", name, evidence="Teacher")
    c.methods.define(name, method or CombatMethod(reach=2), evidence="Measured")
    c.energy.method(name, tier, evidence="Demonstration", **settings)


def ford(rank=11):
    c = bank(rank, full=True)
    c.people.add_person("bo", Person("Bo"), Body("Human"), place="pier")
    c.progression.establish("bo", rank, basis="Trained")
    c.energy.adopt("bo", evidence="Rested")
    for b in ("yu", "bo"):
        c.reserves.set(b, "stamina", Reserve(120, 120, 12), reason="Rested")
    c.combat.open("ford", (Fighter("yu", benchmark=1000), Fighter("bo", 900, benchmark=1000)),
                  sparring=True, purpose="School exercise", authority="One embodied river")
    return c


class EnergyTests(TestCase):
    def replay(self, c):
        fresh = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(fresh.dumps(), c.dumps())
        for body in c.energy._bodies:
            self.assertEqual(fresh.energy.profile(body), c.energy.profile(body))
        return fresh

    def test_exact_scale_and_paid_combat_every_realm(self):
        powers = (None, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 14, 15, 17, 19, 21,
                  24, 27, 30, 33, 36, 39, 42, 45, 48, 51, 54, 57, 60, 63)
        for n, power in enumerate(powers, 1):
            with self.subTest(rank=n):
                s = energy_scale(n)
                c = ford(n)
                if n == 1:
                    self.assertEqual(c.energy.profile("yu").capacity, 0)
                    self.assertEqual(c.energy.endurance("yu"), 600)
                    self.assertNotIn(("yu", "qi"), c.reserves._history)
                    m = Move("Hold the bank")
                else:
                    self.assertEqual(s.capacity, 10**power)
                    teach(c)
                    m = Move("Hold the bank", art="cut")
                r = c.combat.resolve("first", "ford", "yu", "bo", m,
                                     reply=response("hold"), elapsed_ms=1000)
                self.assertEqual(r.reason, "complete")
                self.assertLess(c.reserves.get("yu", "stamina").amount, 120)
                if n > 1:
                    self.assertEqual(c.energy.profile("yu").amount,
                                     s.capacity - s.ordinary - s.intense_per_second)
                self.replay(c)

    def test_xi_actual_clock_and_budget_agree_under_depletion_and_renewal(self):
        for connected, seconds in ((False, 500000), (True, F(2_000_000, 3))):
            c = bank(full=True)
            if connected:
                c.renewal_flow.connect("yu", evidence="Established rhythm")
            self.assertEqual(c.energy.endurance("yu", recovery=connected), seconds)
            start(c, 900000)
            pace = c.energy.exertion("yu", "intense")
            row = c.endurance.step("hold", pace, reason="Against the flood")
            self.assertEqual(row.flows[0].after, 0)
            self.assertEqual(c.reading("sky") * 60, seconds)
            self.assertEqual(self.replay(c).energy.profile("yu").amount, 0)

    def test_energy_management_live_outlet_and_area_conflict(self):
        c = ford()
        c.renewal_flow.connect("yu", evidence="Supported")
        teach(c, tier="signature", method=CombatMethod(reach=2, area=300_000))
        c.energy.stance("ford", "yu", "reinforcement", "movement", evidence="Step through surf")
        args = ("ford", "yu", "bo", Move("Fan of rain", art="cut"))
        before = c.dumps()
        row = c.combat.preview(*args, reply=response("hold"), elapsed_ms=2000)
        self.assertEqual(c.dumps(), before)
        self.assertEqual(dict(row.attack.costs)["qi"], 33_750_000_000)
        self.assertEqual(row.attack.qi_pace.draw, 1_250_000)
        self.assertEqual(row.attack.force, 37)
        self.assertGreater(row.attack.profile.speed, row.defence.profile.speed)
        c.combat.resolve("fan", *args, reply=response("hold"), elapsed_ms=2000)
        self.assertEqual(c.energy.profile("yu").amount, 10**12 - 33_750_000_000 - 1_500_000)
        self.replay(c)

    def test_charged_ultimate_finite_preparation_and_forbidden_art(self):
        c = bank(full=True)
        teach(c, tier="ultimate")
        self.assertFalse(c.arts.assess("cut", "yu").possible)
        c.energy.gather("yu", "cut", 50*10**9, evidence="First form")
        self.assertEqual(c.energy.price("yu", "cut").due, 50*10**9)
        self.assertFalse(c.arts.assess("cut", "yu").possible)
        c.advance(F(1, 60))
        self.assertTrue(c.arts.assess("cut", "yu").possible)
        c.arts.invoke("one", "cut", "yu", target="Gate", result="Hit", duration=0)
        self.assertEqual(c.energy.profile("yu").amount, 900*10**9)
        self.assertFalse(c.arts.assess("cut", "yu").possible)
        teach(c, "burn", "forbidden")
        for i in range(7):
            c.energy.gather("yu", "burn", 50*10**9, evidence="Prepare")
            with self.assertRaisesRegex(ValueError, "cycle"):
                c.energy.gather("yu", "burn", 1, evidence="Instant")
            c.advance(F(1, 60))
        r = self.replay(c)
        r.arts.invoke("two", "burn", "yu", target="Gate", result="Quench", duration=0)
        self.assertEqual(self.replay(r).energy.profile("yu").amount, 500*10**9)
        c.advance(1)
        self.assertEqual(c.energy.price("yu", "burn").gathered, 0)
        self.assertFalse(c.arts.assess("burn", "yu").possible)
        self.assertEqual(c.energy.profile("yu").amount, 550*10**9)

    def test_domain_cannot_be_sustained_without_paying_for_time(self):
        c = bank(full=True)
        teach(c, tier="domain", seconds=60)
        self.assertEqual(c.energy.price("yu", "cut").total, 5_900_000_000)
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "outlast"):
            c.arts.invoke("bad", "cut", "yu", target="Bank", result="Expand", duration=2)
        self.assertEqual(c.dumps(), before)
        c.arts.invoke("good", "cut", "yu", target="Bank", result="Expand")
        self.assertTrue(c.arts.active("good"))
        c.advance(1)
        self.assertFalse(self.replay(c).arts.active("good"))
        c.methods.commit("combat", "yu", "strike", art="cut", target="Pier", result="Held")
        self.assertTrue(self.replay(c).arts.active("combat"))
        c.advance(1)
        self.assertFalse(self.replay(c).arts.active("combat"))
        teach(c, "too-long", tier="domain", seconds=1, method=CombatMethod(duration=2000))
        with self.assertRaisesRegex(ValueError, "outlast"):
            c.methods.ready("yu", "strike", art="too-long")

    def test_live_circuit_uses_scoped_conditions_and_measured_throughput(self):
        c = bank(full=True)
        road = Channel("field", "hand", 10**6, "Palm", "independent", requires=("rain",))
        c.channels.set("yu", "wrist", road, reason="Fracture")
        teach(c, path=("wrist",))
        self.assertFalse(c.arts.assess("cut", "yu").possible)
        self.assertFalse(c.arts.assess("cut", "yu", conditions=("rain",)).possible)
        c.channels.set("yu", "wrist", replace(road, capacity=10**7), reason="Opened")
        self.assertTrue(c.arts.assess("cut", "yu", conditions=("rain",)).possible)
        self.assertEqual(self.replay(c).energy.price("yu", "cut", conditions=("rain",)).total,
                         5_000_000)

    def test_transformation_and_live_trait_do_not_duplicate_a_balance(self):
        c = start_world(seed=82, blueprint={"age": 600, "rank": 11, "people": "human",
                        "functions": ["temper"], "energy": {"purity": "4/5", "control": "5/4"}})
        b = "player"
        self.assertEqual(c.energy.cost(b, "ordinary"), 5_000_000)
        trait = c.people.body(b).traits[0]
        c.energy.adapt(b, "trait", trait, renewal=2, control=2, evidence="Gift")
        self.assertEqual(c.energy.cost(b, "ordinary"), 2_500_000)
        self.assertEqual(c.energy.profile(b).regeneration_per_second, 10**6)
        change = Constitution(density=2, quality_shift=1)
        c.energy.transform(b, change, qi=10**7, function="temper", evidence="Condensed")
        self.assertEqual((c.energy.profile(b).quality, c.energy.profile(b).capacity), (12, 2*10**12))
        self.assertEqual(c.energy.profile(b).amount, 10**12 - 10**7)
        c.people.change_form(b, replace(c.people.body(b), traits=()), reason="Lost gift")
        self.assertEqual(c.energy.cost(b, "ordinary"), 5_000_000)
        self.replay(c)

    def test_advancement_opens_empty_space_and_personal_forecast_takes_precedence(self):
        c = start_world(seed=82, blueprint={"age": 600, "rank": 11, "people": "human"})
        self.assertEqual(c.longevity.forecast("player").remaining, 1900)
        verify_campaign(c.dumps())
        c.progression.offer("dawn", "player", "Tide", kind="natural")
        proof = Demonstration("Current", "One pass", "independent", "Held")
        c.progression.resolve("dawn", "success", proof, changes="A new coast")
        p = c.energy.profile("player")
        self.assertEqual((p.rank, p.amount, p.capacity), (12, 975*10**9, 10**14))
        self.assertEqual(c.longevity.forecast("player").remaining, 3650)
        c.longevity.revise("player", Renewal(5000, loss=240), reason="Specific lineage")
        c.progression.change("player", "regression", basis="Crack", reason="Lost law",
                             surviving=10, functions=())
        self.assertEqual(c.energy.profile("player").amount, 10**11)
        self.assertEqual(c.longevity.forecast("player").remaining, 4160)
        self.replay(c)

    def test_fixed_grade_uses_its_own_reach_and_force(self):
        c = ford()
        teach(c, tier="ordinary", rank=4, method=CombatMethod())
        from living_wuxia import Release
        c.expressions.bind("cut", Release(ranged=True), evidence="A copied scroll")
        row = c.combat.preview("ford", "yu", "bo", Move("Send", art="cut"), reply=response("hold"))
        self.assertEqual(row.attack.force, 12)
        self.assertEqual(row.attack.reach, reach(4).attack_m[0]*1000)
        self.assertIs(row.certain, False)

    def test_new_blueprint_drives_gm_brief_and_old_balances_require_a_choice(self):
        c = start_world(seed=7, blueprint={"age": 600, "rank": 11, "people": "human",
            "arts": [{"ability": {"name": "Strike", "origin": "School", "action": "strike",
                      "subject": "Air", "effect": "Turn", "burden": "One breath",
                      "continuance": "Pass", "resistance": "Brace", "growth": "Polish"},
                      "evidence": "Exam", "combat": {"reach": 40}, "energy": {"tier": "advanced"}}]})
        self.assertEqual(c.energy.price("player", "origin/art/0").total, 50_000_000)
        self.assertIn("50,000,000,000", c.continuity.keeper().render())
        self.assertNotIn("Quality 11 · purity", c.continuity.player().render())
        self.assertFalse(c.energy.tracked("steward"))
        verify_campaign(c.dumps())

    def test_default_ranged_ability_and_measured_free_application(self):
        c = ford()
        for k, costs in (("fall", None), ("free", {"qi": 0})):
            c.arts.define(k, Ability(k, "School", "strike", "Stone", "Thunder",
                                     "Breath", "Flash", "Shelter", "Aim"), costs=costs)
            c.arts.learn("yu", k, evidence="Practice")
            c.methods.define(k, CombatMethod(kind="elemental", reach=5), evidence="School")
        self.assertEqual(dict(c.methods.ready("yu", "strike", art="fall").costs)["qi"], 5*10**6)
        self.assertEqual(dict(c.methods.ready("yu", "strike", art="free").costs)["qi"], 0)
        c.arts.invoke("strike", "fall", "yu", target="Stone", result="Cracked")
        self.assertEqual(self.replay(c).energy.profile("yu").amount, 10**12 - 5*10**6)

    def test_a_qi_circuit_counts_each_current_once_and_paths_respond_to_closure(self):
        from living_wuxia import Current
        c = bank(full=True)
        for key, a, b in (("out", "centre", "palm"), ("back", "palm", "centre")):
            c.channels.set("yu", key, Channel(a, b, 1000, "Emit", "independent", supply="qi"),
                           reason="Two branches")
        currents = (Current(("out", "back"), 120), Current(("out",), 130))
        c.channels.use("yu", currents, reason="Split")
        self.assertEqual(self.replay(c).energy.profile("yu").amount, 10**12 - 250)

    def test_purity_density_quality_and_live_root_absorption(self):
        from living_wuxia import SpiritRoot
        c = bank(full=True)
        for grade, multiple in (("Mortal", F(4, 5)), ("Common", F(1)), ("Primordial", F(5, 2))):
            c.roots.set_root("yu", SpiritRoot(("Rain",), grade, "Dawn", "Mist",
                                              responses=("water",)), cause="Shift", signs="Water beads on the meridians.")
            self.assertEqual(c.energy.profile("yu").absorption_per_second, multiple * 4_000_000)
        c.energy.adapt("yu", "root", "water", evidence="Water cycle", renewal=3)
        self.assertEqual(self.replay(c).energy.profile("yu").regeneration_per_second, 1_500_000)
