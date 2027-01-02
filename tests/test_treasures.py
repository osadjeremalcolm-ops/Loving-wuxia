"""One implement, one custody history, real costs and no personal rank transfer."""
import json
from unittest import TestCase

from living_wuxia import (Chronicle, Crop, GearProfile, Installation, Move, Recipe,
                          Ware, start_world)
from living_wuxia.combat_moves import response
from living_wuxia.grades import grade
from living_wuxia.treasures import Artifice, Relic, amplification
from tests.test_dao import loom
from tests.test_energy import ford


def equipment(c, key, relic, charge=0, body="yu", **kw):
    c.markets.register(key, Ware(key, "Whole", c.atlas.position(body), body, body), "Inspected")
    if relic.kind in ("weapon", "armour"):
        survey = GearProfile(relic.kind, "Storm bronze", grade=grade(relic.grade).major,
                             quality=relic.quality, **kw)
        c.armaments.survey(key, survey, evidence="Measured")
    c.treasures.appraise(key, relic, charge=charge, evidence="Split reed test")


def strike(c, key="blade", contact=True, **kw):
    return c.armaments.commit("yu", "strike", weapon=key, target="bo", result="Test",
                              contact=contact, **kw)


class TreasureTests(TestCase):
    def replay(self, c):
        fresh = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(fresh.dumps(), c.dumps())
        for k in c.treasures._items:
            self.assertEqual(fresh.treasures.history(k), c.treasures.history(k))
        return fresh

    def test_actual_44_grade_30_realm_matrix(self):
        for rank in range(1, 31):
            c = ford(rank)
            for n in range(1, 45):
                with self.subTest(rank=rank, grade=n):
                    key = f"blade{n}"
                    a = Artifice("sweep", "force", min(rank, grade(n).realms[1]))
                    r = Relic("weapon", n, "Old foundry", capacity=a.cost, throughput=a.cost, powers=(a,))
                    equipment(c, key, r, a.cost)
                    c.treasures.select(key, "yu", "sweep", reason="Open")
                    t = strike(c, key)
                    self.assertGreaterEqual(t.force, 2)
                    self.assertEqual(c.treasures.get(key).charge, 0)
                    self.assertEqual(c.progression.get("yu").rank, rank)
            self.replay(c)
        self.assertEqual(amplification(44), 5000)
        self.assertEqual(amplification(44, 5), 6500)
        self.assertEqual(amplification(1), 2)

    def test_cross_realm_power_is_paid_in_combat(self):
        c = ford(10)
        a = Artifice("tide", "force", 11)
        r = Relic("weapon", 24, "Storm", capacity=2*a.cost, throughput=a.cost, powers=(a,))
        self.assertEqual(a.cost, 15_000_000_000)
        equipment(c, "blade", r, 2*a.cost)
        args = ("ford", "yu", "bo", Move("Open a path", weapon="blade"))
        plain = c.combat.preview(*args, reply=response("hold"), elapsed_ms=1000)
        c.treasures.select("blade", "yu", "tide", reason="Cut")
        before = c.dumps()
        burst = c.combat.preview(*args, reply=response("hold"), elapsed_ms=1000)
        self.assertEqual(before, c.dumps())
        self.assertGreater(burst.attack.force, plain.attack.force)
        self.assertLess(burst.attack.equipment.delay, 1)
        self.assertEqual(burst.attack.costs, plain.attack.costs)
        c.combat.resolve("first", *args, reply=response("hold"), elapsed_ms=1000)
        self.assertEqual(c.treasures.get("blade").charge, a.cost)
        strike(c, contact=False)
        with self.assertRaises(ValueError):
            strike(c)
        self.assertEqual(c.progression.get("yu").rank, 10)
        c.treasures.select("blade", "yu", reason="Use the physical edge")
        for _ in range(100):
            strike(c, contact=False)
        self.assertEqual(c.treasures.get("blade").uses, 2)
        self.replay(c)

    def test_reactive_shell_uses_only_on_covered_contact(self):
        c = ford()
        p = Artifice("veil", "intercept", 11)
        r = Relic("armour", 24, "Silt", capacity=p.cost, throughput=p.cost, powers=(p,))
        equipment(c, "robe", r, p.cost)
        c.treasures.select("robe", "yu", "veil", reason="Guard")
        self.assertFalse(strike(c, "", armour="robe", zone="head").protection)
        v = strike(c, "", False, armour="robe")
        self.assertEqual(c.treasures.get("robe").charge, p.cost)
        self.assertEqual(strike(c, "", armour="robe").protection, v.protection)
        self.assertLess(strike(c, "", armour="robe").protection, v.protection)
        self.assertEqual(c.treasures.get("robe").charge, 0)
        self.replay(c)

    def test_spirit_may_withdraw_and_sale_preserves_bond(self):
        c = ford()
        c.social.propose("vow", "yu", ("bo",), "Take only the first stroke")
        equipment(c, "blade", Relic("weapon", 1, "Dream", intelligence=6,
                                     spirit="bo", agreement="vow"))
        with self.assertRaises(ValueError):
            strike(c)
        c.social.answer("vow", "bo", "accept")
        c.treasures.bind("blade", "yu", "soul", evidence="Oath")
        strike(c)
        c.social.answer("vow", "bo", "withdraw")
        with self.assertRaises(ValueError):
            strike(c)
        c.social.answer("vow", "bo", "accept")
        c.markets.fund("bo", 10, "Wages")
        c.markets.sell("blade", "yu", "bo", 10, "Property only")
        with self.assertRaises(ValueError):
            c.armaments.ready("bo", "strike", weapon="blade")
        self.replay(c)

    def test_spatial_storage_respects_custody_load_and_fuel(self):
        c = ford()
        t = c.treasures
        a = Artifice("open", "storage", 2, "ordinary")
        r = Relic("ring", 4, "River pearls", capacity=2, throughput=2,
                  powers=(a,), mass_g=1000, volume_ml=1000)
        equipment(c, "ring", r)
        equipment(c, "blade", Relic("weapon", 1, "Old bronze"))
        qi = c.reserves.get("yu", "qi").amount
        t.recharge("ring", "yu", 2, reason="Preparations")
        self.assertEqual(c.reserves.get("yu", "qi").amount, qi-2)
        t.select("ring", "yu", "open", reason="Store")
        before = c.dumps()
        for mass, volume in [(10, 1000), (1001, 1000), (1000, 1001)]:
            with self.assertRaises(ValueError):
                t.store("ring", "yu", "blade", mass_g=mass, volume_ml=volume, reason="Move")
            self.assertEqual(before, c.dumps())
        t.store("ring", "yu", "blade", mass_g=1000, volume_ml=1000, reason="Move")
        with self.assertRaises(ValueError):
            strike(c)
        with self.assertRaises(ValueError):
            c.markets.sell("blade", "yu", "bo", 1, "Double sale")
        self.replay(c)
        t.retrieve("ring", "yu", "blade", reason="Arrive")
        strike(c)
        self.assertEqual(t.get("ring").charge, 0)
        self.replay(c)

    def test_broken_component_impairs_only_its_power_and_backlash_is_real(self):
        c = loom()
        a = Artifice("cut", "scar", 11, path="edge", parts=("thread",))
        b = Artifice("slice", "pierce", 11, source="bearer")
        r = Relic("weapon", 24, "Tide", capacity=a.cost, throughput=a.cost, powers=(a, b))
        equipment(c, "blade", r, a.cost)
        t = c.treasures
        with self.assertRaises(ValueError):
            t.select("blade", "yu", "cut", reason="Try")
        c.dao.establish("yu", "edge", 3, evidence="Inherited")
        t.select("blade", "yu", "cut", reason="Use")
        self.assertEqual(c.armaments.ready("yu", "strike", weapon="blade").scar_path, "edge")
        t.damage("blade", 50, part="thread", reason="Severed")
        with self.assertRaises(ValueError):
            strike(c)
        t.select("blade", "yu", "slice", reason="Change circuit")
        self.assertEqual(dict(strike(c).costs)["qi"], b.cost)
        self.assertEqual(t.get("blade").integrity, 40)
        t.bind("blade", "yu", "life", evidence="Reciprocal")
        c.armaments.damage("blade", 100, reason="Shattered")
        self.assertLess(c.integrity.assess("yu").spirit, 100)
        self.assertEqual(t.get("blade").charge, 0)
        self.replay(c)

    def test_legacy_forge_new_refit_and_salvage(self):
        c = start_world(seed=42, blueprint=dict(
            people="human", rank=3, family={"kind": "none"}, site="home", coins=5000))
        c.estates.establish("yard", "player", "home", buildings=[Installation("forge", 1, 5)])
        c.harvest.reap("ore", Crop("Iron reed", "stems", "home", "player", 1, 20,
                                   "Grower", "Maker", "player", "No claim", "Family crop"))
        recipe = Recipe("weapon", "Needle", "Thread the reed")
        job = c.fabrication.begin("needle", "yard", "player", recipe, inputs={"ore": 1},
                                  skill=5, material=5, evidence="Temper in ice.")
        c.advance(job.duration)
        c.fabrication.finish("needle")
        t = c.treasures
        a = Artifice("drive", "force", 2, "ordinary")
        r = Relic("weapon", 4, "Ice", quality=job.quality, capacity=10, throughput=2, powers=(a,))
        t.appraise("needle", r, charge=10, evidence="Tested")
        t.select("needle", "player", "drive", reason="Open")
        for _ in range(3):
            c.fabrication.use("needle", "player", "strike", target="post", result="Drill")
        self.assertEqual(t.get("needle").charge, 7)
        self.assertLess(c.armaments.profile("needle").condition, 100)
        for op in ("repair", "nourish", "awaken"):
            t.refit("needle", "player", "ore", estate="yard", operation=op, reason="New metal")
        self.assertEqual(c.armaments.profile("needle").condition, 100)
        self.assertEqual(t.get("needle").relic.intelligence, 1)
        self.assertGreater(t.get("needle").relic.capacity, 10)
        self.assertEqual(c.harvest.available("ore"), 16)
        equipment(c, "cell", Relic("battery", 4, "Ice", capacity=9, throughput=9), body="player")
        self.assertEqual(t.salvage("needle", "player", "cell", reason="Reclaim"), 7)
        self.assertEqual(t.get("cell").charge, 7)
        with self.assertRaises(ValueError):
            c.armaments.ready("player", "strike", weapon="needle")
        self.replay(c)

    def test_replay_rejects_a_forged_core_receipt(self):
        c = ford()
        a = Artifice("sweep", "force", 3)
        r = Relic("weapon", 4, "Old foundry", capacity=a.cost, throughput=a.cost, powers=(a,))
        equipment(c, "blade", r, a.cost)
        c.treasures.select("blade", "yu", "sweep", reason="Open")
        strike(c)
        data = json.loads(c.dumps())
        data["events"][-1][-2][0][3] += 1
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_anchored_cell_can_transfer_only_the_paid_charge(self):
        c = ford(3)
        t = c.treasures
        c.estates.establish("mill", "yu", "pier", buildings=[Installation("forge", 1, 4)])
        a = Artifice("feed", "supply", 3)
        r = Relic("millstone", 4, "Granite", capacity=a.cost, throughput=a.cost,
                  powers=(a,), estate="mill")
        equipment(c, "stone", r, a.cost)
        t.select("stone", "yu", "feed", reason="Power the gate")
        with self.assertRaises(ValueError):
            t.supply("stone", "yu", "bo", reason="No space")
        self.assertEqual(t.get("stone").charge, a.cost)
        c.reserves.spend("bo", {"qi": a.cost}, reason="Gate")
        t.supply("stone", "yu", "bo", reason="Replace")
        self.assertEqual(t.get("stone").charge, 0)
        self.assertEqual(c.energy.profile("bo").amount, c.energy.profile("bo").capacity)
        self.replay(c)
