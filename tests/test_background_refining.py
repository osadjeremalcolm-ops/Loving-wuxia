"""A personal reserve depends on work, a physical source and an actual yield."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia import Body, Chronicle, Crop, Injury, Person, Place, Reserve, Routine, Service, Store
from living_wuxia.background import Ambition, Purchase, Rehearse
from living_wuxia.background_refining import Distill, Refine
from living_wuxia.personality import Goal, Temperament


class RefiningTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("grotto", 2)
        for site in ("well", "yard"):
            c.atlas.add_place(site, Place("grotto", site.title()))
        for who in ("mei", "lin", "yu", "pc"):
            c.people.add_person(who, Person(who.title()), Body("Human"), place="well")
        c.progression.establish("mei", 2, basis="Guided return")
        c.training.begin("reed", "mei", "Carry a current", target=3, steps=("hold",))
        c.reserves.set("mei", "qi", Reserve(0, 8, 3), reason="Waking")
        c.reserves.set("mei", "breath", Reserve(4, 5, 2), reason="Waking")
        c.markets.fund("mei", 12, "Travel purse")
        crop = Crop("Silver reed", "stem", "well", "lin", 1, 2, "Lin", "Lin", "Lin",
                    "Tax paid", "The last stalks", shelf_life=30)
        c.harvest.reap("reed", crop)
        c.harvest.reap("bitter", replace(crop, holder="mei"))
        c.services.set("stall", Service("well", "Silver reed", 3, provider="lin"), reason="Fair")
        self.buy = Purchase("stall", "lin", "reed", 2, 6)
        self.refine = Refine("activity/buy/1", "reed", 2, "qi", 5, "Steep", 6, potency=3,
                             cost_pool="breath", cost=1)
        self.held = replace(self.refine, stock="bitter", crop="bitter")

    def plan(self, key, at, action, *, actor="mei"):
        self.c.background.plan(key, Ambition(actor, "well", key, (action,)),
                               first=at, reason="The tide is turning")

    def begin(self):
        self.c.intervals.begin("watch", "pc", 40, activity="Wait", limits="At the well",
                               interrupt_for="A visitor")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def blocked(self, action, *protected):
        c = self.c
        before = c.dumps()
        issue = action.blocked(c, "mei", "well", frozenset(protected))
        self.assertTrue(issue)
        self.assertEqual(c.dumps(), before)
        return issue

    def test_purchase_refinement_and_paid_training_are_separate(self):
        c = self.c
        self.plan("buy", 4, self.buy)
        self.plan("brew", 10, self.refine)
        self.plan("hold", 15, Rehearse("reed", "Balance", 5, "hold", pool="qi", cost=3))
        self.begin()
        self.assertIsNone(c.background.preview("brew").action)
        c.background.run(limit=1)
        self.assertEqual((c.markets.balance("mei"), c.markets.balance("lin")), (6, 6))
        self.assertEqual(c.harvest.available("activity/buy/1"), 2)
        self.assertEqual(c.reserves.get("mei", "qi").amount, 0)
        self.blocked(self.refine)
        c = self.replay()
        c.background.run(limit=1)
        self.assertEqual(c.harvest.balance("reed").used, 2)
        self.assertEqual(c.harvest.balance("bitter").fresh, 2)
        self.assertEqual(c.training.get("reed").spent, 0)
        self.assertEqual(c.reserves.remaining("mei", "activity/brew/1"), 0)
        credit = c.reserves.history("mei", "qi")[-1]
        self.assertEqual((credit.consumed, credit.delta), (6, 5))
        self.assertEqual(c.reserves.get("mei", "breath").amount, 3)
        self.assertTrue(c.calendar.busy("mei", "grotto", 4, 10))
        c = self.replay()
        c.background.run()
        self.assertEqual(c.training.get("reed").completed, ("hold",))
        self.assertEqual(c.reserves.get("mei", "qi").amount, 2)
        self.assertEqual(self.replay().progression.get("mei").rank, 2)
        self.assertFalse(c.known("pc"))

    def test_cannot_spend_the_same_minutes_on_two_things(self):
        self.plan("brew", 8, self.held)
        self.plan("early", 11, Rehearse("reed", "Balance", 5))
        self.plan("later", 13, Rehearse("reed", "Balance", 5))
        self.begin()
        c = self.c
        c.background.run()
        self.assertIsNone(c.background.history("early")[0].choice.action)
        self.assertEqual(self.replay().training.get("reed").spent, 5)

    def test_lot_competes_with_a_second_buyer_at_the_same_instant(self):
        c = self.c
        c.services.set("basket", Service("well", "Silver reed", 1, provider="mei"),
                       reason="A friend offered a penny")
        c.markets.fund("yu", 2, "Wages")
        self.plan("buy", 8, Purchase("basket", "mei", "bitter", 1, 1), actor="yu")
        self.plan("brew", 8, self.held)
        self.begin()
        stop = c.background.run()
        self.assertEqual(stop.reason, "conflict")
        self.assertIn("lot/bitter", stop.disputed)
        c.background.act("buy", reason="Yu reserved one stem")
        c.background.run(limit=1)
        self.assertEqual(c.harvest.available("bitter"), 1)
        self.assertEqual(c.harvest.balance("bitter").used, 0)
        self.assertEqual(self.replay().reserves.get("mei", "breath").amount, 4)

    def test_unreceived_share_cannot_create_a_setback_or_use_other_stock(self):
        c = self.c
        c.personality.set("mei", Temperament(("brew",)), reason="Learn to refine")
        c.personality.pursue("try", "mei", "well", (Goal("Prepare", "brew", (self.refine,)),),
                             first=8, reason="When the order arrives")
        self.begin()
        c.background.run()
        self.assertFalse(c.personality.history("try")[0].setbacks)
        self.assertEqual(c.harvest.available("reed"), 0)  # Spoiled by the end of the watch.
        self.assertEqual(c.harvest.balance("reed").used, 0)
        self.assertEqual(self.replay().harvest.balance("bitter").used, 0)

    def test_timing_uses_actual_clock_history_after_rate_change(self):
        c = self.c
        c.advance(2)
        self.buy.apply(c, "mei", "well", "activity/buy/1", "Agreed price")
        c.advance(2)  # Four local minutes since taking custody.
        c.change_rate("grotto", Fraction(1, 2), "Tide turns")
        c.advance(3)
        self.assertIn("recent", self.blocked(self.refine))
        c.advance(1)
        self.refine.apply(c, "mei", "well", "brew", "Earliest completion")
        self.assertEqual(self.replay().reserves.get("mei", "qi").amount, 5)

    def test_current_holder_origin_locks_place_expiry_and_injuries(self):
        c = self.c
        c.advance(3)
        self.blocked(self.held, "mei")
        self.blocked(replace(self.held, stock="reed", crop="reed"))
        self.blocked(replace(self.held, crop="reed"))
        c.atlas.locate("mei", "yard", reason="Lunch")
        self.blocked(self.held)
        c.atlas.locate("mei", "well", reason="Return")
        self.assertIn("time", self.blocked(self.held))
        c.advance(3)  # Six local minutes back at the well.
        wound = Injury("Hand", "Scar", "Fall", "No grip", "Tear", "Rest", "Dawn", ("Steep",))
        c.endurance.injure("mei", "cut", wound, evidence="Dropped bowl")
        self.assertIn("cut", self.blocked(self.held))
        c.endurance.reassess("mei", "cut", None, evidence="Can hold the bowl")
        c.harvest.set_store("box", Store("well", "Dry"), reason="Protect the reeds")
        c.harvest.stow("bitter", "box", reason="Put away")
        c.harvest.set_store("box", Store("well", "Dry", locked=True), reason="Lock")
        self.blocked(self.held)
        c.harvest.set_store("box", Store("well", "Dry"), reason="Unlock")
        self.assertFalse(self.held.blocked(c, "mei", "well", frozenset()))
        c.advance(12)
        self.blocked(self.held)
        self.assertEqual(c.harvest.balance("bitter").spoiled, 2)

    def test_release_headroom_and_innate_costs_checked_before_consumption(self):
        c = self.c
        c.advance(3)
        c.reserves.set("mei", "years", Reserve(1, 10, 1, innate=True), reason="Birth")
        self.assertIn("outlet", self.blocked(replace(self.held, cost=3)))
        self.blocked(replace(self.held, cost_pool="years"))
        self.blocked(replace(self.held, pool="years"))
        c.reserves.recover("mei", "qi", 4, reason="Rest")
        self.blocked(self.held)
        self.assertEqual(c.harvest.available("bitter"), 2)
        same = replace(self.held, cost_pool="qi")
        same.apply(c, "mei", "well", "brew", "Draw a spark before receiving five")
        self.assertEqual(self.replay().reserves.get("mei", "qi").amount, 8)

    def test_distillation_cannot_backdate_a_new_intake_or_a_different_body(self):
        c = self.c
        c.advance(40)
        c.reserves.intake("mei", "mist", 6, source="Well vapour")
        still = Distill("mist", 2, "qi", 2, "Thread", 4)
        c.change_rate("grotto", 1, "The well cools")
        c.advance(3)
        self.assertIn("recent", self.blocked(still))
        c = self.replay()
        c.advance(1)
        self.assertFalse(still.blocked(c, "mei", "well", frozenset()))
        c.people.change_form("mei", Body("Crane"), reason="A second breath")
        self.assertIn("form", self.blocked(still))
        c.advance(4)
        still.apply(c, "mei", "well", "dew", "Catch the vapour")
        c = self.replay()
        self.assertEqual(c.reserves.received("mei", "mist"), 40)
        self.assertEqual(c.reserves.remaining("mei", "mist"), 4)

    def test_existing_intake_allows_partial_use_and_a_failed_yield(self):
        c = self.c
        c.reserves.intake("mei", "mist", 5, source="The bell cavern")
        distill = Distill("mist", 2, "qi", 1, "Thread", 5)
        self.plan("waste", 5, replace(distill, yielded=0))
        self.plan("part", 10, distill)
        self.plan("repeat", 15, distill)
        self.begin()
        c.background.run()
        self.assertEqual(c.reserves.remaining("mei", "mist"), 1)
        self.assertIsNone(c.background.history("repeat")[0].choice.action)
        self.assertEqual(self.replay().reserves.get("mei", "qi").amount, 1)

    def test_invalid_recipe_and_event_key_collisions_are_atomic(self):
        for kw in (dict(potency=True), dict(yielded=7), dict(minutes=0), dict(cost=0),
                   dict(quantity=0), dict(cost_pool=""), dict(yielded=-1)):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                replace(self.held, **kw)
        c = self.c
        c.advance(3)
        c.reserves.intake("mei", "busy", 1, source="A separate batch")
        c.calendar.add("background/refine/repeat", Routine("grotto", "Busy", 10, 1))
        before = c.dumps()
        for key in ("busy", "repeat"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.held.apply(c, "mei", "well", key, "Collision")
            self.assertEqual(c.dumps(), before)

    def test_replay_recomputes_input_and_yield(self):
        self.plan("brew", 8, self.held)
        self.begin()
        self.c.background.run()
        raw = self.replay().dumps()
        for kind in ("use", "refine"):
            data = json.loads(raw)
            event = next(e for e in data["events"] if e[1:3] == ["act", "brew"])
            row = next(e for e in event[-1] if e[1] == kind)
            row[3 if kind == "use" else -1] = 100
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
