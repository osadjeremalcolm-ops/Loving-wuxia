"""XV.8. Test a single fruit without silently learning to guide a field."""

import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.identity import Body, Practice
from living_wuxia.interiors import Habitat
from living_wuxia.pear_skin import cut, feel, pear_skin, seal
from living_wuxia.second_frost import DAY, walk


class PearSkinTests(unittest.TestCase):
    def rejected(self, c, fn, *args, **kwargs):
        before = c.dumps()
        with self.assertRaises((ValueError, TypeError, KeyError)):
            fn(c, *args, **kwargs)
        self.assertEqual(before, c.dumps())

    def test_permission_and_the_lesson_are_separate(self):
        c = pear_skin()
        self.assertTrue(c.legacies.admitted("skin", "walker", "touch"))
        self.assertFalse(c.legacies.admitted("skin", "walker", "boundary"))
        self.assertNotIn("warehouse cord", str(c.known("walker")))
        self.rejected(c, seal, "pink", success=True)
        feel(c)
        self.assertEqual(c.legacies.understood("skin", "walker"), {"touch"})
        self.rejected(c, seal, "pink", success=True, hoop=False)
        c.legacies.reflect("skin", "walker", 0, reason="I mistook juice for dew.", meaning=None)
        self.rejected(c, seal, "pink", success=True)

    def test_own_idea_after_cao_goes_home(self):
        c = pear_skin()
        feel(c)
        walk(c, "sunken-back", actor="cao")
        self.rejected(c, feel)
        trial = seal(c, "yellow", success=True)
        self.assertEqual(c.discoveries.lineage("yellow"), ("bare", "frame", "yellow"))
        self.assertEqual(c.legacies.version("yellow").sources, (("skin", "touch"),))
        self.assertEqual(trial.materials, ("attuned hoop",))
        self.assertNotIn("walker", c.people.specialists("guide frost"))
        self.assertFalse(c.legacies.admitted("skin", "walker", "boundary"))
        self.assertEqual(c.harvest.available("practice"), 2)

    def test_hoop_and_field_are_independent(self):
        c = pear_skin()
        feel(c)
        c.markets.mend("hoop", "walker", "Warped", "It came apart at the splice.")
        self.rejected(c, seal, "blue", success=True)
        c.people.set_practice("walker", "guide frost", Practice(True), reason="Prior training.")
        c.interiors.habitat("shed", Habitat(), reason="The sluice stands open.")
        self.rejected(c, seal, "blue", success=True, hoop=False)
        c.interiors.habitat("shed", Habitat(("cold field",)), reason="The sluice closes.")
        self.assertEqual(seal(c, "blue", success=True, hoop=False).materials, ())
        self.assertEqual(c.discoveries.lineage("blue"), ("bare", "blue"))

    def test_every_trial_costs_one_fruit_even_when_it_fails(self):
        c = pear_skin()
        feel(c)
        self.rejected(c, seal, "frame", success=True)
        self.rejected(c, seal, "red", success="maybe")
        for name in ("red", "green", "blue"):
            self.assertFalse(seal(c, name, success=False).success)
            self.rejected(c, seal, name, success=True)
        self.rejected(c, seal, "fourth", success=True)
        self.assertEqual(c.harvest.available("practice"), 0)
        self.assertEqual(c.harvest.balance("bruised").used, 3)
        self.assertEqual(c.harvest.available("bruised"), 3)
        self.assertEqual(c.harvest.available("pale"), 28)

    def test_different_undisclosed_results_identical_observations(self):
        left, right = pear_skin(), pear_skin()
        for c, success in ((left, True), (right, False)):
            feel(c)
            seal(c, "red", success=success)
            self.rejected(c, cut, "red")
        self.assertEqual(left.known("walker"), right.known("walker"))
        for c in (left, right):
            c.advance(DAY + 360)
        self.assertIn("Clear juice", cut(left, "red"))
        self.assertIn("brown", cut(right, "red"))

    def test_local_inspection_after_reload_requires_sight_and_presence(self):
        c = pear_skin()
        feel(c)
        trial = seal(c, "red", success=False)
        c.change_rate("fold", 2, "A long night here.")
        dawn = (trial.local // DAY + 1) * DAY + 360
        c.advance(c.reference_duration("fold", dawn - c.reading("fold") - 1))
        c = Chronicle.loads(c.dumps())
        self.rejected(c, cut, "red")
        c.advance(c.reference_duration("fold", 1))
        walk(c, "rack")
        self.rejected(c, cut, "red")
        walk(c, "rack-back")
        original = c.people.body("walker")
        c.people.change_form("walker", Body("Mist", senses=("touch",)), reason="Frost.")
        self.rejected(c, cut, "red")
        c.people.change_form("walker", original, reason="The frost melts.")
        c.tell("walker", "Cut fruit red", "A guess", "I think it worked.")
        self.assertIn("brown", cut(c, "red"))
        again = Chronicle.loads(c.dumps())
        self.assertEqual(again.dumps(), c.dumps())
        self.rejected(again, cut, "red")
        self.assertFalse(again.legacies.tests("red")[0].success)
