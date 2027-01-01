"""Paid recovery on a running combat clock. No parallel health pool."""

from dataclasses import replace
from fractions import Fraction
from unittest import TestCase

from living_wuxia import Ability, Chronicle, Move, Turning, energy_scale
from living_wuxia.combat_moves import response
from living_wuxia.gifts import Gift
from tests.test_energy import ford
from tests.test_integrity import clinic, stitch, teach, wound


def damage(c):
    c.integrity.harm("yu", "arm", site="Right arm", losses={"physical": 26, "vitality": 13},
                     evidence="Bone split at the elbow", blocked=("right grip",))


def blood(c):
    g = Gift("Stag", "bloodline", "Valley", "Blood", "Growth", "Graft",
             "Winter dormancy", "Second antler", expressions=("regrow", "soul song"))
    c.gifts.grant("antler", "yu", g, reason="Inheritance")
    return g


class PulseTests(TestCase):
    def replay(self, c):
        r = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(c.dumps(), r.dumps())
        self.assertEqual(c.regeneration.active, r.regeneration.active)
        return r

    def test_costs_and_local_deadlines_all_thirty_realms(self):
        previous = None
        for rank in range(1, 31):
            with self.subTest(rank=rank):
                c = ford(rank)
                damage(c)
                key = "qi" if rank >= 2 else "stamina"
                before = c.reserves.get("yu", key).amount
                unchanged = c.dumps()
                quote = c.regeneration.quote("yu", "arm")
                self.assertEqual(c.dumps(), unchanged)
                p = c.regeneration.begin("bind", "yu", "arm", evidence="Join the fibres")
                self.assertEqual(p, quote)
                if previous:
                    self.assertLess(p.due, previous)
                previous = p.due
                price = energy_scale(rank).cost("defence") if rank >= 2 else 1
                self.assertEqual(c.reserves.get("yu", key).amount, before - price)
                c.change_rate("sky", 2, reason="Fast water")
                c.advance(p.due / 2)
                c = self.replay(c)
                r = c.regeneration.finish("bind", evidence="Examined")
                self.assertEqual(r.physical, min(100, 74 + rank + 2))
                self.assertEqual(r.vitality, min(100, 87 + rank + 2))
                self.assertFalse(c.regeneration.active)
                self.replay(c)

    def test_real_exchange_stops_for_tied_questions_and_resumes(self):
        c = ford()
        damage(c)
        c.intervals.schedule("bell", Turning("sky", Fraction(1, 30), "Bell", "Retreat?"))
        p = c.regeneration.begin("mend", "yu", "arm", evidence="Close wound")
        self.assertIn("mend", " ".join(c.integrity.brief("yu")))
        self.assertEqual(p.due, Fraction(1, 30))
        self.assertEqual(dict(p.costs), {"qi": 250_000_000})
        stop = c.combat.resolve("slow", "ford", "yu", "bo", Move("Observe", tactic="feint"),
                                reply=response("hold"), elapsed_ms=6000, face=14)
        self.assertEqual((stop.reason, stop.due, c.now), ("question", ("bell", "mend"), p.due))
        c = self.replay(c)
        reading = c.regeneration.finish("mend", evidence="Joint remains stiff")
        self.assertEqual(c.intervals.due(), ("bell",))
        self.assertEqual(reading.physical, 87)
        self.assertIn("right grip", reading.blocked)
        c.intervals.resolve("bell", "Keep fighting")
        self.assertEqual(c.turns.run("slow").reason, "complete")
        self.assertEqual(c.now, Fraction(1, 10))
        self.assertEqual(len(c.combat.get("ford").history), 1)
        self.replay(c)

    def test_limb_requires_real_function_and_payment_for_each_stage(self):
        c = ford()
        damage(c)
        g = blood(c)
        c.regeneration.sever("yu", "arm", function="regrow", evidence="Forearm lost")
        for kwargs in ({}, {"gift": "soul song"}, {"gift": "fictitious"}):
            with self.assertRaises(ValueError):
                c.regeneration.begin("fail", "yu", "arm", evidence="No graft", **kwargs)
        q = c.regeneration.begin("first", "yu", "arm", gift="regrow", evidence="Socket")
        self.assertEqual(q.due, Fraction(1, 10))
        self.assertEqual(dict(q.costs), {"qi": 15_000_000_000})
        c.advance(q.due)
        r = c.regeneration.finish("first", evidence="Buds")
        self.assertIn("right grip", r.blocked)
        self.assertEqual(c.integrity.losses("yu", "arm"), {"physical": 13})
        c.regeneration.begin("second", "yu", "arm", gift="regrow", evidence="Bone")
        c.gifts.change("antler", replace(g, dormant="Cold"), reason="Frost")
        c.gifts.change("antler", g, reason="Sun")
        c.advance(q.due)
        with self.assertRaises(ValueError):
            c.regeneration.finish("second", evidence="Blocked")
        c.regeneration.interrupt("second", reason="Pattern lost")
        self.assertEqual(c.integrity.losses("yu", "arm"), {"physical": 13})
        c.regeneration.begin("third", "yu", "arm", gift="regrow", evidence="Bone")
        c.advance(q.due)
        r = c.regeneration.finish("third", evidence="Fingers close on command")
        self.assertNotIn("right grip", r.blocked)
        self.assertEqual(c.energy.profile("yu").amount, 955_000_000_000)
        self.assertFalse(self.replay(c).endurance.active("yu"))

    def test_deeper_injury_and_a_trained_method(self):
        c = ford()
        c.integrity.harm("yu", "mind", site="Spirit", losses={"spirit": 12}, evidence="Echo")
        c.arts.define("hum", Ability("Song", "Vale", "heal", "Spirit", "Soothe", "Qi", "Beat",
                                    "Silence", "Practise", requires=("bell",)), costs={"stamina": 2})
        before = c.dumps()
        for kwargs in ({}, {"art": "hum", "conditions": ("bell",)}):
            with self.assertRaises(ValueError):
                c.regeneration.begin("fail", "yu", "mind", layers=("spirit",),
                                     evidence="Rumour", **kwargs)
        self.assertEqual(before, c.dumps())
        c.arts.learn("yu", "hum", evidence="Rehearsal")
        with self.assertRaises(ValueError):
            c.regeneration.begin("fail", "yu", "mind", layers=("spirit",),
                                 art="hum", evidence="Missing bell")
        q = c.regeneration.begin("hum1", "yu", "mind", layers=("spirit",), art="hum",
                                 evidence="Clear tone", conditions=("bell",))
        self.assertEqual(c.reserves.get("yu", "stamina").amount, 118)
        self.assertTrue(c.arts.active("hum1"))
        c.advance(q.due)
        c = self.replay(c)
        self.assertEqual(c.regeneration.finish("hum1", evidence="Settled").spirit, 100)
        self.assertFalse(c.arts.active("hum1"))
        self.replay(c)

    def test_clinic_and_self_repair_cannot_claim_the_same_tissue(self):
        c = clinic()
        c.energy.adopt("li", evidence="A small reserve")
        wound(c)
        teach(c)
        stitch(c)
        with self.assertRaises(ValueError):
            c.regeneration.begin("care2", "li", "cut", evidence="Duplicate")
        c.arts.end("care", reason="Healer driven away")
        c.regeneration.begin("care2", "li", "cut", evidence="Stop bleeding")
        with self.assertRaises(ValueError):
            stitch(c, "care3")
        c.regeneration.interrupt("care2", reason="Under attack")
        self.assertIsNone(c.intervals.next_at("care2"))
        self.replay(c)

    def test_interruption_on_new_damage_form_loss_or_intervening_seal(self):
        for why in ("hit", "seal", "regression"):
            c = ford()
            damage(c)
            q = c.regeneration.begin("one", "yu", "arm", evidence="Restore")
            before = c.dumps()
            with self.assertRaises(ValueError):
                c.advance(1)
            with self.assertRaises(ValueError):
                c.regeneration.finish("one", evidence="Too soon")
            with self.assertRaises(ValueError):
                c.regeneration.begin("two", "yu", "arm", evidence="Duplicate")
            self.assertEqual(c.dumps(), before)
            if why == "hit":
                c.integrity.harm("yu", "repeat", site="Right arm", losses={"physical": 2},
                                 evidence="Second hit")
            elif why == "seal":
                c.progression.influence("cold", "yu", "seal", ("circulate",),
                                        source="Frost", duration=q.due / 2)
            else:
                c.progression.change("yu", "regression", basis="Error", reason="Shock",
                                     surviving=10, functions=())
            c.advance(q.due)
            with self.assertRaises(ValueError):
                c.regeneration.finish("one", evidence="Attempt")
            c.regeneration.interrupt("one", reason="Pattern broken")
            self.assertEqual(c.integrity.losses("yu", "arm"), {"physical": 26, "vitality": 13})
            self.replay(c)

    def test_clinical_art_keeps_its_minimum_duration_and_effect_ceiling(self):
        c = ford()
        damage(c)
        c.arts.define("hum", Ability("Song", "Vale", "heal", "Limb", "Revive", "Qi", "Beat",
                                    "Silence", "Practise"), costs={"qi": 350_000_000})
        c.arts.learn("yu", "hum", evidence="Rehearsal")
        c.integrity.remedy("hum", repairs={"physical": 4}, duration=1, evidence="Measured")
        p = c.regeneration.begin("stitch", "yu", "arm", art="hum", evidence="Bone song")
        self.assertEqual((p.due, dict(p.repairs)), (1, {"physical": 4}))
        self.assertEqual(dict(p.costs), {"qi": 350_000_000})
        c.advance(1)
        r = c.regeneration.finish("stitch", evidence="Partially set")
        self.assertEqual((r.physical, r.vitality), (78, 87))
        self.replay(c)

    def test_non_spell_gift_can_help_when_a_technique_is_blocked(self):
        c = ford()
        blood(c)
        c.integrity.harm("yu", "shock", site="Spirit", losses={"spirit": 12},
                         evidence="Resonance", blocked=("invoke",))
        p = c.regeneration.begin("reprise", "yu", "shock", gift="soul song",
                                 evidence="Ancestral reflex", layers=("spirit",))
        c.advance(p.due)
        c.regeneration.finish("reprise", evidence="Settled")
        self.assertEqual(self.replay(c).integrity.assess("yu").spirit, 100)
