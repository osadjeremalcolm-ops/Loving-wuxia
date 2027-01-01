"""One crop for gatherers, grazers and buyers. One burden for the hands that repair it."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia import (Beast, Body, Chronicle, Crop, Ecology, Injury, Market, Person,
                          Place, Route, Routine, Species, Store, TreasureSource)
from living_wuxia.background import Ambition, Haul, SeekGoods, Shop, StockStall
from living_wuxia.background_gathering import EatShare, Forage, ReadSign, RestoreHabitat
from living_wuxia.ecology import Disturbance
from living_wuxia.personality import Goal, Temperament


class GatheringTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("isle", 2, reading=100)
        for place in ("reed", "village"):
            c.atlas.add_place(place, Place("isle", place.title()))
        for who in ("mei", "lin", "pc", "ox", "yu"):
            body = (Body("Ox", senses=("smell",)) if who == "ox"
                    else Body("Human", senses=("sight", "smell")))
            c.people.add_person(who, Person(who.title()), body,
                                place="village" if who == "yu" else "reed")
        c.beasts.describe("gold", Species("Gold ox", "Reed fruit", "Scent", "Hooves", "Shade",
                                          "Spring", "Imitation", "Warmth"))
        c.beasts.identify("ox", Beast("gold", "Calf", "Clever", "Shy", "Lost", "Eat", "Men"))
        c.wilds.add("pool", Ecology("reed", "Spring", "Run", "Silt"))
        c.wilds.add("bed", Ecology("reed", "Reeds", "Catch mud", "Fruit", ("pool",)))
        c.wilds.register("fruit", TreasureSource("bed", "pod", "Old planting", "Summer",
                         "Wild light", "Keep cool", "Temple tithe"), renewal=10)
        c.wilds.season("fruit", "Gold", 6, evidence="Counted in the morning")
        self.pick = Forage("fruit", "Gold", 4, 3, "Lift the husk", "Basket",
                           weight=Fraction(3, 2), shelf_life=12, threshold=2,
                           sign="Split stems expose the mud.")
        self.lot = "activity/pick/1"
        self.sign = ReadSign("bed", self.lot)
        self.restore = RestoreHabitat("bed", self.lot, 3, "Bind the stems", stock="twine", quantity=2)
        self.twine = Crop("Twine", "coil", "reed", "lin", 1, 3, "Lin", "Lin", "Lin",
                          "Tax paid", "Spun hemp")
        c.harvest.reap("twine", self.twine)

    def plan(self, key, at, who, action, *, place="reed", **kwargs):
        self.c.background.plan(key, Ambition(who, place, key, (action,)), first=100 + at,
                               reason="Keep fruit for the night market", **kwargs)

    def begin(self, end=20):
        self.c.intervals.begin("day", "pc", 100 + end, activity="Rest", limits="Stay",
                               interrupt_for="Visitors")

    def reload(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def test_grader_respects_keep_floor_and_a_smaller_alternative(self):
        c = self.c
        smaller = replace(self.pick, quantity=3, keep=3)
        c.background.plan("pick", Ambition("mei", "reed", "Keep seed",
                          (replace(self.pick, keep=3), smaller)), first=103, reason="Next year")
        self.begin(6)
        c.background.run()
        c = self.reload()
        self.assertEqual(c.background.history("pick")[0].choice.index, 1)
        self.assertEqual(c.wilds.history("fruit")[-1].available("Gold"), 3)
        self.assertEqual(c.harvest.available(self.lot), 3)
        crop = c.harvest.crop(self.lot)
        self.assertEqual((crop.owner, crop.owed, crop.weight), ("mei", "Temple tithe", Fraction(3, 2)))
        self.assertEqual(c.wilds._changed["fruit"], 103)
        self.assertFalse(c.wilds.active("bed"))
        self.assertTrue(c.calendar.busy("mei", "isle", 100, 103))

    def test_hand_and_muzzle_compete_for_one_grade_without_double_counting(self):
        c = self.c
        self.plan("pick", 3, "mei", self.pick)
        self.plan("graze", 3, "ox", replace(self.pick, method="Crop pods", remains="Mouth"))
        self.plan("eat", 4, "ox", EatShare("activity/graze/1", "Gold", 3, keep=1))
        self.begin(6)
        before = c.dumps()
        self.assertIsNotNone(c.background.preview("pick"))
        self.assertEqual(before, c.dumps())
        self.assertIn("wild/fruit", c.background.run().disputed)
        c.background.act("graze", reason="The calf reached the reeds first.")
        c.background.run()
        c = self.reload()
        season = c.wilds.history("fruit")[-1]
        self.assertEqual(season.gathered, ("activity/graze/1",))
        balance = c.harvest.balance("activity/graze/1")
        self.assertEqual((balance.used, balance.fresh, season.available("Gold")), (3, 1, 2))
        self.assertEqual(c.wilds.active("bed"), ("activity/graze/1",))
        self.assertFalse(c.known("pc"))

    def test_wild_weight_and_expiry_follow_a_real_freight_load(self):
        c = self.c
        c.atlas.add_route("boat", Route("reed", "village", duration=5, capacity=7))
        c.atlas.set_budget("mei", "walk", 5, reason="A crossing")
        self.plan("pick", 3, "mei", self.pick)
        self.begin(10)
        c.background.run(limit=1)
        self.plan("haul", 8, "mei", Haul("boat", "village", 5, stock=self.lot,
                  crop=self.lot, quantity=4, loss=1))
        c.background.run()
        c = self.reload()
        lot = c.harvest.lot("activity/haul/1")
        self.assertEqual((lot.quantity, lot.place, lot.expires), (3, "village", 115))
        self.assertEqual(c.harvest.balance(self.lot).lost, 1)
        self.assertEqual(c.wilds.history("fruit")[-1].available("Gold"), 2)

    def test_fruit_becomes_paid_stock_and_only_its_new_holder_can_eat_it(self):
        c = self.c
        c.commerce.open("fruit", Market("reed", "Gold", "pod", 5, 3, 8, 1, 1), source="Spring")
        c.commerce.stall("mat", "fruit", "mei", terms="Per pod")
        c.markets.fund("lin", 10, "Savings")
        self.plan("pick", 3, "mei", self.pick)
        self.plan("lay", 4, "mei", StockStall("mat", self.lot))
        self.plan("offer", 5, "lin", SeekGoods("fruit", 2, 5, 10))
        self.plan("buy", 6, "lin", Shop("fruit"))
        self.plan("take", 7, "mei", EatShare("activity/buy/1", "Gold", 1))
        self.plan("dine", 8, "lin", EatShare("activity/buy/1", "Gold", 1))
        self.begin(9)
        c.background.run()
        c = self.reload()
        self.assertEqual((c.markets.balance("mei"), c.markets.balance("lin")), (10, 0))
        self.assertEqual(c.harvest.available("activity/buy/1"), 1)
        self.assertEqual(c.harvest.balance(self.lot).used, 1)

    def test_cut_observe_restore_and_wait_for_an_entire_new_season(self):
        c = self.c
        self.plan("pick", 3, "mei", replace(self.pick, quantity=6))
        self.plan("read", 4, "lin", self.sign)
        self.plan("early", 6, "lin", self.restore)
        self.plan("work", 7, "lin", self.restore)
        self.begin(16)
        c.background.run(limit=3)
        self.assertEqual(c.wilds.active("bed"), (self.lot,))
        self.assertEqual(c.harvest.available("twine"), 3)
        report, = c.known("lin", "habitat/bed")
        self.assertEqual((report.statement, report.source), (self.pick.sign, self.lot))
        self.assertFalse(c.known("pc"))
        self.assertFalse(c.known("mei"))
        c = self.reload()
        c.background.run()
        self.assertEqual(c.wilds.pressure(self.lot).local_end, 107)
        self.assertEqual(c.harvest.available("twine"), 1)
        self.assertFalse(c.wilds.active("bed"))
        with self.assertRaises(ValueError):
            c.wilds.season("fruit", "Gold", 5, evidence="Still healing")
        c.intervals.end("Camp")
        c.advance(Fraction(1, 2))
        c.wilds.season("fruit", "Gold", 5, evidence="The next pods open")
        self.assertEqual(self.reload().wilds._changed["fruit"], 117)

    def test_reading_one_sign_does_not_explain_the_whole_chain(self):
        c = self.c
        c.wilds.disturb("bank", "pool", "Diversion", "Silt")
        c.wilds.disturb("dust", "bed", "Less water", "Dust in the air", delay=4, via="bank")
        self.plan("early", 4, "lin", ReadSign("bed", "dust"))
        self.plan("look", 5, "ox", ReadSign("bed", "dust"))
        self.plan("smell", 6, "ox", ReadSign("bed", "dust", sense="smell"))
        self.begin()
        c.background.run()
        self.assertFalse(c.known("lin"))
        self.assertEqual(len(c.known("ox")), 1)
        notice = self.reload().known("ox")[0]
        self.assertEqual(notice.statement, "Dust in the air")
        self.assertNotIn("Diversion", str(notice))

    def test_interrupted_work_cannot_use_others_stock_or_restore_a_different_pressure(self):
        c = self.c
        self.plan("pick", 3, "mei", self.pick)
        self.plan("see", 4, "lin", self.sign)
        self.plan("steal", 7, "lin", replace(self.restore, stock=self.lot))
        self.plan("wrong", 8, "lin", replace(self.restore, pressure="other"))
        self.plan("work", 9, "lin", self.restore)
        self.begin()
        c.background.run(limit=2)
        c.calendar.add("lecture", Routine("isle", "Lecture", 106, 1, participants=("lin",)))
        c.background.run()
        self.assertEqual(c.wilds.active("bed"), (self.lot,))
        self.assertEqual(c.harvest.available("twine"), 3)
        self.assertEqual(self.reload().harvest.balance(self.lot).used, 0)

    def test_a_correction_or_absent_report_prevents_unsupported_repair(self):
        c = self.c
        self.plan("pick", 3, "mei", self.pick)
        self.plan("see", 4, "lin", self.sign)
        self.plan("work", 7, "lin", self.restore)
        c.personality.set("ox", Temperament(("nest",)), reason="Find shade")
        c.personality.pursue("help", "ox", "reed", (
            Goal("Repair", "nest", (replace(self.restore, stock="", quantity=0),)),),
            first=108, reason="Help repair the bed")
        self.begin()
        c.background.run(limit=2)
        c.tell("lin", "habitat/bed", "Elder", "Mistaken identification")
        c.background.run()
        self.assertEqual(self.reload().wilds.active("bed"), (self.lot,))
        self.assertFalse(c.personality.memory("ox", "Repair", "setback"))

    def test_no_backdated_picking_on_a_grade_that_just_matured(self):
        c = self.c
        self.plan("pick", 3, "mei", replace(self.pick, grade="Ripe"), period=2, through=105)
        c.wilds.disturb("mist", "pool", "Dawn", "Dew")
        self.plan("wait", 2, "lin", ReadSign("pool", "mist"))
        self.begin(7)
        c.background.run(limit=1)
        c.wilds.change("fruit", "Gold", 4, into="Ripe", reason="Second dawn")
        c.background.run()
        c = self.reload()
        self.assertIsNone(c.background.history("pick")[0].choice.action)
        self.assertEqual(c.wilds.history("fruit")[-1].gathered, ("activity/pick/2",))
        self.assertEqual(c.wilds._grade_since["fruit", "Ripe"], 102)
        self.assertEqual(c.wilds._changed["fruit"], 105)

    def test_strict_shelf_life_and_minimum_access_time(self):
        c = self.c
        self.plan("pick", 3, "mei", self.pick)
        self.plan("early", 4, "mei", EatShare(self.lot, "Gold", 1, 2))
        self.plan("reserve", 5, "mei", EatShare(self.lot, "Gold", 3, keep=2))
        self.plan("wrong", 6, "mei", EatShare(self.lot, "Silver", 1))
        self.plan("eat", 7, "mei", EatShare(self.lot, "Gold", 2))
        self.plan("late", 15, "mei", EatShare(self.lot, "Gold", 1))
        self.begin()
        c.background.run()
        balance = self.reload().harvest.balance(self.lot)
        self.assertEqual((balance.spoiled, balance.used), (2, 2))

    def test_locked_materials_must_be_free_for_the_entire_repair(self):
        c = self.c
        store = Store("reed", "Cool", locked=False)
        c.harvest.set_store("shed", store, reason="Cool")
        c.harvest.stow("twine", "shed", reason="Hang up")
        c.harvest.set_store("shed", replace(store, locked=True), reason="Lock")
        self.plan("pick", 3, "mei", self.pick)
        self.plan("see", 4, "lin", self.sign)
        self.plan("wait", 6, "mei", EatShare(self.lot, "Gold", 1))
        self.plan("work", 7, "lin", self.restore, period=2, through=109)
        self.begin()
        c.background.run(limit=3)
        c.harvest.set_store("shed", store, reason="Unlock")
        c.background.run()
        self.assertIsNone(c.background.history("work")[0].choice.action)
        self.assertEqual(self.reload().wilds.pressure(self.lot).local_end, 109)

    def test_protection_location_and_injury_are_live_checks(self):
        c = self.c
        self.plan("pick", 3, "mei", self.pick)
        self.plan("try", 4, "lin", self.pick)
        self.plan("far", 5, "yu", self.pick)
        c.background.protect("mei")
        c.endurance.injure("lin", "hand", Injury("Hand", "Burn", "Fire", "Grip",
                           "Pain", "Water", "Dawn", ("forage",)), evidence="Burnt hand")
        self.begin()
        c.background.run()
        self.assertFalse(self.reload().wilds.history("fruit")[-1].gathered)

    def test_repair_claims_the_road_and_lifts_only_its_own_closure(self):
        c = self.c
        c.atlas.add_route("path", Route("reed", "village", duration=3))
        c.ecology.schedule("flood", Disturbance("bed", "Water", routes=("path",), closed=True),
                           first=101, reason="River overflow")
        c.wilds.disturb("wind", "bed", "Gale", "Bent stalks")
        flood = "activity/flood/1"
        self.plan("see", 2, "lin", ReadSign("bed", flood))
        self.plan("work", 5, "lin", replace(self.restore, pressure=flood, method="Mend sluice"))
        self.begin(6)
        c.background.run(limit=2)
        self.assertIn("route/path", c.background.preview("work").claims)
        self.assertIn(f"weather/{flood}", c.atlas._effects)
        c.background.run()
        c = self.reload()
        self.assertNotIn(f"weather/{flood}", c.atlas._effects)
        self.assertEqual(c.wilds.active("bed"), ("wind",))

    def test_caretaker_cannot_use_the_players_goods_or_observe_for_them(self):
        c = self.c
        c.harvest.reap("food", replace(self.twine, holder="pc", name="Gold", owner="pc"))
        c.wilds.disturb("rain", "bed", "Rain", "Drops")
        self.plan("see", 1, "lin", ReadSign("bed", "rain"))
        self.plan("read", 2, "pc", ReadSign("bed", "rain"))
        self.plan("eat", 3, "lin", EatShare("food", "Gold", 1))
        self.plan("work", 5, "lin", replace(self.restore, pressure="rain", stock="food"))
        self.begin(6)
        c.background.run()
        c = self.reload()
        self.assertFalse(c.known("pc"))
        self.assertEqual(c.harvest.available("food"), 3)
        self.assertEqual(c.wilds.active("bed"), ("rain",))

    def test_weighted_and_existing_manual_gatherings_support_replay(self):
        c = self.c
        c.wilds.gather("fruit", "Gold", "one", 1, collector="lin", method="Pick",
                       owner="lin", remains="Sack")
        original = json.loads(c.dumps())
        self.assertEqual(original["events"][-1][0], "wild")
        self.assertEqual(len(original["events"][-1]), 11)
        c = self.reload()
        c.wilds.gather("fruit", "Gold", "two", 1, collector="lin", method="Pick",
                       owner="lin", remains="Box", weight=Fraction(1, 3))
        self.assertEqual(self.reload().harvest.crop("two").weight, Fraction(1, 3))
        data = json.loads(c.dumps())
        self.assertEqual(data["events"][-1][0], "wild_weight")
        data["format"] = "lw-34"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        data["events"][-1][0] = "wild"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_bad_plan_inputs_or_changed_outcomes_cannot_be_committed(self):
        c = self.c
        raw = c.dumps()
        for call in (lambda: replace(self.pick, quantity=0),
                     lambda: replace(self.pick, minutes=True),
                     lambda: replace(self.pick, weight=0),
                     lambda: replace(self.pick, sign=""),
                     lambda: replace(self.restore, quantity=0),
                     lambda: self.plan("elsewhere", 1, "yu", self.pick, place="village")):
            with self.assertRaises(ValueError):
                call()
        self.assertEqual(c.dumps(), raw)
        self.plan("pick", 3, "mei", self.pick)
        self.begin()
        c.background.run()
        data = json.loads(c.dumps())
        row = next(e for e in data["events"] if e[1:3] == ["act", "pick"])
        next(e for e in row[-1] if e[0] == "wild_weight")[-1] = "6"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
