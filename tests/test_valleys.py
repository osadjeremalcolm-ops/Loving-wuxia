"""The III.15 gathering distinguishes reputation, skill and actual reach."""

import unittest
from fractions import Fraction

from living_wuxia import Chronicle
from living_wuxia.valleys import SKILL, end_feast, next_feast, six_valleys


class SixValleysTests(unittest.TestCase):
    def setUp(self):
        self.c = six_valleys()

    def test_an_unusual_supper(self):
        select = self.c.people.specialists
        locals_ = select(SKILL, residents="valleys")
        delegates = select(SKILL, present="rehearsal")
        pupils = select(SKILL, present="rehearsal", qualified=False)
        self.assertEqual(len(locals_), 24)
        self.assertEqual(len(delegates), 15)
        self.assertEqual(len(locals_ - delegates), 9)
        self.assertEqual(len(select(SKILL, among=delegates, teaching=True)), 6)
        self.assertEqual(len(pupils), 6)
        self.assertFalse(locals_ & pupils)

    def test_the_nearest_guide_is_busy(self):
        before = self.c.dumps()
        p = self.c.people
        nearby = p.specialists(SKILL, present="frost")
        self.assertEqual(nearby, {"Zhu Fen", "Lin Yue", "Gu Ran"})
        self.assertEqual(p.specialists(SKILL, among=nearby, available=False), {"Zhu Fen"})
        self.assertEqual(self.c.atlas.plan("mill", "herd").arrival, 490)
        self.assertFalse(p.responders(SKILL, "herd", deadline=510 - Fraction(1, 3)))
        self.assertEqual(set(p.responders(SKILL, "herd", deadline=510)), {"Lin Yue"})
        trips = p.responders(SKILL, "herd", among=nearby)
        self.assertEqual({key: j.arrival for key, j in trips.items()},
                         {"Lin Yue": 510, "Gu Ran": 555})
        self.assertEqual(self.c.dumps(), before)

    def test_walk_changes_presence_but_preserves_home(self):
        trip = self.c.people.responders(SKILL, "herd")["Lin Yue"]
        self.c.atlas.travel("Lin Yue", trip.legs[0])
        self.assertEqual(self.c.reading("sky"), 510)
        select = self.c.people.specialists
        self.assertEqual(select(SKILL, present="herd"), {"Lin Yue"})
        self.assertFalse(select(SKILL, present="spring"))
        self.assertEqual(select(SKILL, residents="spring"), {"Lin Yue"})
        self.assertEqual(self.c.people.experience("Gu Ran").elapsed, 30)
        self.c.people.perceive("Lin Yue", "hearing", "ford", "the ice",
                               "A second hoofbeat answers from below.")
        self.assertEqual(len(self.c.known("Lin Yue", "ford")), 1)
        self.assertEqual(self.c.known("Gu Ran", "ford"), ())

    def test_a_larger_profession_can_still_send_fewer_guides(self):
        previous = self.c.people.specialists(SKILL, residents="valleys")
        next_feast(self.c)
        self.assertEqual(self.c.reading("sky"), 480 + 365 * 1440)
        select = self.c.people.specialists
        locals_ = select(SKILL, residents="valleys")
        self.assertEqual(locals_, previous | {"Fan Xin"})
        self.assertEqual(len(select(SKILL, residents="valleys", travelling=True)), 23)
        retired = select(SKILL, residents="valleys", travelling=False, teaching=True)
        self.assertEqual(retired, {"Wu Lan", "Qin Su"})
        self.assertFalse(select(SKILL, present="rehearsal", among=retired))
        self.assertNotIn("Fan Xin", select(SKILL, qualified=False))
        visitors = select(SKILL, residents="plateau", present="rehearsal")
        self.assertEqual(len(visitors), 3)
        self.assertEqual(select(SKILL, present="valleys"), locals_ | visitors)

        resumed = Chronicle.loads(self.c.dumps())
        end_feast(resumed)
        self.assertEqual(resumed.reading("sky"), 480 + 372 * 1440)
        self.assertEqual(resumed.people.specialists(SKILL, present="plateau"), visitors)
        self.assertEqual(resumed.people.specialists(SKILL, present="valleys"), locals_)
        end_feast(self.c)
        self.assertEqual(self.c.dumps(), resumed.dumps())

    def test_ordinary_time_does_not_invent_a_qualification(self):
        self.c.advance(365 * 1440)
        self.assertEqual(len(self.c.people.specialists(SKILL, residents="valleys")), 24)
        self.assertFalse(self.c.people.specialists(SKILL, residents="plateau"))
