"""Dated census observations and projections in a Chronicle."""

from dataclasses import FrozenInstanceError
from fractions import Fraction as F
import json
import unittest

from living_wuxia.census import Census, Change, Count
from living_wuxia.chronicle import Chronicle
from living_wuxia.geography import Place
from living_wuxia.register import CensusRecord


class CensusBookTests(unittest.TestCase):
    def setUp(self):
        self.c = Chronicle()
        self.c.add_world("Sky", F(3, 2))
        self.c.add_world("Basin", 2, parent="Sky", reading=30)
        self.c.atlas.add_place("market", Place("Basin", "Willowwake"))
        self.book = self.c.censuses

    def fair(self):
        return self.book.record("  fair ", " market ", Census(4200, 160, 900, 1100),
                                boundary=" town and gardens ", meaning=" usual residents ",
                                source=" boat ledger ")

    def test_two_clocks_across_rate_changes_and_boundary_revision(self):
        first = self.fair()
        self.assertIsInstance(first, CensusRecord)
        self.assertEqual((first.when, first.local_time), (0, 30))
        self.assertEqual((first.series, first.place, first.source),
                         ("fair", "market", "boat ledger"))
        self.assertEqual(first.totals.midday, Count(6040))
        self.assertIsNone(first.change)
        self.c.advance(F(1, 3))
        delta = Change(births=113, deaths=81, settled=96, left=142, returned=160)
        second = self.book.project(" fair ", delta, source="revised roll")
        self.assertEqual(second.totals, Census(4186))
        self.assertEqual(second.change, delta)
        self.assertEqual(second.boundary, "town and gardens")
        self.assertEqual((second.when, second.local_time), (F(1, 3), 31))
        self.c.change_rate("Sky", F(1, 2), "quiet season")
        self.c.advance(F(1, 7))
        merger = Change(administrative_added=Count(20, 30))
        third = self.book.project("fair", merger, boundary=" both banks ", source=" survey ")
        self.assertEqual((third.when, third.local_time), (F(10, 21), F(218, 7)))
        self.assertEqual(third.totals.residents, Count(4206, 4216))
        self.assertEqual((third.boundary, third.meaning, third.source),
                         ("both banks", "usual residents", "survey"))
        self.assertEqual(self.book.history("fair"), (first, second, third))
        self.assertEqual(first.totals.residents, Count(4200))

    def test_replay_interleaved_series_and_new_projections(self):
        self.fair()
        self.c.advance(F(1, 4))
        self.book.record("visiting", "market", Census(0, 0, Count(850, 920)),
                         boundary="market", meaning="temporary lodgings", source="店")
        self.c.change_rate("Basin", F(1, 3), "frost")
        self.c.advance(33)
        self.book.project("fair", Change(returned=Count(2, 7)), source="ferryman")
        saved = self.c.dumps()
        self.assertEqual(json.loads(saved)["format"], "lw-3")
        restored = Chronicle.loads(saved)
        self.assertEqual(restored.dumps(), saved)
        for series in ("fair", "visiting"):
            self.assertEqual(restored.censuses.history(series), self.book.history(series))
        restored.advance(2)
        next_record = restored.censuses.project("fair", Change(), source="clerk")
        self.assertEqual(next_record.totals.overnight, Count(4042, 4047))
        self.assertEqual(next_record.local_time, self.book.history("fair")[-1].local_time + 1)
        self.assertEqual(self.c.dumps(), saved)

    def test_direct_recount_supersedes_projection_without_erasing_it(self):
        self.assertEqual(self.book.history("fair"), ())
        first = self.fair()
        frozen_history = self.book.history("fair")
        self.book.project("fair", Change(births=4), source="estimate")
        latest = self.fair()
        after = self.book.project("fair", Change(deaths=1), source="record")
        self.assertEqual(frozen_history, (first,))
        self.assertEqual(len(self.book.history("fair")), 4)
        self.assertIs(self.book.history("fair")[-2], latest)
        self.assertEqual(after.totals.residents, Count(4199))
        self.assertEqual(self.c.now, 0)
        with self.assertRaises(FrozenInstanceError):
            first.source = "other"
        with self.assertRaises(FrozenInstanceError):
            first.totals.absent.low = 0

    def test_invalid_input_leaves_journal_and_series_intact(self):
        first = self.fair()
        saved = self.c.dumps()
        kwargs = dict(series="new", place="market", totals=Census(5),
                      source="clerk", boundary="yard", meaning="residents")
        for key, value in (("series", ""), ("place", "elsewhere"), ("source", None),
                           ("meaning", 7), ("boundary", " "), ("totals", 5)):
            with self.subTest(key=key), self.assertRaises((ValueError, TypeError, KeyError)):
                self.book.record(**{**kwargs, key: value})
            self.assertEqual(self.book.history("new"), ())
            self.assertEqual(self.c.dumps(), saved)
        for series, change, source, boundary in (
            ("new", Change(), "clerk", None),
            ("fair", Change(returned=161), "clerk", None),
            ("fair", Change(), None, None),
            ("fair", Change(), "clerk", ""),
            ("fair", Census(2), "clerk", None),
        ):
            with self.assertRaises((ValueError, TypeError, KeyError)):
                self.book.project(series, change, source=source, boundary=boundary)
            self.assertEqual(self.c.dumps(), saved)
            self.assertEqual(self.book.history("fair"), (first,))

    def test_malformed_and_impossible_census_events(self):
        self.fair()
        self.book.project("fair", Change(returned=10), source="clerk")
        saved = self.c.dumps()
        for name, bounds in (("returned", {"low": 161, "high": 161}),
                             ("births", {"low": 1, "high": None}),
                             ("left", {"low": 2, "high": 1}),
                             ("deaths", {"low": False, "high": 0}),
                             ("settled", {"low": 0}), ("returned", 1)):
            data = json.loads(saved)
            data["events"][-1][3][name] = bounds
            with self.subTest(name=name), self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
        missing = json.loads(saved)
        del missing["events"][-2][4]["absent"]
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(missing))
        self.assertEqual(self.c.dumps(), saved)
