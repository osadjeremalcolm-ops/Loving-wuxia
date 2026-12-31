"""New events, old lives and the difference between clues and private causes."""

from contextlib import redirect_stdout
from io import StringIO
import json
import unittest

from living_wuxia import Beast, Chronicle, Habitat, Species
from living_wuxia.__main__ import beast_demo
from living_wuxia.cast_antler import cast_antler, make_contact
from living_wuxia.lower_stone import lower_stone, weigh


class BeastOpenings(unittest.TestCase):
    def test_observer_and_journal(self):
        for scene, visible, hidden in (
            ("ash", "sooty nose", "One cub circling"),
            ("grotto", "first dance", "lost stone threshold"),
            ("ray", "oldest ray", "moving salvage barge"),
            ("otters", "Four square corners", "map scratched"),
            ("salt", "blue bud", "refused every mouthful"),
            ("kite", "shrine banner", "third flute school"),
            ("names", "children", "loves the donkey"),
            ("bell", "one note", "broken rudder"),
            ("shadow", "second bird", "blue egg"),
            ("seal", "blankets", "A narrower gate"),
            ("fans", "ten clear fans", "two behind the shrine"),
            ("plum", "only once", "wren beneath a bucket"),
            ("stone", "third nail", "buried gate"),
            ("tide", "seventy feet", "old salt track"),
            ("ferry", "across the water", "breath under the keel"),
            ("bounty", "eighty copper", "boat hunter"),
            ("stars", "first light to vanish", "buyers for the eye"),
        ):
            with self.subTest(scene=scene):
                out = StringIO()
                with redirect_stdout(out):
                    raw = beast_demo(scene).dumps()
                self.assertIn(visible, out.getvalue())
                self.assertNotIn(hidden, out.getvalue())
                self.assertIn(hidden, raw)
                self.assertEqual(Chronicle.loads(raw).dumps(), raw)
                data = json.loads(raw)
                self.assertEqual(data["format"], "lw-13")
                data["format"] = "lw-12"
                with self.assertRaises(ValueError):
                    Chronicle.loads(json.dumps(data))

    def test_an_old_apprentice_meets_a_living_stag(self):
        from living_wuxia import Body, Person

        c = cast_antler()
        make_contact(c)
        old = c.dumps()
        self.assertEqual(json.loads(old)["format"], "lw-12")
        c = Chronicle.loads(old)
        self.assertEqual(c.dumps(), old)
        c.people.add_person("stag", Person("Seven Returns"),
                            Body("Stag", senses=("hearing",)), place="smithy")
        c.beasts.describe("stag", Species("White stag", "Lichen", "Bone echo",
                          "Bound", "On the knees", "Spring shed", "Name calls", "Returning tone"))
        c.beasts.identify("stag", Beast("stag", "Adult", "Counts returns", "Shy",
                          "Raised by Tian", "Find the herd", "Hammer blows"))
        later = Chronicle.loads(c.dumps())
        self.assertEqual(later.training.get("harness").spent, 15)
        self.assertEqual(later.professions.history("apprentice", "read cast antler")[-1].mode,
                         "assisted")
        self.assertFalse(later.known("stag", "fork"))

    def test_a_finite_stone_needs_the_paired_slopes(self):
        c = lower_stone()
        c.wilds.gather("fall", "Two-faced stone", "pebble", 1, collector="guide",
                       method="Lift from the stair", owner="School", remains="Both banks intact")
        self.assertTrue(weigh(c).success)
        c.interiors.habitat("step", Habitat(("one slope",)), reason="The upper bank is cut.")
        self.assertFalse(weigh(c).success)
        self.assertEqual(c.harvest.available("pebble"), 1)
        self.assertEqual(len(Chronicle.loads(c.dumps()).discoveries.trials("level")), 2)
