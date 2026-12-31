"""Choosing a fair arrangement against the live census and the actual harvest."""

import unittest

from living_wuxia import Census, Change, Chronicle, Count
from living_wuxia.demography import WORLD_TOTAL
from living_wuxia.intervals import Turning
from living_wuxia.willow_fair import borrow_blue, demand, share_leaves, willow_fair


class WillowFairTests(unittest.TestCase):
    def test_attendance_keeps_residence_guests_and_absences_separate(self):
        c = willow_fair()
        before = c.dumps()
        self.assertEqual(c.censuses.latest("willowwake").totals,
                         Census(4200, absent=160, overnight_guests=900, day_visitors=1100))
        self.assertEqual(c.people.owner("figurehead"), "su")
        self.assertIn("su", c.people.residents("willowwake"))
        self.assertNotIn("figurehead", c.people.present("willowwake"))
        root = c.population.root("sky")
        self.assertEqual(c.population.path("willowwake")[-1], root)
        self.assertEqual(c.population.report(root).residents, Count(WORLD_TOTAL))
        self.assertEqual(demand(c).people, Count(6040))
        self.assertEqual(demand(c).shortfall, Count(40))
        self.assertIn("4,940 slept here", c.scenes.inspect(topic="roll"))
        self.assertIn("6,040", c.scenes.inspect())
        self.assertNotIn("daughter", c.scenes.inspect())
        self.assertFalse(c.known("steward", "tail"))
        self.assertTrue(c.known("su", "tail"))
        self.assertEqual(c.dumps(), before)

    def test_same_crowd_two_real_costs_and_no_advance_to_the_bell(self):
        initial = willow_fair().dumps()
        for choose, blue, minutes in ((borrow_blue, 40, 5), (share_leaves, 0, 8)):
            c = Chronicle.loads(initial)
            result = choose(c, expected=demand(c))
            self.assertEqual(result.local, 710 + minutes)
            self.assertEqual(c.people.experience("steward").elapsed, minutes)
            self.assertEqual(c.intervals.next_at("noon-bell") - result.local, 10 - minutes)
            self.assertEqual(c.harvest.balance("green").used, 6000)
            self.assertEqual(c.harvest.balance("blue").used, blue)
            self.assertEqual(c.harvest.available("blue"), 80 - blue)
            self.assertEqual(c.censuses.latest("willowwake").totals.residents, Count(4200))
            self.assertFalse(c.known("su", "tables"))
            after = c.dumps()
            clone = Chronicle.loads(after)
            self.assertEqual(clone.scenes.resume(), result)
            with self.assertRaises(ValueError):
                choose(clone)
            self.assertEqual(clone.dumps(), after)

    def revised(self, c, visitors):
        c.censuses.project("willowwake", Change(overnight_guests=900, day_visitors=visitors),
                           source="The last boat count")
        c.scenes.pause("steward", "Another slip from the ferry.", location="Wish tables")

    def test_arriving_boats_can_exceed_the_volunteers_and_invalidate_old_forecasts(self):
        c = willow_fair()
        first = demand(c)
        self.revised(c, 1120)
        before = c.dumps()
        with self.assertRaises(ValueError):
            borrow_blue(c, expected=first)
        with self.assertRaises(ValueError):
            share_leaves(c)
        self.assertEqual(c.dumps(), before)
        self.assertEqual(demand(c).shortfall, Count(60))
        self.assertIn("6,040", c.scenes.inspect(topic="roll"))
        self.assertEqual(c.population.report(c.population.root("sky")).residents, Count(WORLD_TOTAL))
        borrow_blue(c)
        self.assertEqual(c.harvest.available("blue"), 20)

    def test_fewer_visitors_preserve_unused_stock(self):
        c = willow_fair()
        self.revised(c, 1000)
        self.assertEqual(demand(c).spare, Count(60))
        borrow_blue(c)
        self.assertEqual(c.harvest.available("green"), 60)
        self.assertEqual(c.harvest.available("blue"), 80)

    def test_uncertainty_excess_or_interruption_spends_nothing(self):
        for case in ("uncertain", "excess", "interruption"):
            c = willow_fair()
            if case == "interruption":
                c.intervals.schedule("boat", Turning("sky", 712, "A horn", "More ferries?"))
                c.scenes.pause("steward", "A lookout raises a flag.", location="Wish tables")
            else:
                self.revised(c, Count(1090, 1100) if case == "uncertain" else 1150)
            before = c.dumps()
            for choose in (borrow_blue, share_leaves):
                with self.assertRaises(ValueError):
                    choose(c)
                self.assertEqual(c.dumps(), before)

    def test_lost_leaves_and_changed_clock_are_live(self):
        c = willow_fair()
        c.harvest.use("green", 12, reason="Test folds")
        c.change_rate("sky", 2, reason="Two local minutes per reference minute")
        c.scenes.pause("steward", "Twelve boats bob in a tub.", location="Wish tables")
        start = c.now
        self.assertEqual(demand(c).shortfall, Count(52))
        self.assertEqual(borrow_blue(c).clock, "11:55")
        self.assertEqual(c.now - start, c.reference_duration("sky", 5))
        self.assertEqual(c.harvest.available("blue"), 28)
