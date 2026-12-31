"""Local hospitality, prices, calendar restrictions and actual attendance."""

from dataclasses import FrozenInstanceError, replace
from fractions import Fraction as F
import json
import unittest

from living_wuxia import Body, Chronicle, Person, Place
from living_wuxia.routines import Routine
from living_wuxia.services import Service


class ServiceTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky")
        c.add_world("coast", 2, parent="sky")
        c.atlas.add_place("town", Place("coast", "Harbour"))
        c.atlas.add_place("inn", Place("coast", "Little Summer", parent="town"))
        c.atlas.add_place("oven", Place("coast", "Oven", parent="inn"))
        c.atlas.add_place("quay", Place("coast", "Quay", parent="town"))
        c.people.add_person("nan", Person("Hua Nan"), Body("human"), place="oven")
        cal = c.calendar
        cal.add("heat", Routine("coast", "Heating", 4, 8, 20, "oven"))
        cal.add("clean", Routine("coast", "Sweeping", 6, 2, 20, "inn"))
        cal.add("holiday", Routine("coast", "Holiday", 7, 2, place="town"))
        self.meal = Service("inn", "Noodles", 3, provider="nan", capacity=4)

    def test_four_bowls_and_preview_only(self):
        c = self.c
        c.services.set("meal", self.meal, reason="Winter menu")
        before = c.dumps()
        q = c.services.quote("meal", 4)
        self.assertEqual(q.service.unit, "copper")
        self.assertEqual(q.total, 12)
        self.assertTrue(q.possible)
        self.assertTrue(q.attending)
        self.assertTrue(q.scheduled)
        self.assertEqual(q.blocked_by, ())
        over = c.services.quote("meal", 5)
        self.assertFalse(over.possible)
        self.assertEqual(over.total, 15)
        self.assertEqual(before, c.dumps())
        self.assertEqual(c.atlas.position("nan"), "oven")
        self.assertEqual(c.now, 0)

    def test_provider_active_in_a_focused_body_on_site(self):
        c, people = self.c, self.c.people
        c.services.set("meal", self.meal, reason="At the inn")
        people.attach("nan", "reflection", Body("spirit"), place="quay", reason="Likeness")
        people.attend("nan", ("reflection",))
        self.assertIn("nan", people.present("inn"))
        self.assertFalse(c.services.quote("meal").attending)
        c.atlas.locate("reflection", "inn", reason="Return")
        self.assertTrue(c.services.quote("meal").attending)
        people.link("reflection", False, reason="Mirror covered")
        self.assertFalse(c.services.quote("meal").possible)
        people.attend("nan", ("nan",))
        for state in ("dormant", "active", "ended"):
            people.set_state("nan", state, reason="Season")
            self.assertEqual(c.services.quote("meal").attending, state == "active")
        c.services.set("guest", Service("inn", "Water"), reason="For guests")
        self.assertTrue(c.services.quote("guest").possible)

    def test_simultaneous_heating_cleaning_and_nested_holiday(self):
        c = self.c
        floor = Service("inn", "Warm seat", hours=("heat",), closures=("clean", "holiday"))
        c.services.set("floor", floor, reason="Winter")
        self.assertFalse(c.services.quote("floor").scheduled)
        c.advance(2)
        self.assertTrue(c.services.quote("floor").possible)
        c.advance(F(3, 2))  # 7 local minutes
        q = c.services.quote("floor")
        self.assertTrue(q.scheduled)
        self.assertEqual(q.blocked_by, ("clean", "holiday"))
        self.assertFalse(q.possible)
        c.advance(F(1, 2))
        self.assertEqual(c.services.quote("floor").blocked_by, ("holiday",))
        c.advance(F(1, 2))
        self.assertTrue(c.services.quote("floor").possible)
        c.advance(F(3, 2))
        self.assertFalse(c.services.quote("floor").scheduled)

    def test_alternative_hours_cancellation_and_offsite_schedule(self):
        c = self.c
        c.calendar.add("late", Routine("coast", "Late supper", 2, 4))
        c.calendar.add("dock", Routine("coast", "Breakfast", 0, 20, place="quay"))
        offer = replace(self.meal, hours=("late", "heat", "dock"))
        c.services.set("meal", offer, reason="Two shifts")
        self.assertFalse(c.services.quote("meal").scheduled)
        c.advance(1)
        self.assertTrue(c.services.quote("meal").scheduled)
        c.calendar.cancel("heat", 4, reason="Fuel shortage")
        c.advance(2)
        self.assertFalse(c.services.quote("meal").scheduled)
        c.advance(9)
        self.assertTrue(c.services.quote("meal").scheduled)

    def test_early_cleaning_finish_does_not_supply_heat(self):
        c = self.c
        c.calendar.add("flue", Routine("coast", "Clear flue", 0, 8, 20, "oven"))
        c.services.set("seat", Service("inn", "Warm seat", hours=("heat",),
                                      closures=("flue",)), reason="Winter")
        c.advance(1)
        self.assertEqual(c.services.quote("seat").blocked_by, ("flue",))
        c.calendar.finish("flue", reason="Wind cultivator finished early")
        cold = c.services.quote("seat")
        self.assertFalse(cold.scheduled)
        self.assertEqual(cold.blocked_by, ())
        self.assertFalse(cold.possible)
        c.advance(1)
        self.assertTrue(c.services.quote("seat").possible)
        restored = Chronicle.loads(c.dumps())
        self.assertTrue(restored.services.quote("seat").possible)
        restored.advance(10)
        self.assertFalse(restored.services.quote("seat").possible)

    def test_overlapping_shifts_at_different_venues(self):
        c = self.c
        c.calendar.add("staff", Routine("coast", "Dock hours", 0, 10, place="quay"))
        c.services.set("meal", replace(self.meal, hours=("staff",)), reason="Lunch")
        c.advance(2)
        self.assertFalse(c.services.quote("meal").scheduled)
        c.calendar.revise("staff", Routine("coast", "Inn hours", 4, 6, place="inn"),
                          reason="Additional staff")
        self.assertTrue(c.services.quote("meal").scheduled)
        c.calendar.finish("staff", reason="Dock shift ended")
        self.assertTrue(c.services.quote("meal").scheduled)

    def test_immutable_terms_and_exact_round_trip(self):
        c = self.c
        shifts = ["heat"]
        original = Service("inn", "Inkstone", terms="Read a letter aloud", hours=shifts)
        shifts.clear()
        c.services.set("desk", original, reason="Courtesy")
        saved = c.services.quote("desk")
        with self.assertRaises(FrozenInstanceError):
            saved.service.terms = ""
        self.assertEqual(saved.service.hours, ("heat",))
        revised = replace(original, price=F(1, 3), unit="silver", capacity=F(3, 2))
        c.services.set("desk", revised, reason="New price")
        c.advance(2)
        self.assertEqual(saved.total, 0)
        quoted = c.services.quote("desk", F(3, 2))
        self.assertEqual(quoted.total, F(1, 2))
        self.assertTrue(quoted.possible)
        journal = c.dumps()
        self.assertEqual(json.loads(journal)["format"], "lw-4")
        restored = Chronicle.loads(journal)
        self.assertEqual(restored.dumps(), journal)
        self.assertEqual(restored.services.quote("desk", F(3, 2)), quoted)
        data = json.loads(journal)
        data["events"][-2][3]["price"] = "1/0"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_unknown_venue_provider_or_wrong_clock_does_not_replace_offer(self):
        c = self.c
        c.calendar.add("skyday", Routine("sky", "Feast", 0, 20))
        c.services.set("meal", self.meal, reason="Opening")
        saved = c.dumps()
        for fields in ({"place": "missing"}, {"provider": "unknown"},
                       {"hours": ["gone"]}, {"closures": ["skyday"]}, {"hours": ["skyday"]}):
            with self.subTest(fields=fields), self.assertRaises((KeyError, ValueError)):
                c.services.set("meal", replace(self.meal, **fields), reason="New terms")
        with self.assertRaises(ValueError):
            c.services.set("meal", Service("inn", "Free tea"), reason=" ")
        for bad in (0, -1, True, 1.0):
            with self.assertRaises((ValueError, TypeError)):
                c.services.quote("meal", bad)
        self.assertEqual(c.dumps(), saved)
        self.assertEqual(c.services.quote("meal").service, self.meal)

    def test_validate_service(self):
        for fields in ({"what": ""}, {"place": " "}, {"provider": ""},
                       {"price": False}, {"price": -1}, {"price": 1.5},
                       {"terms": None}, {"capacity": -1}, {"capacity": True},
                       {"unit": ""}, {"hours": "heat"}, {"closures": [""]}):
            with self.subTest(fields=fields), self.assertRaises((TypeError, ValueError)):
                replace(self.meal, **fields)
