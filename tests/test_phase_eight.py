"""Integration across attention, residence, the calendar, survival and disclosure."""

from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
import json
import unittest

from living_wuxia import Chronicle, Interior, Reserve, sustain_rate
from living_wuxia.__main__ import inner_demo
from living_wuxia.inner_scenes import funeral_embassy, ordinary_light, red_flakes, winter_sun
from living_wuxia.renewal import assess_core, three_islands
from living_wuxia.seasons import DAY, YEAR, wheel_of_seasons, white_moth


class InnerWorldExamples(unittest.TestCase):
    def test_eight_openings_replay_without_printing_private_causes(self):
        for scene, spoken, hidden in (
            ("stones", "seven washers", "ribbon of air"),
            ("pears", "Twenty-four baskets", "six blue knots"),
            ("moth", "eighteen days", "enough silver"),
            ("vale", "ferry sleeve", "divided ripening"),
            ("flakes", "Three red flakes", "A seventh is splitting"),
            ("embassy", "I mean to swim", "defeated captain"),
            ("winter", "four are cold", "the frozen seed jars"),
            ("light", "Green.", "a lantern of green silk"),
        ):
            with self.subTest(scene=scene):
                text = StringIO()
                with redirect_stdout(text):
                    raw = inner_demo(scene).dumps()
                self.assertIn(spoken, text.getvalue())
                self.assertNotIn(hidden, text.getvalue())
                self.assertIn(hidden, raw)
                self.assertEqual(json.loads(raw)["format"], "lw-8")
                self.assertEqual(Chronicle.loads(raw).dumps(), raw)

    def test_seven_save_can_continue_without_restarting_the_town(self):
        raw = three_islands().dumps()
        self.assertEqual(json.loads(raw)["format"], "lw-7")
        c = Chronicle.loads(raw)
        self.assertEqual(c.dumps(), raw)
        before = c.known("potter")
        c.interiors.found("basin", Interior("basalt", "Stone lip", "Two tidal channels",
                                            governments=("kilns",)),
                          founder="elder", reason="The third channel cooled")
        assess_core(c, coordinated=False)
        c.interiors.record("basin", "basalt", "The new kiln fires.", cause="The vent stayed shut.")
        self.assertEqual(c.progression.get("elder").rank, 7)
        self.assertEqual(c.known("potter"), before)
        self.assertEqual(c.interiors.get("basin").profile.governments, ("kilns",))
        replay = Chronicle.loads(c.dumps())
        self.assertEqual(replay.dumps(), c.dumps())
        wrong = json.loads(c.dumps())
        wrong["format"] = "lw-7"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(wrong))

    def test_white_moth_missed_tide_and_the_return_trip(self):
        c = white_moth()
        self.assertEqual((c.now, c.reading("moth")), (5 * DAY, 18 * DAY))
        self.assertEqual(c.longevity.exposure("visitor").elapsed, 18 * DAY)
        self.assertEqual(c.people.experience("trader").elapsed, 5 * DAY)
        self.assertTrue(c.calendar.active("sale"))
        self.assertFalse(c.known("visitor", "quay"))
        remaining = c.calendar.next("pattern").start - c.reading("moth")
        self.assertEqual(c.reference_duration("moth", remaining), DAY)
        c.advance(DAY)
        self.assertFalse(c.calendar.active("sale"))
        self.assertTrue(c.calendar.active("pattern"))
        c.gates.cross("return", "visitor", anchor="The case", exit_plan="Stay on the quay",
                      reason="Try to catch another boat")
        c.advance(30)
        self.assertEqual(c.longevity.exposure("visitor").elapsed, 20 * DAY + 30)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_fifty_years_with_zero_partial_exact_or_extra_charge(self):
        for charge, years in ((0, 50), (20, 2030), (50, 5000), (60, 5000)):
            c = wheel_of_seasons(charge)
            powered = sustain_rate(c, "fields", 50 * YEAR, body="sleeper", reserve="summer",
                                   per_minute=Fraction(1, YEAR), fallback=1, reason="Wheel")
            self.assertEqual(powered, min(charge, 50) * YEAR)
            self.assertEqual(c.reading("fields"), years * YEAR)
            self.assertEqual(c.ratio("coast", "fields"), 100 if charge > 50 else 1)
            self.assertEqual(c.reserves.get("sleeper", "summer").amount, max(charge - 50, 0))
            self.assertEqual(c.people.experience("sleeper").active, 0)
            self.assertEqual(c.longevity.exposure("sleeper").elapsed, 50 * YEAR)
            self.assertFalse(c.known("sleeper"))
            if charge <= 50:
                self.assertEqual(c.interiors.get("fields").when, charge * YEAR)
            self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_outlet_stops_an_unfunded_skip_before_its_first_minute(self):
        c = wheel_of_seasons()
        c.reserves.set("sleeper", "summer", Reserve(20, 20, 2), reason="Cracked wheel")
        raw = c.dumps()
        with self.assertRaises(ValueError):
            sustain_rate(c, "fields", 5 * YEAR, body="sleeper", reserve="summer",
                         per_minute=Fraction(1, YEAR), fallback=1, reason="Three summers short")
        self.assertEqual(c.dumps(), raw)

    def test_a_keeper_can_cut_the_warning_with_the_contest_still_live(self):
        c = red_flakes()
        p = c.people
        old = c.known("owner")
        grip = p.mind("owner").attachment("owner").hold
        with self.assertRaises(ValueError):
            p.perceive("image", "sight", "trees", "The blade", "Six props")
        c.interiors.record("vale", "orchard", "Yun wraps the last hinge.", cause="Help arrived.")
        c.gates.close("frost", reason="Cut the copper")
        self.assertIsNone(c.gates.preview("frost", "signal"))
        self.assertEqual(c.known("owner"), old)
        self.assertEqual(c.bouts.get("sleeve").status, "live")
        p.attend("owner", ("image",))
        p.perceive("image", "sight", "trees", "Across the orchard", "A white strip on a tree.")
        self.assertEqual(p.mind("owner").attachment("owner").hold, grip)
        with self.assertRaises(ValueError):
            c.bouts.exchange("sleeve", "move", "A fresh parry while looking into the grove")
        c.bouts.exchange("sleeve", "pause", "The judge calls for a new loop.")
        self.assertEqual(c.bouts.get("sleeve").status, "paused")
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_the_sea_tortoise_can_leave_without_sinking_the_ports(self):
        c = funeral_embassy()
        self.assertEqual(c.people.experience("ancestor").state, "ended")
        self.assertEqual(c.atlas.position("envoy"), "beach")
        self.assertEqual(c.interiors.get("sound").host, "")
        self.assertFalse(c.social.agreed("pier"))
        for key in ("inland", "seaward"):
            c.gates.close(key, reason="Old Apricot dives.")
        before = c.reading("sound")
        c.advance(DAY)
        self.assertEqual(c.reading("sound") - before, 3 * DAY)
        self.assertEqual(c.interiors.get("sound").profile.governments, ("ports",))
        self.assertEqual(len(c.atlas.claims("pier")), 2)
        self.assertIsNone(c.gates.preview("inland", "body"))
        self.assertTrue(c.interiors.active("sound"))

    def test_local_array_test_precedes_outer_search_and_the_ward_cannot_take_heat(self):
        c = winter_sun()
        self.assertEqual(c.reading("terraces"), 90 * YEAR)
        self.assertIsNone(c.gates.preview("heat", "power"))
        self.assertEqual(len(c.gates.history("heat")), 1)
        self.assertEqual(c.reserves.get("keeper", "rays").amount, 4)
        c.advance(c.reference_duration("terraces", DAY))
        self.assertTrue(c.calendar.active("test"))
        self.assertFalse(c.calendar.active("order"))
        self.assertFalse(c.known("alchemist", "test"))

    def test_heat_spent_only_once_when_the_mirrors_allow_it(self):
        c = winter_sun()
        draw = dict(effect="Warm the outer kiln", reason="Half the order", draw=("keeper", "rays"))
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.gates.conduct("heat", "power", 2, **draw)
        self.assertEqual(before, c.dumps())
        c.gates.reopen("heat", reason="The canal subscribers offer two rays.")
        c.gates.conduct("heat", "power", 2, **draw)
        self.assertEqual(c.reserves.get("keeper", "rays").amount, 2)
        c.reserves.spend("keeper", {"rays": 2}, reason="Warm the barley overnight")
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.gates.conduct("heat", "power", 1, **draw)
        self.assertEqual(c.dumps(), before)
        self.assertEqual(Chronicle.loads(before).dumps(), before)
        self.assertEqual(len(c.gates.history("heat")), 2)

    def test_lantern_colour_carries_no_name_or_reply(self):
        c = ordinary_light()
        self.assertEqual(len(c.known("owner", "lamp")), 10)
        self.assertEqual(c.longevity.exposure("maker").elapsed, 9 * YEAR)
        self.assertFalse(c.known("owner", "colour"))
        self.assertNotIn("Ge", repr(c.known("owner")))
        self.assertIsNone(c.gates.preview("colour", "voice"))
        self.assertEqual(c.gates.preview("colour", "sense").entry, 10 * YEAR)
