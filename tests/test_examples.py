"""Worked travel rulings for the two optional districts of the Reed Sky."""

from fractions import Fraction
import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.examples import reed_sky


class ReedSkyTests(unittest.TestCase):
    def setUp(self):
        self.c = reed_sky()
        self.atlas = self.c.atlas

    def test_nine_oclock_walk_beats_waiting_for_the_noon_boat(self):
        self.c.advance(9 * 60)
        before = self.c.dumps()
        walk = self.atlas.plan("willowwake", "quay", modes=("walk", "boat"))
        self.assertEqual(walk.start, 540)
        self.assertEqual(walk.arrival, 15 * 60 + 30)
        self.assertEqual([leg.route for leg in walk.legs], ["south-road"])
        boat = self.atlas.plan("willowwake", "quay", modes=("boat",))
        self.assertEqual(boat.legs[0].departure, 12 * 60)
        self.assertEqual(boat.arrival, 16 * 60)
        self.assertEqual(self.atlas.route("south-road").distance, 26)
        self.assertEqual(self.atlas.route("boat").distance, 30)
        self.assertEqual(self.c.reading("sky"), 540)
        self.assertEqual(self.c.dumps(), before)

    def test_flood_changes_the_walk_until_the_keeper_reopens_the_road(self):
        self.assertEqual(self.c.now, 0)
        self.c.advance(9 * 60)
        self.atlas.set_route_conditions("south-road", closed=True, reason="Flooded ford")
        resumed = Chronicle.loads(self.c.dumps())
        detour = resumed.atlas.plan("willowwake", "quay")
        self.assertEqual([leg.route for leg in detour.legs], ["ridge", "cuttings"])
        self.assertEqual(detour.arrival, 19 * 60)
        self.assertIsNone(resumed.atlas.plan("willowwake", "quay", tags=("full-width-cart",)))
        resumed.atlas.set_route_conditions("south-road", closed=False, reason="Water receded")
        self.assertEqual(resumed.atlas.plan("willowwake", "quay").arrival, 930)
        self.assertEqual(self.atlas.plan("willowwake", "quay").arrival, 1140)
        self.assertEqual(reed_sky().atlas.plan("willowwake", "quay").arrival, 390)

    def test_ferry_on_both_banks_and_the_overnight_wait(self):
        self.assertEqual(self.atlas.route("ferry").distance, Fraction(3, 5))
        self.c.advance(6 * 60)
        for origin, end in (("willowwake", "white-ox"), ("white-ox", "willowwake")):
            direct = self.atlas.plan(origin, end, modes=("ferry",))
            self.assertEqual(direct.arrival, 375)
        self.c.advance(1)
        via_pass = self.atlas.plan("willowwake", "dapple", modes=("ferry", "walk"))
        self.assertEqual(via_pass.legs[0].departure, 390)
        self.assertEqual(via_pass.arrival, 390 + 15 + 420)
        self.c.advance(11 * 60 + 30)
        tomorrow = self.atlas.plan("white-ox", "willowwake", modes=("ferry",))
        self.assertEqual(tomorrow.legs[0].departure, 24 * 60 + 360)
        self.assertEqual(tomorrow.arrival, 24 * 60 + 375)

    def test_orchards_and_the_towpath(self):
        via_town = self.atlas.plan("mulberry", "hollow")
        self.assertEqual(via_town.arrival, 270 + 240)
        direct = self.atlas.plan("mulberry", "hollow", tags=("orchard-permission",))
        self.assertEqual(direct.arrival, 360)
        self.assertEqual(direct.legs[0].route, "orchard")
        for origin, end, duration in (
            ("mulberry", "willowwake", 180),
            ("willowwake", "mulberry", 360),
        ):
            cargo = self.atlas.plan(origin, end, modes=("freight",))
            self.assertEqual(cargo.arrival, duration)

    def test_air_distance_and_usable_flight_time(self):
        self.assertEqual(self.atlas.route("flight").distance, 20)
        self.assertIsNone(self.atlas.route("flight").duration)
        self.c.advance(9 * 60)
        options = dict(modes=("flight",), speeds={"flight": 40})
        short = self.atlas.plan("willowwake", "quay", limits={"flight": 10}, **options)
        self.assertIsNone(short)
        enough = self.atlas.plan("willowwake", "quay", limits={"flight": 30}, **options)
        self.assertEqual(enough.arrival, 570)
        self.assertEqual(enough.legs[0].route, "flight")

    def test_three_bell_courts_at_three_levels(self):
        keys = self.atlas.places_named("sky", "Bell Court")
        self.assertCountEqual(keys, ("sunmarket", "apricot", "underpaint"))
        self.assertEqual({self.atlas.place(key).elevation for key in keys}, {0, -60, -240})
        self.assertEqual(self.atlas.place("west-rim").parent, "sunmarket")
        self.assertEqual(self.atlas.place("east-floor").parent, "underpaint")
        self.assertIsNone(self.atlas.plan("quay", "east-rim", modes=("walk", "boat")))

    def test_east_lift_has_no_ledge_stop_even_when_boarding_now(self):
        self.c.advance(9 * 60)
        self.assertIsNone(self.atlas.plan("east-rim", "apricot", modes=("lift",)))
        ledge = self.atlas.plan("east-rim", "apricot", modes=("walk", "lift"))
        self.assertEqual([leg.route for leg in ledge.legs], ["rim", "upper-stair"])
        self.assertEqual(ledge.arrival, 540 + 15 + 20)
        down = self.atlas.plan("east-rim", "east-floor", modes=("lift",))
        self.assertEqual(down.arrival, 552)
        self.c.advance(1)
        missed = self.atlas.plan("east-rim", "east-floor", modes=("lift",))
        self.assertEqual(missed.legs[0].departure, 600)
        self.assertEqual(missed.arrival, 612)

    def test_loaded_bed_and_closed_cradle(self):
        self.assertEqual(self.atlas.plan("west-rim", "west-floor").arrival, 80)
        self.assertEqual(self.atlas.plan("west-floor", "west-rim").arrival, 120)
        self.atlas.set_route_conditions("lift", closed=True, reason="New terrace")
        options = dict(modes=("walk", "lift"), tags=("assembled-bed",))
        self.assertIsNone(self.atlas.plan("east-rim", "east-floor", **options))
        cart = self.atlas.plan("east-rim", "east-floor", modes=("cart",), tags=options["tags"])
        self.assertEqual(cart.arrival, 2 * 24 * 60)
        on_foot = self.atlas.plan("east-rim", "east-floor", modes=("walk", "lift"))
        self.assertEqual(on_foot.arrival, 15 + 20 + 60 + 10)

    def test_geography_demo_save_is_still_at_the_decision(self):
        import subprocess
        import sys
        from pathlib import Path
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as folder:
            path = Path(folder) / "session.json"
            output = subprocess.run(
                [sys.executable, "-m", "living_wuxia", "--geography", "--save", str(path)],
                check=True, capture_output=True, text=True,
            ).stdout
            resumed = Chronicle.loads(path.read_text(encoding="utf-8"))
        self.assertIn("15:30", output)
        self.assertIn("19:00", output)
        self.assertIn("16:00", output)
        self.assertIn("09:30", output)
        self.assertEqual(resumed.now, 540)
        self.assertEqual(resumed.atlas.position("Mei"), "willowwake")
        self.assertEqual(resumed.atlas.vein("mist").reserve, 30)
        self.assertEqual(len(resumed.atlas.claims("white-ox")), 2)
        old = resumed.atlas.plan("willowwake", "quay", observer="Mei")
        with self.assertRaises(ValueError):
            resumed.atlas.travel("Mei", old.legs[0])
        self.assertEqual(resumed.now, 540)

    def test_proven_short_flight_reaches_the_paper_yard(self):
        a = self.atlas
        a.locate("courier", "east-rim", reason="At the upper balcony")
        a.set_budget("courier", "flight", 1, reason="One minute of controlled descent")
        options = dict(modes=("walk", "lift", "flight"), actor="courier")
        self.assertEqual(a.plan("east-rim", "apricot", **options).arrival, 35)
        speed = {"flight": 6}
        trip = a.plan("east-rim", "apricot", speeds=speed, **options)
        self.assertEqual(trip.arrival, Fraction(3, 5))
        a.travel("courier", trip.legs[0], speeds=speed)
        self.assertEqual(a.budgets("courier"), {"flight": Fraction(2, 5)})
        self.assertIsNone(a.plan("apricot", "east-rim", modes=("flight",),
                                 actor="courier", speeds=speed))

    def test_two_copies_of_an_old_chart_have_one_origin(self):
        a = self.atlas
        a.report("pilot", "ferry", "Winter survey")
        a.set_route_conditions("ferry", closed=True, reason="Ice")
        a.report("pilot", "ferry", "Morning visit")
        self.c.advance(60)
        a.copy_report("clerk", "ferry", "Printer", from_observer="pilot", index=0)
        a.copy_report("porter", "ferry", "Clerk", from_observer="clerk")
        a.copy_report("porter", "ferry", "Shop", from_observer="pilot", index=0)
        a = Chronicle.loads(self.c.dumps()).atlas
        first, latest = a.reports("pilot", "ferry")
        self.assertNotEqual(first.survey, latest.survey)
        copies = a.reports("porter", "ferry")
        self.assertEqual([r.source for r in copies], ["Clerk", "Shop"])
        self.assertEqual({r.survey for r in copies}, {first.survey})
        self.assertEqual(copies[0].received, 60)
        self.assertFalse(copies[0].conditions.closed)
        self.assertTrue(latest.conditions.closed)
        with self.assertRaises(ValueError):
            a.copy_report("clerk", "ferry", "Unknown", from_observer="stranger")
