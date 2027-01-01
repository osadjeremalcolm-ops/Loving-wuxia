"""Package XXXI. One injury ledger, cumulative consequences and paid repair."""

from fractions import Fraction
import json
from unittest import TestCase

from living_wuxia import (Ability, Body, Chronicle, CombatMethod, Fighter, Injury, Move, Pace,
                          Person, Place, Reserve)
from living_wuxia.combat_moves import response


def clinic(rank=3, rate=1):
    c = Chronicle()
    c.add_world("sky", rate)
    c.atlas.add_place("yard", Place("sky", "Courtyard"))
    for b in ("li", "mei"):
        c.people.add_person(b, Person(b), Body("Human"), place="yard")
        c.progression.establish(b, rank, basis="Trained", functions=("weave",))
        c.reserves.set(b, "stamina", Reserve(8, 10, 3), reason="Rested")
        c.reserves.set(b, "qi", Reserve(12, 12, 8), reason="Rested")
    return c


def teach(c, art="stitch", *, repairs=None):
    a = Ability("Stitch", "Clinic", "heal", "Wound", "Grow tissue", "Two qi",
                "While working", "Interrupted", "Practice", functions=("weave",),
                requires=("thread",), occupies=("palm",))
    c.arts.define(art, a, costs={"qi": 2})
    c.arts.learn("mei", art, evidence="Doctor")
    c.integrity.remedy(art, repairs=repairs or {"physical": 10},
                       duration=5, evidence="Three observed trials")


def stitch(c, key="care", *, healer="mei", art="stitch", conditions=("thread",)):
    return c.integrity.begin(key, healer, "li", "cut", art=art, conditions=conditions,
                             evidence="Thread laid across the wound")


def wound(c, **losses):
    c.integrity.harm("li", "cut", site="Right hand", losses=losses or {"physical": 10},
                     blocked=("right grip",), evidence="The blade severed a tendon")


