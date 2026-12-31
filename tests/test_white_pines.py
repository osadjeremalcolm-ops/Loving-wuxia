"""Decision branches of the last blanket and conflicting editions of the letter."""

import unittest

from living_wuxia import Chronicle
from living_wuxia.white_pines import PRIZE, last_bout, offer_wrestling, white_pines, wool


class WinterTests(unittest.TestCase):
    def setUp(self):
        self.c = last_bout()

    def test_every_possible_last_result(self):
        saved = self.c.dumps()
        for who, points, winners in (
            (None, (2, 1, 3), ("yun",)), ("dal", (1, 1, 4), ("yun",)),
            ("yun", (3, 1, 2), ("dal",)),
        ):
            c = Chronicle.loads(saved)
            self.assertEqual(c.meetings.get(PRIZE).standings, {"dal": 1, "jisu": 1, "yun": 2})
            if who:
                wool(c, "afternoon", touching=(who,), witnesses=("cook",))
            else:
                for _ in range(3):
                    c.advance(3)
                    c.bouts.exchange("afternoon", "interval", "Still standing.")
            final = c.bouts.file("afternoon")
            self.assertEqual(tuple(final.standings.values()), points)
            self.assertEqual(final.winners, winners)
            self.assertEqual(Chronicle.loads(c.dumps()).meetings.get(PRIZE), final)
            with self.assertRaises(ValueError):
                c.bouts.file("afternoon")
        self.assertEqual(saved, self.c.dumps())

    def test_restarts_do_not_reset_the_sandglass(self):
        c = self.c
        c.bouts.exchange("afternoon", "interval", "First glass.")
        wool(c, "afternoon", touching=("dal", "yun"))
        bout = wool(c, "afternoon", outside=True, touching=("dal",))
        self.assertEqual((bout.position, bout.intervals, bout.status), ("Standing", 1, "live"))
        self.assertEqual(len(c.meetings.get(PRIZE).results), 2)
        saved = c.dumps()
        for attempt in (
            lambda: wool(c, "afternoon", touching=("dal", "dal")),
            lambda: wool(c, "afternoon", touching=("jisu",)),
            lambda: wool(c, "afternoon", touching=("dal",), witnesses=("writer",)),
            lambda: c.bouts.file("afternoon"),
        ):
            with self.assertRaises(ValueError):
                attempt()
            self.assertEqual(saved, c.dumps())

    def test_winter_letter_never_awards_the_rooms(self):
        c = self.c
        self.assertEqual(c.atlas.position("writer"), "pass")
        wool(c, "afternoon", touching=("yun",), witnesses=("cook",))
        self.assertEqual(c.bouts.file("afternoon").winners, ("dal",))
        c.letters.write("hill", "writer", "winter-report", "Yun won the rooms.",
                        source="Pine Pass copy", previous="first")
        trip = c.letters.preview("hill", "stable")
        self.assertEqual(trip.arrival, 945)
        c.atlas.travel(trip.actor, trip.legs[0])
        c.letters.deliver("hill", ("guest",))
        self.assertFalse(c.known("haejin", "winter-report"))
        c.letters.write("corrected", "cook", "winter-report", "Dal won the rooms.",
                        source="Cook's account", previous="first", carrier="runner", correction=True)
        journey = c.letters.preview("corrected", "stable")
        self.assertEqual(journey.arrival, 1080)
        for leg in journey.legs:
            c.atlas.travel(journey.actor, leg)
        self.assertEqual(len(c.known("guest", "winter-report")), 1)
        c.letters.deliver("corrected", ("guest", "haejin"))
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(restored.meetings.get(PRIZE).winners, ("dal",))
        self.assertEqual([x.statement for x in restored.known("guest", "winter-report")],
                         ["Yun won the rooms.", "Dal won the rooms."])
        self.assertEqual(restored.letters.lineage("corrected"), ("first", "corrected"))
        self.assertEqual(restored.dumps(), c.dumps())

    def test_more_entrants_can_enter_before_lots(self):
        c = white_pines()
        c.meetings.enter(PRIZE, "guest")
        self.assertEqual(len(c.meetings.lock(PRIZE).pending), 6)
        self.assertTrue(c.services.quote("shelter", 2).possible)
        self.assertFalse(c.services.quote("shelter", 3).possible)

    def test_three_way_tie_uses_untimed_deciders_and_preserves_marks(self):
        c = white_pines()
        m = c.meetings
        for a, b in m.lock(PRIZE).pending:
            m.record(PRIZE, a, b, "draw", reason="Three glasses")
        c.advance(24 * 60)
        m.lots(PRIZE, ("jisu", "dal", "yun"))
        for key, loser in (("morning", "jisu"), ("after-meal", "yun")):
            match = offer_wrestling(c, key)
            self.assertIsNone(match.terms.limit)
            for party in match.parties:
                c.bouts.answer(key, party, "accept")
            c.bouts.start(key, position="Standing")
            with self.assertRaises(ValueError):
                c.bouts.exchange(key, "interval", "Cannot time out")
            wool(c, key, touching=(loser,))
            result = c.bouts.file(key)
            if key == "morning":
                c.advance(7 * 60)
                m.lots(PRIZE, ("dal", "yun"))
        self.assertEqual(result.winners, ("dal",))
        self.assertEqual(result.standings, {"dal": 2, "yun": 2, "jisu": 2})
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
