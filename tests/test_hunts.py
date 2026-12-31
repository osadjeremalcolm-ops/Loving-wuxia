"""XIII.14, 16 and 17. One animal, one life and very different witnesses."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia.bright_parasols import PARASOLS, bright_parasols, pull, roughen
from living_wuxia.chronicle import Chronicle
from living_wuxia.five_outlines import five_outlines, take_visitor
from living_wuxia.geography import Place
from living_wuxia.hunts import Bounty, Lure
from living_wuxia.interiors import Habitat
from living_wuxia.turning_stars import inward_turn, turning_stars


class Waters(unittest.TestCase):
    def replay(self, c):
        raw = c.dumps()
        copy = Chronicle.loads(raw)
        self.assertEqual(copy.dumps(), raw)
        return copy

    def refused(self, c, fn, *args, **kwargs):
        old = c.dumps()
        with self.assertRaises((ValueError, KeyError, TypeError)):
            fn(*args, **kwargs)
        self.assertEqual(c.dumps(), old)

    def test_observer_does_not_receive_the_hunters_identity(self):
        c = bright_parasols()
        self.assertEqual(c.hunts.sightings("hook")[0].witness, "pilot")
        self.assertNotIn("Fishhook", str(c.known("pilot")))
        self.assertFalse(c.known("weaver", "ripples"))
        self.refused(c, c.hunts.observe, "hook", "pilot", "reflections",
                     source="water", subject="ripples", sign="A flicker.")
        c.advance(20)
        second = c.hunts.observe("hook", "pilot", "sight", source="surface",
                                 subject="ripples", sign="The same shape again.")
        self.assertEqual(second.local, 20)
        self.assertEqual(len(c.hunts.living("reach")), 1)
        self.assertEqual(len(self.replay(c).known("pilot", "ripples")), 2)

    def test_one_breath_two_subjects_and_one_expenditure(self):
        c = bright_parasols()
        check = c.hunts.check("hook", "draw", PARASOLS)
        self.assertEqual(check.count, 2)
        self.assertEqual(c.reserves.get("hook", "pull").amount, 3)
        attack = pull(c)
        self.assertEqual(attack.lures, PARASOLS)
        self.assertIn("bruised arm", c.people.body("bride").conditions)
        self.assertNotIn("bruised arm", c.people.body("weaver").conditions)
        self.assertFalse(c.known("pilot", "impact"))
        self.assertEqual(self.replay(c).reserves.get("hook", "pull").amount, 0)
        self.refused(c, pull, c)

    def test_no_second_subject_duplicate_or_distant_reflection(self):
        c = bright_parasols()
        h = c.hunts
        self.refused(c, h.check, "hook", "draw", PARASOLS[:1])
        self.refused(c, h.check, "hook", "draw", PARASOLS[:1] * 2)
        folded = (PARASOLS[0], Lure("folded yellow silk", "bride", ("dark",)))
        self.refused(c, h.check, "hook", "draw", folded)
        self.refused(c, h.strike, "hook", "draw", PARASOLS, outcomes=("Nothing falls",))
        c.atlas.add_place("dock", Place("dark", "Dry dock"))
        c.atlas.locate("weaver", "dock", reason="Disembarked.")
        self.refused(c, h.check, "hook", "draw", PARASOLS)
        self.assertEqual(c.reserves.get("hook", "pull").amount, 3)

    def test_changes_to_the_surface_are_checked_at_release(self):
        c = bright_parasols()
        c.hunts.check("hook", "draw", PARASOLS)
        roughen(c)
        self.refused(c, pull, c)
        c.atlas.set_environment("oars", None, reason="The waves settle.")
        c.interiors.habitat("ford", Habitat(conditions=("mirror surface",)),
                            reason="The sun slips behind the last island.")
        self.refused(c, pull, c)
        self.assertEqual(self.replay(c).reserves.get("hook", "pull").amount, 3)

    def test_motive_and_eyes_can_each_remove_an_opportunity(self):
        c = bright_parasols()
        c.hunts.track("hook", "reach", "resident", habits=("boats",),
                      reason="A bird fell from the perch. Fishhook eats.")
        self.refused(c, pull, c)
        c.hunts.track("hook", "reach", "resident", seeking=True, reason="Fresh hunger.")
        c.people.change_form("hook", replace(c.people.body("hook"), traits=()),
                             reason="One eye closes after the hail.")
        self.refused(c, pull, c)
        self.assertEqual(len(self.replay(c).hunts.history("hook")), 3)

    def test_individual_method_changes_preserve_old_cost_and_outcome(self):
        c = bright_parasols()
        h = c.hunts
        old = h.check("hook", "draw", PARASOLS)
        new = replace(old, cost=Fraction(3, 2), action="A shorter sideways tug.")
        h.method("hook", "short", new)
        h.strike("hook", "short", PARASOLS, outcomes=("Retained.", "Retained."))
        h.method("hook", "short", old)
        self.refused(c, h.check, "hook", "short", PARASOLS)
        self.assertEqual(self.replay(c).hunts.strikes("hook")[0].method.cost, Fraction(3, 2))

    def test_a_paid_visitor_does_not_remove_the_boat_hunter(self):
        c = five_outlines()
        h = c.hunts
        self.assertEqual(len(h.living("reach", species="jaw", maturity="adult")), 5)
        take_visitor(c)
        self.assertEqual(c.markets.balance("hunter"), 0)
        c = self.replay(c)
        h = c.hunts
        h.pay("levy", "thread", judgement="The white beads match the plate on the table.")
        self.assertEqual(c.markets.balance("hunter"), 80)
        self.assertEqual(c.markets.balance("court"), 320)
        self.assertEqual(len(h.living("reach")), 4)
        self.assertEqual(len(h.living("reach", tenure="resident")), 3)
        self.assertEqual(h.living("reach", habit="boats", present=True), {"hook"})
        self.refused(c, h.pay, "levy", "thread", judgement="Same plate again.")
        self.assertEqual(len(self.replay(c).known("pilot", "outlines")), 5)

    def test_a_seasonal_departure_and_dormancy_are_distinct_from_death(self):
        c = five_outlines()
        h = c.hunts
        c.atlas.locate("basket", "sound", reason="Autumn has ended.")
        c.people.set_state("dice", "dormant", reason="An early frost.")
        self.assertEqual(h.living("reach", tenure="visitor"), {"basket", "thread"})
        self.assertEqual(h.living("reach", tenure="visitor", present=True), {"thread"})
        self.assertIn("dice", h.living("reach", present=True))
        self.refused(c, h.track, "basket", "reach", "visitor", reason="Rumour.")
        self.refused(c, h.collect, "basket", "hunter", evidence="An old sketch.")
        c.atlas.locate("basket", "ford", reason="The new autumn.")
        self.assertEqual(len(self.replay(c).hunts.living("reach", present=True)), 5)

    def test_ending_an_actual_threat_prevents_a_ghost_attack(self):
        c = five_outlines()
        c.souls.trace("gleam", "hook", basis="A flash behind the left eye.")
        c.souls.die("gleam", cause="A resolved hunt.", remains="A hooked plate.",
                    continuation="A last glimmer.")
        c.hunts.collect("hook", "hunter", evidence="The plate.")
        self.assertEqual(c.souls.get("gleam").state, "departed")
        self.assertFalse(c.hunts.living("reach", habit="boats"))
        self.refused(c, c.hunts.check, "hook", "draw", PARASOLS)
        self.assertEqual(self.replay(c).hunts.trophy("hook").tenure, "resident")

    def test_proof_needs_actual_custody_and_cannot_be_repeated(self):
        c = five_outlines()
        self.refused(c, c.hunts.collect, "thread", "hunter", evidence="A drawing.")
        c.people.set_state("thread", "ended", reason="Death at the mouth.")
        c.advance(100)
        self.refused(c, c.hunts.collect, "thread", "hunter", evidence="Unknown remains.")
        c = five_outlines()
        take_visitor(c)
        self.refused(c, c.hunts.collect, "thread", "pilot", evidence="A second claim.")

    def test_a_precise_notice_or_empty_purse_can_leave_a_proof_unpaid(self):
        c = five_outlines()
        h = c.hunts
        for key, notice in (
            ("name", replace(h.notice("levy"), individual="hook")),
            ("tenure", replace(h.notice("levy"), tenure="resident")),
            ("away", replace(h.notice("levy"), area="sound")),
            ("funds", Bounty("guild", "reach", "jaw", 10, "Verified plate")),
        ):
            h.post(key, notice)
        take_visitor(c)
        for key in ("name", "tenure", "away", "funds"):
            self.refused(c, h.pay, key, "thread", judgement="Attempt")
        self.assertIsNone(h.trophy("thread").paid)
        c.markets.fund("guild", 10, "The late boat arrives.")
        h.pay("funds", "thread", judgement="Accepted.")
        self.refused(c, h.pay, "levy", "thread", judgement="Another fund.")
        self.assertEqual(self.replay(c).markets.balance("hunter"), 10)

    def test_altered_release_or_payment_is_rejected_on_load(self):
        c = bright_parasols()
        pull(c)
        data = json.loads(c.dumps())
        event = next(e for e in data["events"] if e[:2] == ["hunt", "strike"])
        event[4][0]["cues"] = []
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        c = five_outlines()
        take_visitor(c)
        c.hunts.pay("levy", "thread", judgement="Verified.")
        data = json.loads(c.dumps())
        data["events"].append(data["events"][-1])
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_the_ferry_jaw_does_not_gain_the_elders_world(self):
        c = bright_parasols()
        with self.assertRaises(KeyError):
            c.progression.get("hook")
        c = turning_stars()
        self.assertEqual(c.progression.get("old").rank, 8)
        self.assertEqual(c.interiors.get("undersky").host, "old")
        self.assertTrue(inward_turn(c).success)
        self.assertEqual((c.reading("undersky"), c.reading("dark")), (60, 5))
        self.assertTrue(c.known("examiner", "eye"))
        self.assertNotIn("harbour", str(c.known("examiner")))
        self.assertFalse(c.known("old", "sky"))
        self.assertFalse(c.known("navigator", "court"))
        self.refused(c, inward_turn, c)
        self.assertEqual(len(self.replay(c).discoveries.trials("drift")), 1)

    def test_the_navigator_needs_the_sky(self):
        c = turning_stars()
        c.interiors.habitat("observatory", Habitat(), reason="Mist swallows the tower.")
        self.refused(c, inward_turn, c)
        self.assertEqual(c.now, 0)

    def test_a_plate_recovered_later_is_still_only_one_proof(self):
        c = five_outlines()
        c.people.set_state("thread", "ended", reason="The jaw falls beneath the slipway.")
        c.hunts.leave("thread", condition="White beads on a trapped plate",
                      claims="Return the eyes to the shoal.", life=60)
        c.advance(55)
        c = self.replay(c)
        c.hunts.collect("thread", "hunter", evidence="The river drops below the plate.")
        self.refused(c, c.hunts.collect, "thread", "pilot", evidence="Another claim")
        c.hunts.pay("levy", "thread", judgement="The clerk accepts the beads.")
        self.assertEqual(self.replay(c).markets.balance("hunter"), 80)

    def test_remains_can_be_taken_by_kin_or_lost_with_the_tide(self):
        for claimed in (False, True):
            c = five_outlines()
            c.people.set_state("thread", "ended", reason="The last hunt.")
            c.hunts.leave("thread", condition="Beads", claims="The brood", life=5)
            if claimed:
                c.hunts.lose("thread", reason="The brood takes the plate.")
            else:
                c.change_rate("dark", 2, "Rising season")
                c.advance(Fraction(5, 2))
            c = self.replay(c)
            self.refused(c, c.hunts.collect, "thread", "hunter", evidence="Too late")
            self.assertEqual(c.markets.balance("hunter"), 0)
