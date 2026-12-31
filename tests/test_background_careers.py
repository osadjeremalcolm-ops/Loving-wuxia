"""An off-screen student can earn practice and request an adjudicated crossing."""

from dataclasses import replace
import unittest

from living_wuxia import (Body, Chronicle, Demonstration, Injury, Person, Place, Practice,
                          Reserve, Routine)
from living_wuxia.background_careers import Rehearse, SeekBreakthrough


class BackgroundCareerTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky", 2)
        c.atlas.add_place("pier", Place("sky", "Old pier"))
        c.atlas.add_place("inn", Place("sky", "Ferrymen's inn"))
        self.human = Body("Human", traits=("hands",))
        c.people.add_person("mei", Person("Mei"), self.human, place="pier")
        c.people.add_person("yun", Person("Yun"), self.human, place="pier")
        self.teacher = Practice(True, teaching=True, available=True, required_traits=("hands",))
        c.people.set_practice("yun", "pole", self.teacher, reason="Standing lesson offer")
        c.progression.establish("mei", 1, basis="Held a stance on the swaying deck")
        c.training.begin("reed", "mei", "Return a current", target=2, steps=("turn",))
        c.reserves.set("mei", "qi", Reserve(5, 5, 3), reason="At dawn")
        self.lesson = Rehearse("reed", "pivot", 20, "turn", "yun", "pole", "qi", 3)
        self.solo = Rehearse("reed", "dry drill", 20)
        self.seek = SeekBreakthrough("reed", "unaided return", "A strained wrist")

    def blocked(self, option, *protected):
        before = self.c.dumps()
        issue = option.blocked(self.c, "mei", "pier", frozenset(protected))
        self.assertEqual(self.c.dumps(), before)
        self.assertTrue(issue)
        return issue

    def take(self, option, key=None):
        c = self.c
        if key is None:
            key = f"drill/{c.now}"
        now = c.now
        option.validate(c, "mei", "pier")
        self.assertEqual(option.blocked(c, "mei", "pier", frozenset()), "")
        self.assertTrue(option.apply(c, "mei", "pier", key, "Slack water"))
        self.assertEqual(c.now, now)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_active_minutes_are_shared_with_other_courses(self):
        c = self.c
        c.training.begin("river", "mei", "Read ripples")
        c.people.set_state("mei", "dormant", reason="Asleep")
        c.advance(50)
        c.people.set_state("mei", "active", reason="Woke at the bell")
        c.advance(10)
        c.training.record("river", "Count the eddies", spent=5, conditions="Fog")
        self.blocked(self.lesson)
        c.advance(3)
        self.take(self.lesson)
        entry, = c.training.history("reed")
        self.assertEqual((entry.spent, entry.completed, entry.guidance, entry.conditions),
                         (20, ("turn",), "Yun", "Slack water"))
        self.assertEqual(c.reserves.get("mei", "qi").amount, 2)
        self.assertEqual(c.progression.get("mei").rank, 1)
        self.blocked(self.solo)
        c.advance(10)
        self.assertIn("completed", self.blocked(self.lesson))
        self.assertIn("insufficient", self.blocked(replace(self.lesson, step="")))
        self.take(self.solo)

    def test_tutor_is_one_available_person_in_a_suitable_body(self):
        c = self.c
        c.advance(10)
        self.blocked(self.lesson, "mei")
        self.blocked(self.lesson, "yun")
        self.blocked(replace(self.lesson, skill="kite"))
        for flag in ("teaching", "qualified", "available"):
            c.people.set_practice("yun", "pole", replace(self.teacher, **{flag: False}),
                                  reason="New terms")
            self.blocked(self.lesson)
        c.people.set_practice("yun", "pole", self.teacher, reason="Resumed instruction")
        c.atlas.locate("yun", "inn", reason="Lunch")
        self.blocked(self.lesson)
        c.people.attach("yun", "echo", Body("Carp"), place="pier", reason="River shadow")
        echo = replace(self.lesson, tutor="echo")
        self.assertEqual(echo.claims(c, "mei", "pier"), ("person/yun",))
        self.assertIn("traits", self.blocked(echo))
        c.people.change_form("echo", self.human, reason="A shape with fingers")
        self.blocked(echo)
        c.people.attend("yun", ("echo",))
        self.blocked(echo, "yun")
        self.take(echo)
        c.people.lose_body("echo", reason="Dispersed")
        c.advance(10)
        self.assertIn("lost", self.blocked(replace(echo, step="", cost=1)))

    def test_staggered_lessons_cannot_reuse_the_same_teaching_time(self):
        c = self.c
        c.people.add_person("fen", Person("Fen"), self.human, place="pier")
        c.training.begin("raft", "fen", "Keep a raft straight")
        second = Rehearse("raft", "steer", 20, tutor="yun", skill="pole")
        second.validate(c, "fen", "pier")
        c.advance(10)
        self.take(self.lesson)
        self.assertTrue(c.calendar.busy("mei", "sky", 0, 20))
        self.assertTrue(c.calendar.busy("yun", "sky", 0, 20))
        c.advance(9)
        c = Chronicle.loads(c.dumps())
        self.assertIn("teacher", second.blocked(c, "fen", "pier", frozenset()))
        c.advance(1)
        self.assertFalse(second.blocked(c, "fen", "pier", frozenset()))
        second.apply(c, "fen", "pier", "second", "The first pupil left")
        self.assertEqual(c.training.get("raft").spent, 20)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_one_pupil_cannot_report_overlapping_bouts_on_two_courses(self):
        c = self.c
        c.training.begin("new", "mei", "Row upstream")
        c.advance(20)
        self.take(self.lesson)
        other = replace(self.solo, course="new")
        c.advance(1)
        self.assertGreaterEqual(c.training.available("new"), 20)
        self.assertIn("duty", self.blocked(other))
        c.advance(9)
        self.take(other, "evening")

    def test_prior_duties_recovery_and_new_calendar_conflicts(self):
        c = self.c
        c.forces.engage("yun", "patrol", authority="ferry", until=4, recovery=1, willing=True)
        c.advance(14)
        self.assertIn("duty", self.blocked(self.lesson))
        c.advance(1)
        self.assertFalse(self.lesson.blocked(c, "mei", "pier", frozenset()))
        c.calendar.add("shift", Routine("sky", "Supervise crew", 30, 2, participants=("yun",)))
        self.blocked(self.lesson)
        self.take(self.solo)
        c.calendar.add("bail", Routine("sky", "Empty boat", 35, 6, participants=("mei",)))
        c.advance(11)
        self.blocked(self.lesson)
        c.advance(5)
        self.take(self.lesson)

    def test_qualification_cannot_override_injury_or_an_unaffordable_release(self):
        c = self.c
        c.advance(10)
        self.assertIn("outlet", self.blocked(replace(self.lesson, cost=4)))
        c.reserves.set("mei", "essence", Reserve(5, 5, 5, innate=True), reason="Birth share")
        self.assertIn("consequence", self.blocked(replace(self.lesson, pool="essence")))
        wound = Injury("wrist", "swelling", "fall", "Cannot twist", "strain",
                       "rest", "tomorrow", blocked=("pole", "pivot"))
        for who in ("yun", "mei"):
            c.endurance.injure(who, "sprain", wound, evidence="Dropped pole")
            self.assertIn("sprain", self.blocked(self.lesson))
            c.endurance.reassess(who, "sprain", None, evidence="Grip returned")
        self.take(self.lesson)

    def test_a_cancelled_bout_does_not_enable_a_crossing(self):
        c = self.c
        c.training.begin("breath", "mei", "Breathe against the current", target=2)
        seek = replace(self.seek, course="breath")
        c.advance(50)
        c.training.record("breath", "First exhalation", spent=0, conditions="Wind",
                          interruption="The raft broke loose")
        self.assertIn("No actual practice", self.blocked(seek))
        c.advance(10)
        self.take(Rehearse("breath", "Exhale against a gust", 20))
        self.take(seek, "gust")

    def test_proposal_stops_for_a_ruling_even_after_long_practice(self):
        c = self.c
        c.advance(1000)
        self.blocked(self.seek)
        self.take(self.solo)
        self.blocked(self.seek)
        c.advance(10)
        self.take(self.lesson)
        c.training.block("reed", "Flood", cause="The jetty is submerged")
        self.blocked(self.seek)
        self.blocked(self.solo)
        c.training.resolve("reed", "Flood", reason="Jetty dry again")
        self.blocked(self.seek, "mei")
        self.assertTrue(self.seek.review)
        self.take(self.seek, "trial")
        self.assertEqual(c.progression.pending("mei"), ("trial",))
        self.assertTrue(c.social.agreed(c.progression.attempt("trial").proposal))
        self.blocked(self.seek)
        self.blocked(self.solo)
        c.advance(1000)
        self.assertEqual(c.progression.get("mei").rank, 1)
        evidence = Demonstration("Current died", "Deck trial", "uncertain")
        c.progression.resolve("trial", "failure", evidence, changes="Pole slipped")
        self.assertIn("fresh practice", self.blocked(self.seek))
        c.advance(10)
        self.take(self.solo)
        self.take(self.seek, "trial2")
        evidence = Demonstration("Returned it twice", "Deck trial", "independent", "Open channel")
        c.progression.resolve("trial2", "success", evidence, changes="Steady grip")
        self.blocked(self.seek)
        self.blocked(self.solo)
        self.assertEqual(Chronicle.loads(c.dumps()).progression.get("mei").rank, 2)

    def test_shape_and_ownership(self):
        c = self.c
        for change in ({"minutes": True}, {"cost": False}, {"minutes": 0}, {"work": " "},
                       {"skill": ""}, {"step": None}, {"tutor": 3}, {"pool": ""}, {"cost": 0}):
            with self.assertRaises(ValueError):
                replace(self.lesson, **change)
        with self.assertRaises(ValueError):
            replace(self.seek, risk="")
        for option in (self.lesson, self.seek):
            with self.assertRaises(ValueError):
                option.validate(c, "yun", "pier")
        for change in ({"step": "jump"}, {"tutor": "mei"}):
            with self.assertRaises(ValueError):
                replace(self.lesson, **change).validate(c, "mei", "pier")
        c.training.begin("dock", "mei", "Wash the boards")
        with self.assertRaises(ValueError):
            replace(self.seek, course="dock").validate(c, "mei", "pier")
