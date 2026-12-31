"""XVI.6–9. A change of subject, observer or prompt length cannot duplicate time."""

from fractions import Fraction
import json
import unittest

from living_wuxia.basket_turn import basket_turn, first, repeat
from living_wuxia.chronicle import Chronicle
from living_wuxia.drum_yard import bring_news, contest, drum_yard, morning, stay
from living_wuxia.geography import Place
from living_wuxia.identity import Body, Person
from living_wuxia.intervals import Turning
from living_wuxia.plum_calendar import YEAR, plum_calendar, return_home, winters
from living_wuxia.seven_lamps import DAY, read_until, seven_lamps, shut


def ordinary():
    c = Chronicle()
    c.add_world("port", reading=10)
    c.add_world("sail", 3, parent="port")
    c.atlas.add_place("quay", Place("port", "North quay"))
    c.people.add_person("walker", Person("The rope maker"), Body("Human"), place="quay")
    c.intervals.begin("wait", "walker", 70, activity="Wait", limits="Stay by the quay",
                      interrupt_for="The first sail")
    return c


class Intersections(unittest.TestCase):
    def restored(self, c):
        raw = c.dumps()
        copy = Chronicle.loads(raw)
        self.assertEqual(raw, copy.dumps())
        return copy

    def unchanged(self, c, fn, *args, **kwargs):
        before = c.dumps()
        with self.assertRaises((ValueError, TypeError, KeyError)):
            fn(*args, **kwargs)
        self.assertEqual(before, c.dumps())

    def test_private_time_preview_then_step_with_new_rates(self):
        c = ordinary()
        i = c.intervals
        i.schedule("rope", Turning("sail", 4, "A strand breaks", "What still holds?"))
        before = c.dumps()
        self.assertEqual(i.preview().duration, Fraction(4, 3))
        self.assertEqual(before, c.dumps())
        c.change_rate("port", 2, "The tide turns.")
        point = i.step()
        self.assertEqual((point.when, point.local), (Fraction(2, 3), Fraction(34, 3)))
        self.assertEqual(i.span("wait").elapsed, Fraction(4, 3))
        self.assertEqual(point.due, ("rope",))
        self.unchanged(c, i.step)
        i.resolve("rope", "A knot still holds.")
        self.assertEqual(i.step().when, 30)
        self.assertEqual(i.end("No sail.").elapsed, 60)
        self.restored(c)

    def test_coincident_events_do_not_choose_an_initiative_order(self):
        c = ordinary()
        i = c.intervals
        i.schedule("letter", Turning("sail", 15, "A letter", "Who reads it?"))
        i.schedule("bell", Turning("port", 15, "A warning", "Turn back?"))
        self.assertEqual(i.step().due, ("bell", "letter"))
        i.resolve("letter", "The guard unseals it.", interrupt="A private question")
        self.unchanged(c, i.resume, "Walk on")
        self.unchanged(c, i.end, "Leave")
        i.resolve("bell", "A rope snapped.", interrupt="Check the line")
        self.assertFalse(c.known("walker"))
        copy = self.restored(c)
        self.assertEqual(copy.intervals.current().paused, ("A private question", "Check the line"))
        self.unchanged(copy, copy.intervals.step)
        copy.intervals.resume("Stay on the jetty.")
        self.assertTrue(copy.intervals.step().endpoint)
        self.assertEqual(copy.intervals.end("Done").elapsed, 60)
        self.assertEqual(c.reading("port"), 15)

    def test_reject_invalid_recurrences_and_unauthorised_time(self):
        c = ordinary()
        i = c.intervals
        for period, through in ((False, None), (0, 40), (None, 40), (1, 15)):
            self.unchanged(c, Turning, "port", 20, "Tide", "Where?", period, through)
        self.unchanged(c, i.schedule, "last", Turning("port", 5, "Old tide", "Evidence?"))
        self.unchanged(c, i.step, until=71)
        self.unchanged(c, i.step, until=9)
        self.unchanged(c, i.begin, "other", "walker", 500, activity="Wait", limits="Here",
                       interrupt_for="Sails")
        self.unchanged(c, i.resume, "Wait again.")
        self.unchanged(c, i.resolve, "unknown", "Done")

    def test_no_unrecorded_overrun_or_repeated_resolution(self):
        c = ordinary()
        i = c.intervals
        i.schedule("boat", Turning("port", 70, "On time", "Where?"))
        self.unchanged(c, i.resolve, "boat", "Too soon.")
        point = i.step()
        self.assertTrue(point.endpoint)
        self.assertEqual(point.due, ("boat",))
        self.unchanged(c, i.withdraw, "boat", reason="Hide the boat")
        i.resolve("boat", "A fine arrival.")
        self.unchanged(c, i.resolve, "boat", "Again.")
        self.unchanged(c, i.step)
        self.assertEqual(i.end("All done").ended, 60)
        self.unchanged(c, i.end, "Twice")
        self.restored(c)

    def test_recurring_withdrawal_retains_the_first_actual_outcome(self):
        c = ordinary()
        i = c.intervals
        i.schedule("fees", Turning("port", 15, "Market", "Charge rent?", 5))
        i.step()
        i.resolve("fees", "Paid in full.")
        i.withdraw("fees", reason="Moved ashore.")
        self.assertTrue(i.step().endpoint)
        self.assertEqual(len(i.history("fees")), 1)
        self.assertEqual(self.restored(c).intervals.withdrawal("fees"), (5, "Moved ashore."))

    def test_change_of_plan_leaves_the_future_open(self):
        c = ordinary()
        i = c.intervals
        i.schedule("hail", Turning("port", 45, "Weather", "Cover the wood?"))
        i.step(until=30)
        self.assertEqual(i.end("Take a meal.").elapsed, 20)
        i.begin("lunch", "walker", 50, activity="Eat", limits="Only my rice",
                interrupt_for="Rain")
        self.assertEqual(i.step().due, ("hail",))
        i.resolve("hail", "The boat has a roof.")
        self.assertEqual(i.step().duration, 5)
        self.restored(c)

    def test_overdue_records_are_explicit_after_external_time(self):
        c = ordinary()
        i = c.intervals
        i.schedule("passes", Turning("port", 11, "Watch", "Pass?", 1, 13))
        c.advance(5)
        for mark in i.walk():
            if mark.due:
                i.resolve("passes", "Missed.")
        self.assertEqual([(r.scheduled, r.local) for r in i.history("passes")],
                         [(11, 15), (12, 15), (13, 15)])
        self.assertEqual(i.current().elapsed, 55)
        self.restored(c)

    def test_unsettled_present_cannot_spin_or_advance(self):
        c = ordinary()
        c.intervals.schedule("now", Turning("port", 10, "Arrival", "Who?"))
        events = c.intervals.walk()
        self.assertEqual(next(events).duration, 0)
        self.unchanged(c, next, events)
        self.unchanged(c, c.intervals.step)

    def test_tampering_cannot_push_a_boundary_back(self):
        c = ordinary()
        c.intervals.schedule("watch", Turning("port", 40, "Arrival", "Who?"))
        c.intervals.step()
        c.intervals.resolve("watch", "Nobody.")
        for index, field, replacement in ((-2, 3, "31"), (-2, 4, []), (-1, 3, "0")):
            data = json.loads(c.dumps())
            data["events"][index][field] = replacement
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
        self.restored(c)

    def test_focus_lost_or_body_moves_world(self):
        c = ordinary()
        c.people.set_state("walker", "dormant", reason="Rest.")
        self.unchanged(c, c.intervals.step)
        c.people.set_state("walker", "active", reason="Awake.")
        c.atlas.add_place("reef", Place("sail", "The reef"))
        c.atlas.locate("walker", "reef", reason="Cross the skin.")
        self.unchanged(c, c.intervals.step)

    def test_reminder_at_five_pairs_and_staying_for_the_last_three(self):
        c = drum_yard()
        before = c.known("worker")
        plan = morning(c)
        self.assertEqual((plan.elapsed, c.reading("canal"), c.workshops.stock("brass")),
                         (75, 615, 5))
        self.assertTrue(plan.paused)
        c = self.restored(c)
        self.unchanged(c, c.intervals.step)
        self.unchanged(c, morning, c)
        self.assertEqual(stay(c).elapsed, 120)
        self.assertEqual((c.reading("canal"), c.workshops.stock("brass")), (660, 8))
        self.assertEqual(c.bouts.get("skin").winner, "red")
        self.assertEqual(c.bouts.get("skin").exchanges[-1].witnesses, ())
        self.assertEqual(len(c.known("worker")), len(before) + 1)
        self.unchanged(c, stay, c)
        bring_news(c)
        self.assertEqual(c.reading("canal"), 673)
        self.assertEqual(c.known("worker", "result")[0].source, "Sister Fu")
        self.unchanged(c, bring_news, c)
        self.restored(c)

    def test_walk_to_the_yard_and_watch_a_different_result(self):
        c = drum_yard()
        morning(c)
        c.intervals.end("Attend.")
        c.advance(5)
        c.atlas.travel("worker", c.atlas.plan("forge", "yard", actor="worker").legs[0])
        self.assertEqual(c.reading("canal"), 630)
        contest(c)
        c.advance(7)
        contest(c, winner="blue")
        self.assertEqual(c.bouts.get("skin").winner, "blue")
        self.assertIn("Chalk", c.known("worker", "result")[0].statement)
        self.assertEqual(c.workshops.stock("brass"), 5)
        self.restored(c)

    def test_one_opponent_can_withdraw_or_miss_a_match(self):
        for cause in ("refuse", "absent", "closed"):
            c = drum_yard()
            morning(c)
            if cause == "refuse":
                c.bouts.answer("skin", "blue", "withdraw")
            elif cause == "absent":
                c.atlas.locate("red", "forge", reason="Lost a shoe.")
            else:
                c.calendar.cancel("drums", 630, reason="A hole in a drumhead.")
            stay(c)
            self.assertIsNone(c.bouts.get("skin").winner)
            self.assertFalse(c.known("worker", "result"))
            self.assertIn("called off", c.intervals.history("match")[0].outcome)
            self.restored(c)

    def test_seven_nights_split_or_together_match_exactly(self):
        first_week = seven_lamps()
        shut(first_week)
        read_until(first_week)
        second_week = seven_lamps()
        shut(second_week)
        for day in range(1, 8):
            read_until(second_week, day)
            second_week = self.restored(second_week)
        self.assertEqual(first_week.markets.balance("guard"), 14)
        self.assertEqual(first_week.harvest.available("rice"), 0)
        self.assertEqual(first_week.training.get("verses").spent, 7 * 360)
        self.assertEqual(first_week.letters.carrier("slip"), "guard")
        self.assertFalse(first_week.known("reader", "verse"))
        self.assertEqual(first_week.intervals.history("lamp"), second_week.intervals.history("lamp"))
        self.assertEqual(first_week.training.history("verses"), second_week.training.history("verses"))
        self.assertEqual(first_week.markets.entries("guard"), second_week.markets.entries("guard"))
        self.assertEqual(first_week.harvest.balance("rice"), second_week.harvest.balance("rice"))

    def test_a_short_purse_does_not_spend_the_rest_of_the_week(self):
        c = seven_lamps()
        shut(c)
        c.markets.pay("allowance", "smith", 9, "A lock.")
        self.assertTrue(read_until(c).paused)
        self.assertEqual(c.now, 3 * DAY)
        self.assertEqual(c.harvest.available("rice"), 4)
        self.assertEqual(c.markets.balance("guard"), 4)
        self.assertEqual(len(c.intervals.history("paper")), 1)
        self.assertFalse(c.known("reader", "verse"))
        self.restored(c)

    def test_rehearsal_respects_consent_costs_and_limits(self):
        c = basket_turn()
        self.unchanged(c, repeat, c)
        first(c)
        self.assertEqual(c.reserves.get("pupil", "stamina").amount, 9)
        self.assertFalse(c.services.quote("lesson").possible)
        self.assertEqual(c.training.get("heel").spent, 6)
        c = self.restored(c)
        repeat(c)
        self.assertEqual(c.reserves.get("pupil", "stamina").amount, 6)
        self.assertEqual(c.training.get("heel").spent, 20)
        self.assertEqual(c.training.get("heel").remaining, ("Moving cart",))
        self.unchanged(c, repeat, c)
        self.restored(c)

    def test_no_lesson_on_credit(self):
        c = basket_turn()
        c.reserves.spend("pupil", {"stamina": 11}, reason="Road work.")
        self.unchanged(c, first, c)
        self.assertEqual(c.reading("pass"), 420)

    def test_two_clocks_two_lives_one_return(self):
        for celebrate in (True, False):
            c = plum_calendar()
            before = c.known("guest")
            self.unchanged(c, return_home, c)
            winters(c, marry=celebrate)
            self.assertEqual(c.now, 10 * YEAR)
            self.assertEqual(c.longevity.exposure("guest").age, 48)
            self.assertEqual(c.longevity.exposure("friend").age, 41)
            self.assertEqual(c.training.get("bloom").remaining, ("Bloom on dry wood",))
            self.assertEqual(c.social.agreed("home") if celebrate else False, celebrate)
            if celebrate:
                self.assertNotIn("guest", c.households.match("home").partners)
            self.assertEqual(c.known("guest"), before)
            self.assertEqual(len(c.intervals.history("paint")), 10)
            return_home(c)
            self.assertEqual(c.known("guest", "door")[-1].statement, "The door is gold.")
            self.assertEqual(c.atlas.position("guest"), "sill")
            self.unchanged(c, return_home, c)
            self.restored(c)
