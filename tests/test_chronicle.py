import json
import unittest
from fractions import Fraction as F

from living_wuxia import Chronicle, Passage
from living_wuxia.calendar import shift_year, years_between
from living_wuxia.__main__ import example


class CalendarTests(unittest.TestCase):
    def test_signed_years_and_anniversaries(self):
        self.assertEqual(shift_year(-1, 1), 1)
        self.assertEqual(shift_year(1, -1), -1)
        self.assertEqual(years_between(1, 51), 50)
        self.assertEqual(years_between(-11, 51), 61)
        for start in (-500, -1, 1, 2, 99):
            for end in (-100, -1, 1, 2, 500):
                self.assertEqual(shift_year(start, years_between(start, end)), end)

    def test_invalid_labels(self):
        for start in (False, 1.5, "9", 0):
            with self.assertRaises((ValueError, TypeError)):
                years_between(start, 15)


class ChronicleTests(unittest.TestCase):
    def setUp(self):
        self.c = Chronicle()
        self.c.add_world("A")
        self.c.add_world("B", 3, parent="A")
        self.c.add_world("C", 2, parent="B")

    def test_shortcut_changes_route_only(self):
        c = self.c
        c.link("direct", Passage("A", "C", transit_duration=7))
        c.link("long", Passage("A", "B", transit_duration=21))
        self.assertEqual(c.ratio("A", "C"), 6)
        self.assertEqual(c.ratio("C", "A"), F(1, 6))
        self.assertEqual(c.ratio("B", "C"), 2)
        before = c.dumps()
        self.assertEqual(c.preview("direct"), (0, 7))
        self.assertEqual(c.dumps(), before)
        with self.assertRaises(KeyError):
            c.preview("return")

    def test_split_at_a_change_and_anchor_a_late_clock(self):
        c = self.c
        c.advance(120)
        c.change_rate("B", 1, "source failed")
        c.add_world("D", F(1, 3), parent="B", reading=800)
        c.advance(120)
        self.assertEqual([c.reading(n) for n in "ABCD"], [240, 480, 960, 840])
        self.assertEqual(c.ratio("A", "C"), 2)
        self.assertEqual(c.reference_duration("C", 30), 15)

    def test_reference_day_and_local_deadline(self):
        day = 1440
        self.assertEqual(self.c.reference_duration("B", 12 * day), 4 * day)
        self.assertEqual(self.c.reference_duration("B", 10 * day), 4800)
        self.c.advance(4 * day)
        self.assertEqual(self.c.reading("B"), 12 * day)

    def test_elapsed_time_independent_of_chunking(self):
        single = Chronicle.loads(self.c.dumps())
        single.advance(1)
        for _ in range(97):
            self.c.advance(F(1, 97))
        for name in "ABC":
            self.assertEqual(self.c.reading(name), single.reading(name))
        self.assertEqual(self.c.now, single.now)
        before = self.c.dumps()
        self.c.advance(0)
        self.assertEqual(self.c.dumps(), before)

    def test_bad_input_changes_nothing(self):
        c = self.c
        before = c.dumps()
        for bad in [lambda: c.add_world("A"), lambda: c.add_world(" "),
                    lambda: c.add_world("D", parent="D"),
                    lambda: c.change_rate("B", 0, "lost"),
                    lambda: c.change_rate("A", 5, ""),
                    lambda: c.advance(-1), lambda: c.advance(True),
                    lambda: c.advance(0.1),
                    lambda: c.link("invalid", Passage("A", "unknown"))]:
            with self.assertRaises((ValueError, TypeError, KeyError)):
                bad()
            self.assertEqual(c.dumps(), before)

    def test_testimony_can_remain_unsettled_and_conflict(self):
        c = self.c
        c.tell("guest", "fire", "neighbour", "It was arson")
        with self.assertRaises(KeyError):
            c.fact("fire")
        c.establish("fire", "Lightning")
        c.advance(10)
        c.tell("guest", "fire", "healer", "I saw a flash")
        c.tell("expert", "flue", "witness", "The chimney was shut")
        self.assertEqual(c.known("newcomer"), ())
        self.assertEqual(c.known("expert", "fire"), ())
        self.assertEqual([a.received for a in c.known("guest")], [0, 10])
        self.assertNotIn("Lightning", repr(c.known("guest")))
        with self.assertRaises(ValueError):
            c.establish("fire", "Arson")
        self.assertEqual(c.fact("fire"), "Lightning")

    def test_round_trip_preserves_future_and_does_not_replay_costs(self):
        c = example()
        c.add_world("霧", F(3, 7), reading=9)
        c.link("tide", Passage("霧", "Basin", F(2, 5), payload_limit="Voice only"))
        c.change_rate("Basin", F(1, 11), "winter")
        c.advance(F(1, 3))
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(restored.dumps(), c.dumps())
        self.assertEqual(restored.known("courier"), c.known("courier"))
        self.assertEqual(restored.preview("outer gate"), c.preview("outer gate"))
        self.assertEqual(restored.passage("tide").payload_limit, "Voice only")
        self.assertEqual(restored.fact("signal"), c.fact("signal"))
        restored.advance(21)
        self.assertEqual(restored.reading("霧") - c.reading("霧"), 9)

    def test_reject_bad_journals(self):
        data = json.loads(self.c.dumps())
        for event in (["unknown"], ["advance", "1/0"], ["world", "A", "2", None, "0"],
                      ["rate", "ghost", "3", "change"], ["link", "x", {}]):
            bad = dict(data, events=data["events"] + [event])
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(bad))
        self.assertEqual(json.loads(self.c.dumps()), data)
        with self.assertRaises(ValueError):
            Chronicle.loads('{"format":"unreleased","events":[]}')

    def test_no_silent_duplicate_fields(self):
        for text in ('{"format":"lw-1","events":[1],"events":[]}',
                     '{"format":"lw-1","events":[["link","x",{"period":1,"period":2}]]}'):
            with self.assertRaisesRegex(ValueError, "duplicate field"):
                Chronicle.loads(text)

    def test_save_is_exclusive_and_restricted_on_posix(self):
        import os
        import tempfile
        from pathlib import Path
        from living_wuxia.__main__ import save_new

        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "new.json"
            original = example()
            save_new(original, path)
            with self.assertRaises(FileExistsError):
                save_new(self.c, path)
            if os.name == "posix":
                self.assertEqual(path.stat().st_mode & 0o077, 0)
            self.assertEqual(path.read_text(encoding="utf-8"), original.dumps())
