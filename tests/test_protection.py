"""Paid interception must survive real turns, explicit NPC choices and replay."""

from fractions import Fraction as F
from unittest import TestCase

from living_wuxia import (Ability, Body, Chronicle, CombatMethod, Fighter, GearProfile,
                          Move, Person, ProtectiveArt, Reserve, Ware, energy_scale)
from living_wuxia.combat_moves import response
from tests.test_enduring_combat import river
from tests.test_energy import ford, teach


def guard(c, key="bell", *, kinds=("blunt",), subject="bo", **terms):
    c.arts.define(key, Ability(key, "Ferry temple", "protect", "Bearer", "Turn a hard blow",
                               "On impact", "Standing", "Piercing note", "Extend to a pupil"))
    c.arts.learn(subject, key, evidence="Taught at the ferry temple")
    c.protection.define(key, ProtectiveArt(kinds, **terms), evidence="Demonstrated in the yard")
    c.protection.attune(subject, key, evidence="Keep it ready")


def heavy(c, **options):
    teach(c, tier="signature", method=CombatMethod(force=3, kind="blunt", **options))


def strike(c, key="fall", *, art="cut", elapsed=1000, kind="blunt", zone="torso"):
    c.combat.resolve(key, "river", "yu", "bo", Move("Fall", art=art, kind=kind, zone=zone),
                     reply=response("hold"), elapsed_ms=elapsed)
    return c.combat.get("river").history[-1].impact


