"""Use actual domain clashes and area releases on a surveyed battle line."""

from dataclasses import replace
from fractions import Fraction
from unittest import TestCase

from living_wuxia import Chronicle, Installation, Move, Place, Release
from living_wuxia.combat_moves import response
from living_wuxia.geography import Route
from living_wuxia.wilds import Ecology
from tests.test_combat_expression import court, art, field


def contest(c, nodes=("third", "fourth", "fifth")):
    field(c, "sen", "strike", "east", ("first", "second"))
    field(c, "su", "guard", "west", nodes)
    return (("ford", "sen", "su", Move("Press the anchors", formation="east")),
            replace(response("guard"), formation="west"))


def survey(c):
    c.atlas.add_place("dock", Place("sky", "Sun dock"))
    c.atlas.add_route("cross", Route("bank", "dock", duration=1))
    c.wilds.add("fish", Ecology("bank", "shoal", "feeding", "roe"))
    c.wilds.add("heron", Ecology("bank", "wader", "fishing", "flight"))
    for estate in ("forge", "kiln"):
        c.estates.establish(estate, "sen", "bank", buildings=(Installation("forge", 1, 3),))
    c.husbandry.link("forge", grade=3, reason="Lake")
    c.husbandry.link("kiln", grade=3, vein="forge/spring", reason="Same lake")
    d = c.battlefield_damage
    for kind, key, at in (("route", "cross", 1400), ("habitat", "fish", 1400),
                          ("habitat", "heron", 4800), ("spring", "forge", 4700),
                          ("spring", "kiln", 4700)):
        d.mark("bank", kind, key, at, evidence="Ferry survey")


