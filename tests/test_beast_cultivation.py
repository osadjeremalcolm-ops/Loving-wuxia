"""Independent clocks, paid practice, vulnerable anatomy and one life through change."""

from dataclasses import replace
from fractions import Fraction as F
import json
import unittest

from living_wuxia import Chronicle, ChangePath
from living_wuxia.beast_cultivation import MODES, NativeBody
from living_wuxia.endurance import Injury
from living_wuxia.gifts import Gift
from living_wuxia.harvest import Crop
from living_wuxia.identity import Body, Person
from living_wuxia.lineages import BloodTransmission
from living_wuxia.pale_hoof import pale_hoof
from living_wuxia.wilds import Ecology


def horn():
    c = pale_hoof()
    c.instinct.settle("blue", NativeBody("heel", "weight", 2, 2, diet=("Living salt",),
                                        digestion=10, traits=("weight memory",)),
                      age=120, evidence="Two pressure rings under one heel.")
    return c


def pool(c):
    c.wilds.add("lick", Ecology("lake", "Brine pool", "Feeds calves", "New salt"))


def injury():
    return Injury("Heel", "Blood", "Shard", "Heel cannot turn", "Leak",
                  "Wrap", "Test on flat salt", blocked=("heel",))


class NativeTests(unittest.TestCase):
    def replay(self, c):
        saved = c.dumps()
        loaded = Chronicle.loads(saved)
        self.assertEqual(saved, loaded.dumps())
        self.assertEqual(c.instinct.profile("blue"), loaded.instinct.profile("blue"))
        return loaded

    def reject(self, c, action, *args, **kwargs):
        saved = c.dumps()
        with self.assertRaises((ValueError, KeyError, TypeError)):
            action(*args, **kwargs)
        self.assertEqual(saved, c.dumps())

    def test_active_work_is_once_and_stage_is_separate(self):
        c = horn()
        exercise = dict(minutes=10, evidence="Two tracks meet", faculty="Turn under weight",
                        quality=4, lesson="step", context=("bare salt",), cost=1)
        self.reject(c, c.instinct.practise, "turn", "blue", "movement", **exercise)
        c.advance(10)
        work = c.instinct.practise("turn", "blue", "movement", **exercise)
        self.assertEqual((work.paid, c.reserves.get("blue", "weight").amount), (1, 4))
        self.assertEqual(c.training.get("native/blue").spent, 10)
        self.assertGreater(c.cultivation.get("blue").refinement, 0)
        self.assertEqual(c.progression.get("blue").rank, 0)
        self.reject(c, c.instinct.practise, "another", "blue", "movement", **exercise)
        self.reject(c, c.cultivation.work, "blue", "beast/invented", evidence="Bogus", minutes=10)
        self.reject(c, c.cultivation.work, "blue", "beast/turn", evidence="Again", minutes=10)
        self.assertEqual(self.replay(c).instinct.record("turn"), work)

    def test_each_native_mode_except_sleep_pays_active_time(self):
        c = horn()
        pool(c)
        b = c.beasts
        b.revise("blue", replace(b.get("blue"), bloodline="Lake walkers"), reason="Marked")
        c.reserves.intake("blue", "raw", 4, source="From the lake")
        c.harvest.reap("shard", Crop("Living salt", "grain", "lake", "blue", 1, 2,
                                    "Spring", "Herd", "Blue Lip", "None", "Hoof"))
        for mode in MODES:
            if mode == "sleep":
                continue
            c.advance(12)
            extras = {}
            if mode == "group":
                c.companions.contact("call", "blue", "merchant", mode, allows=True,
                                     signal="Bows", motive="Carry calf", way_out="Leave", sense="sight")
                extras = dict(contact="call", sense="sight", independent=False)
            if mode in ("predation", "feeding"):
                extras = dict(lot="shard", quantity=1)
            if mode == "intake":
                extras = dict(lot="raw", quantity=2)
            c.instinct.practise(mode, "blue", mode, minutes=12, evidence="One turn " + mode,
                                habitat="lick", **extras)
        self.assertEqual(c.harvest.balance("shard").used, 2)
        self.assertEqual(c.reserves.remaining("blue", "raw"), 2)
        self.assertEqual(c.training.get("native/blue").spent, 132)
        self.assertEqual(len(c.cultivation.contributions("blue")), 11)
        self.assertFalse(self.replay(c).instinct.record("group").independent)

    def test_food_digestion_stock_and_tamper_detection(self):
        c = horn()
        c.reserves.spend("blue", {"weight": 2}, reason="Hold the road")
        c.advance(4)
        row = c.instinct.practise("meal", "blue", "feeding", minutes=3,
                                  evidence="Salt dissolves", lot="salt", quantity=1, quality=3)
        self.assertEqual(row.yielded, F(3, 4))
        self.assertEqual(c.harvest.available("salt"), 0)
        c.harvest.reap("new", Crop("Living salt", "grain", "lake", "blue", 1, 1,
                                   "Spring", "Herd", "Blue Lip", "None", "Hoof"))
        c.advance(3)
        self.reject(c, c.instinct.practise, "early", "blue", "feeding", minutes=1,
                    evidence="More salt", lot="new", quantity=1)
        self.assertEqual(c.instinct.profile("blue").digestion_left, 7)
        c.advance(7)
        c.instinct.practise("late", "blue", "feeding", minutes=1, evidence="Settled",
                            lot="new", quantity=1)
        self.replay(c)
        save = json.loads(c.dumps())
        save['events'][-1][-1] = '999'
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(save))

    def test_torpor_uses_local_clock_and_never_grants_active_time(self):
        c = horn()
        c.change_rate("flats", 2, "Storm")
        s = c.instinct.hibernate("m", "blue", minutes=60, evidence="Shed", commit=1)
        self.assertEqual(s.prepaid, 2)
        self.reject(c, c.instinct.wake, "m", evidence="Forced open", retained="Strong")
        c.advance(30)
        self.assertIn("torpor/m", c.intervals.due())
        w = c.instinct.wake("m", evidence="Ring hardens", retained="Gold edge")
        self.assertEqual(w.slept, 60)
        self.assertFalse(c.intervals.due())
        self.assertFalse(c.cultivation.contributions("blue"))
        self.assertEqual(c.training.available("native/blue"), 0)
        self.reject(c, c.instinct.mature, "blue", "Elder", minimum_lived=181, evidence="Tall")
        c.instinct.mature("blue", "Yearling", minimum_lived=180, evidence="Ring",
                          awareness="Chooses a dry crossing")
        p = self.replay(c).instinct.profile("blue")
        self.assertEqual((p.age, p.active, p.rank, p.maturity), (180, 0, 0, "Yearling"))

    def test_habitat_pressure_interrupts_both_sleep_and_active_work(self):
        c = horn()
        pool(c)
        c.advance(2)
        c.wilds.disturb("oil", "lick", "Mine", "A slick", blocks=True)
        c.advance(2)
        c.wilds.resolve("oil", "Clean")
        self.reject(c, c.instinct.practise, "bed", "blue", "stewardship", minutes=4,
                    evidence="Scratch channels", habitat="lick")
        c.instinct.hibernate("nap", "blue", minutes=30, commit=1,
                             habitat="lick", evidence="Winter")
        c.wilds.disturb("oil2", "lick", "Mine", "A slick", blocks=True)
        c.advance(30)
        self.reject(c, c.instinct.wake, "nap", retained="Gold edge", evidence="Attempt")
        c.instinct.wake("nap", evidence="Lost the bud")
        self.assertFalse(self.replay(c).instinct.torpor("nap").retained)
        self.assertEqual(c.reserves.get("blue", "weight").amount, F(7, 2))

    def test_active_refusal_and_blocked_heel_spend_nothing(self):
        c = horn()
        c.advance(5)
        c.companions.contact("refuse", "blue", "merchant", "group", allows=False,
                             signal="Leaves", motive="Tired", way_out="Exit", sense="sight")
        self.reject(c, c.instinct.practise, "pair", "blue", "group", minutes=4, independent=False,
                    evidence="Forced", contact="refuse", sense="sight")
        c.endurance.injure("blue", "foot", injury(), evidence="Cracked")
        self.reject(c, c.instinct.use, "blue", "step", 1, context=("bare salt",), evidence="Test")
        c.endurance.reassess("blue", "foot", None, evidence="Healed")
        self.reject(c, c.instinct.practise, "pair", "blue", "movement", minutes=2, evidence="Old")
        self.reject(c, c.instinct.use, "blue", "step", 3, context=("bare salt",), evidence="Excess")
        c.instinct.use("blue", "step", 2, context=("bare salt",), evidence="Hold")
        self.assertEqual(self.replay(c).reserves.get("blue", "weight").amount, 3)

    def test_evolution_and_dormant_descent_are_distinct_from_a_realm(self):
        c = horn()
        c.advance(5)
        c.instinct.practise("trial", "blue", "moult", minutes=5, faculty="A bud", evidence="Green")
        choices = dict(bloom=ChangePath("Stem", "Rain", "Water", "Bud", "Wilt"),
                       track=ChangePath("Track", "Storm", "Salt", "Gap", "Fall"))
        c.instinct.branch("fork", "blue", choices, "track", practice="trial")
        self.reject(c, c.instinct.branch, "fork2", "blue", choices, "bloom", practice="trial")
        gift = Gift("Echo", "Ancestral", "Lake", "Hoof", "Ring", "Tread", "Salt", "Return",
                    expressions=("hear steps",))
        self.reject(c, c.instinct.inherit, "root", "fork", gift, evidence="Unproven")
        c.beasts.resolve("fork", "stable", evidence="A second track", cost="Time",
                         limits="Only wet salt", legacy="Late calves can inherit")
        c.instinct.inherit("root", "fork", gift, evidence="Repeatable marks")
        c.people.add_person("calf", Person("Pearl"), Body("Horn"), place="lake")
        c.lineages.record("calf", ("blue",), reason="Spring",
                          blood=(BloodTransmission("echo", "blue", "root",
                                                   replace(gift, dormant="First tide")),))
        self.assertIn("hear steps", c.gifts.expressions("blue"))
        self.assertNotIn("hear steps", c.gifts.expressions("calf"))
        proof = self.replay(c)
        self.assertEqual(proof.lineages.bloodline("root")[-1].state, "dormant")
        self.assertEqual(proof.instinct.profile("blue").rank, 0)

    def test_ward_repairs_one_pressure_without_removing_another(self):
        c = horn()
        pool(c)
        c.wilds.disturb("mud", "lick", "Runoff", "Mud", blocks=True)
        c.wilds.disturb("noise", "lick", "Miners", "Bells")
        c.advance(5)
        kw = dict(minutes=5, evidence="Hollowed a second spillway", habitat="lick", cost=1)
        self.reject(c, c.instinct.practise, "ditch", "blue", "movement", repair="mud", **kw)
        self.reject(c, c.instinct.practise, "ditch", "blue", "stewardship", repair="noise", **kw)
        c.instinct.practise("ditch", "blue", "stewardship", repair="mud", **kw)
        self.assertEqual(c.wilds.active("lick"), ("noise",))
        self.assertEqual(self.replay(c).wilds.pressure("mud").resolution, kw["evidence"])

    def test_growth_review_retains_stage_and_limits_past_injury(self):
        from living_wuxia import start_world
        c = start_world(seed=82, blueprint=dict(people="carp", age=30, rank=3))
        a = c.instinct.profile("player").native
        previous = c.energy.profile("player").outlet
        c.cultivation.demonstrate("player", "fall", evidence="Another stroke after the fall",
                                  refinement=15, achievement=15, integration=5)
        c.cultivation.review("player", evidence="After the torrent, another stroke")
        self.assertEqual(c.cultivation.get("player").stage, "late")
        self.assertGreater(c.energy.profile("player").outlet, previous)
        c.instinct.settle("player", replace(a, organ="heel", outlet=3, grows=False),
                          evidence="The new outlet is very narrow")
        self.assertEqual(c.energy.profile("player").outlet, 3)
        c.endurance.injure("player", "fin", injury(), evidence="Cracked heel")
        self.assertEqual(c.energy.profile("player").outlet, 0)
        self.reject(c, c.reserves.spend, "player", {"qi": 1}, reason="No path")
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(copy.dumps(), c.dumps())
        self.assertIn("heel", copy.instinct.profile("player").blocked)

    def test_native_faculty_follows_the_organ_and_requires_a_success(self):
        c = horn()
        c.advance(4)
        self.reject(c, c.instinct.practise, "turn", "blue", "movement", minutes=4,
                    quality=0, faculty="Turn", evidence="Lost footing")
        c.instinct.practise("turn", "blue", "movement", minutes=4, quality=3,
                           faculty="Turn", evidence="Held the curve")
        self.assertIn("Turn", c.cultivation.functions("blue"))
        c.endurance.injure("blue", "foot", injury(), evidence="Cracked")
        self.assertNotIn("Turn", c.cultivation.functions("blue"))
        c.endurance.reassess("blue", "foot", None, evidence="Healed")
        self.assertIn("Turn", c.cultivation.functions("blue"))
        c.people.change_form("blue", Body("Floating flame"), reason="Shed hooves")
        self.assertNotIn("Turn", self.replay(c).cultivation.functions("blue"))
