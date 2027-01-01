"""A participant's schedule agrees with a full historical scan."""

from dataclasses import replace
from fractions import Fraction as F
from unittest import TestCase
from unittest.mock import patch

from living_wuxia import Body, Chronicle, Person, Place
from living_wuxia.routines import Routine


def scan(cal, person, world, start, end, serving):
    for key in cal._versions:
        if cal.routine(key).world == world:
            event = cal.next(key, start, participant=person)
            if event and event.start < end and not (key in serving and event.start <= start):
                return True
    return False


class CalendarPerformanceTests(TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky")
        c.add_world("lake", F(3, 2), parent="sky")
        c.atlas.add_place("pier", Place("sky", "Willow Pier"))
        for name in ("wen", "ya"):
            c.people.add_person(name, Person(name.title()), Body("Human"), place="pier")
        self.cal = c.calendar
        self.watch = Routine("sky", "Watch", 1, 2, participants=("wen",))

    def verify(self):
        raw = self.c.dumps()
        for c in (self.c, Chronicle.loads(raw)):
            cal = c.calendar
            for person in ("wen", "ya"):
                expected = tuple(item for k in cal._versions
                                 if (item := cal.next(k, participant=person)))
                self.assertEqual(cal.upcoming(person), expected)
                for world in ("sky", "lake"):
                    for n in range(18):
                        start, end = F(n, 2), F(n + 1, 2)
                        for serving in ((), ("bell",)):
                            self.assertEqual(cal.busy(person, world, start, end, serving=serving),
                                             scan(cal, person, world, start, end, serving),
                                             (person, world, start, serving))
            self.assertEqual(raw, c.dumps())

    def test_half_open_ties_service_and_cancelled_start(self):
        a = self.cal
        a.add("bell", self.watch)
        a.add("late", replace(self.watch, start=F(5, 2), duration=F(1, 2)))
        self.assertFalse(a.busy("wen", "sky", 0, 1))
        self.assertFalse(a.busy("wen", "sky", 3, 4))
        self.assertTrue(a.busy("wen", "sky", 3 - F(1, 10**35), 3))
        self.assertTrue(a.busy("wen", "sky", 0, 2, serving=("bell",)))
        self.assertFalse(a.busy("wen", "sky", 1, F(5, 2), serving=("bell",)))
        self.assertTrue(a.busy("wen", "sky", 1, 3, serving=("bell",)))
        a.cancel("late", F(5, 2), reason="Storm")
        self.c.advance(F(3, 2))
        a.finish("bell", reason="Relieved early")
        self.assertFalse(a.busy("wen", "sky", F(3, 2), 4))
        self.assertTrue(a.busy("wen", "sky", 1, F(3, 2)))
        self.verify()

    def test_revisions_keep_old_people_and_starts_even_after_replay(self):
        a = self.cal
        a.add("bell", replace(self.watch, duration=5))
        a.add("empty", replace(self.watch, participants=()))
        self.c.advance(2)
        a.revise("bell", replace(self.watch, start=3, period=2, participants=("ya",)),
                 reason="Alternate shifts")
        a.revise("empty", replace(self.watch, start=4, participants=("ya",)),
                 reason="Assign a new shift")
        a.cancel("bell", 3, reason="Flood")
        self.assertFalse(a.busy("ya", "sky", 3, 4))
        self.c.advance(3)
        a.revise("bell", replace(self.watch, start=7), reason="Last shift")
        self.assertTrue(a.busy("wen", "sky", 5, 6))
        self.assertFalse(a.busy("ya", "sky", 6, 9))
        self.assertEqual([e.key for e in a.upcoming("wen")], ["bell"])
        self.verify()

    def test_registration_order_survives_out_of_order_dates_and_distinct_clocks(self):
        a = self.cal
        a.add("z", replace(self.watch, start=4))
        a.add("lake", replace(self.watch, world="lake", start=6, duration=1))
        a.add("a", replace(self.watch, start=4))
        a.add("bell", replace(self.watch, start=1, period=3, duration=4))
        self.assertEqual([e.key for e in a.upcoming("wen")], ["z", "lake", "a", "bell"])
        self.c.advance(4)
        self.c.change_rate("lake", F(1, 3), "Winter")
        self.c.advance(1)
        self.assertTrue(a.busy("wen", "lake", F(19, 3), 7))
        self.c.advance(2)
        self.assertEqual([e.key for e in a.upcoming("wen")], ["bell"])
        self.verify()

    def test_expired_unrelated_and_off_clock_records_do_not_need_occurrence_queries(self):
        a = self.cal
        for day in range(500):
            a.add(str(day), replace(self.watch, start=day, duration=1))
        a.add("other", replace(self.watch, start=500, participants=("ya",)))
        a.add("elsewhere", replace(self.watch, world="lake", start=500))
        self.c.advance(500)
        with patch.object(a, "next", wraps=a.next) as lookup:
            self.assertFalse(a.busy("wen", "sky", 500, 501))
            self.assertEqual(a.upcoming("wen"), ())
            lookup.assert_not_called()
            self.assertTrue(a.busy("wen", "sky", F(999, 2), 500))
            self.assertEqual(lookup.call_count, 1)
