"""Combat applications use the existing person, body, art, injury and channel records."""

import json
import unittest
from dataclasses import replace
from fractions import Fraction

from living_wuxia import (Ability, Art, Beast, Body, Channel, Chronicle, Gift, Injury,
                          Person, Place, Reserve, Species)
from living_wuxia.combat_methods import CombatMethod
from living_wuxia.combat_moves import Fighter, Move


def courtyard(rank=3, qi=6):
    c = Chronicle()
    c.add_world("sky")
    c.atlas.add_place("yard", Place("sky", "Yard"))
    c.people.add_person("li", Person("Li"), Body("Human", senses=("sight",), traits=("hands",)),
                        place="yard")
    if rank:
        c.progression.establish("li", rank, basis="Old record", functions=("echo",))
        c.reserves.set("li", "qi", Reserve(qi, 6, 3), reason="Before practice")
        c.reserves.set("li", "stamina", Reserve(10, 12, 3), reason="After the run")
    return c


def teach(c):
    c.arts.define("palm", Ability("Thunder Palm", "Study", "strike", "Opponent", "Shake",
                  "1 qi", "Brief", "Ground it", "Train", functions=("echo",),
                  occupies=("palm",), area=True, establishes=("mist",)), costs={"qi": 1})
    c.arts.learn("li", "palm", evidence="Taught in the yard")


def injure(c, blocked):
    wrist = Injury("wrist", "swelling", "Spar", "weak grip", "worsens", "rest", "dawn",
                   blocked=(blocked,))
    c.endurance.injure("li", "sprain", wrist, evidence="Examined the wrist")


