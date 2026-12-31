"""Local time, movement, weather, contested territory and limited information."""

import json
import unittest
from dataclasses import replace
from fractions import Fraction as F

from living_wuxia import (
    Chronicle, Claim, Conditions, Environment, Leg, Place, Route, Vein,
)
from living_wuxia.examples import reed_sky


class Timetables(unittest.TestCase):
    def test_exact_boundary_and_finite_service(self):
        ferry = Route("a", "b", duration=5, departures=(4, 34), period=60)
        self.assertEqual(ferry.next_departure(4), 4)
        self.assertEqual(ferry.next_departure(4 + F(1, 10**20)), 34)
        self.assertEqual(ferry.next_departure(34 + F(1, 3)), 64)
        self.assertEqual(ferry.next_departure(60 * 10**18 + 34), 60 * 10**18 + 34)
        self.assertIsNone(replace(ferry, period=None).next_departure(35))

    def test_invalid_inputs(self):
        for args in ({"duration": None}, {"duration": False}, {"duration": -1},
                     {"distance": 0.5}, {"departures": (1, 1)}, {"period": 30},
                     {"departures": (30,), "period": 30}, {"capacity": -1},
                     {"excludes": ("cart",), "requires": ("cart",)}, {"requires": "cart"}):
            with self.subTest(args=args), self.assertRaises((ValueError, TypeError)):
                Route("a", "b", **{"duration": 10, **args})
        for first, last in ((True, 3), (1, 2.0), (1, 1)):
            with self.assertRaises((ValueError, TypeError)):
                Leg("way", "a", "b", "walk", first, last)

    def test_distance_only_needs_speed_and_mode(self):
        a = reed_sky().atlas
        self.assertIsNone(a.plan("willowwake", "quay", modes=("flight",)))
        with self.assertRaises(ValueError):
            a.plan("willowwake", "quay", speeds={"flight": 1, " flight": 2})
        with self.assertRaises(ValueError):
            a.plan("willowwake", "quay", actor="M", limits={"flight": 0, "flight ": 60})


class AtlasTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("coast")
        c.add_world("basin", 3, parent="coast", reading=40)
        a = self.a = c.atlas
        for name in ("start", "pass", "harbour"):
            a.add_place(name, Place("basin", name))
        a.add_route("stairs", Route("start", "pass", duration=15))
        a.add_route("ferry", Route("pass", "harbour", mode="ferry", duration=12,
                                   departures=(0,), period=30, capacity=3))
        a.locate("guest", "start", reason="At the inn")

    def test_trip_is_local_and_only_approved_leg_is_committed(self):
        a, c = self.a, self.c
        trip = a.plan("start", "harbour", modes=("walk", "ferry"))
        self.assertEqual((trip.start, trip.waiting, trip.arrival), (40, 5, 72))
        self.assertEqual(c.now, 0)
        a.travel("guest", trip.legs[0])
        self.assertEqual(c.now, 5)
        self.assertEqual(a.position("guest"), "pass")
        saved = c.dumps()
        with self.assertRaises(ValueError):
            a.travel("guest", trip.legs[0])
        with self.assertRaises(ValueError):
            a.travel("guest", trip.legs[1], load=4)
        self.assertEqual(saved, c.dumps())
        restored = Chronicle.loads(saved)
        restored.atlas.travel("guest", trip.legs[1], load=3)
        self.assertEqual(restored.now, F(32, 3))
        self.assertEqual(restored.reading("basin"), 72)
        self.assertEqual(restored.atlas.position("guest"), "harbour")
        self.assertEqual(Chronicle.loads(restored.dumps()).dumps(), restored.dumps())
        self.assertIsNone(a.plan("harbour", "pass", modes=("ferry",)))

    def test_later_arrival_saves_enough_for_the_second_flight(self):
        a, c = self.a, self.c
        a.add_route("glide", Route("start", "pass", mode="flight", duration=5))
        a.add_route("fly", Route("pass", "harbour", mode="flight", duration=10))
        a.add_route("back", Route("harbour", "pass", mode="flight", duration=8))
        a.set_budget("guest", "flight", 10, reason="Known safe limit")
        options = dict(actor="guest", modes=("walk", "flight"))
        trip = a.plan("start", "harbour", **options)
        self.assertEqual([leg.route for leg in trip.legs], ["stairs", "fly"])
        for leg in trip.legs:
            a.travel("guest", leg)
        again = Chronicle.loads(c.dumps()).atlas
        self.assertEqual(again.budgets("guest"), {"flight": 0})
        self.assertIsNone(again.plan("harbour", "pass", limits={"flight": 20}, **options))
        again.set_budget("guest", "flight", 8, reason="Recovered after rest")
        self.assertIsNotNone(again.plan("harbour", "pass", **options))

    def test_delays_stack_and_removing_rain_leaves_damage(self):
        a = self.a
        a.set_route_conditions("stairs", delay=3, reason="Usual queue")
        a.set_environment("ice", Environment("pass", "winter", "Frozen puddles",
                          "Cold current", ("stairs",), delay=2), reason="Dawn")
        for key in ("rain", "damage"):
            a.set_environment(key, Environment("pass", key, "High water",
                              "Storm", ("stairs",), closed=True), reason="Overflow")
        a.set_environment("rain", None, reason="Clear sky")
        self.assertIsNone(a.plan("start", "pass"))
        a = Chronicle.loads(self.c.dumps()).atlas
        self.assertIn("damage", a.environments("pass"))
        a.set_environment("damage", None, reason="Stair repaired")
        self.assertEqual(a.plan("start", "pass").arrival, 60)
        self.assertEqual(a.route("stairs").duration, 15)

    def test_misleading_maps_are_separate_from_events(self):
        a = self.a
        a.report("pilot", "stairs", "A visit")
        a.report("guide", "track", "A guess",
                 route=Route("start", "pass", duration=3), conditions=Conditions())
        self.c.advance(1)
        a.set_route_conditions("stairs", closed=True, reason="Secret order")
        a.add_route("secret", Route("start", "pass", duration=1))
        a = Chronicle.loads(self.c.dumps()).atlas
        self.assertEqual(a.plan("start", "pass").arrival, 44)
        self.assertEqual(a.plan("start", "pass", observer="guide").arrival, 46)
        self.assertIsNone(a.plan("start", "pass", observer="stranger"))
        self.assertIsNone(a.plan("start", "unknown", observer="stranger"))
        stale = a.plan("start", "pass", observer="pilot")
        self.assertEqual(stale.arrival, 58)
        self.assertNotIn("Secret order", repr(a.reports("pilot", "stairs")))
        with self.assertRaises(ValueError):
            a.travel("guest", stale.legs[0])
        a.report("pilot", "stairs", "Messenger")
        self.assertIsNone(a.plan("start", "pass", observer="pilot"))
        self.assertEqual([r.received for r in a.reports("pilot", "stairs")], [0, 1])

    def test_new_terrace_changes_the_lift_without_updating_old_maps(self):
        c = reed_sky()
        a = c.atlas
        a.report("clerk", "lift", "Last year's survey")
        a.revise_route("lift", replace(a.route("lift"), destination="apricot",
                                     duration=4, distance=F(3, 50)), reason="New terrace")
        a = Chronicle.loads(c.dumps()).atlas
        self.assertIsNone(a.plan("east-rim", "east-floor", modes=("lift",)))
        self.assertEqual(a.plan("east-rim", "apricot", modes=("lift",)).arrival, 4)
        self.assertEqual(a.plan("east-rim", "east-floor", observer="clerk",
                                modes=("lift",)).arrival, 12)

    def test_claims_do_not_close_a_route_or_reveal_owner_to_visitors(self):
        a = self.a
        for key, holder, layer in (("law", "judge", "surface"), ("lease", "crew", "surface"),
                                   ("spring", "temple", "underground")):
            a.set_claim(key, Claim("pass", holder, key, layer), reason="Registry")
        a.set_claim("lease", None, reason="Expired")
        a = Chronicle.loads(self.c.dumps()).atlas
        self.assertEqual(set(a.claims("pass")), {"law", "spring"})
        self.assertEqual(set(a.claims("pass", "surface")), {"law"})
        self.assertEqual(a.plan("start", "pass").arrival, 55)
        self.assertEqual(self.c.known("guest"), ())

    def test_vein_draw_uses_local_elapsed_once_across_travel_and_rate_change(self):
        a, c = self.a, self.c
        a.add_vein("seam", "pass", Vein(20, 20, 2, 8))
        a.set_draw("seam", {"floor": 2, "baths": 1}, reason="Baths open")
        self.assertEqual(a.preview_flow("seam", 10).shortage_at, 20)
        self.assertEqual(a.vein("seam").reserve, 20)
        a.travel("guest", a.plan("start", "pass").legs[0])
        self.assertEqual(a.vein("seam").reserve, 5)
        c.change_rate("basin", F(1, 2), "Winter")
        c.advance(10)
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(restored.atlas.vein("seam").reserve, 0)
        self.assertEqual(restored.atlas.delivered("seam"), {"floor": 40, "baths": 20})
        restored.atlas.set_draw("seam", {}, reason="Rest")
        restored.advance(10)
        self.assertEqual(restored.atlas.vein("seam").reserve, 10)
        self.assertEqual(restored.dumps(), Chronicle.loads(restored.dumps()).dumps())

    def test_invalid_map_writes_are_atomic(self):
        a, c = self.a, self.c
        a.add_place("beach", Place("coast", "Beach"))
        saved = c.dumps()
        for attempt in (
            lambda: a.add_place("island", Place("basin", "Isle", parent="beach")),
            lambda: a.add_place("start", Place("basin", "Duplicate")),
            lambda: a.add_route("x", Route("start", "beach", duration=50)),
            lambda: a.add_route("y", Route("start", "missing", duration=50)),
            lambda: a.set_environment("x", Environment("beach", "fog", "X", "Y", ("stairs",)), reason="Z"),
            lambda: a.locate("guest", "missing", reason="Unverified"),
        ):
            with self.assertRaises((KeyError, ValueError)):
                attempt()
            self.assertEqual(c.dumps(), saved)
        malformed = json.loads(saved)
        route = next(e[3] for e in malformed["events"] if e[:2] == ["atlas", "route"])
        route["departures"] = "12"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(malformed))

    def test_legacy_chronicle_round_trip(self):
        old = '{"format":"lw-1","events":[["world","sky","1",null,"0"],["advance","15"]]}'
        loaded = Chronicle.loads(old)
        self.assertEqual(json.loads(loaded.dumps()), json.loads(old))
        loaded.atlas.add_place("city", Place("sky", "A city"))
        updated = json.loads(loaded.dumps())
        self.assertEqual(updated["format"], "lw-2")
        self.assertEqual(Chronicle.loads(loaded.dumps()).now, 15)
        updated["format"] = "lw-1"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(updated))

    def test_settlement_can_move_or_change_name_without_losing_records(self):
        a = self.a
        a.add_place("yard", Place("basin", "Kiln", parent="start"))
        a.add_place("pier", Place("basin", "Clay pier", parent="yard"))
        a.set_claim("rent", Claim("yard", "Potters", "Lease"), reason="Charter")
        a.add_route("kiln-way", Route("pass", "yard", duration=12))
        before = self.c.dumps()
        for invalid in (Place("coast", "Quay"), Place("basin", "Quay", parent="pier")):
            with self.assertRaises(ValueError):
                a.revise_place("yard", invalid, reason="Survey")
            self.assertEqual(self.c.dumps(), before)
        a.revise_place("yard", replace(a.place("yard"), name="Clay Quay", aliases=("Kiln",),
                       parent="harbour"), reason="A new bank joins the port")
        a = Chronicle.loads(self.c.dumps()).atlas
        self.assertEqual(a.places_named("basin", "Kiln"), ("yard",))
        self.assertEqual(a.place("yard").parent, "harbour")
        self.assertEqual(a.place("pier").parent, "yard")
        self.assertEqual(a.claims("yard")["rent"].holder, "Potters")
        self.assertEqual(a.plan("pass", "yard").arrival, 52)

    def test_seasonal_change_keeps_draws_and_prior_delivery(self):
        a, c = self.a, self.c
        a.add_vein("pool", "pass", Vein(6, 12, 2, 3))
        a.set_draw("pool", {"farm": 2}, reason="Planting")
        c.advance(1)
        a.revise_vein("pool", replace(a.vein("pool"), renewal=0), reason="Drought")
        self.assertEqual(a.preview_flow("pool", 2).shortage_at, 3)
        c.advance(2)
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(restored.atlas.delivered("pool"), {"farm": 12})
        self.assertEqual(restored.atlas.vein("pool").reserve, 0)
        self.assertEqual(restored.dumps(), c.dumps())
