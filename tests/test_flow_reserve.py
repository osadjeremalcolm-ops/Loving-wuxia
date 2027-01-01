"""A standing order protects burst capacity. Only committed actions spend the reserve."""

from fractions import Fraction as F
from unittest import TestCase

from living_wuxia import Chronicle, Move
from living_wuxia.combat_moves import response
from tests.test_enduring_combat import river
from tests.test_energy import teach
from tests.test_protection import guard, heavy, strike
from tests.test_regeneration import damage


def protect(c, share, body="bo", **settings):
    c.protection.attune(body, "bell", reserve_flow=share,
                        evidence="Leave room for the next interception", **settings)


class FlowReserveTests(TestCase):
    def replay(self, c):
        other = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(other.dumps(), c.dumps())
        self.assertEqual(other.protection._releases, c.protection._releases)
        self.assertEqual(other.protection._bursts, c.protection._bursts)
        return other

    def test_first_to_thirtieth_has_no_prepayment_and_no_extra_absorption(self):
        for rank in range(1, 31):
            with self.subTest(rank=rank):
                c = river(rank)
                guard(c)
                pool = "stamina" if rank == 1 else "qi"
                initial = c.reserves.get("bo", pool)
                self.assertIsNone(c.protection.release_limit("bo"))
                protect(c, 40, keep=10)
                self.assertEqual(c.protection.release_limit("bo"), initial.outlet * F(3, 5))
                self.assertEqual(c.protection.floor("bo"), initial.capacity / 10)
                self.assertEqual(c.reserves.get("bo", pool), initial)
                action = c.combat.action("river", "yu", "bo", Move("Palm"), reply=response("hold"))
                forecast = c.protection.preview(action)
                self.assertEqual(strike(c, art="").interception, forecast)
                self.assertEqual(forecast.spent, initial.capacity * F(3, 1000))
                self.replay(c)

    def test_full_cost_including_amplification_checked_before_an_attack(self):
        c = river()
        guard(c, subject="yu")
        heavy(c)
        protect(c, 65, "yu")
        c.sustained.push("river", "yu", "cut", "force", evidence="Lean into the blow")
        args = "river", "yu", "bo", Move("Strike", art="cut")
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "defensive flow reserve"):
            c.combat.preview(*args, reply=response("hold"))
        with self.assertRaisesRegex(ValueError, "defensive flow reserve"):
            c.combat.resolve("no", *args, reply=response("hold"))
        self.assertEqual(c.dumps(), before)
        protect(c, 60, "yu")
        c.combat.resolve("yes", *args, reply=response("hold"))
        self.assertEqual(c.protection.release_limit("yu"), 1_250_000_000)
        self.replay(c)

    def test_counter_and_hit_share_one_outlet_and_match_preview(self):
        c = river(16)
        guard(c)
        heavy(c)
        c.arts.learn("bo", "cut", evidence="Same school")
        args = "river", "yu", "bo", Move("Strike", art="cut")
        reply = Move("Riposte", art="cut", tactic="counter")
        protect(c, 71)
        with self.assertRaisesRegex(ValueError, "defensive flow reserve"):
            c.combat.preview(*args, reply=reply)
        protect(c, 70)
        action = c.combat.action(*args, reply=reply)
        before = c.dumps()
        estimate = c.protection.preview(action, margin=10)
        self.assertEqual(before, c.dumps())
        c.combat.resolve("meeting", *args, reply=reply, face=20)
        report = c.combat.get("river").history[-1]
        self.assertEqual(report.impact.interception, estimate)
        self.assertEqual(estimate.absorbed, 6)
        self.assertEqual(c.protection.release_limit("bo"), 0)
        c = self.replay(c)
        c.change_rate("sky", 2, reason="Fast water")
        c.advance(F(1, 240))
        self.assertEqual(c.protection.release_limit("bo"), 0)
        c.advance(F(1, 240))
        self.assertEqual(c.protection.release_limit("bo"), 15 * 10**18)
        self.replay(c)

    def test_repeated_releases_and_retuning_cannot_reuse_a_second(self):
        c = river()
        guard(c, subject="yu")
        heavy(c)
        args = "river", "yu", "bo", Move("Probe", tactic="feint", art="cut")
        protect(c, 50, "yu")
        c.combat.resolve("one", *args, reply=response("hold"))
        protect(c, 55, "yu")
        with self.assertRaisesRegex(ValueError, "defensive flow reserve"):
            c.combat.preview(*args, reply=response("hold"), elapsed_ms=950)
        c.combat.resolve("two", *args, reply=response("hold"), elapsed_ms=1000)
        self.assertEqual(c.protection.release_limit("yu"), 7_500_000_000)
        self.replay(c)

    def test_gather_does_not_shut_down_the_protected_share(self):
        c = river()
        guard(c)
        heavy(c)
        teach(c, name="wave", tier="ultimate")
        c.arts.learn("bo", "wave", evidence="The sea school")
        protect(c, 50)
        with self.assertRaisesRegex(ValueError, "defensive flow reserve"):
            c.energy.gather("bo", "wave", 26 * 10**9, evidence="Too much")
        c.energy.gather("bo", "wave", 25 * 10**9, evidence="One half of the outlet")
        self.assertEqual(c.protection.release_limit("bo"), 0)
        args = "river", "yu", "bo", Move("Fall", art="cut")
        def forecast(ms):
            action = c.combat.action(*args, reply=response("hold"), elapsed_ms=ms)
            return c.protection.preview(action)
        self.assertEqual(forecast(1000).absorbed, 8)
        estimate = forecast(200)
        self.assertEqual(estimate.absorbed, 5)
        self.assertEqual(strike(c, elapsed=200).interception, estimate)
        self.replay(c)

    def test_healing_charges_the_same_window_and_interruption_does_not_refund(self):
        for rank in (1, 11, 16, 30):
            c = river(rank)
            guard(c, subject="yu")
            damage(c)
            protect(c, 100, "yu")
            before = c.dumps()
            with self.assertRaisesRegex(ValueError, "defensive flow reserve"):
                c.regeneration.begin("declined", "yu", "arm", evidence="Cannot spare a pulse")
            self.assertEqual(c.dumps(), before)
            protect(c, 50, "yu")
            initial = c.protection.release_limit("yu")
            p = c.regeneration.begin("mend", "yu", "arm", evidence="Set the arm")
            c.regeneration.interrupt("mend", reason="Fresh attack")
            self.assertEqual(c.protection.release_limit("yu"), initial - p.costs[0][1])
            self.replay(c)

    def test_conversion_restores_the_pool_without_refunding_burst_flow(self):
        c = river()
        guard(c, mode="convert", conversion=50)
        heavy(c)
        protect(c, 50)
        action = c.combat.action("river", "yu", "bo", Move("Fall", art="cut"),
                                 reply=response("hold"), elapsed_ms=1000)
        estimate = c.protection.preview(action)
        self.assertEqual(estimate.recovered, 7_500_000_000)
        self.assertEqual(strike(c).interception, estimate)
        self.assertEqual(c.protection.release_limit("bo"), 2_000_000_000)
        self.replay(c)

    def test_policy_validation_and_legacy_order(self):
        c = river()
        guard(c)
        before = c.dumps()
        for share in (-1, 101, True, 0.2):
            with self.assertRaises(ValueError):
                protect(c, share)
        with self.assertRaises(ValueError):
            c.protection.attune("bo", reserve_flow=20, evidence="No art")
        self.assertEqual(before, c.dumps())
        self.assertNotIn("protection_flow", before)
        protect(c, 100)
        self.assertIn("Reserve 100%", " ".join(c.combat.brief("bo")))
        protect(c, 0)
        self.assertIsNone(c.protection.release_limit("bo"))
        self.replay(c)

    def test_summoning_a_working_and_raising_an_active_ward_share_the_limit(self):
        from living_wuxia import Ability
        c = river(16)
        guard(c)
        c.arts.define("swarm", Ability("Swarm", "Temple", "maintain", "Pier", "Surround",
                                       "Qi", "Until dismissed", "Net", "More wings"))
        c.arts.learn("bo", "swarm", evidence="Demonstrated")
        c.energy.method("swarm", "signature", evidence="Measured")
        protect(c, 80)
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "defensive flow reserve"):
            c.arts.invoke("wings", "swarm", "bo", target="Pier", result="Circle")
        self.assertEqual(c.dumps(), before)
        protect(c, 40)
        start = c.protection.release_limit("bo")
        w = c.arts.invoke("wings", "swarm", "bo", target="Pier", result="Circle")
        ward = c.defences.raise_ward("river", "bo", "mantle", evidence="Raise the outer skin")
        self.assertEqual(c.protection.release_limit("bo"), start - dict(w.costs)["qi"] - ward.price)
        self.replay(c)

    def test_independent_flow_orders_at_character_creation(self):
        from living_wuxia import start_world, verify_campaign
        art = dict(ability=dict(name="Shell", origin="Ford", action="protect",
                                subject="Self", effect="Catch", burden="On impact",
                                continuance="Standing", resistance="Pierce", growth="Control"),
                   evidence="Class", protection=dict(kinds=["blunt"]))
        rival = dict(name="Su", age=510, rank=11, site="home", role="rival",
                     history="Ferry duty", view="Watchful", arts=[art], defence=dict(reserve_flow=60))
        c = start_world(seed=40, blueprint=dict(age=600, rank=11, site="home", arts=[art],
                        defence=dict(keep=10, reserve_flow=25), contacts=[rival]))
        for body, fraction in (("player", F(3, 4)), ("contact/0", F(2, 5))):
            profile = c.energy.profile(body)
            self.assertEqual(c.protection.release_limit(body),
                             fraction * min(profile.circulation, profile.outlet))
        self.assertEqual(verify_campaign(c.dumps()).stop, "scene")