class CombatMethodTests(unittest.TestCase):
    def roundtrip(self, c):
        saved = c.dumps()
        restored = Chronicle.loads(saved)
        self.assertEqual(restored.dumps(), saved)
        return restored

    def test_mortal_and_beast_measurements_follow_form(self):
        c = courtyard(0)
        c.beasts.describe("ox", Species("Ox", "grass", "sight", "walk", "night", "rest",
                                       "training", "none"))
        c.people.add_person("calf", Person("Ash"), Body("Young ox"), place="yard")
        c.beasts.identify("calf", Beast("ox", "young", "alert", "calm", "grazed", "eat", "wolf"))
        for body in ("li", "calf"):
            p = c.methods.profile(body)
            self.assertEqual((p.rank, p.speed, p.reaction, p.stamina), (0, 5, 220, None))
            self.assertTrue(c.methods.brief(body))
            self.assertEqual(c.methods.ready(body, "guard").costs, ())
            with self.assertRaises(ValueError):
                c.methods.ready(body, "strike", art="unknown")
        c.methods.calibrate("calf", force=2, speed=Fraction(7, 2), reaction=180,
                            reason="Timed the charge over the measured stones")
        p = c.methods.profile("calf")
        self.assertEqual((p.force, p.speed, p.reaction), (2, Fraction(7, 2), 180))
        self.assertEqual(self.roundtrip(c).methods.profile("calf"), p)
        c.people.change_form("calf", Body("Grown ox"), reason="Grew up")
        self.assertEqual(c.methods.profile("calf").force, 0)

    def test_scale_and_regression(self):
        for n in range(1, 21):
            p = courtyard(n).methods.profile("li")
            self.assertEqual((p.rank, p.guard, p.spirit), (n, 3*n, 3*n))
            self.assertGreater(p.reaction_us, 0)
        c = courtyard()
        teach(c)
        c.methods.define("palm", CombatMethod(minimum_rank=3), evidence="Third realm")
        c.methods.calibrate("li", guard=10, reason="Withstood a practice blow")
        c.methods.adapt("li", "function", "echo", force=1, evidence="Resonant release")
        p = c.methods.profile("li")
        self.assertEqual((p.force, p.guard, p.speed, p.reaction), (10, 10, 50, 25))
        c.progression.change("li", "regression", surviving=2, functions=(),
                             basis="Lost a layer", reason="Interrupted meditation")
        self.assertEqual(c.methods.profile("li").guard, 6)
        self.assertEqual(c.methods.profile("li").force, 6)
        with self.assertRaises(ValueError):
            c.methods.ready("li", "strike", art="palm")
        self.roundtrip(c)

    def test_live_gift_and_injury_sources(self):
        c = courtyard()
        gift = Gift("Bark", "constitution", "family", "skin", "hard", "train", "limit", "grow",
                    expressions=("bark",), dormant="sealed")
        c.gifts.grant("hide", "li", gift, reason="Birth")
        c.methods.adapt("li", "expression", "bark", evidence="Tested with a dull blade",
                        guard=2, resistances={"slash": 3, "mental": -1})
        self.assertEqual(c.methods.profile("li").resistance("slash"), 9)
        c.gifts.change("hide", replace(gift, dormant=""), reason="First awakening")
        p = c.methods.profile("li")
        self.assertEqual((p.guard, p.resistance("slash"), p.resistance("mental")), (11, 14, 8))
        c.methods.adapt("li", "injury", "sprain", guard=-1, evidence="Wrist buckled")
        injure(c, "parry")
        self.assertEqual(c.methods.profile("li").guard, 10)
        with self.assertRaises(ValueError):
            c.methods.ready("li", "parry")
        c.endurance.reassess("li", "sprain", None, evidence="Recovered")
        self.assertEqual(self.roundtrip(c).methods.profile("li"), p)

    def test_combined_debit_counter_and_locally_timed_effect(self):
        c = courtyard(qi=1)
        teach(c)
        path = Channel("heart", "hand", 2, "echo", "independent", supply="qi")
        c.channels.set("li", "pulse", path, reason="Trained")
        method = CombatMethod(force=2, channels=("pulse",), load=Fraction(3, 2),
                              duration=500, activation=40, recovery=400, reach=Fraction(5, 2),
                              area=1, kind="elemental", counters=("pierce",))
        c.methods.define("palm", method, evidence="Test against spears")
        c.methods.adapt("li", "working", "palm", guard=1, evidence="Mist deflects ash")
        self.assertEqual(c.methods.profile("li").guard, 9)
        args = dict(art="palm", conditions=("against/pierce",))
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.methods.commit("first", "li", "strike", target="post", result="Miss", **args)
        self.assertEqual(c.dumps(), before)
        c.reserves.recover("li", "qi", 5, reason="After rest")
        c.channels.set("li", "pulse", replace(path, capacity=1), reason="Bruised")
        with self.assertRaises(ValueError):
            c.methods.ready("li", "strike", **args)
        c.channels.set("li", "pulse", path, reason="Restored")
        v = c.methods.ready("li", "strike", **args)
        self.assertEqual((v.technique, v.force, v.costs), (1, 2, (("qi", 2),)))
        self.assertEqual((v.activation, v.recovery, v.kind), (40, 400, "elemental"))
        self.assertEqual(c.methods.ready("li", "strike", art="palm").technique, 0)
        self.assertEqual(c.methods.commit("first", "li", "strike", target="post", result="Miss",
                                          **args), v)
        self.assertEqual(c.reserves.get("li", "qi").amount, 4)
        self.assertEqual(len(c.channels.uses("li")), 1)
        self.assertIn("mist", c.arts.laws("yard"))
        self.assertEqual(c.methods.profile("li").guard, 10)
        with self.assertRaises(ValueError):
            c.methods.ready("li", "strike", **args)
        c = self.roundtrip(c)
        self.assertEqual(c.methods.get("palm"), method)
        c.advance(Fraction(1, 120))
        self.assertFalse(c.arts.active("first"))
        self.assertEqual(c.methods.profile("li").guard, 9)
        self.assertEqual(c.methods.ready("li", "strike", **args), v)

    def test_pure_martial_evidence_requires_body_and_ground(self):
        c = courtyard(0)
        c.martial.teach("hook", Art("Hook", "Pull", "Short", "Twist", "Drill", "Lever",
                                    "Close", requires=("firm",), traits=("hands",)), origin="Pier")
        with self.assertRaises(ValueError):
            c.methods.ready("li", "strike", art="hook", conditions=("firm",))
        c.martial.demonstrate("li", "hook", "Disarmed the tutor", level="Expert")
        self.assertEqual(c.methods.profile("li").skill, 3)
        with self.assertRaises(ValueError):
            c.methods.ready("li", "strike", art="hook")
        paid = c.methods.commit("h", "li", "strike", art="hook", conditions=("firm",),
                                target="Staff", result="Caught")
        self.assertEqual((paid.technique, paid.costs), (1, ()))
        injure(c, "hands")
        self.assertEqual(c.methods.profile("li").skill, 0)
        with self.assertRaises(ValueError):
            c.methods.ready("li", "strike", art="hook", conditions=("firm",))
        self.roundtrip(c)

    def test_channel_support_tracks_body_and_dormancy_without_granting_an_art(self):
        c = courtyard()
        teach(c)
        c.methods.define("palm", CombatMethod(channels=("pulse",)), evidence="Testing")
        c.methods.adapt("li", "channel", "pulse", force=1, evidence="Conducts the charge")
        with self.assertRaises(ValueError):
            c.methods.ready("li", "strike", art="palm")
        gift = Gift("Storm", "gift", "family", "chest", "spark", "train", "limit", "grow",
                    expressions=("spark",))
        c.channels.set("li", "pulse", Channel("heart", "hand", 2, "echo", "independent",
                                               gifts=("spark",)), reason="Trained")
        self.assertEqual(c.methods.profile("li").force, 9)
        c.gifts.grant("cloud", "li", gift, reason="Awakening")
        self.assertEqual(c.methods.profile("li").force, 10)
        self.assertEqual(c.methods.ready("li", "strike", art="palm").costs, (("qi", 1),))
        injure(c, "spark")
        self.assertEqual(c.methods.profile("li").force, 9)
        with self.assertRaises(ValueError):
            c.methods.ready("li", "strike", art="palm")
        c.endurance.reassess("li", "sprain", None, evidence="Rested")
        c.gifts.change("cloud", replace(gift, dormant="sealed"), reason="Sealed")
        self.assertEqual(c.methods.profile("li").force, 9)
        with self.assertRaises(ValueError):
            c.methods.ready("li", "strike", art="palm")
        self.roundtrip(c)

    def test_wound_stops_direct_measured_and_combat_invocation(self):
        c = courtyard()
        teach(c)
        c.power.calibrate("measured", "li", "attack", function="echo", value=2,
                          costs={"qi": 1}, basis="Measured reach")
        injure(c, "echo")
        before = c.dumps()
        self.assertIn("echo", c.arts.assess("palm", "li").missing)
        result = dict(target="post", result="Crack")
        with self.assertRaises(ValueError):
            c.arts.invoke("test", "palm", "li", **result)
        with self.assertRaises(ValueError):
            c.power.invoke("test", "measured", "palm", 1, **result)
        with self.assertRaises(ValueError):
            c.methods.commit("test", "li", "strike", art="palm", **result)
        self.assertEqual(c.dumps(), before)
        c.endurance.reassess("li", "sprain", None, evidence="Rested")
        c.power.invoke("test", "measured", "palm", 1, **result)
        self.assertEqual(c.reserves.get("li", "qi").amount, 5)

    def test_encounter_combines_local_activation_range_and_counter(self):
        c = courtyard()
        teach(c)
        c.methods.define("palm", CombatMethod(kind="elemental", reach=4, activation=40,
                                               counters=("pierce",)), evidence="Testing")
        c.people.add_person("mei", Person("Mei"), Body("Human"), place="yard")
        c.reserves.set("mei", "stamina", Reserve(3, 3, 1), reason="Rested")
        c.combat.open("lesson", (Fighter("li"), Fighter("mei", at_mm=3200)), purpose="Practice")
        move = Move("Disperse the tip", art="palm", kind="elemental")
        reply = Move("Parry", tactic="parry", action="parry", kind="pierce")
        before = c.dumps()
        row = c.combat.preview("lesson", "li", "mei", move, reply=reply)
        self.assertEqual((row.attack.ready_us, row.attack.reach), (90_000, 4000))
        self.assertEqual(row.attack.method.technique, 1)
        self.assertEqual(c.dumps(), before)
        c.progression.influence("lock", "li", "seal", ("echo",), source="Tutor")
        with self.assertRaises(ValueError):
            c.combat.preview("lesson", "li", "mei", move, reply=reply)

    def test_legacy_deed_survives_and_new_checked_deed_is_verified(self):
        c = courtyard()
        teach(c)
        injure(c, "run")
        c.arts.invoke("hit", "palm", "li", target="Post", result="Miss")
        data = json.loads(self.roundtrip(c).dumps())
        events = data["events"]
        self.assertEqual(events[-1][:2], ["art_check", "invoke_checked"])
        altered = json.dumps(data).replace('"run"', '"echo"')
        with self.assertRaises(ValueError):
            Chronicle.loads(altered)
        old = json.loads(altered)
        old["events"][-1][1] = "invoke"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(old))
        old["events"][-1][:2] = ["art", "invoke"]
        old["format"] = "lw-49"
        recovered = Chronicle.loads(json.dumps(old))
        self.assertEqual(recovered.arts.get("hit").result, "Miss")
        self.assertFalse(recovered.arts.assess("palm", "li").possible)
        self.roundtrip(recovered)


if __name__ == "__main__":
    unittest.main()
