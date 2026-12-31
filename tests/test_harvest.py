"""Custody, mixed stores, clocks and shared passage limits."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia import Body, Chronicle, Passage, Person, Place, Service
from living_wuxia.gates import Gate
from living_wuxia.harvest import Crop, CropBalance, Store


class HarvestTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("hill", rate=3, reading=100)
        c.add_world("sea", rate=2, reading=10)
        for world, site in (("hill", "beds"), ("hill", "hut"), ("sea", "shore"), ("sea", "boat")):
            c.atlas.add_place(site, Place(world, site))
        for who, site in (("yao", "beds"), ("lei", "beds"), ("wei", "shore"), ("mo", "shore")):
            c.people.add_person(who, Person(who), Body("Human"), place=site)
        c.link("lift", Passage("hill", "sea", period=20, opening_duration=8,
                               transit_duration=Fraction(3, 2)))
        c.gates.open("lift", Gate("beds", "shore", ("cargo",), capacity=4, unit="jar"),
                     reason="Four hooks")
        self.crop = Crop("Plums", "jar", "beds", "yao", 3, 4, "Yao", "Lei",
                         "The temple", "One jar to Lei", "Yao has the key",
                         shelf_life=24, weight=Fraction(3, 2), sensitive_to=("dreams",))
        self.h = c.harvest
        self.h.reap("plums", self.crop)

    def assertRejected(self, action, *args, **kwargs):
        before = self.c.dumps()
        with self.assertRaises((ValueError, KeyError, TypeError)):
            action(*args, **kwargs)
        self.assertEqual(before, self.c.dumps())

    def replay(self):
        raw = self.c.dumps()
        result = Chronicle.loads(raw)
        self.assertEqual(raw, result.dumps())
        return result

    def test_division_does_not_renew_stock_or_grant_remote_access(self):
        c, h = self.c, self.h
        self.assertRejected(h.reap, " plums ", self.crop)
        self.assertRejected(h.reap, "spare", replace(self.crop, place="hut"))
        c.advance(1)
        h.allocate("plums", "wages", 1, holder="lei", reason="Day's work")
        self.assertEqual(h.history("plums")[0].lot.quantity, 12)
        self.assertEqual(h.lot("wages").expires, 124)
        self.assertEqual(h.available("plums"), 11)
        self.assertRejected(h.allocate, "plums", "wages", 1, holder="lei", reason="Again")
        self.assertRejected(h.allocate, "plums", "w", 1, holder="wei", reason="Over the sea")
        c.atlas.locate("yao", "hut", reason="Yao goes to sleep")
        self.assertEqual(h.available("plums"), 0)
        self.assertEqual(h.lot("plums").place, "beds")
        self.assertRejected(h.use, "plums", 1, reason="A late supper")
        self.assertRejected(h.allocate, "plums", "x", 2, holder="lei", reason="Gift")
        h.allocate("plums", "x", 2, holder="lei", reason="Lei breaks the seal", seize=True)
        self.assertEqual(self.replay().harvest.history("x")[0].action, "seize")
        self.assertEqual(h.lot("plums").quantity, 9)
        self.assertFalse(c.known("yao"))

    def test_whole_units_and_failed_draws_do_not_change_accounts(self):
        for n in (0, True, -1, 1.0, Fraction(1, 2), 13):
            self.assertRejected(self.h.use, "plums", n, reason="Tea")
        self.h.use("plums", 12, reason="Meal")
        self.assertRejected(self.h.use, "plums", 1, reason="Tea")
        self.assertEqual(self.replay().harvest.available("plums"), 0)

    def test_storage_access_weight_and_mixed_hazards_in_both_orders(self):
        h = self.h
        chest = Store("beds", "Fireproof cedar", weight_limit=18)
        h.set_store("box", chest, reason="Found in the field")
        h.stow("plums", "box", reason="At dusk")
        h.allocate("plums", "lei", 3, holder="lei", reason="Three on the left")
        h.reap("more", replace(self.crop, name="Moss", beds=1, per_bed=1))
        self.assertRejected(h.stow, "more", "box", reason="One too many")
        self.assertRejected(h.set_store, "box", replace(chest, place="hut"), reason="Moved")
        self.assertRejected(h.set_store, "box", replace(chest, hazards=("dreams",)), reason="Fog")
        h.set_store("box", replace(chest, locked=True), reason="Key turned")
        self.assertEqual(h.available("lei"), 0)
        self.assertRejected(h.stow, "plums", None, reason="Fetch it")
        self.assertRejected(h.allocate, "lei", "x", 1, holder="yao", reason="Force", seize=True)
        h.set_store("box", chest, reason="Key returned")
        h.use("lei", 1, reason="Tea")
        h.reap("seed", replace(self.crop, name="Dragon seed", hazards=["dreams"],
                               sensitive_to=(), beds=1, per_bed=1))
        self.assertRejected(h.stow, "seed", "box", reason="Wrong box")
        h.stow("plums", None, reason="Clear the box")
        h.stow("lei", None, reason="Clear the box")
        h.stow("seed", "box", reason="Safe now")
        self.assertRejected(h.stow, "lei", "box", reason="Wrong box")
        self.assertEqual(self.replay().harvest.lot("seed").store, "box")

    def test_storage_does_not_pause_spoilage_or_free_space_until_disposal(self):
        c, h = self.c, self.h
        h.set_store("box", Store("beds", "Dry", weight_limit=18), reason="New")
        h.stow("plums", "box", reason="At dusk")
        c.advance(2)
        c.change_rate("hill", 2, "Long days")
        c.advance(9)
        self.assertTrue(h.spoiled("plums"))
        self.assertEqual(h.available("plums"), 0)
        h.reap("fresh", self.crop)
        self.assertRejected(h.stow, "fresh", "box", reason="Rot still fills it")
        self.assertRejected(h.use, "plums", 1, reason="Breakfast")
        h.use("plums", 12, reason="Compost", discard=True)
        h.stow("fresh", "box", reason="Cleaned")
        self.assertEqual(self.replay().harvest.available("fresh"), 12)

    def test_uncollected_cargo_ages_in_transit_then_on_its_own_clock(self):
        c, h = self.c, self.h
        c.advance(1)
        cargo = h.ship("plums", "sale", 4, gate="lift", recipient="wei",
                       loss=1, reason="One of the jars broke on the hook")
        self.assertEqual((c.now, cargo.departed, cargo.arrival), (Fraction(5, 2), 1, c.now))
        self.assertEqual(h.history("plums")[-1].when, 1)
        self.assertEqual(cargo.expires, 15 + 21 - Fraction(3, 2))
        self.assertEqual(h.lot("plums").quantity, 8)
        self.assertRejected(h.reap, "sale", self.crop)
        c.atlas.locate("wei", "boat", reason="Late for the tide")
        self.assertRejected(h.receive, "sale")
        self.assertRejected(h.receive, "sale", collector="mo")
        c.gates.close("lift", reason="Storm")
        c.change_rate("sea", Fraction(3, 2), "Slowing")
        c.advance(13)
        lot = h.receive("sale", collector="mo", reason="Wei sent Mo back for the jars")
        self.assertEqual((lot.quantity, lot.holder, lot.place), (3, "mo", "shore"))
        self.assertTrue(h.spoiled("sale"))
        self.assertRejected(h.receive, "sale", collector="mo", reason="Twice")
        self.assertIsNone(cargo.received)
        self.assertEqual(self.replay().harvest.shipment("sale").received, c.now)

    def test_wrong_endpoint_unit_loss_and_shared_window(self):
        c, h = self.c, self.h
        h.reap("tea", replace(self.crop, unit="chest"))
        c.link("far", Passage("hill", "sea"))
        c.gates.open("far", Gate("hut", "shore", ("cargo",)), reason="New")
        self.assertRejected(h.ship, "plums", "sale", 1, gate="far", recipient="wei")
        self.assertRejected(h.ship, "tea", "sale", 1, gate="lift", recipient="wei")
        for loss in (True, -1, 5):
            self.assertRejected(h.ship, "plums", "sale", 4, gate="lift", recipient="wei", loss=loss)
        c.gates.transfer("lift", 1, unit="jar", cargo="Honey", reason="Gift")
        self.assertRejected(h.ship, "plums", "sale", 4, gate="lift", recipient="wei")
        h.ship("plums", "lost", 3, gate="lift", recipient="wei", loss=3, reason="Hook broke")
        self.assertRejected(h.receive, "lost")
        self.assertRejected(h.ship, "plums", "sale", 1, gate="lift", recipient="wei")
        again = self.replay()
        self.assertEqual(again.gates.preview("lift", "cargo", 1, unit="jar").entry, 20)
        self.assertEqual(again.harvest.lot("plums").quantity, 9)

    def test_dispatch_does_not_project_later_processing_backwards(self):
        c, h = self.c, self.h
        c.services.set("oven", Service("beds", "Dry fruit"), reason="Fired")
        h.ship("plums", "first", 1, gate="lift", recipient="wei")
        h.preserve("plums", workshop="oven", shelf_life=300, method="Dry")
        self.assertIsNone(h.receive("first").preparation)
        h.ship("plums", "second", 1, gate="lift", recipient="wei")
        self.assertEqual(h.receive("second").preparation, "Dry")
        self.replay()

    def test_balance_after_a_return_journey_records_each_unit_once(self):
        c, h = self.c, self.h
        c.link("back", Passage("sea", "hill"))
        c.gates.open("back", Gate("shore", "beds", ("cargo",)), reason="A return rope")
        h.reap("other", self.crop)
        h.allocate("plums", "wages", 3, holder="lei", reason="Pay")
        h.use("wages", 1, reason="Tea")
        h.ship("plums", "sale", 4, gate="lift", recipient="wei", loss=1, reason="Cracked jar")
        self.assertEqual(h.balance("plums"), CropBalance(10, 0, 1, 0, 1))
        h.receive("sale")
        h.use("sale", 1, reason="Sample")
        h.ship("sale", "returned", 2, gate="back", recipient="yao")
        c.advance(8)
        h.use("wages", 2, reason="Compost", discard=True)
        before = h.balance("plums")
        self.assertEqual(before, CropBalance(0, 7, 2, 2, 1))
        self.assertEqual(before.total, self.crop.total)
        h.receive("returned")
        self.assertEqual(self.replay().harvest.balance("plums"), before)

    def test_tampered_journal_cannot_double_collect_or_override_the_gate(self):
        h = self.h
        h.ship("plums", "first", 1, gate="lift", recipient="wei")
        h.receive("first")
        saved = self.c.dumps()
        for index, value in ((4, 5), (4, True), (7, -1)):
            data = json.loads(saved)
            data["events"][-2][index] = value
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
        data = json.loads(saved)
        data["events"].append(data["events"][-1])
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        self.assertEqual(saved, self.c.dumps())
