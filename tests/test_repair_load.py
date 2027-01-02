"""Repeated reconstruction shares the limb, the release budget and the local clock."""

from fractions import Fraction as F
from unittest import TestCase

from living_wuxia import Ability, Chronicle
from tests.test_energy import ford
from tests.test_protection import guard
from tests.test_regeneration import damage, blood
from tests.test_trauma import finish


class ReconstructionTests(TestCase):
    def replay(self, c):
        r = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(c.dumps(), r.dumps())
        self.assertEqual(tuple(c.regeneration.brief("yu")), tuple(r.regeneration.brief("yu")))
        return r

    def test_every_realm_three_quick_pulses_then_local_rest(self):
        for rank in range(1, 31):
            with self.subTest(rank=rank):
                c = ford(rank)
                pool = "stamina" if rank == 1 else "qi"
                prices = []
                for j in range(3):
                    incident = f"cut{j}"
                    c.integrity.harm("yu", incident, site="Left wrist", evidence="Wire",
                                     losses={"physical": min(12, rank + 2)})
                    start = c.reserves.get("yu", pool).amount
                    state = c.dumps()
                    offer = c.regeneration.quote("yu", incident)
                    self.assertEqual(state, c.dumps())
                    pulse = c.regeneration.begin(str(j), "yu", incident, evidence="Knit")
                    self.assertEqual(offer, pulse)
                    paid = start - c.reserves.get("yu", pool).amount
                    self.assertEqual(paid, dict(offer.costs)[pool])
                    prices.append(paid)
                    self.assertEqual(offer.surcharge, paid - prices[0])
                    finish(c, str(j))
                self.assertLess(prices[0], prices[1])
                self.assertLess(prices[1], prices[2])
                c.integrity.harm("yu", "again", site="left arm", evidence="Hook",
                                 losses={"physical": 12})
                c = self.replay(c)
                strain, seconds = c.regeneration.load("yu", "again")
                self.assertGreater(strain, 0)
                c.change_rate("sky", 2, reason="Fast water")
                c.advance(seconds / 120)
                self.assertEqual(c.regeneration.load("yu", "again"), (0, 0))
                self.assertEqual(dict(c.regeneration.quote("yu", "again").costs)[pool], prices[0])

    def test_interruption_leaves_paid_work_and_localised_damage(self):
        c = ford(16)
        damage(c)
        q = c.regeneration.begin("first", "yu", "arm", evidence="Knit bone")
        for site in ("RIGHT_FORE-ARM", "left wrist"):
            c.integrity.harm("yu", site, site=site, losses={"physical": 3}, evidence="Wire")
        c.advance(q.due)
        with self.assertRaisesRegex(ValueError, "changed"):
            c.regeneration.finish("first", evidence="Still open")
        c.regeneration.interrupt("first", reason="Struck again")
        c = self.replay(c)
        strain, seconds = c.regeneration.load("yu", "RIGHT_FORE-ARM")
        self.assertEqual((strain, seconds), (F(29, 20), F(29, 5)))
        self.assertEqual(c.regeneration.load("yu", "left wrist"), (0, 0))
        self.assertEqual(c.integrity.losses("yu", "arm")["physical"], 26)
        full = c.regeneration.quote("yu", "RIGHT_FORE-ARM")
        self.assertEqual(full.surcharge, 3 * dict(q.costs)["qi"] * strain ** 2)
        self.assertIn("repeated repair", " ".join(c.regeneration.brief("yu")))
        short = c.regeneration.begin("splint", "yu", "arm", evidence="Hold", mode="stabilise")
        self.assertFalse(short.surcharge)
        self.assertEqual(c.regeneration.load("yu", "arm"), (strain, seconds))
        finish(c, "splint")
        self.assertLess(c.regeneration.quote("yu", "arm").surcharge, full.surcharge)

    def test_severity_scales_effort_and_switching_methods_keeps_load(self):
        costs = []
        for points in (3, 12):
            c = ford(16)
            blood(c)
            c.integrity.harm("yu", "cut", site="left arm", losses={"physical": points},
                             evidence="Lash", blocked=("left grip",))
            c.regeneration.begin("natural", "yu", "cut", evidence="Restore")
            c.regeneration.interrupt("natural", reason="Flinch")
            c.arts.define("song", Ability("Song", "Ferry", "heal", "Arm", "Restore", "Breath",
                                          "Beat", "Noise", "Renew"), costs={"stamina": 2})
            c.arts.learn("yu", "song", evidence="Lesson")
            gift = c.regeneration.quote("yu", "cut", gift="regrow")
            costs.append(gift.surcharge)
            hand = c.regeneration.quote("yu", "cut", mode="functional")
            self.assertEqual(hand.surcharge * 2, gift.surcharge)
            before = c.energy.profile("yu").amount
            p = c.regeneration.begin("sing", "yu", "cut", art="song", evidence="Sing")
            self.assertEqual(dict(p.costs)["qi"], dict(gift.costs)["qi"])
            self.assertEqual(before - c.energy.profile("yu").amount, dict(gift.costs)["qi"])
            self.assertEqual(c.reserves.get("yu", "stamina").amount, 118)
            finish(self.replay(c), "sing")
        self.assertEqual(costs[1], costs[0] * 16)

    def test_maximum_extra_price_and_rejected_release(self):
        c = ford(16)
        damage(c)
        for j in range(4):
            c.regeneration.begin(str(j), "yu", "arm", evidence="Try")
            c.regeneration.interrupt(str(j), reason="Wind")
        self.assertEqual(c.regeneration.quote("yu", "arm").surcharge,
                         c.energy.cost("yu", "signature"))
        guard(c, subject="yu")
        c.protection.attune("yu", "bell", reserve_flow=95, evidence="Shield first")
        c = self.replay(c)
        state = c.dumps()
        load = c.regeneration.load("yu", "arm")
        with self.assertRaisesRegex(ValueError, "flow reserve"):
            c.regeneration.begin("extra", "yu", "arm", evidence="No headroom")
        self.assertEqual(load, c.regeneration.load("yu", "arm"))
        self.assertEqual(c.dumps(), state)
        c.advance(F(1, 10))
        before = c.protection.release_limit("yu")
        q = c.regeneration.begin("rested", "yu", "arm", evidence="Waited")
        self.assertEqual(before - c.protection.release_limit("yu"), dict(q.costs)["qi"])

    def test_old_mends_replay_at_their_original_price(self):
        c = ford(16)
        damage(c)
        for key in ("first", "second"):
            q = c.regeneration.begin(key, "yu", "arm", evidence="Close", _prior=True)
            self.assertFalse(q.surcharge)
            c.regeneration.interrupt(key, reason="Disruption")
        self.assertIn('"lw-54"', c.dumps())
        c = self.replay(c)
        self.assertEqual(c.regeneration.load("yu", "arm"), (0, 0))
        c.regeneration.begin("new", "yu", "arm", evidence="Resume")
        self.assertIn('"lw-55"', c.dumps())
        self.replay(c)