class ProtectionTests(TestCase):
    def replay(self, c):
        again = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(c.dumps(), again.dumps())
        self.assertEqual(c.combat._fights, again.combat._fights)
        self.assertEqual(c.protection._bursts, again.protection._bursts)
        return again

    def test_first_to_thirtieth_real_impacts_preview_spend_and_replay(self):
        for rank in range(1, 31):
            with self.subTest(rank=rank):
                c = river(rank)
                guard(c)
                f = c.combat.get("river")
                pool = "qi" if rank > 1 else "stamina"
                base = c.reserves.get("bo", pool)
                before = c.dumps()
                estimate = c.protection.quote(f, "bo", "blunt", 2)
                plan = c.combat.action("river", "yu", "bo", Move("Fall"), reply=response("hold"))
                self.assertEqual(c.protection.preview(plan), estimate)
                self.assertEqual(c.dumps(), before)
                hit = strike(c, art="")
                self.assertEqual(hit.interception, estimate)
                self.assertEqual(hit.severity, "absorbed")
                self.assertEqual(estimate.spent, base.capacity * F(3, 1000))
                self.assertEqual(c.reserves.get("bo", pool).amount, base.amount - estimate.spent)
                self.replay(c)

    def test_twenty_heavy_blows_surrender_without_a_scratch(self):
        c = river(15)
        guard(c)
        heavy(c)
        for i in range(20):
            hit = strike(c, str(i))
            self.assertEqual(hit.interception.spent, 480 * 10**15)
            self.assertFalse(hit.injury)
            if i == 9:
                c = self.replay(c)
        self.assertEqual(c.energy.profile("bo").amount, energy_scale(15).capacity / F(25))
        self.assertEqual(c.integrity.assess("bo").physical, 100)
        before = c.dumps()
        choice = c.combat.propose("river", "bo", "yu")
        self.assertEqual(choice.tactic, "surrender")
        self.assertFalse(c.guidance.outlook("river", "bo", stakes="last stand").consider_yield)
        self.assertEqual(c.dumps(), before)
        c.combat.resolve("yield", "river", "bo", "yu", choice, reply=response("hold"))
        self.assertEqual(c.combat.get("river").closed, "Concession")
        self.replay(c)

    def test_fractional_interception_costs_and_floor(self):
        for n, absorbed in ((25, 2), (50, 4), (75, 6)):
            c = river()
            guard(c, mode="dampen", percent=n)
            heavy(c)
            r = strike(c).interception
            self.assertEqual((r.absorbed, r.remaining), (absorbed, 8-absorbed))
            self.assertEqual(r.spent, 750_000_000 * absorbed**2)
            self.replay(c)
        c = river()
        guard(c)
        heavy(c)
        c.protection.attune("bo", "bell", keep=98, evidence="Save qi for the gate")
        hit = strike(c)
        self.assertEqual(hit.interception.absorbed, 5)
        self.assertGreaterEqual(c.energy.profile("bo").amount, c.protection.floor("bo"))
        self.assertEqual(hit.severity, "wound")
        self.replay(c)

    def test_one_burst_no_stacking_and_suppression_without_injury(self):
        c = river()
        guard(c)
        guard(c, "lake")
        heavy(c)
        c.protection.attune("bo", "bell", "lake", evidence="In order")
        self.assertEqual(strike(c).interception.art, "bell")
        second = strike(c, "second", elapsed=100)
        self.assertEqual(second.interception.absorbed, 1)
        self.assertEqual(second.severity, "serious")
        self.assertGreater(c.energy.profile("bo").amount, 9 * 10**11)
        self.replay(c)

    def test_piercing_rider_and_healing_disruption_require_contact(self):
        c = river()
        guard(c)
        heavy(c)
        c.regeneration.disruptive("cut", counter="cleanse", evidence="Unquiet iron")
        self.assertFalse(strike(c).injury)
        c.protection.pierce("cut", 2, against=("bell",), evidence="Attack the rim")
        hit = strike(c, "breach", zone="right palm")
        self.assertEqual((hit.interception.bypassed, hit.interception.absorbed), (2, 6))
        self.assertIn("right grip", hit.blocked)
        with self.assertRaisesRegex(ValueError, "cleanse"):
            c.regeneration.quote("bo", hit.injury)
        self.replay(c)

    def test_facing_equipment_and_conversion_account_for_real_supply(self):
        c = river()
        guard(c, mode="deflect")
        heavy(c)
        f = c.combat.get("river")
        self.assertIsNone(c.protection.quote(f, "bo", "blunt", 8, actor="yu"))
        c.combat.position("river", "bo", facing="yu", evidence="Turn")
        self.assertEqual(strike(c).interception.spent, 24 * 10**9)
        self.replay(c)

        c = river()
        c.markets.register("coat", Ware("Scales", "Sound", "pier", "bo", "bo"), reason="Inheritance")
        c.armaments.survey("coat", GearProfile("armour", "scale", protection=0,
                            covers=("head",)), evidence="Inspected")
        guard(c, mode="convert", conversion=50, armour="coat")
        heavy(c)
        f = c.combat.get("river")
        self.assertIsNone(c.protection.quote(f, "bo", "blunt", 8))
        c.combat.position("river", "bo", armour="coat", evidence="Put on the heirloom")
        r = strike(c).interception
        self.assertEqual(r.recovered, energy_scale(11).cost("signature") / F(2))
        self.assertEqual(c.energy.profile("bo").amount, 10**12 - r.spent + r.recovered)
        c.armaments.damage("coat", 100, reason="Shattered")
        self.assertIsNone(c.protection.quote(c.combat.get("river"), "bo", "blunt", 8))
        self.replay(c)

    def test_ally_area_shares_a_single_outlet(self):
        c = river()
        c.combat.close("river", reason="Add a pupil")
        c.people.add_person("li", Person("Li"), Body("Human"), place="pier")
        c.progression.establish("li", 11, basis="Initiate")
        c.energy.adopt("li", evidence="Rested")
        c.reserves.set("li", "stamina", Reserve(120, 120, 12), reason="Rested")
        c.combat.open("yard", (Fighter("yu"), Fighter("bo", 800), Fighter("li", 900)),
                      purpose="Protect a pupil")
        guard(c, reach_m=2)
        c.protection.attune("bo", "bell", allies=("li",), evidence="Shelter Li as well")
        heavy(c, area=2)
        c.combat.resolve("wave", "yard", "yu", "bo", Move("Wave", art="cut"),
                         reply=response("hold"))
        c.combat.exposure("yard", "li", sheltered=False, evidence="Standing beside Bo")
        h = c.combat.get("yard").history[-1]
        self.assertEqual(h.impact.interception.absorbed, 8)
        self.assertEqual(h.effects[0].interception.guardian, "bo")
        self.assertEqual(h.effects[0].interception.absorbed, 1)
        self.assertEqual(c.energy.profile("li").amount, 10**12)
        self.replay(c)

    def test_free_touch_wrong_kind_and_non_damaging_actions(self):
        c = ford()
        guard(c)
        c.combat.resolve("practice", "ford", "yu", "bo", Move("Palm"), reply=response("hold"))
        self.assertEqual(c.energy.profile("bo").amount, 10**12)
        self.assertIsNone(c.combat.get("ford").history[-1].impact.interception)
        c = river()
        guard(c, kinds=("spiritual",))
        self.assertTrue(strike(c, art="").injury)
        self.assertEqual(c.energy.profile("bo").amount, 10**12)
        c.combat.resolve("tie", "river", "yu", "bo", Move("Tie", tactic="bind"),
                         reply=response("hold"))
        self.assertEqual(c.energy.profile("bo").amount, 10**12)
        self.replay(c)

    def test_prepaid_ward_and_ordered_alternative_do_not_pay_twice(self):
        c = river()
        guard(c)
        c.defences.raise_ward("river", "bo", "mantle", evidence="Cover")
        before = c.energy.profile("bo").amount
        hit = strike(c, art="")
        self.assertEqual((hit.warded, hit.interception), (2, None))
        self.assertEqual(c.energy.profile("bo").amount, before)
        self.replay(c)

    def test_orders_cannot_grant_unlearned_arts_or_bypass_retirement(self):
        c = river()
        guard(c)
        with self.assertRaises(ValueError):
            c.protection.attune("yu", "bell", evidence="Saw this once")
        c.arts.retire("bo", "bell", reason="Lost the use")
        self.assertFalse(strike(c, art="").interception)
        self.replay(c)

    def test_universal_origins_for_both_sides_and_private_player_preview(self):
        from living_wuxia import start_world, verify_campaign
        record = dict(ability=dict(name="Golden Bell", origin="Temple", action="protect",
                                   subject="body", effect="Stop a physical blow", burden="On impact",
                                   continuance="Instinctive", resistance="Cut the weave", growth="Control"),
                      evidence="Temple training", protection=dict(kinds=["blunt"], reach_m=4))
        contact = dict(name="Feng", age=310, rank=11, site="home", role="rival",
                       history="The northern bell school", view="Cautious", arts=[record])
        c = start_world(seed=40, blueprint=dict(age=600, rank=11, site="home", arts=[record],
                        defence=dict(keep=20, conserve=30), contacts=[contact]))
        self.assertEqual(c.protection.ready("player"), ("origin/art/0",))
        self.assertEqual(c.protection.ready("contact/0"), ("contact/0/art/0",))
        self.assertEqual(c.protection.floor("player"), c.energy.profile("player").capacity / 5)
        self.assertEqual(verify_campaign(c.dumps()).stop, "scene")
        c.combat.open("gate", (Fighter("player"), Fighter("contact/0", 800)), purpose="Stop the bell")
        c.combat.resolve("hit", "gate", "player", "contact/0", Move("Palm"), reply=response("hold"))
        self.assertIsNotNone(c.combat.get("gate").history[-1].impact.interception)
        self.replay(c)

    def test_an_apprentice_cannot_pay_a_greater_world_bill_with_stamina(self):
        for rank in (1, 2, 15):
            c = river(15)
            c.combat.close("river", reason="Guard joins")
            c.people.add_person("li", Person("Li"), Body("Human"), place="pier")
            c.progression.establish("li", rank, basis="Temple")
            c.energy.adopt("li", evidence="Rested")
            c.reserves.set("li", "stamina", Reserve(120, 120, 12), reason="Rested")
            c.combat.open("yard", (Fighter("yu"), Fighter("bo", 800), Fighter("li", 900)),
                          purpose="Interpose")
            guard(c, subject="li", reach_m=2)
            c.protection.attune("li", "bell", allies=("bo",), evidence="Guard Bo")
            heavy(c)
            c.combat.resolve("wave", "yard", "yu", "bo", Move("Bell", art="cut"),
                             reply=response("hold"))
            h = c.combat.get("yard").history[-1]
            self.assertEqual(bool(h.impact.injury), rank != 15)
            self.assertEqual(bool(h.impact.interception), rank == 15)
            self.replay(c)

    def test_direct_payment_cannot_reuse_an_active_counter_or_mint_free_qi(self):
        c = river()
        guard(c, mode="convert", conversion=80)
        heavy(c)
        f = c.combat.get("river")
        self.assertIsNone(c.protection.quote(f, "bo", "blunt", 8,
                                             committed={"bo": {"qi": 50 * 10**9}}))
        self.assertEqual(strike(c, art="").interception.recovered, 0)
        self.replay(c)

    def test_compatible_gear_and_specific_player_counter_can_be_authored_at_entry(self):
        from living_wuxia import start_world
        from dataclasses import asdict
        coat = dict(name="Iron scales", gear=dict(kind="armour", material="iron",
                                                    traits=["one horn"]))
        veil = dict(ability=asdict(Ability("Veil", "Temple", "protect", "self", "Block",
                                          "On hit", "Instinct", "Pierce", "Control")),
                    protection=dict(kinds=["blunt"]), evidence="Temple training")
        thrust = dict(ability=asdict(Ability("Thrust", "Temple", "strike", "rival", "Slip inside",
                                            "Arm", "One pass", "Parry", "Control")),
                      combat=dict(kind="blunt"), pierce=dict(points=1, against=["contact/0/art/0"]),
                      evidence="Captured manual")
        contact = dict(name="Feng", age=500, rank=11, site="home", role="rival",
                       history="The northern bell school", view="Cautious", arts=[veil])
        worn = dict(veil, protection=dict(kinds=["blunt"], armour="origin/item/0"))
        c = start_world(seed=40, blueprint=dict(age=600, rank=11, site="home", arts=[thrust, worn],
                                               items=[coat], contacts=[contact]))
        f = c.combat.open("gate", (Fighter("player", armour="origin/item/0"),
                                   Fighter("contact/0", 800)), purpose="Stop the bell")
        self.assertIsNone(c.protection.quote(f, "player", "blunt", 2))
        self.assertEqual(c.protection.quote(f, "contact/0", "blunt", 2, art="origin/art/0").bypassed, 1)
        self.replay(c)