class LastingBattlefieldTests(TestCase):
    def replay(self, c):
        r = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(c.dumps(), r.dumps())
        self.assertEqual(c.atlas.environments("bank"), r.atlas.environments("bank"))
        return r

    def test_opposed_fields_and_real_anchor_loss(self):
        c = court()
        args, reply = contest(c)
        d = c.battlefield_damage
        d.aim("ford", "sen", "live/west", "fourth", evidence="The second wall is cracked")
        self.assertEqual(c.combat.preview(*args, reply=reply).attack.aid.circumstances, -1)
        c.combat.resolve("a", *args, reply=reply, face=20)
        self.assertEqual(d.strain("live/west"), 2)
        self.assertEqual(c.combat.preview(*args, reply=reply).defence.aid.circumstances, -1)
        c.combat.resolve("b", *args, reply=reply, face=20)
        event = c.combat.get("ford").history[-1].event
        self.assertEqual(d.clash(event).severed, "fourth")
        self.assertEqual(c.expressions.field("live/west"), (2, Fraction(8, 3)))
        self.assertEqual(d.strain("live/west"), 0)
        self.assertIn("lost fourth", " ".join(c.combat.brief("sen")))
        with self.assertRaisesRegex(ValueError, "opposing"):
            d.aim("ford", "sen", "live/west", "fourth", evidence="Again")
        self.assertEqual(self.replay(c).battlefield_damage.clash(event), d.clash(event))

    def test_defence_can_win_a_clash_and_bracing_costs_a_real_release(self):
        c = court()
        args, reply = contest(c)
        c.combat.resolve("block", *args, reply=reply, face=1)
        self.assertEqual(c.battlefield_damage.strain("live/east"), 2)
        self.assertEqual(c.battlefield_damage.brace("east", evidence="Hold the pylons"), {"qi": 2})
        self.assertEqual(c.reserves.get("sen", "qi").amount, 96)
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "pressure"):
            c.battlefield_damage.brace("east", evidence="Again")
        self.assertEqual(before, c.dumps())
        self.assertEqual(self.replay(c).battlefield_damage.strain("live/east"), 0)

    def test_last_anchor_causes_one_backlash(self):
        c = court()
        args, reply = contest(c, ("last",))
        for key in ("a", "b"):
            c.combat.resolve(key, *args, reply=reply, face=20)
        self.assertFalse(c.arts.active("live/west"))
        self.assertEqual(c.expressions.field("live/west"), (0, 0))
        self.assertEqual(self.replay(c).integrity.assess("su").inner_world, 75)
        with self.assertRaises(ValueError):
            c.combat.preview(*args, reply=reply)

    def test_ground_route_ecology_and_shared_spring_have_independent_repairs(self):
        c = court()
        survey(c)
        art(c, "water", area=4)
        args = ("ford", "sen", "su", Move("Flood", art="water"))
        r = response("hold")
        m = c.combat.action(*args, reply=r)
        before = c.dumps()
        hits = c.battlefield_damage.forecast(m)
        self.assertEqual(c.dumps(), before)
        self.assertEqual([(h.kind, h.force) for h in hits],
                         [("route", 33), ("habitat", 33), ("spring", 17)])
        c.combat.resolve("break", *args, reply=r)
        event = c.combat.get("ford").history[-1].event
        self.assertEqual(self.replay(c).battlefield_damage.damage(event), hits)
        self.assertTrue(c.atlas.conditions("cross").closed)
        self.assertFalse(c.wilds.active("heron"))
        self.assertTrue(c.wilds.pressure(c.wilds.active("fish")[0]).blocks)
        self.assertEqual(c.husbandry.spring("forge").condition, 83)
        self.assertEqual(c.husbandry.spring("forge"), c.husbandry.spring("kiln"))
        self.assertEqual(c.atlas.vein("forge/spring").renewal, Fraction(249, 100))
        c.atlas.set_route_conditions("cross", delay=2, reason="Independent toll")
        c.expressions.repair(event, evidence="Rebuilt the bridge")
        r = self.replay(c)
        self.assertFalse(r.atlas.conditions("cross").closed)
        self.assertEqual(r.atlas.conditions("cross").delay, 2)
        self.assertTrue(r.wilds.active("fish"))
        self.assertEqual(r.husbandry.spring("kiln").condition, 83)

    def test_all_realms_share_proportionate_ground_damage_and_absorption(self):
        for rank in range(1, 31):
            with self.subTest(rank=rank):
                c = court(rank, rank)
                c.wilds.add("rice", Ecology("bank", "crop", "sprouting", "seed"))
                c.battlefield_damage.mark("bank", "habitat", "rice", 700, resistance=3,
                                          evidence="The bank shelters the beds")
                art(c, "billow", area=3)
                m = Move("Throw", art="billow")
                c.combat.resolve("spill", "ford", "sen", "su", m, reply=response("hold"))
                self.assertEqual(bool(c.wilds.active("rice")), rank > 1)
                self.assertEqual(len(c.expressions.scars("bank")), 1)
                self.replay(c)

    def test_restraint_practice_and_altitude(self):
        for condition in ("focus", "sparring", "aloft"):
            with self.subTest(case=condition):
                c = court(sparring=condition == "sparring")
                survey(c)
                art(c, "wave", area=4, reach=20)
                if condition == "focus":
                    c.expressions.bind("wave", Release(shape="focus"), evidence="One point")
                if condition == "aloft":
                    c.combat.position("ford", "su", altitude_mm=4500, evidence="Leapt")
                c.combat.resolve("wave", "ford", "sen", "su", Move("Swell", art="wave"),
                                 reply=response("hold"))
                self.assertFalse(c.atlas.conditions("cross").closed)
                self.assertEqual(c.husbandry.spring("forge").condition, 100)
                self.assertFalse(c.wilds.active("fish"))
                self.replay(c)

    def test_counter_hits_the_advanced_position(self):
        c = court()
        c.combat.position("ford", "su", at_mm=10_000, evidence="On the far bank")
        c.wilds.add("lotus", Ecology("bank", "bed", "growing", "seed"))
        d = c.battlefield_damage
        d.mark("bank", "habitat", "lotus", 9500, evidence="By the landing")
        art(c, "surge", "su", "counter", area=1, reach=2)
        attack = Move("Rush", advance_mm=9500)
        counter = Move("Lift the earth", tactic="counter", action="counter", art="surge")
        args = "ford", "sen", "su", attack
        action = c.combat.action(*args, reply=counter)
        self.assertFalse(d.forecast(action))
        self.assertEqual(d.forecast(action, counter=True)[0].key, "lotus")
        c.combat.resolve("rush", *args, reply=counter, face=1)
        self.assertEqual(c.expressions.scars("bank")[0].centre_mm, 9500)
        self.assertTrue(self.replay(c).wilds.active("lotus"))

    def test_sparring_will_not_rupture_the_domains(self):
        c = court(sparring=True)
        args, reply = contest(c)
        c.combat.resolve("block", *args, reply=reply, face=1)
        self.assertEqual(c.battlefield_damage.strain("live/east"), 0)
        self.assertIsNone(c.battlefield_damage.clash(c.combat.get("ford").history[0].event))
        self.replay(c)
