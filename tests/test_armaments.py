"""Readiness is a fresh inspection, and a contact spends the actual item."""
import json
from fractions import Fraction
from unittest import TestCase

from living_wuxia import Chronicle, Crop, Installation, Recipe, Ware, start_world
from living_wuxia.armaments import GearProfile


class ArmamentsTests(TestCase):
    def setUp(self):
        self.c = c = start_world(seed=42, blueprint=dict(
            people="human", rank=3, family={"kind": "none"}, site="home",
            qi=6, qi_capacity=10, qi_outlet=1, coins=5000))
        c.estates.establish("yard", "player", "home",
                            buildings=[Installation(k, 1, 5, grade=11)
                                       for k in ("forge", "furnace", "library")])
        c.harvest.reap("reed", Crop("Iron reed", "stems", "home", "player", 1, 20,
                                    "Grower", "Maker", "player", "No claim", "Family crop"))
        self.gear = c.armaments

    def make(self, key, kind, qty=1, **fields):
        recipe = Recipe(kind, key, f"Strength of {key}", action="strike", **fields)
        job = self.c.fabrication.begin(key, "yard", "player", recipe, inputs={"reed": qty},
                                       skill=5, material=5, evidence="The forge test.")
        self.c.advance(job.duration)
        self.c.fabrication.finish(key)

    def use(self, contact=True, **options):
        return self.gear.commit("player", "strike", target="post", contact=contact,
                                result="Contact" if contact else "Miss", **options)

    def replay(self):
        restored = Chronicle.loads(self.c.dumps(compact=True))
        self.assertEqual(restored.dumps(), self.c.dumps())
        return restored

    def test_passive_coverage_miss_and_deterioration(self):
        self.make("plates", "armour")
        self.gear.survey("plates", GearProfile(
            "armour", "Heat-woven bronze", covers=("torso", "tail"), resists=("pierce",),
            mass_g=7200), evidence="Two fitted sections.")
        old = self.c.dumps()
        v = self.gear.ready("player", "guard", armour="plates", zone="tail", kind="pierce")
        self.assertEqual(v.protection, 3)
        self.assertEqual(v.delay, 36)
        self.assertEqual(old, self.c.dumps())
        self.assertFalse(self.use(armour="plates", kind="mental").protection)
        self.assertFalse(self.use(armour="plates", zone="head", kind="pierce").protection)
        self.use(False, armour="plates", kind="pierce")
        self.assertEqual(self.gear.charges("plates"), 15)
        self.use(armour="plates", kind="pierce")
        self.assertEqual(self.gear.charges("plates"), 14)
        self.assertEqual(self.gear.profile("plates").condition, 97)
        self.gear.damage("plates", 63, reason="Crushed by a cart.")
        self.assertLess(self.use(armour="plates", kind="pierce").protection, v.protection)
        self.gear.damage("plates", 100, reason="Shattered.")
        self.assertEqual(self.use(armour="plates", kind="pierce").protection, 0)
        self.assertEqual(self.replay().armaments.charges("plates"), 13)

    def test_ward_exhaustion_and_outlet_are_not_immunity(self):
        self.make("seal", "armour", release=1)
        self.make("blade", "weapon", release=1)
        self.gear.survey("seal", GearProfile("armour", "Reed", covers=("torso", "no incoming strike")),
                         evidence="A torso plate.")
        attack = self.use(armour="seal", zone="no incoming strike")
        self.assertFalse(attack.armour_active)
        self.assertEqual(attack.costs, ())
        self.assertGreater(attack.delay, 0)
        self.assertEqual(self.gear.charges("seal"), 15)
        self.assertEqual(self.gear.profile("seal").condition, 100)
        v = self.use(False, armour="seal")
        self.assertTrue(v.armour_active)
        self.assertEqual(self.gear.charges("seal"), 14)
        self.assertEqual(self.gear.profile("seal").condition, 100)
        v = self.use(False, armour="seal", weapon="blade")
        self.assertEqual(v.costs, (("qi", 1),))
        self.assertFalse(v.armour_active)
        self.assertEqual(self.gear.charges("seal"), 14)
        self.assertEqual(self.gear.charges("blade"), 14)
        self.assertEqual(self.c.reserves.get("player", "qi").amount, 4)
        for _ in range(4):
            self.use(armour="seal")
        self.assertFalse(self.use(armour="seal").protection)
        old = self.c.dumps()
        with self.assertRaises(ValueError):
            self.use(weapon="blade")
        self.assertEqual(old, self.c.dumps())
        self.replay()

    def test_weapon_and_armour_have_independent_contact(self):
        self.make("blade", "weapon", release=1)
        self.make("plate", "armour")
        both = dict(weapon="blade", armour="plate")
        self.use(True, armour_contact=False, **both)
        self.assertEqual(self.gear.charges("blade"), 14)
        self.assertEqual(self.gear.profile("blade").condition, 97)
        self.assertEqual(self.gear.charges("plate"), 15)
        self.assertEqual(self.gear.profile("plate").condition, 100)
        self.use(False, armour_contact=True, **both)
        self.assertEqual(self.gear.charges("blade"), 13)
        self.assertEqual(self.gear.profile("blade").condition, 97)
        self.assertEqual(self.gear.charges("plate"), 14)
        self.assertEqual(self.gear.profile("plate").condition, 97)
        with self.assertRaises(ValueError):
            self.use(True, armour_contact=1, **both)
        self.assertEqual(self.replay().reserves.get("player", "qi").amount, 4)

    def test_active_pill_is_rechecked_and_expired_or_toxic_doses_cannot_help(self):
        self.make("cord", "weapon", release=1)
        self.make("dew", "pill", qty=3, duration=30)
        c = self.c
        c.fabrication.dose("dew", "player")
        notes = " ".join(self.gear.brief("player"))
        self.assertIn("30 local min left", notes)
        self.assertIn("1 qi/activation", notes)
        view = self.gear.ready("player", "strike", weapon="cord", pill="dew")
        self.assertEqual((view.equipment, view.circumstances), (2, 2))
        with self.assertRaises(ValueError):
            self.gear.ready("player", "parry", pill="dew")
        c.advance(30)
        before = c.dumps()
        with self.assertRaises(ValueError):
            self.use(weapon="cord", pill="dew")
        self.assertEqual(before, c.dumps())
        c.fabrication.dose("dew", "player")
        c.fabrication.dose("dew", "player", risked=True)
        self.assertEqual(self.use(weapon="cord").circumstances, -2)
        self.assertEqual(self.use(pill="dew").circumstances, -2)
        self.replay()

    def test_grade_changes_capability_without_inflating_the_roll(self):
        self.make("simple", "weapon")
        self.make("peak", "weapon", grade=11)
        ordinary = self.use(weapon="simple")
        rare = self.use(weapon="peak")
        self.assertEqual(ordinary.equipment, rare.equipment)
        self.assertGreater(rare.force, ordinary.force)
        self.assertGreater(rare.penetration, ordinary.penetration)
        self.assertEqual(self.gear.charges("peak"), 164)
        self.gear.damage("peak", 70, reason="Edge turned.")
        self.assertLess(self.c.fabrication.factor("peak", "player", "strike").amount, 2)
        self.gear.damage("peak", 30, reason="Snapped.")
        with self.assertRaises(ValueError):
            self.c.fabrication.use("peak", "player", "strike", target="post", result="Hit")
        self.replay()

    def test_unforged_gear_uses_a_real_item_and_survives_sale(self):
        c = self.c
        c.markets.register("pike", Ware("Pike", "Worn", "home", "player", "player"),
                           reason="From the guardhouse.")
        measure = GearProfile("weapon", "Glass reed", reach_cm=245, mass_g=3000,
                              quality=4, hardness=5, toughness=1, condition=90)
        self.gear.survey("pike", measure, evidence="Inspected the haft.")
        with self.assertRaises(ValueError):
            self.gear.survey("pike", measure, evidence="Second grant.")
        v = self.use(weapon="pike")
        self.assertEqual((v.reach, v.delay, v.penetration), (Fraction(245, 100), 60, 2))
        self.assertEqual(self.gear.profile("pike").condition, 85)
        c.atlas.locate("carrier", "home", reason="Delivery")
        c.markets.sell("pike", "player", "carrier", 2, "Sale")
        with self.assertRaises(ValueError):
            self.use(weapon="pike")
        received = self.gear.ready("carrier", "strike", weapon="pike")
        self.assertEqual((received.equipment, received.reach, received.delay), (1, v.reach, 60))
        self.assertEqual(self.replay().armaments.charges("pike"), 11)

    def test_missing_gear_or_body_trait_and_real_depletion(self):
        self.assertEqual(Recipe("weapon", "Hook", "Push").action, "strike")
        self.assertEqual(Recipe("armour", "Cowl", "Dampen").action, "guard")
        before = self.c.dumps()
        for key in (None, " ", False):
            with self.assertRaises(ValueError):
                self.use(weapon=key)
        self.assertEqual(self.c.dumps(), before)
        self.make("gauntlet", "weapon", traits=("claws",))
        with self.assertRaises(ValueError):
            self.use(weapon="gauntlet")
        self.make("veil", "armour")
        for _ in range(15):
            self.assertTrue(self.use(armour="veil").armour_active)
        self.assertEqual(self.gear.charges("veil"), 0)
        self.assertFalse(self.use(armour="veil").armour_active)
        self.assertGreater(self.replay().armaments.profile("veil").condition, 0)

    def test_compromised_armour_cannot_protect_its_former_wearer(self):
        self.make("robe", "armour")
        self.c.atlas.locate("carrier", "home", reason="Delivery")
        self.c.fabrication.sell("robe", "carrier", "neighbourhood", price=2, reason="Bargain")
        self.assertEqual(self.use(armour="robe").protection, 0)
        view = self.gear.ready("carrier", "guard", armour="robe")
        self.assertEqual(view.protection, 3)
        self.assertEqual(self.replay().armaments.charges("robe"), 15)

    def test_severed_ward_is_salvage(self):
        self.make("robe", "armour", release=1)
        c = self.c
        c.creation.refit("robe", "player", c.creation.get("robe").finish,
                         sever=("robe",), reason="Removed the embroidery.")
        view = self.use(armour="robe")
        self.assertEqual((view.protection, view.costs), (0, ()))
        self.assertIn("Unavailable", " ".join(self.gear.brief("player")))
        c.atlas.locate("carrier", "home", reason="Delivery")
        with self.assertRaises(ValueError):
            c.fabrication.sell("robe", "carrier", "neighbourhood", reason="Ordinary sale")
        c.fabrication.sell("robe", "carrier", "neighbourhood", price=1, reason="Salvage")
        self.assertEqual(self.replay().armaments.charges("robe"), 0)

    def test_measured_function_survives_publication(self):
        self.make("arc", "technique", functions=("gather and retain qi",))
        self.assertEqual(self.replay().arts.ability("arc").functions, ("gather and retain qi",))
        with self.assertRaises(ValueError):
            self.make("nonsense", "weapon", functions=("climb",))

    def test_false_charge_receipt_rejected(self):
        self.make("iron", "weapon", release=1)
        self.use(weapon="iron")
        record = json.loads(self.c.dumps())
        record["events"][-1][-2][0][1] += 1
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(record))
