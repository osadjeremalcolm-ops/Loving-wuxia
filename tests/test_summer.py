"""The Little Summer begins before anyone chooses to visit, play or gossip."""

import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.summer import little_summer


class LittleSummerTests(unittest.TestCase):
    def setUp(self):
        self.c = little_summer()

    def test_market_round_and_its_exceptional_evenings(self):
        c = self.c
        self.assertEqual(c.reading("coast"), 8280)
        cal = c.calendar
        self.assertTrue(cal.active("cleaning"))
        self.assertEqual(cal.next("clasps").start, 9720)
        self.assertEqual(cal.next("reading").start, 11160)
        for day in range(1, 13):
            start = (day - 1) * 1440 + 1080
            for key, days, duration in (
                ("clasps", (1, 4, 7, 10), 180),
                ("reading", (2, 8), 120),
                ("cleaning", (6, 12), 180),
            ):
                self.assertEqual(cal.active(key, start), day in days)
                self.assertEqual(cal.active(key, start + duration - 1), day in days)
                self.assertFalse(cal.active(key, start + duration))

    def test_the_empty_seat(self):
        c = self.c
        self.assertIn("nan", c.people.present("summer"))
        self.assertIn("diao", c.people.specialists("clasps", present="shop"))
        c.advance(1440)
        self.assertTrue(c.calendar.active("clasps"))
        self.assertNotIn("diao", c.people.present("summer"))
        self.assertFalse(c.known("guest"))
        trip = c.atlas.plan("shop", "summer", actor="diao")
        c.atlas.travel("diao", trip.legs[0])
        self.assertEqual(c.reading("coast"), 9730)
        self.assertIn("diao", c.people.present("summer"))
        self.assertFalse(c.known("guest"))

    def test_even_a_visit_need_not_start_a_rumour(self):
        c = self.c
        self.assertIn("games", c.social.standing("nan", "diao"))
        self.assertEqual(c.social.standing("diao", "nan"), {})
        secret = c.social.confidence("sketch")
        self.assertEqual(secret.circle, {"nan", "diao"})
        heard, = c.known("diao", "sketch")
        self.assertEqual((heard.source, heard.statement), ("Nan", secret.request))
        self.assertNotIn(secret.understood, heard.statement)
        walk = c.atlas.plan("summer", "shop", actor="customer")
        self.assertEqual(walk.arrival, 8290)
        c.atlas.travel("customer", walk.legs[0])
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(c.dumps(), copy.dumps())
        self.assertEqual(copy.people.present("shop"), {"diao", "customer"})
        self.assertIsNone(copy.social.first_outside("sketch"))
        for observer in ("master", "customer", "guest"):
            self.assertFalse(copy.known(observer, "sketch"))

    def test_lesson_anniversary_is_private_and_independent_of_market_round(self):
        c = Chronicle.loads(self.c.dumps())
        cal = c.calendar
        day = cal.next("anniversary")
        self.assertEqual(day.start, 10560)
        self.assertFalse(day.routine.welcome)
        memory, = cal.known("nan", "anniversary")
        self.assertIn("practice sheet", memory.source)
        self.assertEqual(cal.next("anniversary", day.end).start, 10560 + 365 * 1440)
        c.advance(day.start - c.reading("coast"))
        self.assertTrue(cal.active("anniversary"))
        for observer in ("diao", "master", "guest"):
            self.assertFalse(cal.known(observer, "anniversary"))
