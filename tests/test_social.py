"""Private understandings, corrections, invitations and individual choices."""

import json
import unittest

from living_wuxia import Chronicle
from living_wuxia.summer import little_summer


class SocialTests(unittest.TestCase):
    def setUp(self):
        self.c = little_summer()
        self.s = self.c.social

    def test_a_shutter_a_mistake_a_correction_and_two_kinds_of_repair(self):
        c, s = self.c, self.s
        c.establish("clasp", "It closes. No apprenticeship was offered.")
        c.atlas.travel("customer", c.atlas.plan("summer", "shop").legs[0])
        sight = s.observe("sketch", "customer", "The open shutter",
                          "I saw the old master's knot.", inference="Nan has returned to study.")
        self.assertEqual(sight, 1)
        self.assertEqual(s.first_outside("sketch").observer, "customer")
        self.assertEqual(s.first_outside("sketch").when, 10)
        self.assertNotIn("study", c.known("customer", "sketch")[0].statement)
        self.assertFalse(c.known("nan", "sketch"))
        rumour = s.relay("sketch", "customer", "master", "Your pupil is back.",
                         source="Min's letter", previous=sight, inference="She wants a lesson.")
        self.assertEqual(s.trace("sketch")[rumour].previous, sight)
        self.assertEqual(c.known("master")[0].statement, "Your pupil is back.")
        self.assertNotIn("shutter", repr(c.known("master")))
        self.assertFalse(c.known("guest"))
        c.advance(60)
        s.relay("sketch", "master", "nan", "I have an opening tomorrow.",
                source="A letter from the school", previous=rumour)
        s.record("nan", "diao", "drawings", "No further designs", reason="I felt exposed")
        c.establish("curtain", "Diao fitted a curtain over the workbench.")
        s.relay("sketch", "nan", "master", "I need a clasp, not a lesson.",
                source="Nan's note", previous=0)
        s.record("nan", "diao", "games", "Tea and guessing games again",
                 reason="An apology over tea", initiated_by="diao")
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(copy.dumps(), c.dumps())
        self.assertEqual(copy.social.trace("sketch"), s.trace("sketch"))
        self.assertEqual(len(copy.known("master", "sketch")), 2)
        self.assertEqual(copy.social.standing("nan", "diao")["drawings"], "No further designs")
        self.assertEqual(copy.social.history("nan", "diao")[-1].initiated_by, "diao")
        self.assertEqual(copy.social.standing("diao", "nan"), {})
        self.assertFalse(copy.known("master", "clasp"))
        self.assertEqual(copy.fact("clasp"), c.fact("clasp"))

    def test_authorised_expert_is_not_informed_until_contact_and_truth_can_escape(self):
        s = self.s
        s.confide("book", "reader", "nan", "Keep this in the house",
                  source="Teacher", understood="I can read it", circle=("father",))
        self.assertFalse(self.c.known("father"))
        step = s.relay("book", "nan", "father", "Keep this in the house",
                       previous=0, source="Nan")
        self.assertIsNone(s.first_outside("book"))
        s.relay("book", "father", "guest", "Keep this in the house",
                previous=step, source="Old Luo")
        self.assertEqual(s.first_outside("book").observer, "guest")
        self.assertEqual(s.first_outside("book").statement, s.confidence("book").request)

    def test_mutual_answers_are_explicit_revocable_and_limited_to_exact_terms(self):
        s = self.s
        s.propose("rent", "father", ("nan", "diao"), "Share the studio for one winter",
                  consequences="Each pays half the heating bill.")
        self.assertFalse(s.agreed("rent"))
        with self.assertRaises(ValueError):
            s.answer("rent", "father", "accept")
        s.answer("rent", "diao", "accept")
        for answer in ("undecided", "decline"):
            s.answer("rent", "nan", answer)
            self.assertFalse(s.agreed("rent"))
        s.answer("rent", "nan", "accept")
        self.assertTrue(s.agreed("rent"))
        self.c.advance(10)
        s.answer("rent", "diao", "withdraw")
        self.assertFalse(s.agreed("rent"))
        self.assertEqual(s.answers("rent")[-1].when, 10)
        self.assertFalse(self.c.known("guest"))
        self.assertFalse(s.standing("diao", "nan"))
        self.assertEqual(self.c.atlas.position("diao"), "shop")
        self.assertEqual(Chronicle.loads(self.c.dumps()).dumps(), self.c.dumps())

    def test_invalid_requests_preserve_state_and_privacy(self):
        s = self.s
        s.propose("meal", "nan", ("guest",), "Eat with us")
        self.c.people.set_state("guest", "dormant", reason="Deep sleep")
        before = self.c.dumps()
        for attempt in (
            lambda: s.record("nan", "nan", "game", "yes", reason="duplicate"),
            lambda: s.record("nan", "diao", "game", "yes", reason="missing", initiated_by="lost"),
            lambda: s.propose("meal", "nan", ("guest",), "Move in"),
            lambda: s.propose("wrong", "nan", ("guest", "guest"), "Eat"),
            lambda: s.answer("meal", "guest", "accept"),
            lambda: s.relay("sketch", "master", "reader", "Private", source="A", previous=0),
            lambda: s.relay("sketch", "diao", "reader", "Private", source="A", previous=-1),
            lambda: s.observe("unknown", "reader", "A", "Private"),
            lambda: s.confide("x", "nan", "diao", "Private", understood="A", source="Nan",
                              circle=("nobody",)),
        ):
            with self.assertRaises((KeyError, ValueError)):
                attempt()
            self.assertEqual(self.c.dumps(), before)
        data = json.loads(before)
        self.assertEqual(data["format"], "lw-4")
        data["format"] = "lw-3"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        data["format"] = "lw-4"
        data["events"].append(["social", "relay", "sketch", "master", "reader", "X", "Y", 0, None])
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        self.assertEqual(self.c.dumps(), before)
