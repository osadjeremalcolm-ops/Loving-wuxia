"""Expected visits and individual recollections across changing local clocks."""

from dataclasses import FrozenInstanceError, replace
from fractions import Fraction as F
import json
import unittest

from living_wuxia import Body, Chronicle, Person, Place
from living_wuxia.routines import Routine


class RoutineTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky")
        c.add_world("coast", 3, parent="sky")
        c.atlas.add_place("oven", Place("coast", "Little Summer"))
        c.atlas.add_place("home", Place("coast", "Harbour"))
        c.atlas.add_place("park", Place("sky", "Orchard"))
        c.people.add_person("diao", Person("Diao"), Body("otter"), place="home")
        self.calendar = c.calendar
        self.market = Routine("coast", "Jewellery", 10, 5, 60, "oven", ["diao"])

    def test_expected_visits_do_not_move_or_inform_people(self):
        self.calendar.add("first", self.market)
        self.calendar.add("fourth", replace(self.market, start=40))
        self.c.advance(F(10, 3))
        saved = self.c.dumps()
        first = self.calendar.next("first")
        self.assertEqual((first.start, first.end), (10, 15))
        self.assertEqual(first.routine.participants, ("diao",))
        self.assertEqual(first.routine.place, "oven")
        self.assertTrue(self.calendar.active("first"))
        self.assertFalse(self.calendar.active("fourth"))
        self.assertEqual(self.calendar.next("fourth").start, 40)
        self.assertEqual(self.c.atlas.position("diao"), "home")
        self.assertEqual(self.c.known("diao"), ())
        self.assertEqual(saved, self.c.dumps())

    def test_half_open_windows_change_rate_and_exact_future(self):
        self.calendar.add("clasp", self.market)
        self.assertFalse(self.calendar.active("clasp", 9))
        self.assertTrue(self.calendar.active("clasp", 10))
        self.assertEqual(self.calendar.next("clasp", 15 - F(1, 10**30)).start, 10)
        self.assertFalse(self.calendar.active("clasp", 15))
        self.assertEqual(self.calendar.next("clasp", 15).start, 70)
        self.c.advance(4)
        self.assertTrue(self.calendar.active("clasp"))
        self.c.change_rate("coast", F(1, 3), "light fades")
        self.c.advance(9)
        self.assertEqual(self.c.reading("coast"), 15)
        self.assertEqual(self.calendar.next("clasp").start, 70)
        rule = Routine("sky", "Chime", F(1, 7), F(1, 19), F(2, 9))
        self.calendar.add("bell", rule)
        at = rule.start + rule.period * 10**30
        self.assertEqual(self.calendar.next("bell", at).start, at)
        self.assertEqual(self.calendar.next("bell", at + rule.duration).start, at + rule.period)

    def test_single_event_expiry_and_cancelled_once(self):
        self.calendar.add("first", Routine("sky", "A meal", 4, 2))
        self.assertEqual(self.calendar.next("first", 2).start, 4)
        self.assertTrue(self.calendar.active("first", 4))
        self.assertIsNone(self.calendar.next("first", 6))
        self.calendar.cancel("first", 4, reason="illness")
        self.assertIsNone(self.calendar.next("first"))
        self.assertFalse(self.calendar.active("first", 4))

    def test_consecutive_cancellations_and_historical_revisions(self):
        cal = self.calendar
        cal.add("market", self.market)
        cal.cancel("market", 70, reason="cleaning")
        cal.cancel("market", 130, reason="storm")
        self.assertEqual(cal.next("market", 15).start, 190)
        self.c.advance(4)  # local minute 12
        revised = replace(self.market, title="New shift", duration=2, place="home")
        cal.revise("market", revised, reason="repair")
        self.assertEqual(cal.routine("market"), revised)
        self.assertEqual(cal.next("market").routine, self.market)
        self.assertTrue(cal.active("market", 14))
        self.assertEqual(cal.next("market", 15).start, 190)
        self.assertFalse(cal.active("market", 130))
        self.assertEqual(cal.next("market", 190).end, 192)
        self.assertFalse(cal.active("market", 192))
        self.c.advance(60)
        self.assertEqual(cal.next("market", 0).routine, self.market)
        self.assertEqual(cal.next("market").start, 250)

    def test_revisions_replace_only_future_starts(self):
        cal = self.calendar
        cal.add("market", self.market)
        self.c.advance(10)
        cal.revise("market", replace(self.market, start=4, period=10), reason="new timetable")
        self.assertEqual(cal.next("market", 16).start, 34)
        self.assertEqual(cal.next("market").start, 34)
        self.assertFalse(cal.active("market", 24))
        self.assertTrue(cal.active("market", 34))

    def test_private_anniversary_and_fallible_inherited_reports(self):
        cal = self.calendar
        rule = Routine("coast", "Secret birthday", 11, 2, 1440, welcome=False)
        cal.add("date1", rule)
        cal.remember("diao", "date1", 14, source="friend")
        cal.remember("nan", "date1", 11, source="host", welcome=False, note="No gifts.")
        self.assertEqual(cal.known("guest", "date1"), ())
        hearsay, = cal.known("diao", "date1")
        self.assertEqual(hearsay.source, "friend")
        self.assertIn("14", hearsay.statement)
        self.assertNotIn("welcome", hearsay.statement)
        self.assertNotIn(rule.title, repr(hearsay))
        self.assertIn("unwelcome", cal.known("nan", "date1")[0].statement)
        cal.revise("date1", replace(rule, start=30, welcome=True), reason="family request")
        self.assertEqual(cal.known("diao", "date1"), (hearsay,))
        self.assertIn("No gifts.", cal.known("nan", "date1")[0].statement)
        self.assertEqual(self.c.known("diao"), (hearsay,))
        self.c.people.attach("diao", "shadow", Body("shadow"), place="home", reason="tide")
        self.c.people.separate("shadow", Person("Ink"), share_memories=True, reason="spring")
        cal.remember("diao", "date1", 30, source="host")
        self.assertEqual(cal.known("shadow", "date1"), (hearsay,))
        self.assertEqual(len(cal.known("diao", "date1")), 2)

    def test_overlapping_dates_can_cancel_one_without_losing_the_other(self):
        self.calendar.add("meet", Routine("sky", "Craft fair", 3, 6, 5))
        self.assertEqual(self.calendar.next("meet", 8).start, 3)
        self.calendar.cancel("meet", 3, reason="frost")
        self.assertEqual(self.calendar.next("meet", 8).start, 8)
        with self.assertRaises(ValueError):
            self.calendar.cancel("meet", 3, reason="twice")

    def test_early_finish_truncates_one_local_window_across_replay(self):
        cal = self.calendar
        cal.add("market", self.market)
        self.c.advance(24)  # Local minute 72, second opening
        self.c.change_rate("coast", F(1, 3), "winter")
        self.c.advance(1)
        end = F(217, 3)
        cal.remember("guest", "market", 70, source="baker")
        before = cal.known("guest", "market")
        cal.finish("market", reason="Sold out")
        saved = self.c.dumps()
        restored = Chronicle.loads(saved)
        self.assertEqual(restored.dumps(), saved)
        for calendar in (cal, restored.calendar):
            self.assertEqual(calendar.next("market", 10).end, 15)
            self.assertTrue(calendar.active("market", end - F(1, 500)))
            self.assertEqual(calendar.next("market", 70).end, end)
            self.assertFalse(calendar.active("market", end))
            self.assertFalse(calendar.active("market"))
            self.assertEqual(calendar.next("market").start, 130)
            self.assertEqual(calendar.next("market", 130).end, 135)
            self.assertEqual(calendar.known("guest", "market"), before)

    def test_finish_selects_only_earliest_overlapping_occurrence(self):
        cal = self.calendar
        cal.add("long", Routine("sky", "Long fair", 1, 12, 5))
        cal.cancel("long", 6, reason="frost")
        self.c.advance(12)
        self.assertEqual(cal.next("long").start, 1)
        cal.finish("long", reason="First party leaves")
        self.assertEqual(cal.next("long", 11).end, 12)
        self.assertTrue(cal.active("long"))
        self.assertEqual(cal.next("long").start, 11)
        cal.finish("long", reason="Second party leaves")
        self.assertFalse(cal.active("long"))
        self.assertEqual(cal.next("long", 12).start, 16)
        restored = Chronicle.loads(self.c.dumps())
        self.assertEqual(restored.calendar.next("long"), cal.next("long"))

    def test_finish_at_start_and_reject_when_idle(self):
        cal = self.calendar
        cal.add("meal", Routine("sky", "Breakfast", 3, 1))
        saved = self.c.dumps()
        with self.assertRaises(ValueError):
            cal.finish("meal", reason="Too early")
        self.assertEqual(self.c.dumps(), saved)
        self.c.advance(3)
        before = self.c.dumps()
        with self.assertRaises(ValueError):
            cal.finish("meal", reason=" ")
        self.assertEqual(self.c.dumps(), before)
        cal.finish("meal", reason="Boiler failed")
        self.assertIsNone(cal.next("meal", 0))
        self.assertFalse(cal.active("meal"))
        with self.assertRaises(ValueError):
            cal.finish("meal", reason="Already finished")

    def test_roundtrip_preserves_plans_exceptions_and_reports_once(self):
        cal = self.calendar
        cal.add("market", self.market)
        cal.cancel("market", 70, reason="ice")
        self.c.advance(6)
        cal.remember("nan", "market", F(11, 3), source="visitor", welcome=True)
        cal.revise("market", replace(self.market, duration=F(7, 2)), reason="early closing")
        saved = self.c.dumps()
        self.assertEqual(json.loads(saved)["format"], "lw-4")
        restored = Chronicle.loads(saved)
        self.assertEqual(restored.dumps(), saved)
        self.assertEqual(restored.calendar.next("market").start, 130)
        self.assertEqual(restored.calendar.next("market", 14).end, 15)
        self.assertEqual(restored.calendar.next("market").end, F(267, 2))
        self.assertEqual(restored.calendar.known("nan", "market"), self.c.known("nan"))
        self.assertEqual(len(restored.known("nan")), 1)

    def test_reject_malformed_schedule_and_invalid_cancellation_on_replay(self):
        self.calendar.add("market", self.market)
        saved = self.c.dumps()
        for key, value in (("duration", "0"), ("period", 1), ("start", "2/0"),
                           ("participants", ["unknown"]), ("place", "park")):
            data = json.loads(saved)
            data["events"][-1][-1][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
        data = json.loads(saved)
        data["events"].append(["routine", "cancel", "market", "11", "storm"])
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        self.assertEqual(self.c.dumps(), saved)

    def test_reject_bad_input_atomically(self):
        cal = self.calendar
        cal.add("market", self.market)
        self.c.advance(5)
        saved = self.c.dumps()
        for bad in (
            lambda: cal.add("market", self.market),
            lambda: cal.add("other", replace(self.market, world="unknown")),
            lambda: cal.add("other", replace(self.market, place="park")),
            lambda: cal.add("other", replace(self.market, participants=["unknown"])),
            lambda: cal.revise("missing", self.market, reason="shift"),
            lambda: cal.revise("market", replace(self.market, world="sky", place=None), reason="move"),
            lambda: cal.revise("market", self.market, reason=" "),
            lambda: cal.cancel("market", 10, reason="too late"),
            lambda: cal.cancel("market", 71, reason="wrong time"),
            lambda: cal.remember("diao", "market", 4, source="a", welcome=1),
            lambda: cal.remember("diao", "market", False, source="a"),
            lambda: cal.remember("diao", "market", 6, source=" "),
            lambda: cal.next("market", -1),
        ):
            with self.assertRaises((KeyError, TypeError, ValueError)):
                bad()
            self.assertEqual(self.c.dumps(), saved)
        self.assertEqual(cal.routine("market"), self.market)
        self.assertEqual(cal.next("market").start, 70)
        self.assertEqual(cal.known("diao", "market"), ())

    def test_immutable_inputs_and_validation(self):
        participants = [" diao "]
        rule = replace(self.market, participants=participants)
        participants.clear()
        self.assertEqual(rule.participants, ("diao",))
        with self.assertRaises(FrozenInstanceError):
            rule.start = 20
        for fields in ({"title": ""}, {"world": " "}, {"start": -1}, {"start": 1.0},
                       {"duration": 0}, {"duration": True}, {"period": False},
                       {"period": 0}, {"period": -1}, {"welcome": 0},
                       {"place": ""}, {"participants": "diao"}):
            with self.subTest(fields=fields), self.assertRaises((ValueError, TypeError)):
                replace(self.market, **fields)