class IntegrityTests(TestCase):
    def replay(self, c):
        other = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(other.dumps(), c.dumps())
        self.assertEqual(c.integrity.assess("li"), other.integrity.assess("li"))
        return other

    def test_applicable_structures_and_independent_stores(self):
        c = clinic()
        c.people.add_person("bo", Person("Bo"), Body("Human"), place="yard")
        before = c.dumps()
        ordinary = c.integrity.assess("bo")
        self.assertEqual(ordinary.vitality, 100)
        for k in ("meridians", "foundation", "inner_world", "anchor", "stamina", "qi"):
            self.assertIsNone(getattr(ordinary, k))
        self.assertFalse(c.integrity.tracked("bo"))
        self.assertEqual(c.integrity.assess("li").stamina, Fraction(4, 5))
        self.assertEqual(c.integrity.assess("li").qi, 1)
        for damage in ({}, {"x": 5}, {"meridians": True}, {"vitality": 101},
                       {"spirit": -1}, {"inner_world": 10}, {"anchor": 1}):
            with self.assertRaises(ValueError):
                c.integrity.harm("li", "cut", site="Hand", losses=damage, evidence="Nothing")
        self.assertEqual(before, c.dumps())
        c.integrity.harm("bo", "bruise", losses={"physical": 7}, site="Arm", evidence="Fall")
        self.assertEqual(c.integrity.assess("bo").physical, 93)
        self.replay(c)

    def test_historical_wound_measurement_and_clearance_stay_on_one_ledger(self):
        c = clinic()
        old = Injury("Wrist", "Swelling", "Fall", "Grip", "Pain", "Rest", "Dawn", ("left grip",))
        c.endurance.injure("li", "sprain", old, evidence="Bent wrist")
        r = c.integrity.assess("li")
        self.assertEqual((r.physical, r.blocked), (100, ("left grip",)))
        c.integrity.measure("li", "sprain", losses={"physical": 20}, evidence="Examination")
        with self.assertRaises(ValueError):
            c.integrity.measure("li", "sprain", losses={"physical": 50}, evidence="Again")
        detached = c.integrity.losses("li", "sprain")
        detached.clear()
        self.assertEqual(c.integrity.assess("li").physical, 80)
        wound(c)
        c.endurance.reassess("li", "sprain", None, evidence="Full range of movement")
        self.assertEqual(c.integrity.losses("li", "sprain"), {})
        self.assertEqual(c.integrity.assess("li").physical, 90)
        self.assertEqual(c.integrity.assess("li").blocked, ("right grip",))
        self.replay(c)

    def test_cumulative_thresholds_recompute_without_automatic_death(self):
        c = clinic()
        for n in range(3):
            c.integrity.harm("li", f"hit{n}", losses={"vitality": 35, "physical": 14},
                             evidence="Poison takes hold", site="Lungs")
        r = c.integrity.assess("li")
        self.assertEqual((r.vitality, r.physical), (0, 58))
        self.assertIn("combat", r.blocked)
        with self.assertRaises(ValueError):
            c.endurance.require("li", "combat")
        self.assertIn("exertion", r.blocked)
        self.assertEqual(c.people.experience("li").state, "active")
        self.assertEqual(c.reserves.get("li", "stamina").amount, 8)
        c.endurance.reassess("li", "hit0", None, evidence="Antidote")
        r = c.integrity.assess("li")
        self.assertEqual(r.vitality, 30)
        self.assertNotIn("combat", r.blocked)
        self.assertIn("exertion", r.blocked)
        self.replay(c)

    def test_upper_aspects_can_be_lost_and_survive_regression(self):
        c = clinic(30)
        c.integrity.harm("li", "thread", losses={"anchor": 75, "foundation": 40,
                                                "inner_world": 30, "spirit": 60},
                         site="Axis", evidence="World bond ruptured")
        r = c.integrity.assess("li")
        self.assertEqual((r.physical, r.inner_world, r.anchor), (100, 70, 25))
        self.assertTrue({"authority", "domain"} <= set(r.blocked))
        e = c.integrity.effects("li")
        self.assertLess(e.spirit, 0)
        self.assertGreater(e.reaction, 1)
        self.assertEqual(e.outlet, Fraction(3, 5))
        c.progression.change("li", "regression", surviving=3, functions=(),
                             basis="Last thread cut", reason="Forced retreat")
        self.assertEqual(c.integrity.assess("li").anchor, 25)
        c.endurance.reassess("li", "thread", None, evidence="Rupture isolated")
        self.assertIsNone(c.integrity.assess("li").anchor)
        self.replay(c)

    def test_regeneration_per_aspect_and_incident_on_local_clock(self):
        c = clinic(rate=2)
        wound(c, physical=14, meridians=5)
        c.integrity.harm("li", "other", site="Arm", losses={"physical": 4}, evidence="Bruise")
        teach(c)
        self.assertEqual(stitch(c).due, 5)
        self.assertEqual(c.reserves.get("mei", "qi").amount, 10)
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.integrity.finish("care", evidence="Too soon")
        with self.assertRaises(ValueError):
            stitch(c, "other")
        self.assertEqual(before, c.dumps())
        c.advance(Fraction(5, 2))
        c = self.replay(c)
        r = c.integrity.finish("care", evidence="Partial closure")
        self.assertEqual((r.physical, r.meridians), (92, 95))
        self.assertIn("right grip", r.blocked)
        self.assertFalse(c.arts.active("care"))
        stitch(c, "second")
        c.advance(Fraction(5, 2))
        r = c.integrity.finish("second", evidence="Grip recovered")
        self.assertEqual((r.physical, r.meridians), (96, 95))
        self.assertNotIn("right grip", r.blocked)
        self.assertEqual(c.integrity.losses("li", "cut"), {"meridians": 5})
        with self.assertRaises(ValueError):
            stitch(c, "third")
        teach(c, "reopen", repairs={"meridians": 8})
        stitch(c, "fourth", art="reopen")
        c.advance(Fraction(5, 2))
        r = c.integrity.finish("fourth", evidence="Flow restored")
        self.assertEqual((r.physical, r.meridians), (96, 100))
        self.assertEqual(list(c.endurance.active("li")), ["other"])
        self.assertEqual(c.reserves.get("mei", "qi").amount, 6)
        self.replay(c)

    def test_requires_a_paid_learned_art_and_interruption_keeps_the_cost(self):
        c = clinic()
        wound(c)
        teach(c)
        c.arts.define("free", c.arts.ability("stitch"))
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.integrity.remedy("free", repairs={"physical": 5}, duration=3, evidence="Rumour")
        with self.assertRaises(ValueError):
            stitch(c, healer="li")
        with self.assertRaises(ValueError):
            stitch(c, conditions=())
        self.assertEqual(before, c.dumps())
        stitch(c)
        c.arts.end("care", reason="Pulled out of the clinic")
        c.advance(6)
        with self.assertRaises(ValueError):
            c.integrity.finish("care", evidence="Claimed completion")
        self.assertEqual(c.reserves.get("mei", "qi").amount, 10)
        self.assertEqual(c.integrity.assess("li").physical, 90)
        self.replay(c)

    def test_during_treatment_a_changed_wound_or_lapsed_function_blocks_completion(self):
        for reason in ("review", "seal", "trauma"):
            c = clinic()
            wound(c)
            teach(c)
            stitch(c)
            c.advance(1)
            if reason == "review":
                c.endurance.reassess("li", "cut", c.endurance.active("li")["cut"],
                                     evidence="A second examination")
            elif reason == "seal":
                c.progression.influence("seal", "mei", "seal", ("weave",),
                                        source="Disruption", duration=2)
            else:
                for key in ("shock", "echo"):
                    c.integrity.harm("mei", key, site="Spirit", losses={"spirit": 40},
                                     evidence="Interrupted concentration")
                c.advance(1)
                c.endurance.reassess("mei", "echo", None, evidence="The echo fades")
                self.assertNotIn("invoke", c.integrity.assess("mei").blocked)
            c.advance(5)
            before = c.dumps()
            with self.assertRaises(ValueError):
                c.integrity.finish("care", evidence="Attempt to close")
            self.assertEqual(before, c.dumps())
            self.replay(c)

    def test_invalid_replay_rejected(self):
        c = clinic()
        wound(c)
        data = json.loads(c.dumps())
        data["events"][-1][4]["physical"] = 150
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_real_combat_records_exactly_once_and_sparring_is_harmless(self):
        for training in (True, False):
            c = clinic()
            fresh = c.methods.profile("mei")
            c.combat.open("ring", (Fighter("li"), Fighter("mei", 800)), purpose="Duel",
                          sparring=training)
            c.combat.resolve("hit", "ring", "li", "mei",
                             Move("Disrupt the grip", zone="right wrist", kind="pierce"),
                             reply=response("hold"))
            hit = c.combat.get("ring").history[-1].impact
            c = self.replay(c)
            self.assertEqual(c.integrity.tracked("mei"), not training)
            if training:
                self.assertEqual(c.integrity.assess("mei").physical, 100)
                continue
            self.assertEqual(c.integrity.losses("mei", hit.injury), {"physical": 12, "vitality": 6})
            self.assertLess(c.methods.profile("mei").speed, fresh.speed)
            self.assertGreater(c.methods.profile("mei").reaction_us, fresh.reaction_us)
            self.assertIn("right grip", c.integrity.assess("mei").blocked)
            with self.assertRaises(ValueError):
                c.integrity.impair(hit)

    def test_injured_outlet_binds_both_discrete_and_sustained_use_without_drain(self):
        c = clinic()
        c.integrity.harm("li", "burn", losses={"meridians": 25}, site="Channel",
                         evidence="Torn during refinement")
        c.intervals.begin("test", "li", 1, activity="Test the outlet", limits="One cycle",
                          interrupt_for="Unsteady pressure")
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "outlet"):
            c.reserves.spend("li", {"qi": 7}, reason="Attempt")
        with self.assertRaisesRegex(ValueError, "outlet"):
            c.endurance.step("attempt", Pace("li", "qi", 1, draw=7, restore=3), reason="Attempt")
        self.assertEqual(before, c.dumps())
        c.endurance.step("draw", Pace("li", "qi", 1, draw=6), reason="Limit")
        self.assertEqual(c.reserves.get("li", "qi").amount, 6)
        self.replay(c)

    def test_measured_reinforcement_has_activation_expiry_cost_and_interruptions(self):
        c = clinic(rate=2)
        a = Ability("Iron coat", "Forge", "reinforce", "Self", "Protect", "Two qi",
                    "One minute", "Interrupted", "Practice", functions=("weave",))
        c.arts.define("coat", a, costs={"qi": 2})
        c.arts.learn("li", "coat", evidence="Paid tuition")
        c.methods.define("coat", CombatMethod(force=1, guard=3, activation=1000, duration=60_000),
                         evidence="A timed test")
        fresh = c.methods.profile("li")
        c.integrity.reinforce("first", "li", art="coat", evidence="Brace for the impact")
        self.assertEqual(c.methods.profile("li").guard, fresh.guard)
        self.assertEqual(c.reserves.get("li", "qi").amount, 10)
        c.advance(Fraction(1, 120))
        self.assertEqual(c.methods.profile("li").guard, fresh.guard + 3)
        self.assertEqual(c.methods.profile("li").force, fresh.force + 1)
        self.assertTrue(any("Reinforcement" in row for row in c.integrity.brief("li")))
        with self.assertRaises(ValueError):
            c.integrity.reinforce("duplicate", "li", art="coat", evidence="Attempt to stack")
        c = self.replay(c)
        self.assertEqual(c.methods.profile("li").guard, fresh.guard + 3)
        c.advance(Fraction(59, 120))
        self.assertEqual(c.methods.profile("li").guard, fresh.guard)
        c.integrity.reinforce("second", "li", art="coat", evidence="Start again")
        c.advance(Fraction(1, 120))
        c.arts.end("second", reason="Stance broken")
        self.assertEqual(c.methods.profile("li").guard, fresh.guard)
        c.integrity.harm("li", "tear", site="Channel", losses={"meridians": 80},
                         evidence="Backlash")
        with self.assertRaises(ValueError):
            c.integrity.reinforce("third", "li", art="coat", evidence="Attempt")
        self.assertEqual(c.reserves.get("li", "qi").amount, 8)
        self.replay(c)

    def test_reserve_refinement_uses_actual_intake_and_leaves_wounds_in_place(self):
        for pool in ("stamina", "qi"):
            c = clinic()
            wound(c)
            restore = Ability("Steep", "Clinic", "heal", "Patient", "Infuse", "Pay two qi",
                              "One minute", "Interrupted", "Practice", functions=("weave",))
            c.arts.define("brew", restore, costs={"qi": 2})
            c.arts.learn("mei", "brew", evidence="Practice")
            c.integrity.replenishment("brew", pool, amount=4, yielded=3, duration=1,
                                      evidence="Tested decoction")
            if pool == "qi":
                c.reserves.spend("li", {"qi": 5}, reason="Prior injury")
            c.reserves.intake("li", "cup", 4, source="Four measures of broth")
            c.integrity.begin("pour", "mei", "li", art="brew", lot="cup", evidence="Infusion")
            self.assertEqual(c.reserves.get("mei", "qi").amount, 10)
            self.assertEqual(c.reserves.remaining("li", "cup"), 4)
            c.advance(1)
            c = self.replay(c)
            r = c.integrity.finish("pour", evidence="Absorbed")
            self.assertEqual(r.physical, 90)
            self.assertEqual(c.reserves.remaining("li", "cup"), 0)
            self.assertEqual(c.reserves.get("li", pool).amount, 10)
            with self.assertRaises(ValueError):
                c.integrity.finish("pour", evidence="Twice")
            self.replay(c)

    def test_no_replenishment_when_another_use_consumed_the_supply(self):
        c = clinic()
        a = Ability("Broth", "Clinic", "heal", "Patient", "Strength", "One qi",
                    "One minute", "Interrupted", "Practice")
        c.arts.define("broth", a, costs={"qi": 1})
        c.arts.learn("mei", "broth", evidence="Taught")
        c.integrity.replenishment("broth", "stamina", amount=3, yielded=2, duration=1,
                                  evidence="Measured dose")
        c.reserves.intake("li", "bowl", 3, source="One serving")
        c.integrity.begin("offer", "mei", "li", art="broth", lot="bowl", evidence="Begin")
        c.reserves.refine("li", "bowl", "stamina", 2, method="Diverted", yielded=0)
        c.advance(1)
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.integrity.finish("offer", evidence="Attempt")
        self.assertEqual(before, c.dumps())
        self.assertEqual(c.reserves.get("li", "stamina").amount, 8)
        self.replay(c)

    def test_lost_limb_requires_a_working_regenerative_function(self):
        c = clinic()
        c.integrity.harm("li", "cut", site="Right arm", blocked=("right grip",),
                         losses={"physical": 30}, evidence="The arm is lost")
        teach(c)
        c.integrity.prescribe("li", "cut", function="regrow limb", evidence="Missing tissue")
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "regrow limb"):
            stitch(c)
        self.assertEqual(before, c.dumps())
        a = Ability("Willow graft", "Clinic", "heal", "Patient", "Regrow an arm", "Five qi",
                    "An hour", "Interrupted", "Practise", functions=("regrow limb",))
        c.arts.define("graft", a, costs={"qi": 5})
        c.arts.learn("mei", "graft", evidence="Apprenticeship")
        c.integrity.remedy("graft", repairs={"physical": 30}, duration=60, evidence="Trial")
        with self.assertRaises(ValueError):
            stitch(c, art="graft")
        c.progression.influence("willow", "mei", "aid", ("regrow limb",),
                                source="The sacred tree", duration=90)
        stitch(c, art="graft")
        c.advance(60)
        r = c.integrity.finish("care", evidence="The new arm grips the staff")
        self.assertNotIn("right grip", r.blocked)
        self.assertEqual(r.physical, 100)
        self.assertEqual(c.reserves.get("mei", "qi").amount, 7)
        self.replay(c)

    def test_top_realm_contacts_follow_the_reached_structure(self):
        for kind, site, primary, secondary in (
                ("dao", "Heaven anchor", "anchor", "spirit"),
                ("spiritual", "Inner world", "inner_world", "spirit"),
                ("internal", "Foundation", "foundation", "spirit"),
                ("meridian", "Channel", "meridians", "spirit"),
                ("poison", "Torso", "vitality", "physical")):
            with self.subTest(kind=kind):
                c = clinic(30)
                c.combat.open("ring", (Fighter("li", benchmark=480),
                                       Fighter("mei", 800, benchmark=480)),
                              purpose="Duel", authority="Shared world")
                c.combat.resolve("hit", "ring", "li", "mei",
                                 Move("Strike", zone=site, kind=kind,
                                      evidence="The shared source exposes this structure"),
                                 reply=response("hold"))
                hit = c.combat.get("ring").history[-1].impact
                saved = self.replay(c)
                self.assertEqual(saved.integrity.losses("mei", hit.injury),
                                 {primary: 12, secondary: 6})
