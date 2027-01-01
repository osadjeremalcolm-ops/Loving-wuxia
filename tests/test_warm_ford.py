"""Paired histories, annual balances and both sides of the final question."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from living_wuxia import Chronicle
from living_wuxia.__main__ import main
from living_wuxia.era_scale import YEAR
from living_wuxia.ford_house import ORIGIN, stewards
from living_wuxia.ford_trade import ACCOUNTS, FUND, KITCHEN, PURSE
from living_wuxia.warm_ford import BELL, COUNT, PATHS, respond, simulate


def cli(*args):
    with patch("sys.argv", ["living_wuxia", *args]), redirect_stdout(StringIO()) as out:
        main()
        return out.getvalue()


class FordComparison(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = {path: simulate(path) for path in PATHS}

    def test_every_season_reconciles_the_two_harvests_money_and_members(self):
        for path, run in self.runs.items():
            c = run.session
            totals = run.totals()
            self.assertEqual(sum(c.markets.balance(key) for key in ACCOUNTS), PURSE)
            self.assertEqual(PURSE - c.markets.balance("grain boats"), totals["receipts"])
            self.assertEqual(c.districts.free(FUND), totals["closing treasury"])
            self.assertEqual(c.districts.owing(FUND), ())
            self.assertEqual(c.reading("burr"), 480 * YEAR)
            self.assertEqual(len(c.gates.history("husk")), 240)
            self.assertEqual(len(c.intervals.history(COUNT)), 240)
            self.assertIsNone(c.intervals.next_at(COUNT))
            self.assertEqual(c.history.date("sky").year, 291)
            self.assertEqual(len(stewards(c)), 9)
            self.assertEqual(c.scenes.player(), "lan-9")
            self.assertEqual(c.harvest.available("last-load"), 80)
            paid = [e.when // YEAR for e in c.markets.entries("diggers")]
            reserve = enrolled = 0
            for r in run.rows:
                with self.subTest(path=path, year=r.year):
                    self.assertEqual(r.terraces, 20 + sum(y < r.year for y in paid)
                                     - (4 if r.war else 0))
                    self.assertEqual(r.harvest + r.imported + r.drawn + r.shortfall,
                                     KITCHEN + r.stored + (r.war.issued if r.war else 0)
                                     + 20 * r.school.admitted + r.sold + r.relief)
                    self.assertEqual(r.reserve, reserve + r.stored - r.drawn)
                    reserve = r.reserve
                    self.assertTrue(0 <= reserve <= 1350)
                    enrolled += r.school.admitted - r.school.graduated
                    self.assertEqual(r.school.enrolled, enrolled)
                    self.assertTrue(0 <= enrolled <= 36)
                    self.assertLessEqual(r.school.advanced, r.school.graduated)
                    self.assertEqual(c.harvest.lot(f"millet-{r.year}").quantity, 0)
                    if r.war:
                        self.assertLessEqual(r.school.admitted, 2)
                        if r.war.closed:
                            self.assertEqual((r.sold, r.receipts), (0, 0))
            self.assertEqual(c.organisations.report("reeds").direct, enrolled + 2)
            if path != "peace":
                levies = [c.forces.tally(name) for name in ("ford-53", "ford-145")]
                self.assertEqual(sum(t.dead for t in levies), totals["guards lost"])
                self.assertEqual(sum(t.dead + t.discharged for t in levies), 80)
            self.assertEqual(c.harvest.balance("chestnuts @ " + str(480 * YEAR)).fresh, 80)

    def test_weather_is_paired_and_only_war_disrupts_the_first_comparison(self):
        peace = self.runs["peace"]
        self.assertEqual(peace.rows[:52], self.runs["war"].rows[:52])
        weather = [r.harvest // r.terraces for r in peace.rows]
        for run in self.runs.values():
            self.assertEqual([r.harvest // r.terraces for r in run.rows], weather)
        self.assertNotEqual(peace.rows[:5], simulate("peace", years=5, seed=52).rows)
        self.assertEqual(peace.rows[:5], simulate("peace", years=5).rows)
        self.assertEqual([self.runs[k].totals()["guards lost"] for k in PATHS], [0, 20, 13, 11, 6])
        self.assertEqual([self.runs[k].totals()["closed seasons"] for k in PATHS], [0, 9, 7, 5, 3])
        self.assertLess(self.runs["stores"].rows[52].reserve, self.runs["stores"].rows[51].reserve)
        self.assertEqual(self.runs["stores"].rows[54].reserve, 0)
        self.assertEqual(self.runs["stores"].rows[59].reserve, 1350)

    def test_three_halved_crops_after_the_first_war(self):
        for path, missed in zip(PATHS, (528, 804, 49, 118, 0), strict=True):
            run = simulate(path, years=65, blight=True)
            self.assertEqual(run.rows[:62], self.runs[path].rows[:62])
            self.assertEqual(run.totals()["kitchen shortfall"], missed)
            places = sum(r.school.admitted for r in run.rows[62:])
            self.assertEqual(places, 2 if path in ("wide", "both") else 0)
            self.assertTrue(all(not r.school.admitted for r in run.rows if r.shortfall))

    def test_a_petition_can_release_grain_when_a_full_rack_is_still_too_little(self):
        strict = simulate("stores", years=65, blight=True)
        relief = simulate("stores", years=65, blight=True, emergency=True)
        self.assertEqual(strict.rows[:-1], relief.rows[:-1])
        self.assertEqual(relief.rows[-1].drawn, 499)
        self.assertEqual(relief.rows[-1].shortfall, 0)
        self.assertEqual(strict.rows[-1].reserve - relief.rows[-1].reserve, 49)
        c = Chronicle.loads(relief.session.dumps())
        self.assertEqual(c.history.years_since("extra-ration-65"), 0)
        self.assertEqual(c.harvest.available("rack-63"), 238)
        with self.assertRaises(ValueError):
            simulate("war", emergency=True)

    def test_an_interrupted_career_reaches_a_different_age_inside_its_world(self):
        for path, run in self.runs.items():
            c = run.session
            p = c.progression
            year = 147 if path in ("peace", "both") else 163
            self.assertEqual([x.rank for x in p.history("fen")], [3, 4, 5, 6])
            self.assertEqual(p.history("fen")[-1].when, year * YEAR)
            self.assertEqual(c.history.elapsed("clay", year * YEAR), 240 - year)
            self.assertEqual(c.longevity.exposure("fen").age, 275)
            self.assertEqual(c.reserves.get("fen", "qi").amount, 3)
            self.assertEqual(p.result("firing-8").outcome, "partial")
            self.assertEqual(p.result("firing-147").outcome,
                             "success" if year == 147 else "interrupted")
            self.assertEqual(c.practitioners.current("middle-reach").at(6).low, 3)
            self.assertTrue(c.known("lan-9", ORIGIN))
            self.assertNotEqual(c.known("lan-9", ORIGIN)[0].statement, c.fact(ORIGIN))

    def test_a_saved_player_can_weigh_or_release_once_then_the_bell_is_due(self):
        raw = self.runs["both"].session.dumps()
        for choice, remainder in (("weigh", 80), ("send", 0)):
            c = Chronicle.loads(raw)
            self.assertEqual(c.dumps(), raw)
            self.assertEqual(c.intervals.intersections(8), (8, (BELL,)))
            respond(c, choice)
            self.assertEqual(c.intervals.due(), (BELL,))
            self.assertEqual(c.harvest.available("last-load"), remainder)
            heard = c.scenes.recall("lan-9", "sticks")
            self.assertEqual(any("saw marks" in a.statement for a in heard), choice == "weigh")
            self.assertNotIn("split grip", " ".join(a.statement for a in heard))
            after = c.dumps()
            with self.assertRaises(ValueError):
                respond(c, choice)
            self.assertEqual(c.dumps(), after)
            self.assertEqual(Chronicle.loads(after).dumps(), after)

    def test_cli_private_save_and_replay(self):
        with TemporaryDirectory() as folder:
            path = str(Path(folder) / "lan.json")
            opening = cli("--centuries", "--weather", "7", "--blight", "--save", path)
            self.assertIn("Warm Ford", opening)
            self.assertNotIn("guards lost", opening)
            self.assertIn("The boatman", cli("--resume", path))
            self.assertIn("eighty", cli("--resume", path, "--recall", "tally").lower())
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                cli("--centuries", "compare", "--save", path)
        for args in (("--weather", "1"), ("--history", "--blight")):
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                cli(*args)
        for kw in (dict(seed=True), dict(years=0), dict(years=241), dict(path="unknown")):
            with self.assertRaises(ValueError):
                simulate(**kw)
