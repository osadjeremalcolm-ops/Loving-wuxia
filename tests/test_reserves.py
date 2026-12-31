"""Power in the environment, intake, refinement, simultaneous costs and recovery."""

from dataclasses import FrozenInstanceError, replace
from fractions import Fraction as F
import json
import unittest

from living_wuxia import Body, Chronicle, Person, Place, Vein
from living_wuxia.reserves import Reserve


class ReserveTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("coast", 2)
        c.atlas.add_place("pool", Place("coast", "Amber Pool"))
        for who in ("ling", "mei"):
            c.people.add_person(who, Person(who), Body("Tortoise"), place="pool")
        r = self.r = c.reserves
        r.set("ling", "qi", Reserve(7, 10, F(3, 2), "Etched scute"), reason="Winter")
        r.set("ling", "focus", Reserve(2, 3, 4, "Sea of consciousness"), reason="After class")
        r.set("ling", "seed", Reserve(1, 1, 1, "Heartwood", innate=True), reason="Inheritance")

    def rejects(self, action, *args, **kwargs):
        before = self.c.dumps()
        records = tuple(self.r.history("ling", k) for k in ("qi", "focus", "seed"))
        with self.assertRaises((KeyError, ValueError, TypeError)):
            action(*args, **kwargs)
        self.assertEqual(before, self.c.dumps())
        self.assertEqual(records, tuple(self.r.history("ling", k) for k in ("qi", "focus", "seed")))

    def replay(self):
        saved = self.c.dumps()
        self.assertEqual(json.loads(saved)["format"], "lw-6")
        loaded = Chronicle.loads(saved)
        self.assertEqual(saved, loaded.dumps())
        for k in ("qi", "focus", "seed"):
            self.assertEqual(loaded.reserves.history("ling", k), self.r.history("ling", k))
        return loaded

    def test_store_and_outlet_are_independent_and_updates_cannot_replace_power(self):
        r = self.r
        qi = r.get("ling", "qi")
        self.assertEqual((qi.centre, qi.amount), ("Etched scute", 7))
        with self.assertRaises(FrozenInstanceError):
            qi.amount = 80
        r.set("ling", "qi", replace(qi, capacity=30), reason="Wider store")
        self.rejects(r.check, "ling", {"qi": 2})
        self.rejects(r.spend, "ling", {"qi": 2}, reason="Burst")
        self.rejects(r.spend, "ling", {"focus": 3}, reason="Track five birds")
        self.rejects(r.set, "ling", "qi", replace(qi, amount=10), reason="Refill")
        self.rejects(r.set, "ling", "seed", Reserve(1, 1, 1), reason="Remove innate status")
        r.set("ling", "qi", replace(qi, outlet=0), reason="Outlet sealed")
        self.rejects(r.check, "ling", {"qi": F(1, 100)})
        r.check("ling", {"qi": 0})
        self.replay()

    def test_whole_use_validates_before_any_change_and_logs_once(self):
        c, r = self.c, self.r
        for bad in ({"qi": 1, "focus": 3}, {"qi": 1, "gone": 1},
                    {"qi": 1, " qi ": 1}, {"qi": 1, "seed": F(1, 2)}):
            self.rejects(r.spend, "ling", bad, reason="One pulse")
        for consequence in (" ", False, ()):
            self.rejects(r.check, "ling", {"qi": 1}, consequence=consequence)
            self.rejects(r.spend, "ling", {"focus": 1}, reason="Move", consequence=consequence)
        charge = {"qi": F(3, 2), "focus": 2, "seed": 0}
        before = c.dumps()
        r.check("ling", charge)
        self.assertEqual(before, c.dumps())
        self.assertEqual(r.get("ling", "qi").amount, 7)
        self.rejects(r.spend, "ling", charge, reason=" ")
        r.spend("ling", charge, reason="Direct the blade")
        charge["qi"] = 99
        self.assertEqual(len(json.loads(c.dumps())["events"]),
                         len(json.loads(before)["events"]) + 1)
        self.assertEqual(r.get("ling", "qi").amount, F(11, 2))
        self.assertEqual(r.get("ling", "focus").amount, 0)
        self.assertEqual(len(r.history("ling", "seed")), 1)
        self.assertEqual(self.replay().now, 0)

    def test_innate_cost_needs_recorded_consequence_and_stays_private(self):
        r = self.r
        charge = {"focus": 1, "seed": F(1, 3)}
        self.rejects(r.check, "ling", charge)
        self.rejects(r.spend, "ling", charge, reason="Grow a shell", consequence=" ")
        price = "The shell will no longer renew in spring."
        r.spend("ling", charge, reason="Grow a shell", consequence=price)
        payment = r.history("ling", "seed")[-1]
        self.assertEqual((payment.delta, payment.consequence), (-F(1, 3), price))
        self.assertEqual(payment.reserve.amount, F(2, 3))
        self.assertFalse(self.c.known("mei"))
        self.replay()

    def test_consequence_needs_a_positive_charge(self):
        for costs in ({}, {"qi": 0}, {"qi": 0, "seed": 0}):
            self.r.check("ling", costs)
            self.rejects(self.r.check, "ling", costs, consequence="Lost renewal")
            self.rejects(self.r.spend, "ling", costs, reason="Rest", consequence="Lost renewal")

    def test_intake_is_not_refined_power_and_a_batch_cannot_be_reused(self):
        r = self.r
        original = r.intake("ling", "first", 8, source="Dew from a copper leaf")
        self.assertEqual(r.get("ling", "qi").amount, 7)
        self.rejects(r.intake, "ling", "first", 5, source="Same cup")
        self.rejects(r.refine, "mei", "first", "qi", 1, method="Steep")
        self.rejects(r.refine, "ling", "first", "missing", 1, method="Steep")
        self.rejects(r.refine, "ling", "first", "qi", 1, method="Steep", yielded=2)
        self.assertEqual(original, r.source("ling", "first"))
        first = r.refine("ling", "first", "qi", 2, method="Warm", yielded=F(3, 2))
        self.assertEqual((first.consumed, first.yielded, first.delta), (2, F(3, 2), F(3, 2)))
        failed = r.refine("ling", "first", "qi", 1, method="Bitter salt", yielded=0)
        self.assertEqual(failed.delta, 0)
        final = r.refine("ling", "first", "qi", 5, method="Filter")
        self.assertEqual((final.consumed, final.yielded, final.delta), (5, 5, F(3, 2)))
        self.assertEqual(final.reserve.amount, 10)
        self.assertEqual(r.remaining("ling", "first"), 0)
        self.assertEqual(original.remaining, 8)
        self.rejects(r.refine, "ling", "first", "qi", 1, method="Retry")
        resumed = self.replay().reserves
        self.assertEqual(resumed.source("ling", "first").source, "Dew from a copper leaf")
        self.assertEqual(resumed.remaining("ling", "first"), 0)

    def test_actual_delivery_allocated_once_even_across_bodies_and_after_reload(self):
        c, r = self.c, self.r
        c.atlas.add_vein("vent", "pool", Vein(5, 5, 0, 2))
        c.atlas.set_draw("vent", {"roots": 3, "kiln": 1}, reason="Two outlets in use")
        self.rejects(r.from_vein, "ling", "first", "vent", "roots", 1)
        c.advance(F(1, 2))
        self.assertEqual(c.atlas.delivered("vent")["roots"], F(3, 2))
        self.rejects(r.from_vein, "ling", "first", "vent", "roots", 2)
        r.from_vein("ling", "first", "vent", "roots", 1)
        self.rejects(r.from_vein, "ling", "first", "vent", "roots", F(1, 2))
        self.rejects(r.from_vein, "mei", "second", "vent", "roots", 1)
        r.from_vein("mei", "second", "vent", "roots", F(1, 2))
        r.from_vein("ling", "ash", "vent", "kiln", F(1, 2))
        self.assertEqual(c.atlas.vein("vent").reserve, 3)
        self.assertEqual(c.now, F(1, 2))
        copy = self.replay()
        with self.assertRaises(ValueError):
            copy.reserves.from_vein("mei", "third", "vent", "roots", 1)
        copy.advance(1)
        copy.reserves.from_vein("mei", "third", "vent", "roots", F(9, 4))
        self.assertEqual(copy.atlas.vein("vent").reserve, 0)

    def test_recovery_and_condition_are_independent(self):
        c, r = self.c, self.r
        c.people.set_state("ling", "dormant", reason="Winter sleep")
        scar = "Sharp pain under the fifth scute"
        r.recover("ling", "qi", 0, reason="Old wound", condition=scar)
        c.advance(30)
        self.assertEqual(r.get("ling", "qi").amount, 7)
        gain = r.recover("ling", "qi", 9, reason="Rest by the fire")
        self.assertEqual((gain.when, gain.delta, gain.reserve.condition), (30, 3, scar))
        self.assertEqual(gain.reserve.outlet, F(3, 2))
        r.recover("ling", "qi", 0, reason="Pain gone on examination", condition="")
        self.assertEqual(r.get("ling", "qi").condition, "")
        self.assertEqual(gain.reserve.condition, scar)
        self.replay()

    def test_same_body_keeps_reserves_across_forms_and_lost_vessel_retains_history(self):
        c, r = self.c, self.r
        c.people.change_form("ling", Body("Human"), reason="Disguise")
        r.spend("ling", {"qi": 1}, reason="Hold a shape")
        c.people.change_form("ling", Body("Tortoise"), reason="Home")
        self.assertEqual(r.get("ling", "qi").amount, 6)
        c.people.attach("ling", "mask", Body("Lacquer"), place="pool", reason="Other body")
        self.rejects(r.spend, "mask", {"qi": 1}, reason="Empty")
        r.set("mask", "qi", Reserve(1, 1, 1), reason="Pigment")
        c.people.lose_body("mask", reason="Burned")
        self.rejects(r.spend, "mask", {"qi": 1}, reason="Borrow")
        self.rejects(r.recover, "mask", "qi", 1, reason="Rain")
        self.assertEqual(self.replay().reserves.history("mask", "qi")[0].reserve.amount, 1)

    def test_invalid_quantities_and_tampered_replay(self):
        r = self.r
        for value in (False, -1, 2.5, "1"):
            self.rejects(Reserve, value, 5, 1)
            self.rejects(r.check, "ling", {"qi": value})
            self.rejects(r.recover, "ling", "qi", value, reason="Rest")
            self.rejects(r.intake, "ling", "cup", value, source="Dew")
        self.rejects(Reserve, 6, 5, 1)
        self.rejects(Reserve, 0, 1, 1, innate=1)
        self.rejects(r.recover, "ling", "qi", 1, reason="Rest", condition=False)
        self.rejects(r.set, "unknown", "qi", Reserve(1, 1, 1), reason="Missing")
        r.spend("ling", {"qi": 1}, reason="Pulse")
        data = json.loads(self.c.dumps())
        for forged in ("1/0", "2", 1, False, "XXX"):
            data["events"][-1][3]["qi"] = forged
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
        self.replay()
