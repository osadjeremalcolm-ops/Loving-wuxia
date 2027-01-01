"""Drive actual turns and journal replay across the seven combat components."""

from dataclasses import replace
from fractions import Fraction
import json
from unittest import TestCase
from unittest.mock import patch

from living_wuxia import (Ability, Body, Chronicle, CombatMethod, Crop, Fighter, GearProfile,
                          Ground, Installation, Move, Person, Place, Recipe, Reserve, Terms,
                          Ware, start_world)
from living_wuxia.combat_moves import KINDS, response


def yard(*, other=3, qi=6):
    c = Chronicle()
    c.add_world("sky")
    c.atlas.add_place("court", Place("sky", "Cliff Court"))
    for b, rank in (("lan", 3), ("du", other), ("bo", 3), ("nan", 3)):
        c.people.add_person(b, Person(b.title()), Body("Human"), place="court")
        c.progression.establish(b, rank, basis="Prior record", functions=("echo",))
        c.reserves.set(b, "stamina", Reserve(12, 12, 3), reason="Rested")
        c.reserves.set(b, "qi", Reserve(qi, 6, 3), reason="Awake")
    return c


def ring(c, **settings):
    return c.combat.open("ring", (Fighter("lan"), Fighter("du", 800)),
                         purpose="Control the ford", **settings)


def equip(c, key, bearer, kind="weapon", **fields):
    c.markets.register(key, Ware(key, "Sound", "court", bearer, bearer), reason="Issue")
    c.armaments.survey(key, GearProfile(kind, "Steel", **fields), evidence="Proof test")


def teach(c, **values):
    c.arts.define("palm", Ability("Echo", "Practice", "strike", "Target", "Shake", "1 qi",
                  "Brief", "Earth", "Train", functions=("echo",), area=True), costs={"qi": 1})
    c.arts.learn("lan", "palm", evidence="Apprentice")
    c.methods.define("palm", CombatMethod(**values), evidence="Measured in the yard")


def world():
    return start_world(seed=42, blueprint=dict(age=18, people="human", rank=3, qi=5,
                       qi_capacity=15, site="home", family={"kind": "none"},
                       sect={"kind": "disciple", "members": 50, "rank": 3}))


