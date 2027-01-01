"""Standing orders must still meet the same constraints as acts in a scene."""

from dataclasses import replace
from fractions import Fraction
import unittest

from living_wuxia import (DAY, Body, Chronicle, Command, Crop, Injury, Institution, Person,
                          Place, Polity, Routine, Standing, Store)
from living_wuxia.background_conflicts import Petition, Provision, TakeWatch


class BackgroundConflictTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky", 2)
        c.atlas.add_place("quay", Place("sky", "Heron Quay"))
        c.atlas.add_place("loft", Place("sky", "Signal loft"))
        for who in ("lin", "shu"):
            c.people.add_person(who, Person(who), Body("Human"), place="quay")
        c.institutions.found("council", Institution(
            "Pilots", "Harbour council", "quay", "Keep the sound open", "Dues",
            "Ferry families", "Count each boat once"),
            founder="lin", powers=("table", "procedure", "post"), reason="Spring vote")
        c.courts.charter("council", Polity("Pilot seals", "Estuary", "Thin stores", "Vote"))
        c.courts.procedure("council", "levy", ("ferries",), by="lin", reason="Charter")
        c.forces.commission("levy", Command(
            "Li", "Hold the quay", "For board", "At thaw", "Wet", "Boatmen"), promised=50)
        c.forces.muster("levy", ("mei", "lei", "he"), "quay", reason="Counted in person")
        for stock, donor in (("grain", "lin"), ("cakes", "shu")):
            c.harvest.reap(stock, Crop("Millet", "daily portion", "quay", donor, 1, 10,
                                       "Pilots", donor, donor, "Families", donor))
        self.issue = Provision("levy", "grain", days=2, reserve=6)
        self.watch = TakeWatch("council", "post", "Signal", duration=9, recovery=3)
        self.petition = Petition("council", "levy", "Release rice", "Request volunteers")

    def assert_blocked(self, option, actor="lin", protected=()):
        before = self.c.dumps()
        self.assertTrue(option.blocked(self.c, actor, "quay", frozenset(protected)))
        self.assertEqual(before, self.c.dumps())

    def act(self, option, key, actor="lin"):
        c = self.c
        before = c.dumps()
        option.validate(c, actor, "quay")
        self.assertEqual(option.blocked(c, actor, "quay", frozenset()), "")
        self.assertEqual(before, c.dumps())
        now = c.now
        self.assertTrue(option.apply(c, actor, "quay", key, "Spring flood"))
        self.assertEqual(now, c.now)
        replay = Chronicle.loads(c.dumps())
        self.assertEqual(c.dumps(), replay.dumps())
        return replay

    def test_whole_portions_live_roll_and_no_second_donor_in_same_local_interval(self):
        c = self.c
        self.assert_blocked(self.issue)
        c.forces.account("levy", ("lei",), Standing("missing"), evidence="Missed recall")
        c.forces.account("levy", ("mei",), Standing("present", "quay", "Arm", "Rest"),
                         evidence="The surgeon saw her")
        self.assert_blocked(self.issue, protected=("mei",))
        self.assertEqual(self.issue.claims(c, "lin", "quay"), ("lot/grain", "command/levy"))
        replay = self.act(self.issue, "first")
        self.assertEqual(replay.harvest.available("grain"), 6)
        offer = Provision("levy", "cakes")
        self.assertTrue(offer.blocked(replay, "shu", "quay", frozenset()))
        c.advance(DAY - 1)
        self.assert_blocked(offer, "shu")
        c.advance(1)
        replay = self.act(offer, "second", "shu")
        self.assertEqual(replay.harvest.available("cakes"), 8)
        self.assert_blocked(offer, "shu")

    def test_no_seizure_no_locked_stores_no_absent_mouths(self):
        c = self.c
        order = Provision("levy", "grain")
        self.assert_blocked(order, "shu")
        self.assert_blocked(replace(order, unit="sack"))
        c.harvest.set_store("bin", Store("quay", "Dry"), reason="Repair")
        c.harvest.stow("grain", "bin", reason="Rain")
        c.harvest.set_store("bin", Store("quay", "Dry", locked=True), reason="Curfew")
        self.assert_blocked(order)
        c.forces.account("levy", ("lei", "mei", "he"), Standing("present", "loft"),
                         evidence="The signal officer called them up")
        self.assert_blocked(Provision("levy", "cakes"), "shu")

    def test_watch_includes_recovery_and_obeys_other_bookings(self):
        c = self.c
        c.calendar.add("lesson", Routine("sky", "Teach knots", 11, 2, participants=("lin",)))
        self.assert_blocked(self.watch)
        c.calendar.cancel("lesson", 11, reason="School closed")
        replay = self.act(self.watch, "watch")
        duty = replay.forces.attending("lin")
        self.assertEqual((duty.place, duty.authority, duty.until, duty.recovery),
                         ("quay", "council", Fraction(9, 2), Fraction(3, 2)))
        c.advance(5)
        self.assertIsNone(c.forces.attending("lin"))
        self.assert_blocked(self.watch)
        c.advance(1)
        self.assertEqual(self.watch.blocked(c, "lin", "quay", frozenset()), "")
        c.endurance.injure("lin", "arm", Injury("Elbow", "Bruise", "Fall", "Cannot signal",
                           "Swelling", "Rest", "Tomorrow", ("Signal",)), evidence="Surgeon")
        self.assert_blocked(self.watch)

    def test_current_rules_but_no_assumed_votes_or_duplicate_pending_terms(self):
        c = self.c
        self.petition.validate(c, "lin", "quay")
        c.courts.procedure("council", "levy", ("ferries", "pilots"), by="lin",
                           reason="New compact")
        replay = self.act(self.petition, "flood")
        motion = replay.courts.motion("flood")
        self.assertTrue(self.petition.review)
        self.assertEqual((motion.by, motion.needed, motion.votes, motion.closed),
                         ("lin", 2, (), None))
        self.assertFalse(motion.passed)
        self.assert_blocked(self.petition)
        c.courts.close("flood", by="lin", reason="No quorum")
        self.assertEqual(self.petition.blocked(c, "lin", "quay", frozenset()), "")

    def test_authority_and_protection_are_live(self):
        c = self.c
        for action in (self.watch, self.petition, Provision("levy", "grain")):
            self.assert_blocked(action, protected=("lin",))
        with self.assertRaises(ValueError):
            self.petition.validate(c, "lin", "loft")
        c.institutions.leave("council", "lin", "founder", by="lin", reason="Retired")
        for action in (self.petition, self.watch):
            self.assert_blocked(action)

    def test_invalid_options_fail_before_registration(self):
        for option, change in ((self.issue, {"days": True}), (self.issue, {"reserve": -1}),
                               (self.issue, {"unit": ""}), (self.watch, {"duration": 0}),
                               (self.watch, {"recovery": False}), (self.petition, {"text": 1})):
            with self.subTest(change=change), self.assertRaises(ValueError):
                replace(option, **change)


if __name__ == "__main__":
    unittest.main()
