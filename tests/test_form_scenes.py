"""Two possible journeys and two ways for the potter's bowl to speak."""

import unittest

from living_wuxia import Chronicle
from living_wuxia.clay_voice import awaken, clay_voice
from living_wuxia.rain_letter import fall, rain_letter


class FormScenes(unittest.TestCase):
    def test_quick_route_leaves_the_sealed_score_behind(self):
        c = rain_letter()
        self.assertIsNone(c.letters.preview("score", "court", deadline=18 * 60))
        self.assertEqual(c.atlas.plan("eaves", "court", actor="courier").arrival, 18 * 60 + 25)
        fall(c)
        self.assertFalse(c.martial.assess("courier", "wind").possible)
        trip = c.atlas.plan("eaves", "court", actor="courier")
        self.assertEqual(trip.legs[0].route, "drain")
        c.atlas.travel("courier", trip.legs[0])
        c.forms.restore("courier", duration=1, costs={"mist": 1}, reason="Gather in the pool.")
        self.assertTrue(c.martial.assess("courier", "wind").possible)
        self.assertEqual(c.reading("city"), 17 * 60 + 49)
        self.assertEqual(c.reserves.get("courier", "mist").amount, 0)
        self.assertEqual(c.letters.carrier("score"), "writer")
        self.assertFalse(c.known("sister"))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_accepting_the_letter_changes_the_options(self):
        c = rain_letter()
        c.letters.hand_over("score", "courier")
        before = c.dumps()
        with self.assertRaises(ValueError):
            fall(c)
        self.assertEqual(c.dumps(), before)
        self.assertNotIn("sing it", repr(c.known("courier")))
        self.assertEqual(Chronicle.loads(before).dumps(), before)

    def test_the_clay_voice_cannot_improvise_a_second_order(self):
        c = clay_voice()
        self.assertEqual(c.people.mind("potter").focus, ("potter",))
        self.assertFalse(c.people.mind("potter").can_sense("clay"))
        options = dict(sense="hearing", subject="order", source="A clay throat")
        c.forms.deliver("clay", "captain", **options)
        self.assertEqual(c.known("captain", "order")[0].statement,
                         "Keep the ferry tied up until I come down.")
        self.assertFalse(c.known("captain", "warning"))
        with self.assertRaises(ValueError):
            c.forms.deliver("clay", "captain", **options)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_an_awakening_changes_who_may_decide(self):
        c = clay_voice()
        awaken(c)
        self.assertEqual(c.people.owner("clay"), "clay")
        self.assertFalse(c.known("clay", "warning"))
        self.assertFalse(c.known("potter", "instruction"))
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.forms.deliver("clay", "captain", sense="hearing", subject="order", source="A bead")
        self.assertEqual(before, c.dumps())
        self.assertEqual(Chronicle.loads(before).dumps(), before)