class CombatTests(TestCase):
    def replay(self, c):
        r = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(r.dumps(), c.dumps())
        self.assertEqual(r.combat.get("ring"), c.combat.get("ring"))
        return r

    def test_measured_reach_time_and_direct_inability(self):
        c = yard(other=6)
        ring(c)
        args = "ring", "lan", "du", Move("Break their guard")
        c.combat.position("ring", "du", at_mm=1500, evidence="At the steps")
        with self.assertRaisesRegex(ValueError, "reach"):
            c.combat.preview(*args, reply=response("guard"))
        c.combat.position("ring", "du", altitude_mm=100, evidence="On a stone")
        with self.assertRaisesRegex(ValueError, "reach"):
            c.combat.preview(*args[:3], replace(args[3], advance_mm=500), reply=response("guard"))
        m = replace(args[3], advance_mm=600)
        before = c.dumps()
        row = c.combat.preview(*args[:3], m, reply=response("guard"))
        self.assertEqual(c.dumps(), before)
        self.assertIs(row.certain, False)
        self.assertIsNone(row.chances)
        with patch("living_wuxia.combat.randbelow", side_effect=AssertionError):
            s = c.combat.resolve("dawn", *args[:3], m, reply=response("guard"), face=20)
        self.assertEqual(s.reason, "failure")
        self.assertIsNone(s.outcomes[0].face)
        self.assertEqual(c.now, row.duration)
        self.assertEqual(c.combat.get("ring").positions["lan"].entrant.at_mm, 600)
        self.assertFalse(c.endurance.active("du"))
        self.replay(c)

    def test_first_touch_with_a_real_judge(self):
        c = yard()
        terms = Terms("court", "Practice", "Touch", "Palm", "Injury", "Fatigue", "Pride", "bo")
        c.bouts.challenge("match", "lan", "du", terms)
        with self.assertRaises(ValueError):
            ring(c, sparring=True, first_touch=True, bout="match")
        for name in ("lan", "du"):
            c.bouts.answer("match", name, "accept")
        c.bouts.start("match", position="By the bell")
        ring(c, sparring=True, first_touch=True, bout="match")
        s = c.combat.resolve("point", "ring", "lan", "du", Move("Touch", tactic="touch"),
                             face=20, reply=response("guard"))
        self.assertEqual(s.reason, "complete")
        self.assertEqual(c.bouts.get("match").winner, "lan")
        self.assertTrue(c.combat.get("ring").closed)
        self.assertFalse(c.endurance.active("du"))
        self.assertEqual(c.methods.profile("du").experience, 1)
        self.replay(c)

    def test_a_wrist_hit_persists_until_review_and_has_a_real_workaround(self):
        c = yard()
        ring(c)
        m = Move("Hit the lead arm", zone="right wrist")
        c.combat.resolve("first", "ring", "lan", "du", m, face=12)
        c = self.replay(c)
        move = Move("Return the blow")
        with self.assertRaisesRegex(ValueError, "right grip"):
            c.combat.preview("ring", "du", "lan", move, reply=response("guard"))
        c.combat.position("ring", "du", hand="left", evidence="Switched hands")
        c.combat.preview("ring", "du", "lan", move, reply=response("guard"))
        c.combat.close("ring", reason="A truce")
        with self.assertRaises(ValueError):
            c.endurance.require("du", "right grip")
        c.endurance.reassess("du", "turn/first/1", None, evidence="Examined after healing")
        self.replay(c).endurance.require("du", "right grip")

    def test_all_families_and_fitted_protection(self):
        for kind in KINDS:
            with self.subTest(kind=kind):
                c = yard()
                equip(c, "shell", "du", "armour", resists=("slash",), protection=3)
                c.combat.open("ring", (Fighter("lan"), Fighter("du", 800, armour="shell")),
                              purpose="Test the shell", authority="Both connected at the ancestral seal")
                move = Move("Strike", kind=kind, evidence="An established imbued palm")
                c.combat.resolve("hit", "ring", "lan", "du", move, reply=response("hold"))
                effect = c.combat.get("ring").history[0].impact
                self.assertEqual(effect.kind, kind)
                self.assertEqual(effect.severity, "absorbed" if kind == "slash" else "wound")
                self.assertEqual(c.armaments.profile("shell").condition < 100, kind == "slash")
                if kind == "meridian":
                    with self.assertRaises(ValueError):
                        c.endurance.require("du", "invoke")
                self.replay(c)

    def test_area_release_once_and_only_those_in_range(self):
        c = yard()
        teach(c, area=1, reach=3, duration=2000, recovery=700, kind="elemental")
        c.combat.open("ring", (Fighter("lan"), Fighter("du", 1500), Fighter("bo", 2000),
                                Fighter("nan", 2600)), purpose="Cross the ford")
        m = Move("Strike", art="palm", kind="elemental")
        s = c.combat.resolve("echo", "ring", "lan", "du", m, reply=response("hold"))
        self.assertEqual(s.reason, "complete")
        f = c.combat.get("ring")
        self.assertEqual(f.history[0].exposed, ("bo",))
        self.assertEqual(c.reserves.get("lan", "qi").amount, 5)
        self.assertTrue(c.arts.active("turn/echo/1/a"))
        self.assertEqual(c.combat.initiative("ring")[-1][0], "lan")
        with self.assertRaisesRegex(ValueError, "exposed"):
            c.combat.preview("ring", "lan", "du", Move("Attack"), reply=response("hold"))
        for who in ("nan", "du"):
            with self.assertRaises(ValueError):
                c.combat.exposure("ring", who, sheltered=False, evidence="In the open")
        c.combat.exposure("ring", "bo", sheltered=False, evidence="In the open")
        self.assertTrue(c.endurance.active("bo"))
        self.assertEqual(c.reserves.get("lan", "qi").amount, 5)
        with self.assertRaises(ValueError):
            c.combat.exposure("ring", "bo", sheltered=True, evidence="Too late")
        c.combat.resolve("stop", "ring", "du", "lan",
                         Move("End it", tactic="interrupt", working="turn/echo/1/a", advance_mm=500),
                         reply=response("hold"))
        self.assertFalse(c.arts.active("turn/echo/1/a"))
        self.replay(c)

    def test_one_simultaneous_budget_and_one_missed_release(self):
        c = yard(qi=1)
        ring(c)
        equip(c, "sabre", "lan", release=1)
        teach(c)
        m = Move("Double expenditure", weapon="sabre", art="palm")
        old = c.dumps()
        with self.assertRaises(ValueError):
            c.combat.resolve("thin", "ring", "lan", "du", m, reply=response("guard"))
        self.assertEqual(c.dumps(), old)
        c.reserves.recover("lan", "qi", 1, reason="Rest")
        s = c.combat.resolve("miss", "ring", "lan", "du", m, face=1, reply=response("guard"))
        self.assertEqual(s.reason, "failure")
        self.assertFalse(c.endurance.active("du"))
        self.assertEqual(c.armaments.profile("sabre").condition, 100)
        self.assertEqual(c.reserves.get("lan", "qi").amount, 0)
        self.replay(c)

    def test_counter_window_one_draw_and_concession(self):
        c = yard()
        ring(c)
        m = Move("Palm")
        with patch("living_wuxia.combat.randbelow", return_value=0) as die:
            s = c.combat.resolve("riposte", "ring", "lan", "du", m, reply=response("counter"))
            die.assert_called_once_with(20)
        self.assertEqual(s.reason, "failure")
        self.assertTrue(c.endurance.active("lan"))
        self.assertFalse(c.endurance.active("du"))
        equip(c, "sword", "lan", release=1)
        old = c.reserves.get("lan", "qi").amount
        s = c.combat.resolve("bow", "ring", "lan", "du", Move("Strike", weapon="sword"),
                             reply=response("yield"))
        self.assertTrue(c.combat.get("ring").closed)
        self.assertFalse(c.endurance.active("du"))
        self.assertEqual(c.armaments.profile("sword").condition, 100)
        self.assertEqual(c.reserves.get("lan", "qi").amount, old)
        self.replay(c)

    def test_interruption_costs_both_bodies_and_cannot_replay_a_different_hit(self):
        c = world()
        a, d = "player", "sect/teacher"
        c.combat.open("ring", (Fighter(a), Fighter(d, 800)), purpose="Test an opening")
        c.continuity.remember("drum", after=1)
        old = [c.reserves.get(b, "stamina").amount for b in (a, d)]
        with patch("living_wuxia.combat.randbelow", side_effect=AssertionError):
            stop = c.combat.resolve("rush", "ring", a, d, Move("Strike"), elapsed_ms=120000)
        self.assertEqual(stop.reason, "reminder")
        self.assertEqual(c.now, 1)
        for b, amount in zip((a, d), old):
            self.assertLess(c.reserves.get(b, "stamina").amount, amount)
        self.assertFalse(c.combat.get("ring").history)
        paused = self.replay(c)
        paused.combat.terrain("ring", Ground("Flood"), evidence="River rises")
        self.assertEqual(paused.turns.run("rush").reason, "blocked")
        paused.turns.cancel("rush", reason="Take cover")
        self.assertEqual(paused.now, 1)
        self.replay(paused)
        with patch("living_wuxia.combat.randbelow", return_value=14):
            self.assertEqual(c.turns.run("rush").reason, "complete")
        self.assertEqual(c.now, 2)
        self.replay(c)
        for invalid in (None, 1):
            data = json.loads(c.dumps())
            event = data["events"][-1]
            self.assertEqual(event[1], "finish")
            event[4]["face"] = invalid
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))

    def test_free_form_scene_private_context_and_player_defence(self):
        c = world()
        a, d = "player", "sect/teacher"
        c.combat.open("ring", (Fighter(a), Fighter(d, 800, goal="Conceal the amber seal")),
                      purpose="Practice", sparring=True)
        guide = c.continuity.keeper()
        self.assertIn("amber seal", guide.render())
        self.assertNotIn("amber seal", guide.player.render())
        attack = Move("Take their seal", tactic="touch")
        with self.assertRaisesRegex(ValueError, "player"):
            c.combat.step("ring", d, a, attack)
        step = c.combat.step("ring", d, a, attack, reply=Move("Give ground", tactic="evade"), face=1)
        self.assertEqual(step.clause.text, "Give ground")
        c.continuity.play(guide, key="retreat", words="I slip away from his outstretched arm.",
                          steps=(step,), limits="One dodge")
        scene = c.continuity.player().render()
        for text in ("amber seal", "Take their seal", "sect/teacher", "Response margin"):
            self.assertNotIn(text, scene)
        self.replay(c)

    def test_repeated_cues_feints_and_unseen_intentions(self):
        c = yard()
        ring(c, sparring=True)
        m = Move("Draw the guard", tactic="feint", signal="low elbow")
        c.combat.resolve("first", "ring", "lan", "du", m, reply=response("parry"), face=17)
        f = c.combat.get("ring")
        self.assertEqual(f.positions["du"].opening, 2)
        strike = Move("Come over the guard", signal="low elbow", tactic="touch")
        row = c.combat.preview("ring", "lan", "du", strike, reply=response("guard"))
        self.assertEqual(row.threshold, 10)  # Opening +2, seen once −1.
        c.combat.resolve("second", "ring", "lan", "du", strike, face=8, reply=response("guard"))
        self.assertEqual(c.turns.history("second")[0].result, "partial")
        c.combat.close("ring", reason="Sunset")
        c = self.replay(c)
        f = c.combat.open("next", (Fighter("lan"), Fighter("du", 800)), purpose="At dawn")
        self.assertEqual(c.combat.recognition(f, "du", "lan", m), 2)
        hidden = replace(m, concealed=True, evidence="The robe conceals the arm")
        self.assertEqual(c.combat.recognition(f, "du", "lan", hidden), 0)
        self.assertEqual(c.combat.recognition(f, "lan", "du", m), 0)
        c.combat.terrain("next", Ground("Mist", visibility_mm=400), evidence="Fog")
        self.assertEqual(c.combat.recognition(c.combat.get("next"), "du", "lan", m), 0)
        with self.assertRaisesRegex(ValueError, "visibility"):
            c.combat.preview("next", "lan", "du", strike, reply=response("guard"))
        self.replay(c)

    def test_held_ally_rescue_and_loss_of_an_actual_weapon(self):
        c = yard()
        equip(c, "knife", "du", action="parry")
        c.combat.open("ring", (Fighter("lan"), Fighter("du", 800), Fighter("bo", 1200)),
                      purpose="Free the porter")
        c.combat.resolve("trap", "ring", "du", "bo", Move("Seize him", tactic="bind"),
                         reply=response("hold"))
        self.assertEqual(c.combat.get("ring").positions["bo"].bound_by, "du")
        with self.assertRaisesRegex(ValueError, "binding"):
            c.combat.preview("ring", "bo", "du", Move("Hit"), reply=response("hold"))
        defence = Move("Block", tactic="parry", action="parry", weapon="knife")
        c.combat.resolve("cut", "ring", "lan", "du", Move("Disarm", tactic="disarm"),
                         face=18, reply=defence)
        with self.assertRaisesRegex(ValueError, "disarmed"):
            c.combat.preview("ring", "lan", "du", Move("Hit"), reply=defence)
        c.combat.position("ring", "du", recover="knife", evidence="Recovered under cover")
        m = Move("Drag him clear", tactic="rescue", rescue="bo")
        c.combat.resolve("save", "ring", "lan", "du", m, face=18, reply=defence)
        self.assertEqual(self.replay(c).combat.get("ring").positions["bo"].status, "rescued")

    def test_movement_reaches_safety_only_when_there_is_time(self):
        c = yard()
        ring(c)
        evade = Move("Run for cover", tactic="retreat", action="run", advance_mm=2400)
        m = Move("Strike")
        args = "ring", "lan", "du", m
        row = c.combat.preview(*args, reply=evade)
        self.assertLess(row.lead_us, 0)
        self.assertIs(row.certain, True)
        with self.assertRaises(ValueError):
            c.combat.preview(*args, reply=evade, warning_ms=40)
        row = c.combat.preview(*args, reply=evade, warning_ms=40, evidence="Shouted warning")
        self.assertIs(row.certain, False)
        result = c.combat.resolve("back", *args, reply=evade, warning_ms=40,
                                  evidence="Shouted warning", viewpoint="du")
        self.assertEqual(result.reason, "complete")
        self.assertIsNone(result.outcomes[0].face)
        self.assertEqual(self.replay(c).combat.get("ring").closed, "Disengaged")

    def test_courage_injury_and_priorities_change_an_npc_choice(self):
        c = yard()
        ring(c)
        m = Move("Attack")
        c.combat.position("ring", "du", goal="Win honour", nerve=2, evidence="Public challenge")
        self.assertEqual(c.combat.decide("ring", "lan", "du", m).reply.tactic, "counter")
        c.combat.resolve("hurt", "ring", "lan", "du", Move("Strike", zone="right wrist"),
                         reply=response("hold"))
        c.combat.position("ring", "du", goal="Escape", nerve=-1, evidence="The bridge is clear")
        flee = Move("Leave", tactic="withdraw", action="step", advance_mm=3000)
        before = c.dumps()
        self.assertEqual(c.combat.propose("ring", "du", "lan", (m, flee)), flee)
        self.assertEqual(c.combat.decide("ring", "lan", "du", m).reply.tactic, "evade")
        self.assertEqual(c.dumps(), before)

    def test_forged_spear_and_active_pill_in_a_played_exchange(self):
        c = world()
        a, d = "player", "sect/teacher"
        c.estates.establish("yard", a, "home",
                            buildings=tuple(Installation(k, 1, 5) for k in ("forge", "furnace")))
        c.harvest.reap("reed", Crop("Iron reed", "stems", "home", a, 1, 20, "Grower",
                                    "Maker", a, "No claim", "Family crop"))
        for key, recipe in (
                ("spear", Recipe("weapon", "Reed spear", "Balance", action="strike", release=1)),
                ("tonic", Recipe("pill", "Clear mind", "Focus", action="strike", duration=15))):
            job = c.fabrication.begin(key, "yard", a, recipe, inputs={"reed": 1}, skill=5,
                                      evidence="Tested", material=5)
            c.intervals.begin("make/" + key, a, c.reading("sky") + job.duration,
                              activity="Fabrication", limits="Finish the job", interrupt_for="Danger")
            self.assertEqual(c.background.run().reason, "endpoint")
            c.intervals.end("Finished")
            self.assertEqual(c.fabrication.finish(key).quality, 5)
        c.fabrication.dose("tonic", a)
        c.combat.open("ring", (Fighter(a), Fighter(d, 800)), purpose="A mark on the sash",
                      sparring=True, first_touch=True)
        bare = Move("Touch the sash", tactic="touch")
        spear = replace(bare, weapon="spear")
        both = replace(spear, pill="tonic")
        odds = [c.combat.preview("ring", a, d, m, reply=response("guard")).chances.full
                for m in (bare, spear, both)]
        self.assertEqual(odds, [Fraction(2, 5), Fraction(1, 2), Fraction(3, 5)])
        expired = self.replay(c)
        expired.advance(16)
        with self.assertRaises(ValueError):
            expired.combat.preview("ring", a, d, both, reply=response("guard"))
        result = c.combat.resolve("point", "ring", a, d, both, face=10, reply=response("guard"))
        self.assertEqual(result.reason, "complete")
        self.assertEqual(c.reserves.get(a, "qi").amount, 7)
        self.assertEqual(c.armaments.charges("spear"), 14)
        self.assertEqual(c.armaments.profile("spear").condition, 97)
        self.assertFalse(c.endurance.active(d))
        self.replay(c)

    def test_only_the_plate_that_was_hit_wears(self):
        for face, hit, missed in ((1, "lan", "du"), (20, "du", "lan")):
            c = yard()
            for who in ("lan", "du"):
                equip(c, who + "/plate", who, "armour")
            c.combat.open("ring", (Fighter("lan", armour="lan/plate"),
                                   Fighter("du", 800, armour="du/plate")), purpose="Clash")
            c.combat.resolve("contact", "ring", "lan", "du", Move("Strike"),
                             face=face, reply=response("counter"))
            self.assertEqual(c.armaments.charges(hit + "/plate"), 8)
            self.assertEqual(c.armaments.charges(missed + "/plate"), 9)
            self.replay(c)

    def test_loss_of_a_building_and_high_realm_conditions(self):
        c = yard(other=18)
        ring(c)
        with self.assertRaisesRegex(ValueError, "law"):
            c.combat.preview("ring", "du", "lan", Move("Hit"), reply=response("guard"))
        c.combat.close("ring", reason="Change of venue")
        c.estates.establish("forge", "lan", "court", buildings=(Installation("forge", 1, 3),))
        c.combat.open("gate", (Fighter("du", benchmark=500), Fighter("lan", 500)),
                      purpose="Siege", authority="Both stand within the hearth covenant")
        c.combat.resolve("ruin", "gate", "du", "lan",
                         Move("Ruin forge", tactic="break", estate="forge", facility="forge"),
                         reply=response("hold"))
        self.assertLess(c.estates.get("forge").buildings[0].condition, 100)
        self.replay(c)

    def test_an_area_counter_spends_once_and_points_back_to_the_countering_body(self):
        c = yard()
        teach(c, area=2, kind="spiritual", force=1)
        c.combat.open("ring", (Fighter("lan"), Fighter("du", 800), Fighter("bo", 1100)),
                      purpose="Break a pursuit")
        reply = Move("Turn the echo", tactic="counter", kind="spiritual", art="palm")
        c.combat.resolve("burst", "ring", "du", "lan", Move("Hit"), reply=reply, face=1)
        h = c.combat.get("ring").history[-1]
        self.assertTrue(h.counter)
        self.assertEqual(h.exposed, ("bo",))
        c.combat.exposure("ring", "bo", sheltered=False, evidence="Inside the ring")
        self.assertEqual(c.combat.get("ring").history[-1].effects[0].kind, "spiritual")
        self.assertEqual(c.reserves.get("lan", "qi").amount, 5)
        self.replay(c)

    def test_strong_gate_is_a_real_limit_even_when_the_guard_stands_aside(self):
        c = yard()
        ring(c)
        c.estates.establish("wall", "du", "court",
                            buildings=(Installation("yard", 1, 5, grade=10),))
        m = Move("Smash", tactic="break", facility="yard", estate="wall")
        stop = c.combat.resolve("gate", "ring", "lan", "du", m, reply=response("hold"))
        self.assertEqual(stop.reason, "failure")
        self.assertIsNone(stop.outcomes[0].face)
        self.assertEqual(c.estates.get("wall").buildings[0].condition, 100)
        self.replay(c)

    def test_a_forged_turn_cannot_omit_the_opponents_effort(self):
        c = yard()
        ring(c)
        s = c.combat.step("ring", "lan", "du", Move("Hit"), reply=response("guard"))
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "exact effort"):
            c.turns.plan("free", "lan", "Hit", (replace(s, paces=s.paces[:1]),), limits="Once")
        with self.assertRaisesRegex(ValueError, "counters"):
            c.combat.preview("ring", "lan", "du", Move("Hit", conditions=("against/wind",)),
                             reply=response("guard"))
        self.assertEqual(before, c.dumps())

    def test_a_true_late_counter_fails_even_with_a_long_narrated_duration(self):
        c = yard()
        ring(c)
        c.methods.calibrate("du", reaction=140, reason="Still regaining balance")
        m = Move("Hit")
        row = c.combat.preview("ring", "lan", "du", m, reply=response("counter"), elapsed_ms=30000)
        self.assertTrue(row.certain)
        self.assertFalse(row.counter)
        self.assertEqual(row.duration, Fraction(1, 2))
        with self.assertRaisesRegex(ValueError, "time"):
            c.combat.preview("ring", "lan", "du", m, reply=response("counter"), elapsed_ms=30)
