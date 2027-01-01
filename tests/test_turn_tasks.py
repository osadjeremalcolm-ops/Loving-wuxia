"""Exercise player tasks against live market, travel, training and calendar state."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia import Body, Chronicle, Crop, Injury, Person, Place, Route, Routine, Service
from living_wuxia.turn_tasks import Buy, Practice, Travel


class TurnTaskTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky", 2, reading=100)
        c.atlas.add_place("bank", Place("sky", "River bank"))
        c.atlas.add_place("hill", Place("sky", "Tea hill"))
        for name in ("Li", "Mei"):
            c.people.add_person(name.lower(), Person(name), Body("Human"), place="bank")
        self.road = Route("bank", "hill", duration=4, departures=(103,), capacity=3)
        c.atlas.add_route("road", self.road)
        c.atlas.set_budget("li", "walk", 6, reason="Dry boots")
        c.training.begin("steps", "li", "Circular footwork", steps=("stride",))
        self.drill = Practice("steps", "Turn the heel", 4, "Loose gravel",
                              retained=("light tread",), completed=("stride",), uses=("foot",))
        self.walk = Travel("road", limit=7, practice=self.drill, basis="Practise on the bends")
        c.markets.fund("li", 12, "Wages")
        self.offer = Service("bank", "Rice", 3, provider="mei")
        c.services.set("stall", self.offer, reason="Morning rate")
        c.harvest.reap("bag", Crop("Rice", "bowl", "bank", "mei", 1, 4, "Mei", "Mei",
                                   "Mei", "The ferry", "Morning harvest", weight=1))
        c.markets.bind_stock("stall", "bag", "Today's offering")
        self.buy = Buy("stall", "mei", "bag", 2, ceiling=6)

    def test_exact_round_trip_and_input_validation(self):
        for action in (self.buy, self.drill, replace(self.walk, speed=Fraction(3, 7),
                                                    carry=[["bundle", 2]])):
            copy = type(action).read(json.loads(json.dumps(action.record())))
            self.assertEqual(action, copy)
            self.assertEqual(action.bind(self.c, "li"), copy.bind(self.c, "li"))
        for change in (dict(basis=""), dict(practice=None), dict(limit=0),
                       dict(carry=(("load", 1), ("load", 2)))):
            with self.assertRaises(ValueError):
                replace(self.walk, **change)
        with self.assertRaises(TypeError):
            replace(self.drill, minutes=True)

    def test_no_reservation_and_no_substitution_at_checkout(self):
        c = self.c
        c.atlas.locate("li", "hill", reason="Visit relatives")
        saved = c.dumps()
        binding = self.buy.bind(c, "li")
        with self.assertRaises(ValueError):
            self.buy.check(c, "li", binding)
        self.assertEqual(saved, c.dumps())
        c.atlas.locate("li", "bank", reason="Return")
        self.assertEqual(self.buy.check(c, "li", binding), 0)
        for offer in (replace(self.offer, price=4), replace(self.offer, provider="li")):
            c.services.set("stall", offer, reason="Changed terms")
            saved = c.dumps()
            with self.assertRaises(ValueError):
                self.buy.finish(c, "li", "mine", binding, start=100)
            self.assertEqual(saved, c.dumps())
        c.services.set("stall", self.offer, reason="Restored price")
        c.harvest.use("bag", 3, reason="Feed the boatmen")
        with self.assertRaises(ValueError):
            self.buy.check(c, "li", binding)
        self.assertEqual(c.markets.balance("li"), 12)

    def test_move_new_share_and_practise_without_reusing_wait_or_time(self):
        c = self.c
        walk = replace(self.walk, carry=(("mine", 2),))
        binding = walk.bind(c, "li")  # This share does not yet exist.
        self.buy.finish(c, "li", "mine", self.buy.bind(c, "li"), start=100)
        self.assertEqual(c.markets.balance("li"), 6)
        self.assertEqual(c.harvest.available("bag"), 2)
        self.assertEqual(walk.check(c, "li", binding), 7)
        c.advance(2)
        walk.validate(c, "li", binding, start=100)
        with self.assertRaises(ValueError):
            walk.finish(c, "li", "ascent", binding, start=100)
        self.assertFalse(c.training.history("steps"))
        c.advance(Fraction(3, 2))
        result, status = walk.finish(c, "li", "ascent", binding, start=100, location="The ridge")
        self.assertEqual(status, "success")
        self.assertIn("The ridge", result)
        self.assertNotIn("Tea hill", result)
        self.assertEqual(c.now, Fraction(7, 2))
        self.assertEqual(c.atlas.position("li"), "hill")
        self.assertEqual(c.atlas.budgets("li")["walk"], 2)
        self.assertEqual(c.atlas._sailings["road", 103], 3)
        self.assertEqual(c.harvest.lot("mine").quantity, 0)
        self.assertEqual(c.harvest.available("ascent/cargo/1"), 2)
        self.assertEqual(c.commerce.account("ascent/cargo/1").basis.acquisition, 6)
        bout, = c.training.history("steps")
        self.assertEqual((bout.spent, bout.completed, bout.retained),
                         (4, ("stride",), ("light tread",)))
        self.assertIn(walk.basis, bout.conditions)
        self.assertTrue(c.calendar.busy("li", "sky", 100, 103))
        self.assertFalse(c.calendar.busy("li", "sky", 107, 108))

    def test_no_wait_credit_no_extra_load_no_missed_limit(self):
        c = self.c
        for action in (replace(self.walk, practice=replace(self.drill, minutes=5)),
                       replace(self.walk, limit=6), replace(self.walk, load=4)):
            with self.assertRaises(ValueError):
                action.check(c, "li", action.bind(c, "li"))
        self.buy.finish(c, "li", "mine", self.buy.bind(c, "li"), start=100)
        heavy = replace(self.walk, load=2, carry=(("mine", 2),))
        with self.assertRaises(ValueError):
            heavy.check(c, "li", heavy.bind(c, "li"))
        self.assertFalse(c.atlas._sailings)

    def test_decline_changed_route_budget_and_recovered_injury_on_resume(self):
        c = self.c
        binding = self.walk.bind(c, "li")
        c.advance(1)
        saved = c.dumps()
        c.atlas.set_route_conditions("road", delay=1, reason="Rain")
        c.atlas.set_route_conditions("road", reason="Dry again")
        with self.assertRaises(ValueError):
            self.walk.validate(c, "li", binding, start=100)
        c = Chronicle.loads(saved)
        c.atlas.set_budget("li", "walk", 7, reason="New boots")
        with self.assertRaises(ValueError):
            self.walk.validate(c, "li", binding, start=100)
        c = Chronicle.loads(saved)
        wound = Injury("foot", "swelling", "fall", "Cannot twist", "strain",
                       "rest", "tomorrow", blocked=("foot",))
        c.endurance.injure("li", "sprain", wound, evidence="Missed step")
        with self.assertRaises(ValueError):
            self.walk.validate(c, "li", binding, start=100)
        c.endurance.reassess("li", "sprain", None, evidence="No swelling")
        with self.assertRaises(ValueError):
            self.walk.validate(c, "li", binding, start=100)
        self.assertEqual(c.atlas.position("li"), "bank")
        self.assertFalse(c.training.history("steps"))

    def test_cargo_collision_cannot_partially_finish_composite_action(self):
        c = self.c
        self.buy.finish(c, "li", "mine", self.buy.bind(c, "li"), start=100)
        walk = replace(self.walk, carry=(("mine", 1), ("trip/cargo/2", 1)))
        self.buy.finish(c, "li", "trip/cargo/2", self.buy.bind(c, "li"), start=100)
        binding = walk.bind(c, "li")
        self.assertEqual(walk.check(c, "li", binding), 7)
        c.advance(Fraction(7, 2))
        saved = c.dumps()
        with self.assertRaises(ValueError):
            walk.finish(c, "li", "trip", binding, start=100)
        self.assertEqual(c.dumps(), saved)
        self.assertEqual(c.atlas.position("li"), "bank")
        self.assertEqual(c.atlas.budgets("li")["walk"], 6)
        self.assertFalse(c.atlas._sailings)
        self.assertFalse(c.training.history("steps"))

    def test_future_duty_and_last_minute_conflict(self):
        c = self.c
        c.calendar.add("guard", Routine("sky", "Guard duty", 103, 1, participants=("li",)))
        for action in (self.drill, self.walk):
            with self.assertRaises(ValueError):
                action.check(c, "li", action.bind(c, "li"))
        c.advance(Fraction(3, 2))
        with self.assertRaises(ValueError):
            self.buy.check(c, "li", self.buy.bind(c, "li"))

    def test_standalone_work_uses_exact_minutes_and_disallows_overlap(self):
        c = self.c
        c.training.begin("other", "li", "Watch the river")
        binding = self.drill.bind(c, "li")
        self.assertEqual(self.drill.check(c, "li", binding), 4)
        c.advance(1)
        self.drill.validate(c, "li", binding, start=100)
        c.advance(1)
        self.drill.finish(c, "li", "practice", binding, start=100)
        self.assertEqual(c.training.get("steps").spent, 4)
        another = Practice("other", "Listen", 4, "Ferry bell")
        with self.assertRaises(ValueError):
            another.finish(c, "li", "other", another.bind(c, "li"), start=100)
        with self.assertRaises(ValueError):
            self.drill.check(c, "li", binding)
        self.assertEqual(another.check(c, "li", another.bind(c, "li")), 4)
        self.assertFalse(c.training.history("other"))

    def test_new_obstacle_requires_new_practice_even_after_resolution(self):
        c = self.c
        binding = self.drill.bind(c, "li")
        c.advance(1)
        c.training.block("steps", "mud", cause="Quay flooded")
        with self.assertRaises(ValueError):
            self.drill.validate(c, "li", binding, start=100)
        c.training.resolve("steps", "mud", reason="Dry again")
        with self.assertRaises(ValueError):
            self.drill.validate(c, "li", binding, start=100)
        self.assertEqual(self.drill.check(c, "li", binding), 4)


    def test_site_is_required_at_start_not_at_planning(self):
        c = self.c
        drill = replace(self.drill, site="hill")
        binding = drill.bind(c, "li")
        with self.assertRaises(ValueError):
            drill.check(c, "li", binding)
        with self.assertRaises(ValueError):
            replace(self.walk, practice=drill)
        c.atlas.locate("li", "hill", reason="At the summit")
        self.assertEqual(drill.check(c, "li", binding), 4)

    def test_changed_arrival_during_same_instant_cannot_extend_watch(self):
        c = self.c
        binding = self.walk.bind(c, "li")
        duration = self.walk.check(c, "li", binding)
        c.intervals.begin("trip", "li", 100 + duration, activity="Ascend the hill",
                          limits="The ridge only", interrupt_for="A fall")
        c.atlas.revise_route("road", replace(self.road, duration=4, departures=(101,)),
                             reason="Road opened sooner")
        with self.assertRaises(ValueError):
            self.walk.validate(c, "li", binding, start=100)

    def test_expiry_is_checked_at_departure_and_preserved_on_arrival(self):
        c = self.c
        crop = replace(c.harvest.crop("bag"), holder="li", shelf_life=3)
        c.harvest.reap("old", crop)
        c.harvest.reap("fresh", replace(crop, shelf_life=5))
        old = Travel("road", carry=(("old", 1),))
        with self.assertRaises(ValueError):
            old.check(c, "li", old.bind(c, "li"))
        trip = replace(old, carry=(("fresh", 1),))
        binding = trip.bind(c, "li")
        self.assertEqual(trip.check(c, "li", binding), 7)
        c.advance(Fraction(7, 2))
        outcome, _ = trip.finish(c, "li", "trip", binding, start=100)
        self.assertIn("spoiled", outcome)
        self.assertEqual(c.harvest.lot("trip/cargo/1").expires, 105)
        self.assertEqual(c.harvest.available("trip/cargo/1"), 0)

    def test_credit_already_spent_elsewhere_cannot_settle_trip(self):
        c = self.c
        c.training.begin("rival", "li", "Tally passing boats")
        binding = self.walk.bind(c, "li")
        c.advance(Fraction(7, 2))
        c.training.record("rival", "Count boats", spent=6, conditions="Clear")
        saved = c.dumps()
        with self.assertRaises(ValueError):
            self.walk.finish(c, "li", "trip", binding, start=100)
        self.assertEqual(c.dumps(), saved)
        self.assertEqual(c.atlas.position("li"), "bank")
        self.assertFalse(c.atlas._sailings)
        self.assertFalse(c.calendar.busy("li", "sky", 100, 107))

    def test_route_cannot_be_substituted_between_plan_and_departure(self):
        c = self.c
        binding = self.walk.bind(c, "li")
        c.atlas.add_place("fen", Place("sky", "Flooded fields"))
        c.atlas.revise_route("road", replace(self.road, destination="fen"),
                             reason="Washout")
        with self.assertRaises(ValueError):
            self.walk.check(c, "li", binding)
