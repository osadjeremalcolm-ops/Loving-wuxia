"""A named clinician, a free interval and the particular review that was authorised."""

from dataclasses import replace
import json
import unittest

from living_wuxia import Body, Chronicle, Injury, Person, Place, Practice, Reserve, Routine
from living_wuxia.background import Ambition, Rehearse
from living_wuxia.background_recovery import Mend, Recuperate
from living_wuxia.personality import Goal, Temperament


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("river", 2, reading=100)
        c.atlas.add_place("gate", Place("river", "Snow Gate"))
        c.atlas.add_place("inn", Place("river", "Salt Inn"))
        self.form = Body("Human", traits=("hands",))
        for name in ("mei", "hu", "yu", "pc"):
            c.people.add_person(name, Person(name.title()), self.form, place="gate")
        self.practice = Practice(True, available=True, required_traits=("hands",))
        c.people.set_practice("hu", "warm palm", self.practice, reason="Will take patients")
        c.reserves.set("mei", "qi", Reserve(1, 5, 2, condition="turbid"), reason="After patrol")
        c.markets.fund("mei", 5, "Day's wages")
        c.progression.establish("mei", 1, basis="Rooted stance")
        c.training.begin("current", "mei", "Return a current", target=2, steps=("turn",))
        self.wound = Injury("wrist", "swelling", "forced gate", "Cannot turn the wrist",
                            "reopening", "warm wraps", "turn a wet cloth", blocked=("twist",))
        self.visit = Mend("activity/trial/1", "hu", "warm palm", 10, "warm wraps",
                          "turn a wet cloth", "Twisted the cloth under load.", fee=3, keep=2)
        self.rest = Recuperate("qi", 3, 10, "Still breath")

    def hurt(self, body="mei", wound=None):
        self.c.endurance.injure(body, self.visit.injury, wound or self.wound, evidence="Swelling")

    def plan(self, key, actor, at, action):
        self.c.background.plan(key, Ambition(actor, "gate", key, (action,)), first=100 + at,
                               reason="A quiet morning")

    def begin(self):
        self.c.intervals.begin("watch", "pc", 160, activity="Guard gate", limits="Stay here",
                               interrupt_for="A raid")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def test_full_interval_after_spending_across_rate_change_and_no_free_cure(self):
        c = self.c
        self.hurt()
        c.advance(2)
        c.reserves.spend("mei", {"qi": 1}, reason="Last thread")
        c.advance(3)
        c.change_rate("river", 1, "Frost")
        c.advance(3)
        self.assertTrue(self.rest.blocked(c, "mei", "gate", ()))
        c.advance(1)
        self.rest.apply(c, "mei", "gate", "first", "On the veranda")
        self.assertTrue(self.rest.blocked(c, "mei", "gate", ()))
        c.advance(10)
        self.rest.apply(c, "mei", "gate", "second", "After tea")
        full = c.reserves.get("mei", "qi")
        self.assertEqual((full.amount, full.condition), (5, "turbid"))
        self.assertEqual(c.reserves.history("mei", "qi")[-1].delta, 2)
        self.assertTrue(self.rest.blocked(c, "mei", "gate", ()))
        self.assertEqual(self.replay().endurance.active("mei"), {self.visit.injury: self.wound})

    def test_scheduled_care_after_injury_can_reopen_practice_without_granting_it(self):
        c = self.c
        self.plan("first", "mei", 10, self.visit)
        self.plan("follow", "mei", 14, self.visit)
        self.plan("again", "mei", 24, self.visit)
        self.plan("use", "mei", 29, Rehearse("current", "twist", 5, "turn"))
        c.advance(2)
        self.hurt()
        c.endurance.injure("mei", "heel", replace(self.wound, blocked=("leap",)), evidence="Lame")
        self.begin()
        c.background.run(limit=1)
        self.assertFalse(c.background.history("first")[0].choice.action)
        self.assertEqual(c.markets.balance("mei"), 5)
        c = self.replay()
        c.background.run(limit=1)
        self.assertEqual(c.now, 7)
        self.assertFalse(c.training.history("current"))
        self.assertEqual(c.progression.get("mei").rank, 1)
        self.assertEqual(set(c.endurance.active("mei")), {"heel"})
        self.assertEqual(c.endurance.history("mei", self.visit.injury)[-1].evidence,
                         self.visit.evidence)
        self.assertEqual(c.calendar.routine("background/recovery/activity/follow/1").participants,
                         ("mei", "hu"))
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertFalse(c.background.history("again")[0].choice.action)
        self.assertEqual((c.markets.balance("mei"), c.markets.balance("hu")), (2, 3))
        self.assertEqual(self.replay().training.get("current").completed, ("turn",))

    def test_overlapping_rest_visits_and_training_all_compete_for_real_minutes(self):
        self.hurt()
        self.hurt("yu")
        self.plan("visit", "mei", 10, self.visit)
        self.plan("second", "yu", 18, replace(self.visit, fee=0, keep=0))
        self.plan("breath", "mei", 19, self.rest)
        self.plan("early", "mei", 20, Rehearse("current", "twist", 11))
        self.plan("later", "mei", 21, self.rest)
        self.begin()
        self.c.background.run()
        for key in ("second", "breath", "early"):
            self.assertIsNone(self.c.background.history(key)[0].choice.action)
        self.assertTrue(self.c.endurance.active("yu"))
        self.assertEqual(self.replay().reserves.get("mei", "qi").amount, 4)

    def test_stale_review_or_mismatched_plan_cannot_heal_or_take_a_fee(self):
        c = self.c
        self.hurt()
        c.advance(10)
        for edit in ({"care": "more sleep"}, {"criterion": "other"}, {"revision": 2},
                     {"fee": 4}, {"keep": 3}, {"skill": "herbalism"}):
            before = c.dumps()
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                replace(self.visit, **edit).apply(c, "mei", "gate", "bad", "Visit")
            self.assertEqual(c.dumps(), before)
        c.endurance.reassess("mei", self.visit.injury, self.wound, evidence="Still stiff")
        c.advance(6)
        self.assertTrue(self.visit.blocked(c, "mei", "gate", ()))
        self.assertFalse(replace(self.visit, revision=2).blocked(c, "mei", "gate", ()))
        self.assertEqual(self.replay().markets.balance("hu"), 0)

    def test_busy_injured_absent_or_unqualified_clinicians_cannot_sign(self):
        c = self.c
        self.hurt()
        c.calendar.add("rounds", Routine("river", "Rounds", 102, 2, participants=("hu",)))
        c.advance(5)
        self.assertTrue(self.visit.blocked(c, "mei", "gate", ()))
        c.advance(2)
        self.assertFalse(self.visit.blocked(c, "mei", "gate", ()))
        c.atlas.locate("hu", "inn", reason="Lunch")
        self.assertTrue(self.visit.blocked(c, "mei", "gate", ()))
        c.atlas.locate("hu", "gate", reason="Return")
        for edit in ({"available": False}, {"qualified": False}, {"required_traits": ("wings",)}):
            c.people.set_practice("hu", "warm palm", replace(self.practice, **edit), reason="Change")
            c.advance(5)
            self.assertTrue(self.visit.blocked(c, "mei", "gate", ()))
        c.people.set_practice("hu", "warm palm", self.practice, reason="Back")
        self.hurt("hu", replace(self.wound, blocked=("warm palm",)))
        c.advance(5)
        self.assertTrue(self.visit.blocked(c, "mei", "gate", ()))
        self.assertEqual(self.replay().markets.balance("mei"), 5)

    def test_secondary_body_claims_the_person_and_pays_the_clinician_once(self):
        c = self.c
        c.people.attach("mei", "shadow", self.form, place="gate", reason="A shadow")
        c.people.attach("hu", "echo", self.form, place="gate", reason="A second hand")
        self.hurt("shadow")
        self.hurt("mei")
        visit = replace(self.visit, tutor="echo")
        self.plan("care", "shadow", 10, visit)
        self.begin()
        c.advance(5)
        self.assertTrue(visit.blocked(c, "shadow", "gate", ()))
        c.people.attend("mei", ("shadow",))
        c.people.attend("hu", ("echo",))
        self.assertIn("person/hu", c.background.preview("care").claims)
        c.background.run()
        self.assertFalse(c.endurance.active("shadow"))
        self.assertTrue(c.endurance.active("mei"))
        self.assertEqual(self.replay().markets.balance("hu"), 3)

    def test_simultaneous_patients_cannot_both_receive_the_same_clinicians_time(self):
        self.hurt()
        self.hurt("yu")
        self.plan("a", "mei", 10, self.visit)
        self.plan("b", "yu", 10, replace(self.visit, fee=0, keep=0))
        self.begin()
        c = self.c
        self.assertIn("person/hu", c.background.run().disputed)
        c.background.act("b", reason="Yu is in greater need.")
        c.background.run()
        self.assertTrue(c.endurance.active("mei"))
        self.assertFalse(c.endurance.active("yu"))
        self.assertEqual(self.replay().markets.balance("mei"), 5)

    def test_missing_injury_protected_healer_and_full_store_teach_no_setback(self):
        c = self.c
        c.reserves.recover("mei", "qi", 4, reason="Rested")
        c.background.protect("hu")
        c.personality.set("mei", Temperament(("health",)), reason="Protect the hands.")
        c.personality.pursue("health", "mei", "gate", (
            Goal("Treatment", "health", (self.visit,)),
            Goal("Recover", "health", (self.rest,)),
        ), first=110, period=10, through=120, reason="Protect the hands.")
        self.begin()
        c.background.run(limit=1)
        self.hurt()
        c.background.run()
        self.assertTrue(c.endurance.active("mei"))
        self.assertEqual(c.markets.balance("hu"), 0)
        for entry in self.replay().personality.history("health"):
            self.assertFalse(entry.setbacks)

    def test_collision_innate_and_malformed_inputs_do_nothing(self):
        c = self.c
        self.hurt()
        c.reserves.set("mei", "essence", Reserve(1, 2, 1, innate=True), reason="Birth")
        with self.assertRaises(ValueError):
            replace(self.rest, pool="essence").validate(c, "mei", "gate")
        with self.assertRaises(ValueError):
            replace(self.visit, tutor="mei").validate(c, "mei", "gate")
        for act, change in ((self.rest, {"minutes": True}), (self.rest, {"amount": -1}),
                            (self.visit, {"evidence": " "}), (self.visit, {"revision": 0}),
                            (self.visit, {"fee": False}), (self.visit, {"care": ""})):
            with self.assertRaises(ValueError):
                replace(act, **change)
        c.advance(10)
        c.calendar.add("background/recovery/duplicate", Routine("river", "Other", 300, 1))
        for action in (self.visit, self.rest):
            before = c.dumps()
            with self.assertRaises(ValueError):
                action.apply(c, "mei", "gate", "duplicate", "Care")
            self.assertEqual(c.dumps(), before)

    def test_receipt_replay_checks_the_fee_and_clinical_finding(self):
        self.hurt()
        self.plan("care", "mei", 10, self.visit)
        self.begin()
        self.c.background.run(limit=1)
        for prefix in (["market", "pay"], ["endurance", "review"]):
            raw = json.loads(self.c.dumps())
            event = next(e for e in raw["events"] if e[1:3] == ["act", "care"])
            row = next(r for r in event[-1] if r[:2] == prefix)
            row[-1] = "Invented"
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(raw))
