"""Testing a private interpretation costs time. Insight is local and fallible."""

from dataclasses import replace
import json
import unittest

from living_wuxia import Body, Chronicle, Dao, Injury, Person, Place, Practice, Routine
from living_wuxia.background import Ambition, Rehearse
from living_wuxia.background_insight import Reflect
from living_wuxia.personality import Goal, Temperament


class InsightTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky", 2)
        c.atlas.add_place("stage", Place("sky", "Tile theatre"))
        for name in ("mei", "fen", "li", "pc"):
            c.people.add_person(name, Person(name.title()), Body("Human", senses=("hearing",)),
                                place="stage")
        c.paths.define("ladder", Dao("Soft Ladder", "Weight shifts", "Springboard",
                                     "Travelling theatre", "Needs a rebound"))
        c.progression.establish("mei", 1, basis="Stable landing")
        c.training.begin("roof", "mei", "Cross a tiled roof", target=2, steps=("balance",))
        self.act = Reflect("roof", "ladder", "Move while the plank is rising.",
                           "Begin the ascent before the crest.", 4, source="Fen", subject="plank",
                           obstacle="late step", finding="understood", scope="Ride the rebound",
                           transfer="Recover on a falling roof tile")

    def work(self):
        c = self.c
        c.advance(2)
        c.training.record("roof", "Cross the plank", spent=4, conditions="Rain",
                          completed=("balance",))
        c.training.block("roof", "late step", cause="The far end dips into the mud.")

    def hear(self):
        self.c.scenes.say("line", "fen", "plank", self.act.observation, source="Fen", to=("mei",))

    def plan(self, key, first, action):
        self.c.background.plan(key, Ambition("mei", "stage", key, (action,)),
                               first=first, reason="Test the teacher's advice")

    def begin(self):
        self.c.intervals.begin("rest", "pc", 40, activity="Listen to the drums",
                               limits="Stay in the audience", interrupt_for="A visitor")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def test_only_targeted_obstacle_clears_and_comprehension_does_not_promote(self):
        c = self.c
        self.work()
        self.hear()
        c.training.block("roof", "broken ladder", cause="Missing rungs.")
        self.plan("test", 8, self.act)
        self.begin()
        c.background.run()
        c = self.replay()
        lesson, = c.paths.history("mei", "ladder")
        self.assertEqual((lesson.observation, lesson.transfer, lesson.course),
                         (self.act.observation, self.act.transfer, "roof"))
        course = c.training.get("roof")
        self.assertEqual((course.retained, course.blockers), ((self.act.scope,), ("broken ladder",)))
        self.assertEqual((course.spent, course.completed), (8, ("balance",)))
        self.assertEqual(c.progression.get("mei").rank, 1)
        self.assertFalse(c.progression.pending("mei"))
        self.assertFalse(c.known("pc") or c.known("li"))
        self.assertTrue(c.calendar.busy("mei", "sky", 4, 8))

    def test_partial_and_mistaken_findings_need_new_evidence(self):
        self.work()
        self.hear()
        mistaken = replace(self.act, finding="mistaken", transfer="", scope="")
        partial = replace(self.act, finding="partial", scope="Quiet feet", transfer="")
        self.plan("wrong", 8, mistaken)
        self.plan("repeat", 12, self.act)
        self.plan("small-gain", 16, partial)
        self.plan("second-repeat", 20, self.act)
        self.begin()
        self.c.background.run(limit=1)
        c = self.replay()
        c.background.run(limit=1)
        self.assertFalse(c.background.history("repeat")[0].choice.action)
        self.assertFalse(c.training.get("roof").retained)
        c.tell("mei", "plank", "Fen", self.act.observation)
        c.background.run()
        c = self.replay()
        self.assertEqual(c.training.get("roof").retained, ("Quiet feet",))
        self.assertEqual(c.training.blockers("roof"), ("late step",))
        self.assertEqual([r.finding for r in c.paths.history("mei", "ladder")],
                         ["mistaken", "partial"])
        self.assertFalse(c.background.history("second-repeat")[0].choice.action)

    def test_stale_corrected_spoken_and_unknown_accounts_supply_no_private_case(self):
        c = self.c
        self.work()
        c.establish("plank", self.act.observation)
        c.tell("li", "plank", "Fen", self.act.observation)
        c.scenes.say("boast", "mei", "plank", self.act.observation, source="Fen", to=("li",))
        self.assertFalse(self.act.prompt(c, "mei"))
        self.hear()
        self.assertFalse(replace(self.act, observation=" " + self.act.observation).prompt(c, "mei"))
        self.assertFalse(replace(self.act, source="Li").prompt(c, "mei"))
        c.tell("mei", "plank", "Li", "The plank is broken.")
        self.assertFalse(self.act.prompt(c, "mei"))
        c.personality.set("mei", Temperament(("study",)), reason="Interested in footwork")
        c.personality.pursue("test", "mei", "stage", (
            Goal("Seek the rebound", "study", (self.act,)),),
            first=8, reason="The last rehearsal")
        self.begin()
        c.background.run()
        self.assertFalse(c.personality.history("test")[0].setbacks)
        self.assertFalse(self.replay().paths.history("mei", "ladder"))

    def test_a_guided_lesson_can_supply_one_case_without_any_rumour(self):
        c = self.c
        c.people.set_practice("fen", "balance", Practice(True, teaching=True, available=True),
                              reason="Open class")
        lesson = Rehearse("roof", "Catch a falling tile", 4, tutor="fen", skill="balance")
        study = replace(self.act, subject="", observation=lesson.work, obstacle="")
        self.plan("class", 4, lesson)
        self.plan("study", 8, study)
        self.plan("again", 12, study)
        self.begin()
        c.background.run(limit=1)
        self.assertTrue(study.prompt(c, "mei"))
        self.assertFalse(replace(study, source="Li").prompt(c, "mei"))
        c.background.run()
        self.assertEqual(len(self.replay().paths.history("mei", "ladder")), 1)
        self.assertFalse(c.known("mei", "plank"))
        self.assertFalse(c.background.history("again")[0].choice.action)

    def test_observation_must_precede_the_entire_test_under_changed_clock_rates(self):
        c = self.c
        self.work()
        c.advance(3)
        self.hear()
        c.advance(1)
        c.change_rate("sky", 1, reason="The festival enchantment fades.")
        c.advance(1)
        self.assertTrue(self.act.blocked(c, "mei", "stage", frozenset()))
        c.advance(1)
        self.assertFalse(self.act.blocked(c, "mei", "stage", frozenset()))
        self.assertTrue(replace(self.act, within=2).blocked(c, "mei", "stage", frozenset()))
        self.assertFalse(replace(self.act, within=3).blocked(c, "mei", "stage", frozenset()))

    def test_protection_injury_pending_crossing_and_duty_each_prevent_the_test(self):
        c = self.c
        self.work()
        self.hear()
        c.advance(2)
        self.assertTrue(self.act.blocked(c, "mei", "stage", {"mei"}))
        injury = Injury("head", "dizziness", "fall", "Cannot focus", "collapse", "rest",
                        "dusk", blocked=("reflection",))
        c.endurance.injure("mei", "bruise", injury, evidence="Fell from the stage.")
        self.assertIn("bruise", self.act.blocked(c, "mei", "stage", frozenset()))
        c.endurance.reassess("mei", "bruise", None, evidence="Clear sight.")
        c.calendar.add("shift", Routine("sky", "Sweep floor", 7, 1, participants=("mei",)))
        self.assertIn("duty", self.act.blocked(c, "mei", "stage", frozenset()))
        c.advance(3)
        c.progression.offer("cross", "mei", "Latch the current", course="roof")
        self.assertIn("awaits", self.act.blocked(c, "mei", "stage", frozenset()))
        self.assertFalse(c.paths.history("mei", "ladder"))

    def test_no_study_without_completed_work_or_the_matching_live_obstacle(self):
        c = self.c
        self.hear()
        c.advance(4)
        c.training.record("roof", "Rain", spent=0, conditions="Storm", interruption="Cancelled")
        self.assertFalse(replace(self.act, obstacle="").prompt(c, "mei"))
        self.work()
        self.assertFalse(replace(self.act, obstacle="unknown").prompt(c, "mei"))
        c.training.resolve("roof", "late step", reason="Found an alternate method.")
        self.assertFalse(self.act.prompt(c, "mei"))

    def test_invalid_case_and_journal_tampering_leave_no_free_understanding(self):
        c = self.c
        for bad in ({"finding": "certain"}, {"minutes": True}, {"within": -1},
                    {"scope": ""}, {"transfer": ""}, {"finding": "clue", "transfer": ""}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                replace(self.act, **bad)
        with self.assertRaises(KeyError):
            replace(self.act, path="unknown").validate(c, "mei", "stage")
        with self.assertRaises(ValueError):
            self.act.validate(c, "li", "stage")
        self.work()
        self.hear()
        self.plan("test", 8, self.act)
        self.begin()
        c.background.run()
        data = json.loads(c.dumps())
        decision = next(event for event in data["events"] if event[1:3] == ["act", "test"])
        changed = next(event for event in decision[-1] if event[:2] == ["path", "examine"])
        changed[9] = "Invented transfer"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_an_earlier_case_can_travel_but_new_world_time_cannot_be_backdated(self):
        c = self.c
        self.work()
        self.hear()
        c.advance(6)
        c.add_world("hall", 2, reading=80)
        c.atlas.add_place("mirror", Place("hall", "Mirror stage"))
        c.atlas.locate("mei", "mirror", reason="Arrival from outside.")
        self.assertTrue(self.act.blocked(c, "mei", "mirror", frozenset()))
        c.advance(2)
        self.assertFalse(self.act.blocked(c, "mei", "mirror", frozenset()))

    def test_a_person_cannot_reuse_a_spent_account_on_another_path_after_replay(self):
        c = self.c
        self.work()
        self.hear()
        c.paths.define("reflection", Dao("Still pond", "Stillness", "Drifting leaves",
                                         "Temple", "Wind"))
        first = replace(self.act, path="reflection", finding="clue", scope="", transfer="")
        self.plan("pond", 8, first)
        self.plan("ladder", 12, self.act)
        self.begin()
        c.background.run(limit=1)
        c = self.replay()
        c.background.run()
        self.assertEqual(c.paths.history("mei", "reflection")[0].finding, "clue")
        self.assertFalse(c.paths.history("mei", "ladder"))
        self.assertEqual(c.training.blockers("roof"), ("late step",))
