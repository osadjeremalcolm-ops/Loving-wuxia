"""VII.23–28. Work, discovery and a durable achievement are separate decisions."""

from dataclasses import FrozenInstanceError
from fractions import Fraction as F
import json
import unittest

from living_wuxia import Body, Chronicle, Person, Place


class TrainingTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("hill", reading=540)
        c.add_world("garden", 3, parent="hill")
        c.atlas.add_place("shop", Place("hill", "South Wall paper shop"))
        c.atlas.add_place("pool", Place("garden", "Still Water"))
        for name in ("porter", "clerk"):
            c.people.add_person(name, Person(name), Body("Human"), place="shop")
        self.t = c.training

    def test_six_of_eight_reports_only_the_measured_work(self):
        t, c = self.t, self.c
        names = ["Heel", "Ankle", "Knee", "Hip", "Waist", "Elbow", "Wrist", "Hand"]
        course = t.begin("return", "porter", "Keep a safe return", target=2,
                         measure="Steady passages under load", steps=names)
        names.clear()
        self.assertEqual(course.target, "Meridian Opening")
        self.assertEqual(course.fraction, 0)
        t.block("return", "release", cause="Teacher's sleeve still carries the overflow.")
        c.tell("porter", "pulse", "At practice", "The thread goes quiet when you step away.")
        c.advance(7 * 1440)
        t.record("return", "Carried frames on six mornings.", spent=6 * 30,
                 conditions="Light loads", guidance="A teacher steadied the last turn.",
                 retained=("Soft descent",), completed=course.steps[:6])
        work = t.get("return")
        self.assertEqual(work.fraction, F(3, 4))
        self.assertEqual(work.remaining, ("Wrist", "Hand"))
        self.assertEqual(work.spent, 180)
        self.assertEqual(work.blockers, ("release",))
        self.assertNotIn("overflow", repr(c.known("porter")))
        self.assertFalse(c.known("clerk"))
        c.advance(10)
        t.record("return", "Steadied the last two.", spent=10, conditions="Assisted",
                 completed=work.remaining)
        self.assertEqual(t.get("return").fraction, 1)
        self.assertEqual(t.blockers("return"), ("release",))
        t.resolve("return", "release", reason="Independent release at the third stair.")
        self.assertFalse(t.blockers("return"))
        self.assertEqual(t.get("return").obstacles[0].resolved, c.now)
        self.assertEqual(work.fraction, F(3, 4))
        self.assertEqual(t.history("return")[0].completed, course.steps[:6])
        self.assertEqual(Chronicle.loads(c.dumps()).training.get("return"), t.get("return"))

    def test_unmeasured_work_and_interruptions(self):
        c, t = self.c, self.t
        t.begin("paste", "clerk", "Set down a frame without losing paste")
        t.record("paste", "First morning cancelled", spent=0, conditions="Shuttered shop",
                 interruption="Roof repairs")
        c.advance(60)
        t.record("paste", "Carried two frames.", conditions="Dry boards", spent=15,
                 retained=("A steadier grip",), interruption="Called to balance the books.")
        c.advance(90)
        t.record("paste", "Lost the paste at the second landing.", spent=4,
                 conditions="The loose stair flexed.")
        item = t.get("paste")
        self.assertIsNone(item.fraction)
        self.assertIsNone(item.target)
        self.assertEqual(item.retained, ("A steadier grip",))
        self.assertEqual(item.spent, 19)
        self.assertEqual(item.history[1].interruption, "Called to balance the books.")
        self.assertEqual(c.now, 150)
        self.assertEqual(t.available("paste"), 0)
        self.assertEqual(Chronicle.loads(c.dumps()).training.get("paste"), item)

    def test_lived_minutes_follow_clock_body_dormancy_and_rate_changes(self):
        c, t = self.c, self.t
        c.advance(90)
        t.begin("note", "porter", "Distinguish the high note")
        self.assertEqual(t.available("note"), 0)
        c.advance(2)
        c.people.set_state("porter", "dormant", reason="Dreamless sleep")
        c.advance(80)
        c.people.set_state("porter", "active", reason="A bell")
        c.people.attach("porter", "voice", Body("Voice"), place="pool", reason="A song")
        c.people.set_clock_body("porter", "voice", reason="Awake inside")
        c.people.attend("porter", ("voice",))
        c.advance(F(1, 2))
        c.change_rate("garden", F(1, 2), "Winter")
        c.advance(1)
        self.assertEqual(t.available("note"), 4)
        with self.assertRaises(ValueError):
            t.record("note", "Listened", spent=4 + F(1, 100), conditions="Still pond")
        work = t.record("note", "Listened", spent=F(7, 2), conditions="A reed in the wind")
        self.assertEqual(work.when - work.since, F(167, 2))
        self.assertEqual(work.active_until - work.active_from, 4)
        self.assertEqual(work.active_from, 90)
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(copy.training.history("note"), (work,))
        self.assertEqual(copy.dumps(), c.dumps())

    def test_overlapping_periods_never_spend_the_same_minutes_twice(self):
        c, t = self.c, self.t
        t.begin("footing", "porter", "Step softly")
        t.begin("paper", "clerk", "Learn the accounts")
        c.advance(60)
        t.begin("carry", "porter", "Stack the frames")
        c.advance(20)
        t.begin("ink", "porter", "Copy the brushwork")
        c.advance(20)
        t.record("footing", "Repeated the climb", spent=50, conditions="Quiet stairs")
        self.assertEqual(t.available("carry"), 40)
        t.record("carry", "Practised with two frames", spent=35, conditions="Empty frames")
        self.assertEqual(t.available("ink"), 5)
        self.assertEqual(t.available("paper"), 100)
        with self.assertRaises(ValueError):
            t.record("ink", "Copied six lines", spent=6, conditions="Inkstone on loan")
        t.record("ink", "Copied five lines", spent=5, conditions="Inkstone on loan")
        c.advance(3)
        self.assertEqual(t.available("carry"), 3)
        self.assertEqual(Chronicle.loads(c.dumps()).training.available("ink"), 3)

    def test_partial_loss_and_recovery_retain_the_original_evidence(self):
        c, t = self.c, self.t
        t.begin("balance", "porter", "Learn to land", target="Body Tempering",
                steps=("stair", "stone"))
        c.advance(30)
        t.record("balance", "Carried two loads", spent=20, conditions="Full light",
                 completed=("stair", "stone"), retained=("Light step", "Firm grip"))
        t.block("balance", "swelling", cause="A missed step")
        t.setback("balance", cause="Twisted ankle", steps=("stone",), gains=("Light step",))
        injured = t.get("balance")
        self.assertEqual(injured.retained, ("Firm grip",))
        self.assertEqual(injured.fraction, F(1, 2))
        self.assertEqual(injured.history[0].completed, ("stair", "stone"))
        c.advance(3000)
        t.resolve("balance", "swelling", reason="Restored range of movement")
        self.assertEqual(t.get("balance").remaining, ("stone",))
        t.record("balance", "Tried again", spent=10, conditions="Dry market stairs",
                 completed=("stone",))
        t.block("balance", "swelling", cause="Overwork")
        restored = Chronicle.loads(c.dumps()).training.get("balance")
        self.assertEqual(restored, t.get("balance"))
        self.assertEqual(restored.setbacks[0].cause, "Twisted ankle")
        self.assertEqual(restored.blockers, ("swelling",))
        self.assertEqual(restored.obstacles[0].resolved, 3030)
        self.assertEqual(restored.fraction, 1)

    def test_invalid_claims_and_malformed_journals(self):
        c, t = self.c, self.t
        course = t.begin("route", "porter", "Open a passage", steps=("a", "b"))
        t.block("route", "heat", cause="Warming too quickly")
        with self.assertRaises(FrozenInstanceError):
            course.steps = ()
        c.advance(10)
        before = c.dumps()
        for action in (
            lambda: t.begin("route", "porter", "Rename"),
            lambda: t.begin("x", "missing", "Work"),
            lambda: t.begin("x", "porter", "Work", target=True),
            lambda: t.begin("x", "porter", "Work", steps=("a", "a")),
            lambda: t.begin("x", "porter", "Work", measure="Blank"),
            lambda: t.block("route", "heat", cause="Again"),
            lambda: t.resolve("route", "rain", reason="Clear sky"),
            lambda: t.setback("route", cause="Slip", steps=("a",)),
            lambda: t.record("route", "Test", conditions="Fine", spent=2, completed=("a", "c")),
            lambda: t.record("route", "Test", conditions="Fine", spent=0, retained=("a",),
                             interruption="Stopped"),
        ):
            with self.assertRaises((ValueError, KeyError, TypeError)):
                action()
            self.assertEqual(c.dumps(), before)
        for bad in (-1, 0, True, 1.5, 11):
            with self.assertRaises((TypeError, ValueError)):
                t.record("route", "Try", spent=bad, conditions="Fine")
        self.assertEqual(t.get("route").fraction, 0)
        t.record("route", "Try", spent=10, conditions="Fine", completed=("a",))
        data = json.loads(c.dumps())
        self.assertEqual(data["format"], "lw-7")
        data["format"] = "lw-6"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        data["format"] = "lw-7"
        for bad in (10, False, "11", "1/0"):
            data["events"][-1][4] = bad
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
