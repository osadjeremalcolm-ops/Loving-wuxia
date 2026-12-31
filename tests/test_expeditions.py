"""The pilot's clock, the guides' movements and the cook's portions."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.crane_tide import crane_tide, listen
from living_wuxia.expeditions import Manifest, Traveller
from living_wuxia.geography import Route
from living_wuxia.harvest import Store
from living_wuxia.mist_rations import CREW, GUESTS, arrive, invite, mist_rations
from living_wuxia.reed_quarry import GUIDES, evacuate, handover, reed_quarry
from living_wuxia.wedding_bark import deliver, part, wedding_bark


class ExpeditionsTest(unittest.TestCase):
    def resume(self, c):
        saved = c.dumps()
        resumed = Chronicle.loads(saved)
        self.assertEqual(saved, resumed.dumps())
        return resumed

    def refused(self, c, fn, *args, **kwargs):
        saved = c.dumps()
        with self.assertRaises((KeyError, TypeError, ValueError)):
            fn(*args, **kwargs)
        self.assertEqual(saved, c.dumps())

    def test_space_and_carrying(self):
        c = reed_quarry()
        e = c.expeditions
        self.assertEqual(c.reading("pit"), 720)
        load = Manifest("homeward", ("pilot",), ("cutter",))
        self.assertEqual(e.preview("reed", load).load, 3)
        crowded = replace(load, passengers=("cutter", "aunt"))
        self.assertIsNone(e.preview("reed", crowded))
        self.refused(c, e.cross, "reed", crowded, reason="Another stretcher.")
        self.refused(c, e.cross, "reed", Manifest("climb", ("cutter",)), reason="He walks.")
        self.refused(c, e.cross, "reed", Manifest("homeward", ("niece",)), reason="Borrow it.")
        self.assertEqual(e.landing("skiff"), "low")
        self.assertEqual(set(e.at("reed", "low")), set(GUIDES + ("pilot", "cutter")))

    def test_quarry_no_interruption(self):
        c = reed_quarry()
        evacuate(c, climb=False)
        self.assertEqual(c.reading("pit"), 740)
        handover(c)
        self.assertEqual(c.reading("pit"), 750)
        self.refused(c, handover, c)
        e = self.resume(c).expeditions
        trip = e.preview("reed", Manifest("out", ("pilot",)))
        self.assertEqual(trip.leg.arrival, 770)
        c = self.resume(c)
        c.expeditions.cross("reed", Manifest("out", ("pilot",)), reason="The flood held off.")
        c.expeditions.cross("reed", Manifest("homeward", ("pilot",), GUIDES),
                            reason="Guides board in calm water.")
        self.assertEqual(c.reading("pit"), 790)
        self.assertEqual(self.resume(c).expeditions.landing("skiff"), "home")

    def test_independent_timelines_on_changed_clock(self):
        c = reed_quarry()
        c.change_rate("pit", 3, reason="Fold the quarry clock.")
        pilot, climb = evacuate(c, climb=True)
        self.assertEqual((climb.arrival, pilot.arrival), (Fraction(70, 3), Fraction(80, 3)))
        self.assertEqual(c.reading("pit"), 740)
        self.assertEqual(c.expeditions.passages("reed")[-2:], (climb, pilot))
        self.assertEqual(c.expeditions.at("reed", "shelf"), GUIDES)
        self.assertFalse(c.known("pilot", "song"))
        handover(c)
        self.assertEqual(c.now, 30)
        c.expeditions.cross("reed", Manifest("out", ("pilot",)), reason="Go to the old landing.")
        self.refused(c, c.expeditions.cross, "reed", Manifest("homeward", ("pilot",), GUIDES),
                     reason="The boat cannot reach the shelf.")
        self.assertEqual(self.resume(c).expeditions.at("reed", "low"), ("pilot",))

    def test_other_landing_requires_actual_agreement_in_the_fiction(self):
        c = reed_quarry()
        evacuate(c, climb=True)
        handover(c)
        winch = Manifest("winch", GUIDES)
        self.assertIsNone(c.expeditions.preview("reed", winch))
        c.expeditions.cross("reed", Manifest("hookward", ("pilot",)),
                            replace(winch, tags=("brake released",)),
                            reason="Bai frees the brake while Tao rows.")
        self.assertEqual(c.reading("pit"), 770)
        self.assertEqual(set(c.expeditions.at("reed", "hook")), {"aunt", "niece", "pilot"})
        c.expeditions.cross("reed", Manifest("from-hook", ("pilot",), GUIDES),
                            reason="Load at the winch instead.")
        self.assertEqual(self.resume(c).reading("pit"), 790)

    def test_the_same_skiff_cannot_leave_twice(self):
        c = reed_quarry()
        evacuate(c, climb=True)
        handover(c)
        c.atlas.locate("pilot", "low", reason="Cross alone on a borrowed rope.")
        self.refused(c, c.expeditions.cross, "reed", Manifest("homeward", ("pilot",)),
                     reason="Missing craft")
        self.assertEqual(c.expeditions.landing("skiff"), "home")

    def test_shared_time_and_no_double_spending(self):
        c = reed_quarry()
        c.atlas.set_budget("pilot", "row", 21, reason="A short rest")
        c.atlas.set_budget("cutter", "row", 0, reason="Cannot row")
        c.atlas.set_budget("aunt", "walk", 9, reason="Tired")
        self.refused(c, evacuate, c, climb=True)
        self.assertEqual(c.atlas.budgets("pilot")["row"], 21)
        c.atlas.set_budget("aunt", "walk", 12, reason="A walking stick")
        evacuate(c, climb=True)
        c = self.resume(c)
        self.assertEqual(c.atlas.budgets("pilot")["row"], 1)
        self.assertEqual(c.atlas.budgets("aunt")["walk"], 2)
        self.assertEqual(c.atlas.budgets("cutter")["row"], 0)

    def test_prevent_clones_and_duplicate_routes(self):
        c = reed_quarry()
        with self.assertRaises(ValueError):
            Manifest("homeward", ("pilot",), ("pilot",))
        self.refused(c, c.expeditions.cross, "reed", Manifest("climb", ("aunt",)),
                     Manifest("climb", ("niece",)), reason="Use one manifest.")
        self.refused(c, c.expeditions.cross, "reed", Manifest("climb", ("aunt",)),
                     Manifest("homeward", ("pilot",), ("aunt",)), reason="One guide twice.")

    def test_actual_stores_go_with_holder(self):
        c = mist_rations()
        e = c.expeditions
        self.assertEqual(e.provisions("ice", "cakes", CREW).days, 4)
        self.assertEqual(e.preview("ice", Manifest("east", CREW, packs=("cakes",))).load, 8)
        arrive(c)
        self.assertEqual(c.harvest.lot("cakes").place, "weir")
        self.assertEqual(c.harvest.balance("cakes").used, 12)
        self.assertEqual(e.provisions("ice", "cakes", CREW).days, 2)
        invite(c)
        self.assertEqual(e.provisions("ice", "cakes", CREW + GUESTS).days, Fraction(3, 2))
        self.refused(c, e.issue, "ice", "cakes", CREW + GUESTS, 2, reason="Too many")
        e.issue("ice", "cakes", CREW + GUESTS, Fraction(3, 2), reason="Three meals apiece")
        c = self.resume(c)
        self.assertEqual(c.harvest.balance("cakes").used, 24)
        self.assertEqual(c.harvest.available("cakes"), 0)

    def test_different_needs(self):
        c = mist_rations()
        arrive(c)
        invite(c, mist=True)
        e = c.expeditions
        self.assertEqual(e.provisions("ice", "cakes", CREW + GUESTS).days, 2)
        self.assertIsNone(e.provisions("ice", "cakes", GUESTS).days)
        self.refused(c, e.issue, "ice", "cakes", GUESTS, 1, reason="No demand.")
        e.issue("ice", "cakes", CREW + GUESTS, 2, reason="Full return issue.")
        e.cross("ice", Manifest("west", CREW + GUESTS), reason="Along the cloud.")
        self.assertEqual(len(self.resume(c).expeditions.at("ice", "post")), 8)

    def test_illegal_load_and_supply(self):
        c = mist_rations()
        e = c.expeditions
        self.refused(c, e.issue, "ice", "cakes", ("porter", "porter"), 1, reason="Duplicate")
        self.refused(c, e.issue, "ice", "cakes", ("porter",), Fraction(1, 2), reason="Split")
        self.refused(c, e.issue, "ice", "cakes", CREW, True, reason="Flag")
        self.refused(c, e.cross, "ice", Manifest("east", ("rope",), packs=("cakes",)),
                     reason="Another person's lunch")
        c.harvest.set_store("cellar", Store("post", "Cool"), reason="Safe storage")
        c.harvest.stow("cakes", "cellar", reason="Leave the sack.")
        self.refused(c, arrive, c)
        c.harvest.set_store("cellar", Store("post", "Cool", locked=True), reason="Locked")
        self.assertEqual(e.provisions("ice", "cakes", CREW).units, 0)
        self.refused(c, e.issue, "ice", "cakes", CREW, 1, reason="No key")

    def test_exact_schedule_and_route_access(self):
        c = crane_tide()
        ridge = Manifest("ridge", ("visitor",))
        self.assertIsNone(c.expeditions.preview("gong", ridge))
        self.assertEqual(listen(c).leg.departure, 1810)
        self.assertEqual(c.expeditions.results("gong", "visitor")[0][0], 31)
        c.expeditions.cross("gong", replace(ridge, tags=("ridge key",)), reason="A loan.")
        self.assertEqual(self.resume(c).reading("marsh"), 1160)

    def test_unread_packet_and_reunion(self):
        c = wedding_bark()
        part(c)
        self.assertEqual(c.now, 75)
        self.assertFalse(c.known("host", "bark"))
        self.assertFalse(c.known("leader", "bark"))
        c = self.resume(c)
        deliver(c)
        self.assertTrue(c.known("host", "bark"))
        self.assertFalse(c.known("leader", "bark"))
        self.assertEqual(c.now, 125)
        self.assertEqual(self.resume(c).expeditions.at("tree", "court"), ("scholar", "leader"))

    def test_withdrawal_before_and_after_the_fork(self):
        c = wedding_bark()
        c.social.answer("help", "leader", "withdraw")
        self.refused(c, part, c)
        self.assertFalse(c.expeditions.passages("tree"))
        c.social.answer("help", "leader", "accept")
        part(c)
        c.social.answer("help", "scholar", "withdraw")
        self.refused(c, deliver, c)
        self.assertFalse(self.resume(c).known("host", "bark"))

    def test_distance_and_budget(self):
        c = crane_tide()
        c.atlas.add_route("wind", Route("temple", "village", mode="flight", distance=20))
        m = Manifest("wind", ("visitor",), speed=40)
        c.atlas.set_budget("visitor", "flight", 30, reason="One breath")
        c.expeditions.cross("gong", m, reason="The sky clears.")
        self.assertEqual(self.resume(c).atlas.budgets("visitor")["flight"], 0)

    def test_forged_record_cannot_pass(self):
        c = reed_quarry()
        data = json.loads(c.dumps())
        groups = next(event[3] for event in data["events"]
                      if event[:2] == ["expedition", "cross"])
        groups.append(False)
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_invalid_entries(self):
        c = mist_rations()
        for invalid in (True, 0, -1):
            with self.assertRaises((ValueError, TypeError)):
                Traveller("Learn", "One crossing", load=invalid)
        self.refused(c, c.expeditions.join, "ice", "left", Traveller(
            "Learn", "One crossing", agreement="nobody"))


    def test_new_weather_changes_a_share_without_rewriting_the_old_trip(self):
        c = mist_rations()
        arrive(c)
        invite(c, mist=True)
        e = c.expeditions
        old = e.traveller("ice", "left")
        e.revise("ice", "left", replace(old, share=1), reason="Rain loses the mist bowl.")
        e = self.resume(c).expeditions
        self.assertEqual(e.history("ice", "left")[0][1].share, 0)
        self.assertEqual(e.provisions("ice", "cakes", CREW + GUESTS).days, Fraction(12, 7))

    def test_spoilage_while_moving_and_no_implicit_cargo(self):
        from living_wuxia.harvest import Crop

        c = mist_rations()
        c.harvest.reap("curds", Crop("Fresh curds", "daily portion", "post", "porter",
                                     2, 1, "Smith", "Dairy", "Shi", "None", "Ladle",
                                     weight=1, shelf_life=30))
        c.expeditions.cross("ice", Manifest("east", CREW, packs=("curds",)),
                            reason="The dairy sends samples.")
        c = self.resume(c)
        self.assertTrue(c.harvest.spoiled("curds"))
        self.assertEqual(c.harvest.balance("curds").spoiled, 2)
        self.assertEqual(c.harvest.lot("cakes").place, "post")
        self.assertEqual(c.harvest.available("cakes"), 0)
