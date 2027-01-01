"""Run the six districts with and without a traveller at the counter."""

import unittest

from living_wuxia import Body, Chronicle, Clause, Person, Step, Travel, TurnAttempt
from living_wuxia.era_scale import ReedDate, YEAR
from living_wuxia.origin_peoples import KIN, body
from living_wuxia.origin_regions import REGIONS, district


def visit(origin, place="home", form=None):
    c = Chronicle()
    district(c, origin)
    c.people.add_person("guest", Person("Hu"), form or Body("Human"), place=place)
    return c


class OriginRegionTests(unittest.TestCase):
    def replay(self, c):
        raw = c.dumps()
        other = Chronicle.loads(raw)
        self.assertEqual(other.dumps(), raw)
        return other

    def wait(self, c, duration):
        key = f"rest-{c.now}"
        step = Step(Clause("act", "Rest."), TurnAttempt(
            key, "Time passes.", basis="A quiet place."), duration=duration)
        c.turns.plan(key, "guest", "Rest here.", (step,), limits="Stay in place.")
        self.assertEqual(c.turns.run(key).reason, "complete")

    def test_one_local_map_with_dated_history_and_an_annual_observance(self):
        areas = {"quince": 61_200_000_000, "basin": 61_200_000_000,
                 "roof": 3_800_000, "grove": 18_360_000_000}
        self.assertEqual(set(REGIONS), set(areas) | {"crown", "tables"})
        for origin, r in REGIONS.items():
            with self.subTest(origin=origin):
                c = Chronicle()
                district(c, origin)
                c = self.replay(c)
                self.assertEqual(c.now, 0)
                self.assertEqual(c.history.date("sky"), ReedDate(51, 1, 1, 380))
                self.assertFalse(c.intervals.current())
                with self.assertRaises(ValueError):
                    c.scenes.player()
                for site in ("home", "market", "beyond"):
                    self.assertTrue(c.atlas.contains("district", site))
                    self.assertTrue(c.atlas.contains("region", site))
                if origin in areas:
                    self.assertEqual(c.regions.containing("market").area_km2, areas[origin])
                else:
                    self.assertIsNone(c.regions.containing("market"))
                    if origin == "crown":
                        self.assertEqual(c.terrain.get("region", "area").exact, 24_000_000)
                    else:
                        self.assertEqual(c.terrain.get("district", "upper face").exact, 61)
                self.assertEqual(c.history.years_since("local-history"), r.ago)
                self.assertEqual(c.people.community("locals").languages, (r.language,))
                festival = c.calendar.routine("festival")
                self.assertEqual(festival.title, r.festival)
                self.assertTrue(c.calendar.active("festival", festival.start + YEAR, place="market"))
                self.assertFalse(c.calendar.active("festival", festival.start + festival.duration))

    def test_shortcut_checks_the_body_and_load_and_return_waits_for_the_gate(self):
        for origin, kind in (("quince", "fox"), ("basin", "crane"), ("tables", "crane"),
                             ("crown", "eel"), ("roof", "ember"), ("grove", "sapling")):
            with self.subTest(origin=origin):
                r = REGIONS[origin]
                form = body({"people": kind, "appearance": KIN[kind].appearances[0]})
                c = visit(origin, form=form)
                a = c.atlas
                self.assertEqual(a.plan("home", "market").arrival, 380 + r.walk)
                self.assertEqual(a.plan("market", "home").arrival, 380 + r.walk)
                self.assertIsNone(a.plan("home", "market", allowed_routes=("shortcut",)))
                self.assertEqual(a.plan("home", "market", actor="guest", load=4).legs[0].route,
                                 "home-market")
                self.assertIsNone(a.plan("market", "beyond", load=2 + r.need))
                self.assertEqual(a.plan("beyond", "market").waiting,
                                 -380 % r.return_period if r.return_period else 0)
                c.atlas.set_budget("guest", "walk", r.walk, reason="Morning trip.")
                step = Step(Clause("act", "Take the shortcut."), Travel("shortcut"),
                            location=r.market)
                c.turns.plan("cross", "guest", "Cross.", (step,), limits="Travel light.")
                self.assertEqual(c.turns.run("cross").reason, "complete")
                self.assertLess(c.now, r.walk)
                self.assertEqual(self.replay(c).atlas.position("guest"), "market")

    def test_delivery_consumes_real_goods_after_inspection_and_enables_a_finite_yield(self):
        for origin, r in REGIONS.items():
            with self.subTest(origin=origin):
                c = visit(origin)
                h = r.habitat
                self.wait(c, 12)
                self.assertEqual(c.harvest.available("stock"), r.stock - r.need)
                self.assertEqual(c.markets.balance("vendor"), r.need * r.price)
                self.assertEqual(c.markets.balance("carrier"), 0)
                self.assertEqual(c.atlas.position("carrier"), "market")
                self.assertFalse(c.known("guest", "request"))
                c = self.replay(c)
                self.wait(c, r.haul)
                parcel = "activity/delivery/1"
                self.assertEqual(c.harvest.lot(parcel).place, "beyond")
                self.assertFalse(c.known("carrier", "habitat/habitat"))
                self.wait(c, h.minutes)
                self.assertEqual(c.harvest.available(parcel), r.need)
                self.assertEqual(c.wilds.active("habitat"), ("damage",))
                self.assertTrue(c.known("carrier", "habitat/habitat"))
                self.assertFalse(c.known("guest", "habitat/habitat"))
                c = self.replay(c)
                self.wait(c, 1)
                self.assertEqual(c.harvest.available(parcel), 0)
                self.assertFalse(c.wilds.active("habitat"))
                self.wait(c, h.wait - 1)
                self.assertFalse(c.wilds.history("spring"))
                self.wait(c, 1)
                season, = self.replay(c).wilds.history("spring")
                self.assertEqual(season.available(h.grade), h.yield_size)

    def test_correction_or_shortage_changes_the_purchase_without_triggering_a_delivery(self):
        r = REGIONS["grove"]
        for reason, taken in (("correction", 0), ("short", 2), ("sold out", r.stock)):
            with self.subTest(reason=reason):
                c = visit("grove", "market")
                if taken:
                    c.markets.fund("guest", taken * r.price, "Money for the nursery.")
                    c.markets.buy("stall", "guest", "vendor", taken, stock="stock", share="pads")
                else:
                    c.tell("carrier", "request", "Night watch", "Wait for a second count.")
                self.wait(c, r.habitat.wait + 100)
                c = self.replay(c)
                bought = int(taken < r.stock)
                self.assertEqual(c.harvest.available("stock"), r.stock - taken - bought)
                self.assertEqual(c.markets.balance("carrier"), (r.need - bought) * r.price)
                self.assertFalse(c.simulation.history("delivery"))
                self.assertEqual(c.atlas.position("carrier"), "market")
                self.assertEqual(c.wilds.active("habitat"), ("damage",))
                self.assertFalse(c.wilds.history("spring"))

    def test_closure_after_sale_keeps_supplies_at_market_and_prevents_recovery(self):
        c = visit("roof")
        self.wait(c, 12)
        c.atlas.set_route_conditions("market-beyond", closed=True, reason="The cage is stuck.")
        self.wait(c, 600)
        c = self.replay(c)
        stock = c.harvest.lot("activity/supply/1")
        self.assertEqual((stock.holder, stock.place, stock.quantity), ("carrier", "market", 3))
        self.assertFalse(c.simulation.history("inspect"))
        self.assertEqual(c.wilds.active("habitat"), ("damage",))
        self.assertFalse(c.wilds.history("spring"))
