"""The same goods leave the source, burden a route and age on the way to market."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia import (Body, Chronicle, Crop, Person, Place, Route, Service,
                          Store, Traveller, Trek)
from living_wuxia.background import Ambition, Purchase, Traverse
from living_wuxia.background_freight import Haul
from living_wuxia.personality import Goal, Temperament


class FreightTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("river", 2, reading=100)
        for site in ("mill", "dock", "gate"):
            c.atlas.add_place(site, Place("river", site))
        for who in ("lin", "wu", "li", "pc"):
            c.people.add_person(who, Person(who.title()), Body("Human"),
                                place="dock" if who == "pc" else "mill")
        self.route = Route("mill", "dock", duration=6, capacity=9, excludes=("fire",))
        c.atlas.add_route("ferry", self.route)
        c.atlas.add_route("steps", Route("dock", "gate", duration=4, capacity=5))
        c.atlas.set_budget("li", "walk", 14, reason="After a rest")
        c.markets.fund("li", 20, "Savings")
        self.crop = Crop("Plums", "basket", "mill", "lin", 1, 6, "Lin", "Lin", "Lin",
                         "Rent settled", "Summer fruit", shelf_life=50, weight=2)
        c.harvest.reap("orchard", self.crop)
        c.harvest.reap("home", replace(self.crop, holder="li", owner="Li"))
        c.services.set("stall", Service("mill", "Plums", 3, provider="lin"), reason="Summer")
        self.buy = Purchase("stall", "lin", "orchard", 4, 12)
        self.haul = Haul("ferry", "dock", 6, stock="home", crop="home", quantity=4,
                         fee=3, payee="boat hire", keep=1)

    def plan(self, key, after, action, *, actor="li", place="mill"):
        self.c.background.plan(key, Ambition(actor, place, "Trade in fruit", (action,)),
                               first=100 + after, reason="Pay for the crossing")

    def begin(self):
        self.c.intervals.begin("watch", "pc", 130, activity="Wait", limits="Stay at the dock",
                               interrupt_for="A visitor")

    def reload(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def test_purchase_carry_loss_resale_and_replay_preserve_units_and_copper(self):
        self.plan("buy", 2, self.buy)
        self.plan("haul", 9, replace(self.haul, stock="activity/buy/1", crop="orchard", loss=1))
        self.begin()
        c = self.c
        c.background.run(limit=1)
        c = self.reload()
        c.background.run(limit=1)
        receipt = "activity/haul/1"
        lot = c.harvest.lot(receipt)
        self.assertEqual((lot.crop, lot.place, lot.holder, lot.quantity), ("orchard", "dock", "li", 3))
        self.assertEqual(lot.expires, 150)
        self.assertEqual(c.harvest.history(receipt)[0].related, "activity/buy/1")
        self.assertEqual(c.harvest.lot("activity/buy/1").quantity, 0)
        self.assertEqual(c.harvest.lot("orchard").quantity, 2)
        self.assertEqual(c.atlas.budgets("li")["walk"], 8)
        self.assertTrue(c.calendar.busy("li", "river", 103, 109))
        self.assertEqual(c.now, Fraction(9, 2))
        self.assertEqual([c.markets.balance(k) for k in ("lin", "li", "boat hire")], [12, 5, 3])
        self.assertFalse(c.known("pc"))
        c.markets.fund("pc", 18, "Wages")
        c.services.set("boat", Service("dock", "Plums", 6, provider="li"), reason="Landing")
        c.markets.buy("boat", "pc", "li", 3, stock=receipt, share="supper")
        c.harvest.use("supper", 2, reason="Eat")
        c = self.reload()
        self.assertEqual(c.markets.balance("li"), 23)
        balance = c.harvest.balance("orchard")
        self.assertEqual((balance.total, balance.fresh, balance.lost, balance.used), (6, 3, 1, 2))

    def test_following_leg_cannot_renew_expiry_or_recover_previous_loss(self):
        self.plan("haul", 6, replace(self.haul, loss=2))
        self.plan("continue", 11, Haul("steps", "gate", 4, stock="activity/haul/1",
                                       crop="home", quantity=2, loss=1), place="dock")
        self.begin()
        self.c.background.run()
        c = self.reload()
        self.assertEqual(c.atlas.position("li"), "gate")
        last = c.harvest.lot("activity/continue/1")
        self.assertEqual((last.expires, last.quantity, last.place), (150, 1, "gate"))
        self.assertEqual(c.harvest.lot("home").quantity, 2)
        self.assertEqual(c.harvest.balance("home").lost, 3)
        self.assertEqual(c.harvest.balance("home").total, 6)
        c.advance(10)
        self.assertEqual(c.harvest.balance("home").spoiled, 3)

    def test_spoilage_or_total_loss_still_charges_the_real_journey(self):
        for loss in (0, 4):
            self.setUp()
            c = self.c
            c.harvest.reap("short", replace(self.crop, holder="li", shelf_life=6))
            move = replace(self.haul, stock="short", crop="short", loss=loss)
            c.personality.set("li", Temperament(("trade",)), reason="Income")
            c.personality.pursue("haul", "li", "mill", (
                Goal("Deliver", "trade", (move,), target=1),), first=106, reason="Save the fruit")
            self.begin()
            c.background.run()
            c = self.reload()
            self.assertEqual(c.atlas.position("li"), "dock")
            self.assertEqual(c.markets.balance("boat hire"), 3)
            self.assertEqual(c.harvest.available("activity/haul/1"), 0)
            self.assertEqual(c.harvest.balance("short").lost, loss)
            self.assertEqual(c.harvest.balance("short").spoiled, 6 - loss)
            self.assertEqual(c.personality.progress("haul"), {"Deliver": 0})
            self.assertEqual(c.background.history("haul")[0].successes, 0)
            self.assertEqual(c.personality.memory("li", "Deliver", "setback"), ("activity/haul/1",))

    def test_expiry_while_waiting_for_boarding_leaves_stock_at_origin(self):
        c = self.c
        c.harvest.reap("short", replace(self.crop, holder="li", shelf_life=4))
        c.atlas.revise_route("ferry", replace(self.route, departures=(104,)), reason="One boat")
        self.plan("haul", 10, replace(self.haul, minutes=10, stock="short", crop="short"))
        self.begin()
        c.background.run()
        self.assertEqual(c.harvest.lot("short").quantity, 6)
        self.assertEqual(c.atlas.position("li"), "mill")
        self.assertEqual(self.reload().markets.balance("boat hire"), 0)

    def test_shared_departure_reserves_the_gross_load_including_later_loss(self):
        c = self.c
        c.atlas.revise_route("ferry", replace(self.route, departures=(104,)), reason="One boat")
        self.plan("haul", 10, replace(self.haul, minutes=10, loss=1))
        self.plan("walk", 10, Traverse("ferry", "dock", 8), actor="wu")
        self.begin()
        race = c.background.run()
        self.assertEqual(race.reason, "conflict")
        self.assertIn("departure/ferry", race.disputed)
        self.assertEqual(c.markets.balance("boat hire"), 0)
        self.assertEqual(c.harvest.lot("home").quantity, 6)
        c.background.act("haul", reason="Li booked first.")
        c = self.reload()
        c.background.run()
        self.assertEqual(c.atlas.position("wu"), "mill")
        self.assertEqual(c.atlas.position("li"), "dock")
        self.assertEqual(c.atlas.budgets("li")["walk"], 8)

    def test_wrong_owner_crop_lock_capacity_hazard_and_short_purse_are_atomic(self):
        for issue in ("owner", "crop", "lock", "weight", "unknown", "hazard", "budget",
                      "fee", "payee", "missing", "actor", "quantity", "departure"):
            with self.subTest(issue=issue):
                self.setUp()
                c = self.c
                move = self.haul
                if issue == "owner":
                    move = replace(move, crop="orchard", stock="orchard")
                elif issue == "crop":
                    move = replace(move, crop="orchard")
                elif issue == "lock":
                    c.harvest.set_store("bin", Store("mill", "Cool"), reason="Storage")
                    c.harvest.stow("home", "bin", reason="Put away")
                    c.harvest.set_store("bin", Store("mill", "Cool", locked=True), reason="Close")
                elif issue == "weight":
                    move = replace(move, quantity=5, loss=2)
                elif issue in ("unknown", "hazard"):
                    cargo = replace(self.crop, holder="li", weight=None if issue == "unknown" else 1,
                                    hazards=("fire",) if issue == "hazard" else ())
                    c.harvest.reap("other", cargo)
                    move = replace(move, crop="other", stock="other")
                elif issue == "budget":
                    c.atlas.set_budget("li", "walk", 5, reason="Tired")
                elif issue == "fee":
                    move = replace(move, keep=18)
                elif issue == "payee":
                    move = replace(move, payee="pc")
                elif issue == "missing":
                    move = replace(move, stock="activity/sale/1")
                elif issue == "quantity":
                    move = replace(move, quantity=7)
                elif issue == "departure":
                    c.atlas.set_route_conditions("ferry", closed=True, reason="Flood")
                self.plan("haul", 6, move)
                if issue == "actor":
                    c.background.protect("li")
                self.begin()
                c.background.run()
                c = self.reload()
                self.assertEqual(c.atlas.position("li"), "mill")
                self.assertEqual(c.markets.balance("li"), 20)
                self.assertEqual(c.harvest.lot("home").quantity, 6)
                self.assertEqual(c.harvest.lot("orchard").quantity, 6)
                self.assertFalse(c.calendar.busy("li", "river", 100, 106))
                with self.assertRaises(KeyError):
                    c.harvest.lot("activity/haul/1")

    def test_inaccessible_store_cannot_be_backdated_to_before_unlocking(self):
        c = self.c
        c.harvest.set_store("bin", Store("mill", "Cool"), reason="Storage")
        c.harvest.stow("home", "bin", reason="Put away")
        c.harvest.set_store("bin", Store("mill", "Cool", locked=True), reason="Night")
        self.plan("early", 6, self.haul)
        self.plan("haul", 11, self.haul)
        c.advance(2)
        c.harvest.set_store("bin", Store("mill", "Cool"), reason="Open")
        self.begin()
        c.background.run(limit=1)
        self.assertEqual(c.atlas.position("li"), "mill")
        c = self.reload()
        c.background.run()
        self.assertIsNone(c.harvest.lot("activity/haul/1").store)
        self.assertEqual(c.harvest.lot("home").store, "bin")
        self.assertEqual(c.harvest.lot("home").quantity, 2)

    def test_real_expedition_load_and_provisions_count_separately(self):
        c = self.c
        c.expeditions.organise("trek", Trek("Trade", "Dock", "Ring bell"))
        c.expeditions.join("trek", "li", Traveller("Fruit", "Before dusk", load=3))
        c.harvest.reap("ration", replace(self.crop, holder="li", unit="daily portion"))
        move = replace(self.haul, trek="trek", pack="ration", days=1)
        self.plan("full", 6, move)
        self.plan("light", 9, replace(move, quantity=3))
        self.begin()
        c.background.run(limit=1)
        self.assertEqual(c.harvest.balance("ration").used, 0)
        c = self.reload()
        c.background.run()
        self.assertEqual(c.harvest.balance("ration").used, 1)
        self.assertEqual(c.harvest.lot("activity/light/1").quantity, 3)
        self.assertEqual(len(self.reload().expeditions.results("trek", "li")), 1)

    def test_duplicate_lot_key_changes_nothing(self):
        c = self.c
        c.harvest.reap("activity/haul/1", replace(self.crop, holder="li"))
        self.plan("haul", 6, self.haul)
        self.begin()
        c.intervals.step()
        raw = c.dumps()
        with self.assertRaises(ValueError):
            c.background.run()
        self.assertEqual(c.dumps(), raw)
        self.assertEqual(c.atlas.position("li"), "mill")
        self.assertEqual(c.markets.balance("li"), 20)

    def test_freight_must_specify_honest_cost_and_loss(self):
        for fields in (dict(payee=""), dict(fee=0), dict(loss=5), dict(quantity=True),
                       dict(trek="journey", pack="home", days=1), dict(keep=-1)):
            with self.assertRaises(ValueError):
                replace(self.haul, **fields)
        with self.assertRaises(ValueError):
            self.plan("own", 6, replace(self.haul, payee="li"))

    def test_replay_rejects_changed_receipts(self):
        c = self.c
        self.plan("haul", 6, self.haul)
        self.begin()
        c.background.run()
        for change in ("loss", "fee", "version"):
            data = json.loads(c.dumps())
            act = next(e for e in data["events"] if e[1:3] == ["act", "haul"])
            if change == "version":
                data["format"] = "lw-32"
            elif change == "loss":
                act[4]["choice"]["action"]["loss"] = 2
            else:
                payment = next(e for e in act[-1] if e[0:2] == ["market", "pay"])
                payment[4] = 2
            with self.subTest(change=change), self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
