"""A measured coast-to-coast expedition across two days of the same clock."""

from dataclasses import replace
import unittest

from living_wuxia import Bearing, Chronicle, REED_GLOBE
from living_wuxia.intervals import Turning
from living_wuxia.orchard_sail import orchard_sail, passage, sail, wait_for_company


class OrchardSailTests(unittest.TestCase):
    def test_the_pilots_chart_has_no_return_and_the_cargo_fills_the_hold(self):
        c = orchard_sail()
        saved = c.dumps()
        self.assertIn("Aunt Ru", c.scenes.inspect())
        self.assertIn("960 km", c.scenes.inspect(topic="course"))
        self.assertNotIn("apprentices", c.scenes.inspect())
        trip = passage(c)
        self.assertEqual((trip.load, trip.arrival - c.now), (4, 1440))
        self.assertIsNone(passage(c, speed=31))
        options = dict(modes=("sail",), speeds={"sail": 40})
        self.assertIsNone(c.atlas.plan("loom-pier", "mirror-pier", **options))
        self.assertIsNone(c.atlas.plan("mirror-pier", "loom-pier", actor="pilot", **options))
        self.assertEqual(c.dumps(), saved)
        c.expeditions.revise("pears", "pilot", replace(c.expeditions.traveller("pears", "pilot"),
                                                       load=2), reason="A second chest")
        self.assertIsNone(passage(c))

    def test_single_clock_crossing_carries_the_fruit_and_only_the_pilot(self):
        c = Chronicle.loads(orchard_sail().dumps())
        trip = passage(c)
        view = sail(c, expected=trip)
        self.assertIn("sing back", view.render())
        self.assertIn("second day", view.render())
        self.assertEqual(view.company, ("An",))
        self.assertEqual((c.reading("sky"), c.people.experience("pilot").elapsed), (1800, 1440))
        self.assertEqual(c.atlas.budgets("pilot")["sail"], 360)
        self.assertEqual(c.expeditions.landing("lark"), "mirror-pier")
        self.assertEqual(c.atlas.position("pilot"), "mirror-pier")
        self.assertEqual(c.atlas.position("ru"), "loom-pier")
        self.assertEqual(c.harvest.lot("fruit").place, "mirror-pier")
        self.assertEqual(c.harvest.available("fruit"), 3)
        self.assertFalse(c.known("pilot", "bowls"))
        self.assertFalse(c.known("an", "pears"))
        self.assertEqual(len(c.known("ru", "pears")), 1)
        clone = Chronicle.loads(c.dumps())
        self.assertEqual(clone.dumps(), c.dumps())
        self.assertEqual(clone.scenes.resume(), view)
        self.assertEqual(clone.expeditions.passages("pears")[0].leg, trip.leg)

    def test_waiting_takes_time_without_spending_wind_or_committing_to_the_fleet(self):
        c = orchard_sail()
        before = passage(c)
        wait_for_company(c)
        self.assertEqual(c.scenes.resume().clock, "12:00")
        self.assertEqual(c.atlas.budgets("pilot")["sail"], 1800)
        self.assertEqual(c.expeditions.landing("lark"), "loom-pier")
        self.assertFalse(c.expeditions.passages("pears"))
        saved = c.dumps()
        c = Chronicle.loads(saved)
        with self.assertRaises(ValueError):
            sail(c, expected=before)
        self.assertEqual(c.dumps(), saved)
        self.assertIn("Only wicker", sail(c).render())
        self.assertEqual(c.harvest.balance("fruit").spoiled, 3)
        self.assertEqual(c.harvest.lot("fruit").place, "mirror-pier")
        self.assertEqual(c.harvest.available("fruit"), 0)

    def test_lighter_wind_reaches_the_pier_at_the_last_minute_of_power(self):
        c = orchard_sail()
        view = sail(c, speed=32)
        self.assertEqual((view.clock, c.atlas.budgets("pilot")["sail"]), ("12:00", 0))
        self.assertTrue(c.harvest.spoiled("fruit"))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_pear_life_and_sail_budget_follow_local_time(self):
        c = orchard_sail()
        c.change_rate("sky", 2, "Two local minutes per reference minute")
        c.scenes.pause("pilot", "The wind is steady.", location="Pier")
        start = c.now
        wait_for_company(c)
        sail(c)
        self.assertEqual(c.now - start, 900)
        self.assertEqual(c.atlas.budgets("pilot")["sail"], 360)
        self.assertTrue(c.harvest.spoiled("fruit"))

    def test_a_new_sounding_changes_the_crossing_but_keeps_the_morning_chart(self):
        c = orchard_sail()
        before = passage(c)
        start = c.surface.point("loom-pier").position
        revised = Bearing(start.latitude + REED_GLOBE.longitude_span(1200), start.longitude)
        c.surface.resurvey("mirror-pier", revised, reason="The chart marked the wrong inlet")
        c.scenes.pause("pilot", "A new chart comes ashore.", location="Pier")
        self.assertEqual(c.atlas.reports("pilot", "orchard-out")[-1].route.distance, 960)
        self.assertEqual(passage(c).arrival - c.now, 1800)
        with self.assertRaises(ValueError):
            sail(c, expected=before)
        self.assertIn("Only wicker", sail(c).render())

    def test_no_partial_motion_on_closure_interruption_or_changed_conditions(self):
        for change in ("closed", "interruption", "delay"):
            with self.subTest(change=change):
                c = orchard_sail()
                trip = passage(c)
                if change == "interruption":
                    c.intervals.schedule("call", Turning("sky", 600, "Harbour whistle", "Answer?"))
                else:
                    c.atlas.set_route_conditions("orchard-out", closed=change == "closed",
                                                 delay=60 if change == "delay" else 0,
                                                 reason="A bank of fog")
                c.scenes.pause("pilot", "Grey water.", location="Pier")
                saved = c.dumps()
                with self.assertRaises(ValueError):
                    sail(c, expected=trip)
                self.assertEqual(c.dumps(), saved)
                if change == "interruption":
                    with self.assertRaises(ValueError):
                        wait_for_company(c)
                    self.assertEqual(c.dumps(), saved)
