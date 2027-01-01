"""Long skips through the same continuing instructions used by the player."""

import unittest

from living_wuxia import (Body, Chronicle, Clause, Person, Place, Step, TurnAttempt,
                          YEAR, new_campaign)
from living_wuxia.background import Ambition, Invite, Rehearse
from living_wuxia.sovereign_lands import DAY


def knot(c, who, count=1):
    key = "knot/" + who
    c.training.begin(key, who, "Tie a strip of cloth one-handed.")
    goal = Ambition(who, c.atlas.position(who), "Rehearse the knot.",
                    (Rehearse(key, "Secure the loop", 6),), target=count)
    first = c.reading("sky") + DAY
    c.background.plan(key, goal, first=first, period=DAY, through=first + (count - 1) * DAY,
                      reason="A private contest over the neatest knot.")
    return key


def household():
    c = Chronicle()
    c.add_world("sky")
    c.atlas.add_place("home", Place("sky", "Home"))
    for who in ("player", "aunt", "cousin"):
        c.people.add_person(who, Person(who.title()), Body("Human", senses=("hearing",)),
                            place="home")
    c.intervals.begin("watch", "player", DAY, activity="Stay at home.",
                      limits="Stay ashore.", interrupt_for="A call for supper.")
    return c


def mark(c):
    c.scenes.pause("player", "The steamer is cold.", location="Home")
    c.continuity.remember("Check the stove", after=DAY)


class CampaignHorizonTests(unittest.TestCase):
    def reload(self, c):
        saved = c.dumps()
        restored = Chronicle.loads(saved)
        self.assertEqual(restored.dumps(), saved)
        return restored

    def test_year_at_tern_resumes_after_decision_cap_and_coincident_reminder(self):
        c = new_campaign(origin="tern", seed=4)
        course = knot(c, "cousin", 300)
        ages = {who: c.longevity.exposure(who).age for who in ("player", "cousin")}
        c.scenes.pause("player", "A kettle whistles.", location="Home")
        c.continuity.remember("Look in on my cousin", after=260 * DAY)
        words = "Stay here until next spring."
        action = TurnAttempt("Stay with the family", "Spring has come again.",
                             basis="There is a place for me at the table.")
        step = Step(Clause("act", words), action, duration=YEAR)
        first = c.turns.submit(key="spring", words=words, steps=[step.record()],
                               limits="Stay ashore.", watch=tuple(ages))
        self.assertIn("still in progress", first.moment)
        self.assertLess(c.now, 260 * DAY)
        self.assertFalse(c.turns.history("spring"))

        c = self.reload(c)
        pause = c.requests.play_on()
        self.assertIn("Reminder · Look in on my cousin", pause.moment)
        self.assertEqual(c.now, 260 * DAY)
        self.assertEqual(c.continuity.player().work.left, YEAR - 260 * DAY)
        self.assertEqual(c.training.get(course).spent, 260 * 6)

        c = self.reload(c)
        end = c.requests.play_on()
        self.assertEqual(end.moment, "Spring has come again.")
        self.assertEqual(c.now, YEAR)
        self.assertIsNone(c.turns.current())
        self.assertEqual(len(c.turns.history("spring")), 1)
        self.assertEqual(c.training.get(course).spent, 300 * 6)
        self.assertEqual([row.when for row in c.background.history(course)],
                         [day * DAY for day in range(1, 301)])
        self.assertIsNone(c.intervals.next_at(course))
        self.assertNotIn("private contest", c.continuity.player().render())
        for who, age in ages.items():
            self.assertEqual(c.longevity.exposure(who).age, age + 1)
        self.reload(c)

    def test_tied_work_and_reminder_at_end_of_watch_survive_batch_limits(self):
        c = household()
        keys = [knot(c, who) for who in ("aunt", "cousin")]
        mark(c)
        whole = self.reload(c)
        expected = whole.requests.play_on()
        pause = c.requests.play_on(limit=1)
        self.assertIn("still in progress", pause.moment)
        self.assertNotIn("Reminder", pause.moment)
        self.assertEqual(c.now, DAY)
        self.assertEqual(len(c.intervals.due()), 1)
        c = self.reload(c)
        end = c.requests.play_on(limit=1)
        self.assertEqual(end, expected)
        self.assertEqual(end.moment.count("Reminder · Check the stove"), 1)
        self.assertEqual(c.intervals.due(), ())
        for key in keys:
            self.assertEqual(c.background.history(key), whole.background.history(key))
            self.assertEqual(c.training.get(key).spent, 6)
        self.assertEqual(c.now, DAY)
        self.assert_finished(c)

    def test_alarm_rings_when_one_decision_uses_the_entire_last_batch(self):
        c = household()
        knot(c, "aunt")
        mark(c)
        end = c.requests.play_on(limit=1)
        self.assertIn("Reminder · Check the stove", end.moment)
        self.assertEqual(c.continuity.threads()[0].notified, DAY)
        self.assert_finished(c)

    def test_a_final_invitation_still_requires_an_answer_before_the_reminder(self):
        c = household()
        invite = Invite("player", "rice", "More rice?", "Aunt")
        c.background.plan("supper", Ambition("aunt", "home", "Eat.", (invite,), target=1),
                          first=DAY, reason="The rice is ready.")
        mark(c)
        offer = c.requests.play_on()
        self.assertNotIn("Reminder", offer.moment)
        self.assertEqual(offer.last.statement, "More rice?")
        with self.assertRaises(ValueError):
            c.requests.play_on()
        c.requests.turn("decline", "No more, thanks.")
        c = self.reload(c)
        self.assertIn("Reminder · Check the stove", c.requests.play_on().moment)
        self.assertEqual(c.now, DAY)
        self.assertFalse(c.social.agreed("activity/supper/1"))
        self.assert_finished(c)

    def assert_finished(self, c):
        c = self.reload(c)
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.requests.play_on()
        self.assertEqual(c.dumps(), before)
