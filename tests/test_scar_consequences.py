"""Verify inspections against actual footprints, local assets and the journal."""

import json
from unittest import TestCase

from living_wuxia import Ability, Chronicle, Crop, Gate, Move, Passage, Place
from living_wuxia.combat_moves import response
from living_wuxia.geography import Route
from living_wuxia.wilds import Ecology
from tests.test_battlefield_damage import survey
from tests.test_combat_expression import art, court


def strike(c, key="crest", area=4):
    art(c, key, area=area, reach=20)
    c.combat.resolve(key, "ford", "sen", "su", Move("Raise the river", art=key),
                     reply=response("hold"))
    return c.combat.get("ford").history[-1].event


def stock(c):
    c.harvest.reap("sacks", Crop("Tea", "sack", "bank", "sen", 2, 5,
                                "Su", "Sen", "Sen", "None", "Ferry stores"))
    c.economy.open("yard", "bank", reason="Landing auction")
    c.economy.revise("yard", "tea", reference=20, normal=10, reason="Weekly price")
    c.economy.offer("yard", "tea", "sacks", seller="sen", reason="Counted")


def mirror(c):
    c.add_world("pool", parent="sky")
    c.atlas.add_place("stairs", Place("pool", "Lower stairs"))
    for name, a, b in (("up", "stairs", "bank"), ("down", "bank", "stairs")):
        c.link(name, Passage(c.atlas.place(a).world, c.atlas.place(b).world))
        c.gates.open(name, Gate(a, b, ("cargo", "power")), reason="Mirrored door")


