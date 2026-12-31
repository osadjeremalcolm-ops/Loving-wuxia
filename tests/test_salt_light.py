"""The curvature of the bay, available light and the watcher's own testimony."""

import unittest

from living_wuxia import Chronicle
from living_wuxia.intervals import Turning
from living_wuxia.salt_light import climb, salt_light, stay


class SaltLightTests(unittest.TestCase):
    def test_the_stair_changes_the_horizon_without_opening_a_sea_route(self):
        c = salt_light()
        raw = c.dumps()
        low, high = (c.surface.sight(site, "mirror-pan", eye_m=2, target_m=0, clarity_km=300)
                     for site in ("salt-steps", "drying-rail"))
        self.assertAlmostEqual(float(low.distance_km), 240, places=2)
        self.assertEqual(low.distance_km, high.distance_km)
        self.assertFalse(low.possible)
        self.assertTrue(high.possible)
        self.assertIsNone(c.atlas.plan("salt-steps", "mirror-pan"))
        self.assertEqual(c.scenes.resume().clock, "18:55")
        self.assertIn("spear final", c.scenes.inspect())
        self.assertNotIn("shutter", c.scenes.inspect())
        self.assertEqual(c.dumps(), raw)

    def test_same_flash_and_same_time_on_the_steps(self):
        c = salt_light()
        low = stay(c)
        self.assertIn("no light", low.render())
        self.assertEqual(low.company, ("Lan",))
        self.assertEqual(c.atlas.position("watcher"), "salt-steps")
        self.assertEqual(low.when, climb(salt_light()).when)
        saved = c.dumps()
        with self.assertRaises(ValueError):
            climb(c)
        self.assertEqual(c.dumps(), saved)

    def test_an_observation_can_be_saved_before_speaking_to_lan(self):
        c = Chronicle.loads(salt_light().dumps())
        self.assertEqual(climb(c).clock, "18:57")
        saved = c.dumps()
        c = Chronicle.loads(saved)
        self.assertEqual(c.atlas.position("watcher"), "drying-rail")
        self.assertEqual(c.atlas.position("lan"), "salt-steps")
        self.assertEqual(c.people.experience("watcher").elapsed, 2)
        self.assertEqual(c.intervals.next_at("drums") - c.reading("sky"), 3)
        self.assertIn("white point", c.scenes.inspect(topic="bay"))
        self.assertIn("drummers", c.scenes.inspect(topic="contest"))
        self.assertFalse(c.known("lan", "bay"))
        self.assertFalse(c.known("watcher", "shutter"))
        self.assertIn("judges", c.fact("shutter"))
        self.assertEqual(c.dumps(), saved)

    def test_haze_and_missed_flashes_do_not_settle_the_contest(self):
        for change in (dict(clarity_km=180), dict(noticed=False)):
            with self.subTest(change=change):
                c = salt_light()
                view = climb(c, **change).render()
                self.assertIn("no light", view)
                self.assertNotIn("judges", view)
                self.assertEqual(c.reading("sky"), 18 * 60 + 57)

    def test_no_partial_walk_after_closure_or_interruption(self):
        for obstruction in ("closure", "interruption"):
            c = salt_light()
            if obstruction == "closure":
                c.atlas.set_route_conditions("loft-stair", closed=True, reason="A loose tread")
            else:
                c.intervals.schedule("song", Turning("sky", 18 * 60 + 56, "Lan", "One verse?"))
            c.scenes.pause("watcher", "A red paper tail flutters.", location="Salt steps")
            saved = c.dumps()
            with self.assertRaises(ValueError):
                climb(c)
            self.assertEqual(c.dumps(), saved)
