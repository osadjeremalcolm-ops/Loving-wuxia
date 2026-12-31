"""Count demonstrated passages and follow each load to its destination."""

from dataclasses import replace
from fractions import Fraction
import unittest

from living_wuxia import Chronicle, Current, Restriction
from living_wuxia.oar_house import DRIVE, PUNT, ROADS, night_shift, oar_house


class OarHouseTests(unittest.TestCase):
    def setUp(self):
        self.c = oar_house()
        self.h = self.c.channels

    def test_the_cuff_gets_her_through_one_shift_without_a_return(self):
        c, h = self.c, self.h
        diagram = h.openings("keeper")
        self.assertEqual(diagram.total, 6)
        self.assertEqual(diagram.independent, ("root", "crook", "sweep", "eel"))
        self.assertEqual((diagram.assisted, diagram.closed), (("door",), ("bend",)))
        raw = c.dumps()
        self.assertTrue(night_shift(c).possible)
        self.assertEqual(c.dumps(), raw)
        used = night_shift(c, commit=True)
        self.assertEqual((used.loops, used.assisted), ((), ()))
        self.assertEqual(dict(used.costs), {"qi": 2, "stamina": 1, "reeds": 1})
        self.assertEqual(h.openings("keeper"), diagram)
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(copy.channels.uses("keeper")[-1].flow, used)
        self.assertEqual(copy.reserves.get("keeper", "qi").amount, 6)
        self.assertEqual(copy.reserves.get("keeper", "stamina").amount, 5)
        self.assertEqual(copy.reserves.get("keeper", "reeds").amount, 0)
        self.assertFalse(night_shift(copy).possible)
        with self.assertRaises(ValueError):
            night_shift(copy, commit=True)
        self.assertEqual(copy.dumps(), c.dumps())
        copy.reserves.recover("keeper", "reeds", 1, reason="Replaced the wet reeds")
        self.assertTrue(night_shift(copy).possible)

    def test_a_physical_release_can_rescue_the_pole_without_new_openings(self):
        c, h = self.c, self.h
        before = c.dumps()
        heavy = night_shift(c, shock=3)
        self.assertFalse(heavy.possible)
        self.assertEqual({issue.split()[0] for issue in heavy.issues}, {"eel", "cuff"})
        with self.assertRaises(ValueError):
            night_shift(c, shock=3, commit=True)
        self.assertEqual(before, c.dumps())
        c.martial.demonstrate("keeper", "punt", "Levered the pole out using the loose oarlock.",
                              witnesses=("aunt",))
        c.reserves.spend("keeper", {"stamina": 1}, reason="Pulled free before the log struck")
        self.assertEqual(h.openings("keeper"), Chronicle.loads(before).channels.openings("keeper"))
        self.assertEqual(h.uses("keeper"), ())
        self.assertEqual(c.reserves.get("keeper", "reeds").amount, 1)
        self.assertEqual(c.martial.mastery("keeper", "punt"), "Skilled")
        self.assertFalse(c.martial.recognised("house", "badge"))

    def test_presence_feedback_and_return_are_separate_requirements(self):
        c, h = self.c, self.h
        path = (Current(ROADS, 1),)
        conditions = PUNT + ("responsive wood",)
        self.assertFalse(h.preview("keeper", path, conditions=conditions, guide="teacher").possible)
        trip = c.atlas.plan("shed", "punt", actor="teacher")
        c.atlas.travel("teacher", trip.legs[0])
        assisted = h.preview("keeper", path, conditions=conditions, guide="teacher")
        self.assertEqual(assisted.issues, ("bend is closed",))
        h.set("keeper", "bend", replace(h.get("keeper", "bend"), opening="independent"),
              reason="A week of separate trials revealed a reliable Home Bend")
        self.assertFalse(h.preview("keeper", path, conditions=PUNT, guide="teacher").possible)
        trial = h.use("keeper", path, conditions=conditions, guide="teacher",
                      reason="The second ripple appeared with guidance")
        self.assertEqual(trial.loops, (0,))
        self.assertEqual(trial.assisted, ("door",))
        self.assertFalse(h.preview("keeper", path, conditions=conditions).possible)
        h.set("keeper", "door", replace(h.get("keeper", "door"), opening="independent"),
              reason="Repeated the passage alone under the teacher's eye")
        full = h.use("keeper", path, conditions=conditions, reason="A loaded return")
        self.assertEqual((full.loops, full.assisted), ((0,), ()))
        self.assertFalse(c.martial.recognised("house", "badge"))
        self.assertEqual(len(h.openings("keeper").independent), 6)
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_pulse_and_inquiry_fit_but_interfere(self):
        h = self.h
        listen = Current(("sweep",), 1, "listen")
        both = h.preview("keeper", (DRIVE, listen), conditions=PUNT)
        self.assertEqual(dict(both.loads)["sweep"], 3)
        self.assertEqual(both.issues, ("drive and listen interfere at sweep",))
        for current in (DRIVE, listen):
            self.assertTrue(h.preview("keeper", (current,), conditions=PUNT).possible)

    def test_a_restricted_eel_keeps_its_history_and_the_sweep_still_works(self):
        c, h = self.c, self.h
        healthy = h.get("keeper", "eel")
        injury = Restriction("injury", Fraction(1, 4), "A fish knock still travels",
                             "A sudden load", "The teacher isolates the return",
                             "A clean note under the lightest load")
        h.set("keeper", "eel", replace(healthy, restriction=injury), reason="Caught on the log")
        c.reserves.recover("keeper", "qi", 2, reason="A quiet morning")
        self.assertFalse(night_shift(c).possible)
        self.assertTrue(h.preview("keeper", (DRIVE,), conditions=PUNT).possible)
        self.assertTrue(night_shift(c, shock=Fraction(1, 4)).possible)
        self.assertEqual(len(h.openings("keeper").independent), 4)
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(copy.channels.get("keeper", "eel").restriction, injury)
        copy.channels.set("keeper", "eel", healthy, reason="Recovered under changing load")
        self.assertTrue(night_shift(copy).possible)
        self.assertEqual(len(copy.channels.history("keeper", "eel")), 3)
        self.assertFalse(night_shift(c).possible)