class AftermathTests(TestCase):
    def replay(self, c):
        r = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(c.dumps(), r.dumps())
        return r

    def reject(self, c, *args, **kw):
        before = c.dumps()
        with self.assertRaises((KeyError, ValueError)):
            c.battlefield_damage.expose(*args, evidence="A report", **kw)
        self.assertEqual(c.dumps(), before)

    def test_actual_loss_moves_one_market_without_imposing_a_tariff(self):
        c = court()
        stock(c)
        event = strike(c)
        d = c.battlefield_damage
        args = event, "stock", "sacks", 4700
        before = c.dumps()
        self.assertEqual(d.inspect(*args, resistance=10).force, 7)
        self.assertIsNone(d.inspect(*args, resistance=17))
        self.assertEqual(before, c.dumps())
        for lost in (0, 11, True, -1):
            self.reject(c, *args, lost=lost)
        self.assertEqual(c.economy.ask("yard", "tea"), 20)
        c.harvest.allocate("sacks", "rescued", 1, holder="su", reason="After the flood")
        self.reject(c, event, "stock", "rescued", 700, lost=1)
        hit = d.expose(*args, resistance=10, lost=6, evidence="Six sacks washed away")
        self.assertEqual((hit.force, hit.lost), (7, 6))
        self.reject(c, *args, lost=1)
        self.assertEqual(d.damage(event), (hit,))
        self.assertEqual(c.harvest.history("sacks")[-1].related, event)
        c.expressions.repair(event, evidence="Refilled the embankment")
        r = self.replay(c)
        self.assertEqual(r.harvest.balance("sacks").lost, 6)
        self.assertEqual(r.harvest.balance("sacks").total, 10)
        self.assertEqual(r.economy.stock("yard", "tea"), {"sacks": 3})
        self.assertEqual(r.economy.ask("yard", "tea"), 27)
        self.assertEqual(r.battlefield_damage.damage(event), (hit,))

    def test_severing_one_direction_cuts_its_conduit_until_separate_repair(self):
        c = court()
        mirror(c)
        c.arts.define("lamp", Ability("Lamp", "School", "carry", "Road", "Glow", "Oil",
                                      "An hour", "Rain", "Brighten", conduit="up"))
        c.arts.learn("sen", "lamp", evidence="Instruction")
        c.arts.invoke("burn", "lamp", "sen", target="bank", result="Lit")
        event = strike(c)
        args = event, "gate", "up", 700
        self.reject(c, *args, resistance=29)
        self.reject(c, *args, lost=1)
        self.assertTrue(c.arts.active("burn"))
        c.battlefield_damage.expose(*args, resistance=28, evidence="Source glass cracked")
        self.assertFalse(c.arts.active("burn"))
        c.expressions.repair(event, evidence="Replanted the bank")
        r = self.replay(c)
        self.assertIsNone(r.gates.preview("up", "cargo"))
        self.assertIsNotNone(r.gates.preview("down", "cargo"))
        r.gates.reopen("up", reason="Mirror recast")
        self.assertIsNotNone(r.gates.preview("up", "cargo"))
        self.assertFalse(self.replay(r).arts.active("burn"))

    def test_environmental_recovery_respects_ownership(self):
        c = court()
        c.atlas.add_place("dock", Place("sky", "Sun dock"))
        c.atlas.add_route("cross", Route("bank", "dock", duration=1))
        c.atlas.set_route_conditions("cross", delay=2, reason="Unrelated toll")
        c.wilds.add("fish", Ecology("bank", "shoal", "feeding", "roe"))
        event = strike(c)
        d = c.battlefield_damage
        d.expose(event, "route", "cross", 700, resistance=29, evidence="Debris")
        d.expose(event, "habitat", "fish", 700, evidence="Silt on the beds")
        self.assertEqual(self.replay(c).atlas.conditions("cross").delay, 62)
        c.expressions.repair(event, evidence="Debris lifted")
        self.reject(c, event, "route", "cross", 700)
        r = self.replay(c)
        self.assertEqual(r.atlas.conditions("cross").delay, 2)
        pressure, = r.wilds.active("fish")
        self.assertTrue(r.wilds.pressure(pressure).blocks)
        r.wilds.resolve(pressure, reason="Clean spawning beds")
        self.assertFalse(self.replay(r).wilds.active("fish"))

    def test_original_survey_including_misses_and_shared_veins_stands(self):
        c = court()
        survey(c)
        event = strike(c)
        for kind, key in (("spring", "forge"), ("spring", "kiln"), ("habitat", "heron"),
                          ("habitat", "fish"), ("route", "cross")):
            self.reject(c, event, kind, key, 700)
        self.assertEqual(c.husbandry.spring("kiln").condition, 83)
        self.assertFalse(self.replay(c).wilds.active("heron"))

    def test_site_altitude_timing_and_identity(self):
        c = court()
        mirror(c)
        c.wilds.add("reed", Ecology("stairs", "crop", "buds", "bloom"))
        c.combat.position("ford", "su", altitude_mm=3000, evidence="A leap")
        event = strike(c)
        self.reject(c, event, "habitat", "reed", 700)
        self.reject(c, event, "gate", "up", 3400)
        self.reject(c, event, "gate", "up", True)
        self.reject(c, "other", "gate", "up", 700)
        self.reject(c, event, "gate", "up", 700, resistance=-1)

        stock(c)
        self.reject(c, event, "stock", "sacks", 700, lost=1)
        c.gates.close("up", reason="Inspection")
        c.gates.reopen("up", reason="Cleared")
        self.reject(c, event, "gate", "up", 700)
        self.assertFalse(self.replay(c).battlefield_damage.damage(event))

    def test_all_realms_and_forged_duplicate(self):
        for rank in range(1, 31):
            with self.subTest(rank=rank):
                c = court(rank, rank)
                stock(c)
                event = strike(c)
                hit = c.battlefield_damage.expose(event, "stock", "sacks", 700,
                                                  lost=1, evidence="One broken seal")
                self.assertEqual(hit.force, 3 * rank)
                self.assertEqual(self.replay(c).harvest.balance("sacks").lost, 1)
        data = json.loads(c.dumps())
        data["events"].append(data["events"][-1])
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
