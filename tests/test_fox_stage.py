"""The public view of a private chart, through two different kinds of gate."""

from fractions import Fraction
import unittest

from living_wuxia import Chronicle
from living_wuxia.cosmology import LOCAL_CLUSTER
from living_wuxia.fox_stage import depart, descend, enter, fox_stage, inspect_fox
from living_wuxia.intervals import Turning


class FoxStageTests(unittest.TestCase):
    def test_opening_leaves_the_choice_and_the_mechanism_unresolved(self):
        c = fox_stage()
        saved = c.dumps()
        c = Chronicle.loads(saved)
        self.assertEqual(c.scenes.player(), "visitor")
        self.assertEqual(c.scenes.resume().clock, "12:00")
        self.assertIn("Apricot Heaven", c.scenes.inspect())
        self.assertIn("Hollow Drum", c.scenes.inspect(topic="performance"))
        self.assertEqual(c.cosmos.worlds_named("Apricot Heaven"), ("hollow",))
        self.assertEqual(c.cosmos.members(LOCAL_CLUSTER), ("hollow", "sky"))
        self.assertEqual(c.cosmos.shared("gallery", "hollow"), "World")
        shadow = c.cosmos.laws("gallery")
        self.assertIn("weight", shadow[0])
        self.assertFalse(c.interiors.assess("screen", laws=shadow).missing)
        self.assertEqual(c.interiors.assess("lower", laws=shadow).missing, shadow)
        self.assertFalse(c.known("visitor", "seam"))
        self.assertEqual(c.dumps(), saved)
        inspect_fox(c)
        self.assertEqual(c.atlas.position("visitor"), "yard")
        self.assertIn("ridge", c.scenes.inspect())
        self.assertNotIn("shadow", c.scenes.inspect(topic="seam"))
        self.assertFalse(c.gates.history("blossom"))

    def test_journey_restarts_at_either_landing(self):
        c = fox_stage()
        self.assertEqual(c.cosmos.crossings("sky", "hollow", mode="body"),
                         (("blossom", (720, 724)),))
        self.assertEqual(c.cosmos.crossings("hollow", "sky", mode="body"),
                         (("bark", (735, 737)),))
        self.assertEqual(enter(c).clock, "08:12")
        self.assertFalse(c.known("visitor", "tree"))
        c = Chronicle.loads(c.dumps())
        self.assertEqual(descend(c).clock, "08:42")
        self.assertIn("unbroken", c.scenes.inspect())
        self.assertEqual(c.now, 734)
        c = Chronicle.loads(c.dumps())
        self.assertEqual(depart(c).clock, "12:17")
        self.assertEqual(c.atlas.position("visitor"), "yard")
        self.assertEqual(c.people.experience("visitor").elapsed, 4 + 30 + 3 + 6)
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_missed_departure_never_silently_waits_until_tomorrow(self):
        c = fox_stage()
        enter(c)
        descend(c)
        c.advance(3)
        c.scenes.pause("visitor", "The last seller is gone.", location="Market")
        self.assertEqual(c.scenes.resume().clock, "08:51")
        self.assertEqual(c.gates.preview("bark", "body").entry, 735 + 480)
        saved = c.dumps()
        with self.assertRaises(ValueError):
            depart(c)
        self.assertEqual(saved, c.dumps())

    def test_interruption_precedes_wait_and_departure(self):
        c = fox_stage()
        enter(c)
        descend(c)
        c.intervals.schedule("tune", Turning("hollow", 524, "Drummer", "A second rehearsal?"))
        c.scenes.pause("visitor", "A drum rolls down the steps.", location="Market")
        saved = c.dumps()
        with self.assertRaisesRegex(ValueError, "intervening"):
            depart(c)
        self.assertEqual(saved, c.dumps())

    def test_two_signals_cross_clusters_without_moving_anyone(self):
        c = fox_stage()
        self.assertEqual(c.cosmos.shared("sky", "far"), "Star Sea")
        self.assertEqual(c.cosmos.crossings("gallery", "far", mode="body"), ())
        self.assertEqual(c.cosmos.crossings("gallery", "far", mode="signal"),
                         (("leaf", (720, 720 + Fraction(1, 60))),))
        c.gates.send("leaf", "usher", "boy", "A fox dips its head.", subject="bow",
                     source="Bronze leaf", sense="sight")
        c.gates.send("echo", "boy", "usher", "A sleeve moves. The fox bows again.",
                     subject="bow", source="The ceiling", sense="sight")
        c = Chronicle.loads(c.dumps())
        self.assertEqual(c.reading("gallery") - 480, Fraction(6, 60))
        self.assertEqual(c.atlas.position("usher"), "screen")
        self.assertEqual(c.atlas.position("boy"), "stage")
        self.assertIn("sleeve", c.known("usher", "bow")[0].statement)
        self.assertFalse(c.known("visitor", "bow"))
