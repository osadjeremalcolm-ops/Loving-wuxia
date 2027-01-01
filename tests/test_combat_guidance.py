"""Combat advice must be useful without changing the world on a read."""

from fractions import Fraction as F
from unittest import TestCase

from living_wuxia import (Ability, Body, Chronicle, CombatMethod, Fighter, Move, Person, Place,
                          ProtectiveArt, REALMS,
                          realm_guidance, technique_prompts)
from living_wuxia.combat_moves import response
from tests.test_enduring_combat import river
from tests.test_energy import teach


def fatigued():
    c = river(3)
    for _ in range(19):
        c.reserves.spend("yu", {"qi": 50}, reason="Turn aside a spear")
    c.reserves.spend("yu", {"qi": 10}, reason="Last step")
    return c


class CombatGuidanceTests(TestCase):
    def test_all_realms_offer_questions_without_unlocking_techniques(self):
        prompts = set()
        for stage in REALMS:
            c = river(stage.rank)
            before = c.dumps()
            review = c.guidance.review("yu", answers={"passive protection": "Tempered scales"})
            self.assertEqual(review.realm, realm_guidance(stage.name))
            prompts.add(review.realm.question)
            self.assertEqual(review.learned, ())
            self.assertNotIn("passive protection", review.questions)
            self.assertIn("counter", review.questions)
            o = c.guidance.outlook("river", "yu")
            self.assertEqual(o.pool, "stamina" if stage.rank == 1 else "qi")
            self.assertEqual(o.condition, "abundant")
            self.assertFalse(o.consider_yield)
            self.assertEqual(before, c.dumps())
        self.assertEqual(len(prompts), 30)
        self.assertIn("mastery", " ".join(technique_prompts()))
        self.assertEqual(realm_guidance(15).breadth, "25–70")

    def test_review_follows_learning_and_retirement(self):
        c = river(15)
        teach(c, tier="signature")
        review = c.guidance.review("yu")
        self.assertIn(("signature", "cut"), review.answers)
        self.assertIn(("offence", "cut"), review.answers)
        c.arts.retire("yu", "cut", reason="Incompatible with the new meridians")
        self.assertIn("offence", c.guidance.review("yu").questions)

    def test_estimate_changes_proposal_without_injury_or_an_automatic_concession(self):
        c = fatigued()
        before = c.dumps()
        o = c.guidance.outlook("river", "yu", expected_qi=48)
        self.assertTrue(o.consider_yield)
        self.assertEqual((o.condition, o.usable), ("near exhaustion", 40))
        self.assertFalse(c.guidance.outlook("river", "yu", expected_qi=40).consider_yield)
        self.assertFalse(c.guidance.outlook("river", "yu").consider_yield)
        concession = c.combat.propose("river", "yu", "bo", expected_qi=48)
        self.assertEqual(concession.tactic, "surrender")
        self.assertEqual(before, c.dumps())
        c.combat.resolve("end", "river", "yu", "bo", concession, reply=response("hold"))
        self.assertEqual(c.combat.get("river").closed, "Concession")
        self.assertFalse(c.endurance.active("yu"))
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_unhurt_surrender_from_real_interception_is_optional_and_replays(self):
        c = river(3)
        teach(c, method=CombatMethod(force=6, reach=2))
        c.arts.define("bell", Ability("Bell", "Court", "protect", "Self", "Repel",
                                      "On impact", "Always", "Piercing", "Practice"))
        c.arts.learn("bo", "bell", evidence="Graduated")
        c.protection.define("bell", ProtectiveArt(("blunt",)), evidence="Measured in the yard")
        c.protection.attune("bo", "bell", evidence="Keep the bell ready")
        for _ in range(18):
            c.reserves.spend("bo", {"qi": 50}, reason="Earlier exertion")
        c.reserves.spend("bo", {"qi": 10}, reason="Approach")
        c.combat.resolve("strike", "river", "yu", "bo", Move("Palm", art="cut"),
                         reply=response("hold"))
        self.assertFalse(c.endurance.active("bo"))
        self.assertIn(("passive protection", "bell"), c.guidance.review("bo").answers)
        o = c.guidance.outlook("river", "bo")
        self.assertEqual((o.usable, o.expected), (42, 48))
        self.assertTrue(o.consider_yield)
        self.assertIn("another comparable impact", " ".join(c.combat.brief("bo")))
        c = Chronicle.loads(c.dumps())
        self.assertEqual(o, c.guidance.outlook("river", "bo"))
        self.assertEqual(c.combat.propose("river", "bo", "yu").tactic, "surrender")
        self.assertFalse(c.combat.get("river").closed)
        self.assertFalse(c.guidance.outlook("river", "bo", expected_qi=0).consider_yield)

    def test_survival_duty_nerves_and_protected_people(self):
        c = fatigued()
        for overrides in (dict(relief=True), dict(escape=True), dict(willing=False),
                          dict(stakes="last stand"), dict(stakes="duty")):
            self.assertFalse(c.guidance.outlook("river", "yu", expected_qi=48,
                                                **overrides).consider_yield)
        c.combat.position("river", "yu", evidence="Sworn oath", goal="Protect the ferries")
        self.assertFalse(c.guidance.outlook("river", "yu", expected_qi=48).consider_yield)
        c.combat.position("river", "yu", evidence="Pride", goal="Win", nerve=2)
        self.assertFalse(c.guidance.outlook("river", "yu", expected_qi=48).consider_yield)
        c.background.protect("yu")
        self.assertFalse(c.guidance.outlook("river", "yu", expected_qi=48,
                                            willing=True).consider_yield)
        with self.assertRaisesRegex(ValueError, "player"):
            c.combat.propose("river", "yu", "bo", expected_qi=48, willing=True)

    def test_live_fallback_and_actual_outlet(self):
        c = river(3)
        self.assertTrue(c.guidance.outlook("river", "yu", expected_qi=51).consider_yield)
        teach(c)
        self.assertFalse(c.guidance.outlook("river", "yu", expected_qi=51).consider_yield)
        c.combat.position("river", "bo", at_mm=4900, evidence="Leap beyond reach")
        self.assertTrue(c.guidance.outlook("river", "yu", expected_qi=51).consider_yield)
        with self.assertRaises(ValueError):
            c.guidance.outlook("river", "yu", expected_qi=F(-1, 4))
        with self.assertRaises(ValueError):
            c.guidance.outlook("river", "yu", stakes="guaranteed victory")
        with self.assertRaises(TypeError):
            c.guidance.outlook("river", "yu", relief="impossible")

    def test_unmeasured_bodies_do_not_concede(self):
        c = Chronicle()
        c.add_world("sky")
        c.atlas.add_place("copse", Place("sky", "Thorn copse"))
        for key in ("fox", "bear"):
            c.people.add_person(key, Person(key), Body(key), place="copse")
        c.combat.open("den", (Fighter("fox"), Fighter("bear")), purpose="Block the path")
        self.assertIsNone(c.guidance.review("fox").realm)
        o = c.guidance.outlook("den", "fox")
        self.assertEqual(o.condition, "unmeasured")
        self.assertFalse(o.consider_yield)
        with self.assertRaises(ValueError):
            c.guidance.outlook("den", "fox", expected_qi=20)
