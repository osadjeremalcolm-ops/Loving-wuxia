"""Paid decisions about an existing injury. No second health pool."""

import json
from unittest import TestCase

from living_wuxia import Ability, Chronicle, CombatMethod, Fighter, Move
from living_wuxia.combat_moves import response
from tests.test_energy import ford, teach
from tests.test_regeneration import blood, damage


def duel(rank=15):
    c = ford(rank)
    c.combat.close("ford", reason="Practice over")
    c.combat.open("fight", (Fighter("yu"), Fighter("bo", 800)), purpose="Keep the pier",
                  authority="The ford links both bodies")
    return c


def strike(c, key, zone="right wrist", *, art="", source="yu"):
    target = "yu" if source == "bo" else "bo"
    c.combat.resolve(key, "fight", source, target, Move("Strike", zone=zone, art=art),
                     reply=response("hold"))
    return c.combat.get("fight").history[-1].impact


def finish(c, key):
    p = c.regeneration.get(key)
    c.advance(p.due - c.reading(p.world))
    return c.regeneration.finish(key, evidence="Tested under load")


class Wounds(TestCase):
    def replay(self, c):
        r = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(c.dumps(), r.dumps())
        for b in ("yu", "bo"):
            self.assertEqual(c.integrity.assess(b), r.integrity.assess(b))
            self.assertEqual(tuple(c.integrity.brief(b)), tuple(r.integrity.brief(b)))
        return r

    def test_normalised_overlap_and_exactly_one_aggravation(self):
        c = duel()
        first = strike(c, "first", "right forearm").injury
        self.assertEqual(c.integrity.losses("bo", first)["physical"], 12)
        strike(c, "other", "left forearm")
        self.assertEqual(c.integrity.losses("bo", first)["physical"], 12)
        second = strike(c, "again", "RIGHT_FORE-ARM").injury
        self.assertEqual(c.integrity.losses("bo", first)["physical"], 15)
        strike(c, "third", "right arm")
        self.assertEqual(c.integrity.losses("bo", first)["physical"], 18)
        self.assertEqual(c.integrity.losses("bo", second)["physical"], 12)
        self.replay(c)

    def test_four_grazes_on_one_tendon_impair_only_that_grip(self):
        c = duel()
        c.methods.calibrate("bo", resistances={"blunt": 1}, reason="Thick skin")
        for number in range(4):
            hit = strike(c, f"cut{number}")
            self.assertEqual(hit.severity, "graze")
            r = c.integrity.assess("bo")
            self.assertEqual("right grip" in r.blocked, number == 3)
            self.assertNotIn("left grip", r.blocked)
        self.replay(c)

    def test_stabilise_prevents_one_aggravation_and_no_injury_is_erased(self):
        c = duel()
        key = strike(c, "first", "right hand").injury
        full = c.regeneration.quote("bo", key)
        p = c.regeneration.begin("bind", "bo", key, mode="stabilise", evidence="Splint")
        self.assertEqual(p.due - c.now, (full.due - c.now) / 4)
        self.assertEqual(dict(p.costs)["qi"] * 4, dict(full.costs)["qi"])
        c = self.replay(c)
        self.assertIn("right grip", finish(c, "bind").blocked)
        with self.assertRaises(ValueError):
            c.regeneration.begin("stack", "bo", key, mode="stabilise", evidence="Double")
        strike(c, "again", "Right palm")
        self.assertEqual(c.integrity.losses("bo", key)["physical"], 12)
        self.assertNotIn("stabilised", " ".join(c.regeneration.brief("bo")))
        self.replay(c)

    def test_functional_recovery_and_forced_exertion_all_realms(self):
        for rank in range(1, 31):
            with self.subTest(rank=rank):
                c = duel(rank)
                key = strike(c, "hit", source="bo").injury
                pool = "stamina" if rank == 1 else "qi"
                before = c.reserves.get("yu", pool).amount
                offer = c.regeneration.force("fight", "yu", key, use="right grip", evidence="Brace")
                self.assertEqual(c.reserves.get("yu", pool).amount, before - offer[pool])
                with self.assertRaises(ValueError):
                    c.endurance.require("yu", "right grip")
                c = self.replay(c)
                strike(c, "retort")
                self.assertEqual(c.integrity.losses("yu", key)["physical"], 15)
                with self.assertRaises(ValueError):
                    c.combat.preview("fight", "yu", "bo", Move("Strike"), reply=response("hold"))
                if rank <= 3:
                    with self.assertRaises(ValueError):
                        c.regeneration.quote("yu", key, mode="functional")
                    c.regeneration.begin("reduce", "yu", key, evidence="Reduce trauma")
                    finish(c, "reduce")
                c.regeneration.begin("fast", "yu", key, mode="functional", evidence="Grip")
                r = finish(c, "fast")
                self.assertNotIn("right grip", r.blocked)
                self.assertLess(r.vitality, 100)
                self.assertTrue(c.integrity.losses("yu", key))
                self.replay(c)

    def test_disruption_requires_matching_counter_even_for_clinical_methods(self):
        c = duel()
        blood(c)
        teach(c, "frost", method=CombatMethod(reach=2))
        c.arts.learn("bo", "frost", evidence="Studied winter")
        c.regeneration.disruptive("frost", counter="soul song", evidence="Leaves cold behind",
                                  layers=("physical",))
        key = strike(c, "cut", art="frost", source="bo").injury
        c.arts.define("stitch", Ability("Stitch", "Ferry", "heal", "Patient", "Seal", "Qi",
                                        "Breathe", "Cold", "Train"), costs={"stamina": 1})
        c.arts.learn("bo", "stitch", evidence="Learned")
        c.integrity.remedy("stitch", repairs={"physical": 5}, duration=1, evidence="Stitch")
        c = self.replay(c)
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "soul song"):
            c.integrity.begin("clinic", "bo", "yu", key, art="stitch", evidence="Stitch")
        with self.assertRaisesRegex(ValueError, "soul song"):
            c.regeneration.begin("no", "yu", key, gift="regrow", evidence="Ordinary graft")
        self.assertEqual(c.dumps(), before)
        c.regeneration.begin("yes", "yu", key, gift="soul song", evidence="Drive out frost")
        self.assertEqual(finish(c, "yes").physical, 100)
        self.replay(c)

    def test_paid_repair_interrupts_only_on_penetrating_reinjury(self):
        for ward in (True, False):
            c = duel()
            damage(c)
            if ward:
                c.defences.raise_ward("fight", "yu", "mantle", evidence="Shield")
            p = c.regeneration.begin("repair", "yu", "arm", evidence="Mend bone")
            hit = strike(c, "again", "right_forearm", source="bo")
            self.assertEqual(bool(hit.injury), not ward)
            c.advance(p.due - c.reading("sky"))
            c = self.replay(c)
            if ward:
                c.regeneration.finish("repair", evidence="Set")
            else:
                with self.assertRaisesRegex(ValueError, "changed"):
                    c.regeneration.finish("repair", evidence="Blocked")
                c.regeneration.interrupt("repair", reason="New damage")
            self.assertEqual(c.integrity.losses("yu", "arm")["physical"], 9 if ward else 29)
            self.replay(c)

    def test_severance_and_unrelated_wound_cannot_be_forced(self):
        c = duel()
        damage(c)
        c.integrity.harm("yu", "hand", site="Right palm", losses={"physical": 12},
                         blocked=("right grip",), evidence="Torn")
        with self.assertRaises(ValueError):
            c.regeneration.force("fight", "yu", "arm", use="right grip", evidence="Try")
        c.endurance.reassess("yu", "hand", None, evidence="Treated")
        blood(c)
        c.regeneration.sever("yu", "arm", function="regrow", evidence="Gone")
        with self.assertRaises(ValueError):
            c.regeneration.force("fight", "yu", "arm", use="right grip", evidence="Try again")
        with self.assertRaises(ValueError):
            c.regeneration.begin("fast", "yu", "arm", mode="functional", gift="regrow",
                                 evidence="Skip reconstruction")
        self.replay(c)

    def test_legacy_pulse_retains_exact_site_interruption_and_wire_format(self):
        c = ford()
        damage(c)
        c.regeneration.begin("old", "yu", "arm", evidence="Original", _legacy=True)
        c.integrity.harm("yu", "wrist", site="right wrist", losses={"physical": 3},
                         evidence="Distant bruise")
        finish(c, "old")
        d = json.loads(c.dumps())
        self.assertIn(["regeneration", "begin", "old", "yu", "arm", "Original", "", "",
                       ["physical", "vitality"], []], d["events"])
        self.replay(c)
