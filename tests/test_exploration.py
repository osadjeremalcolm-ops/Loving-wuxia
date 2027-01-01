"""Package XVII. Real player turns, old lives, adverse branches and persistent geography."""

from contextlib import redirect_stdout, redirect_stderr
from dataclasses import replace
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from living_wuxia import Archive, Chronicle, Clause, Fieldwork, Step, Travel, explore, new_campaign, open_book
from living_wuxia.wayfarer_lands import HOME, TERRAINS, generate
from living_wuxia.wayfarer_trade import offers


def start():
    return new_campaign(origin="crown", choices=dict(people="eel", coins=100,
                        standing="merchant", training="adept"), seed=4)


def reach(c):
    return c.exploration.land(c.atlas.position("player"))


def pause(c):
    here = c.atlas.place(c.atlas.position("player"))
    c.scenes.pause("player", "A little later.", location=here.name)


class PersistentRoadTests(unittest.TestCase):
    def reload(self, c):
        raw = c.dumps()
        with patch("living_wuxia.exploration.generate", side_effect=AssertionError("rerolled")):
            other = Chronicle.loads(raw)
        self.assertEqual(other.dumps(), raw)
        return other

    def test_all_seven_starts_have_real_return_routes(self):
        for i, origin in enumerate(HOME):
            with self.subTest(origin=origin):
                c = new_campaign(origin=origin, seed=i)
                before = c.dumps()
                pos = c.atlas.position("player")
                self.assertNotIn("visited", c.exploration.guide().lower())
                self.assertEqual(before, c.dumps())
                trip = explore(c, "low", seed="spring")
                self.assertEqual(before, c.dumps())
                land = reach(trip)
                self.assertEqual(land.origin, origin)
                self.assertEqual(trip.now, land.minutes)
                self.assertTrue(trip.atlas.contains(land.territory, land.town))
                self.assertEqual(trip.censuses.latest(land.prefix + "/residents").totals.residents.low,
                                 land.population)
                self.assertEqual(trip.atlas.route(land.prefix + "/back").destination, pos)
                self.assertIn(land.town_name, trip.scenes.inspect())
                self.assertFalse(trip.institutions.roles(land.prefix + "/sect", "player"))
                trip.turns.respond("first-reply", "What is that sound?")
                self.assertEqual(trip.known(land.prefix + "/steward", land.prefix + "/welcome")[-1].statement,
                                 "What is that sound?")
                trip = explore(self.reload(trip), "back")
                self.assertEqual(trip.atlas.position("player"), pos)
                self.assertIn(land.town_name, trip.exploration.guide())
                self.assertEqual(self.reload(trip).now, 2 * land.minutes)

    def test_each_biome_and_multiple_sizes_are_reachable(self):
        lands = [generate(str(seed), origin, "market", "Local", way)
                 for seed in range(30) for origin in HOME for way in ("low", "high")]
        self.assertEqual({land.biome for land in lands}, set(TERRAINS))
        self.assertEqual({land.size for land in lands}, {"hamlet", "village", "town"})
        self.assertGreater(len({land.town_name for land in lands}), 180)
        for a, b in zip(lands[::2], lands[1::2]):
            self.assertNotEqual(a.town_name, b.town_name)
            self.assertNotEqual(a.prefix, b.prefix)

    def test_branch_order_and_return_preserve_history_and_consumption(self):
        samples = []
        for a, b in (("high", "low"), ("low", "high")):
            c = explore(start(), a, seed=214)
            first = reach(c)
            p = first.prefix
            c = explore(c, "buy")
            c = explore(c, "rest")
            old = c.harvest.available(p + "/stock")
            c = explore(c, "back")
            c = explore(c, "rest")
            c = explore(c, b)
            second = reach(c)
            self.assertNotEqual(first.town_name, second.town_name)
            self.assertEqual(c.harvest.available(p + "/stock"), old)
            samples.append({land.way: land for land in c.exploration.history()})
            for key in ("back", "rest", a):
                c = explore(c, key)
            self.assertEqual(reach(c), first)
            self.assertEqual(len(c.exploration.history()), 2)
            self.assertEqual(c.harvest.available(p + "/stock"), old)
            self.assertIsNone(c.scenes.resume().last)
            self.reload(c)
        self.assertEqual(*samples)

    def test_cross_territory_goods_come_from_the_previous_market(self):
        c = explore(start(), "low", seed="kelp")
        first = reach(c)
        origin_goods = c.harvest.crop(first.prefix + "/stock").name
        c = explore(c, "high")
        second = reach(c)
        self.assertEqual(c.atlas.route(second.prefix + "/road").origin, first.town)
        self.assertNotIn("import  ·", c.exploration.guide())
        self.assertEqual(c.diplomacy.state(second.prefix + "/accord"), "unsigned")
        c = explore(c, "rest")
        self.assertIn("import  ·", c.exploration.guide())
        imported, = [o for o in offers(c, second) if o.stall.endswith("/imports")]
        self.assertEqual(imported.name, origin_goods)
        before = c.markets.balance("player")
        c = explore(c, "import")
        self.assertEqual(c.markets.balance("player"), before - imported.price)
        self.assertEqual(c.exploration.pack()[0][1], origin_goods)
        self.reload(c)

    def test_unseen_shortcut_requires_dated_investigation_and_light_load(self):
        c = explore(start(), "low", seed="kelp")
        land = reach(c)
        cut = land.prefix + "/cut"
        self.assertTrue(land.bypass)
        c = explore(c, "wild")
        self.assertNotIn("cut  ·", c.exploration.guide())
        self.assertFalse(c.atlas.reports("player", cut))
        with self.assertRaises(ValueError):
            explore(c, "cut")
        c = explore(c, "survey")
        self.assertEqual(c.now, land.minutes + land.approach + 6)
        self.assertEqual(c.surveys.findings("player", "markers")[0].result, "present")
        self.assertIn("cut  ·", c.exploration.guide())
        start_count = c.wilds.history(land.prefix + "/source")[-1]
        c = explore(c, "gather")
        self.assertNotEqual(c.wilds.history(land.prefix + "/source")[-1], start_count)
        lot, = c.exploration.pack()
        self.assertEqual(c.harvest.lot(lot[0]).place, land.wild)
        later = explore(c, "gather")
        with self.assertRaises(ValueError):
            explore(later, "cut", carry=tuple((k, 1) for k, _, _ in later.exploration.pack()))
        c = explore(c, "cut", carry=((lot[0], 1),))
        self.assertEqual(c.atlas.position("player"), "home")
        self.assertEqual(c.harvest.available(lot[0]), 0)
        self.assertIn(lot[1], self.reload(c).exploration.guide())

    def test_mundane_sign_or_erased_mark_cannot_open_a_path(self):
        for seed, erase in ((3, False), ("kelp", True)):
            c = explore(explore(start(), "low", seed=seed), "wild")
            land = reach(c)
            if erase:
                c.traces.erase(land.prefix + "/mark", reason="A flood buried the stones.")
                pause(c)
            c = explore(c, "survey")
            self.assertNotIn("cut  ·", c.exploration.guide())
            self.assertEqual(c.surveys.findings("player")[0].result,
                             "unresolved" if erase else "present")
            self.reload(c)

    def test_old_reports_never_override_a_new_closure(self):
        c = explore(explore(start(), "low", seed="kelp"), "wild")
        land = reach(c)
        c.atlas.set_route_conditions(land.prefix + "/cut", closed=True, reason="High water.")
        pause(c)
        c = explore(c, "survey")
        self.assertIn("closed", c.scenes.inspect())
        self.assertIn("reported closed", c.exploration.guide())
        with self.assertRaises(ValueError):
            explore(c, "cut")
        c = explore(c, "town")
        c.atlas.set_route_conditions(land.prefix + "/back", closed=True, reason="Roadworks.")
        pause(c)
        self.assertNotIn("reported closed", c.exploration.guide())
        with self.assertRaises(ValueError):
            explore(c, "back")

    def test_failed_journeys_do_not_change_the_world_or_the_seed(self):
        c = start()
        before = c.dumps()
        for kwargs in (dict(limit=1), dict(seed=True), dict(carry=(("kit", 3),)),
                       dict(carry=(("kit", 1), ("kit", 1)))):
            with self.assertRaises(ValueError):
                c.exploration.go("high", **kwargs)
            self.assertEqual(c.dumps(), before)
        c.exploration.go("low", seed="kelp", carry=(("kit", 2),))
        self.assertEqual(c.exploration.pack()[0][2], 2)
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.exploration.go("low", seed="mist")
        self.assertEqual(before, c.dumps())
        with self.assertRaises(ValueError):
            c.exploration._arrive("player", reach(c).prefix + "/out")
        self.assertEqual(before, c.dumps())

    def test_only_the_current_observer_can_inspect_a_visible_counter(self):
        c = explore(start(), "low", seed="kelp")
        c.people.change_form("player", replace(c.people.body("player"), senses=()), reason="Mist.")
        pause(c)
        with self.assertRaises(ValueError):
            c.exploration.guide()
        with self.assertRaises(ValueError):
            explore(c, "buy")

    def test_recovery_costs_time_and_does_not_refill_qi_or_undo_actions(self):
        c = start()
        c.reserves.spend("player", {"qi": 1}, reason="Testing the channel.")
        c.atlas.set_budget("player", "walk", 2, reason="A long day's walk.")
        pause(c)
        with self.assertRaises(ValueError):
            explore(c, "high", seed=7)
        c = explore(c, "rest")
        self.assertEqual(c.now, 30)
        self.assertEqual(c.atlas.budgets("player")["walk"], 20)
        self.assertEqual(c.reserves.get("player", "qi").amount, 1)
        self.assertTrue(c.training.history("house-craft"))
        self.assertEqual(json.loads(c.dumps())["format"], "lw-41")
        self.reload(c)

    def test_old_route_still_works_through_the_free_form_turn_api(self):
        c = explore(start(), "low", seed="kelp")
        land = reach(c)
        step = Step(Clause("act", "Walk out."), Travel(land.prefix + "/out"),
                    location=land.wild_name)
        work = Step(Clause("act", "Read the signs."), Fieldwork("survey", land.wild))
        c.turns.submit(key="look", words="Walk out and check the marks.",
                       steps=(step.record(), work.record()), limits="Inspect only.")
        self.assertTrue(c.atlas.reports("player", land.prefix + "/cut"))
        self.assertEqual(c.now, land.minutes + land.approach + 6)
        self.reload(c)

    def test_registration_and_turn_version_cannot_be_spliced(self):
        c = explore(start(), "low", seed="kelp")
        for field, value in (("population", 42), ("size", "town"), ("biome", "river"),
                             ("trail", "hh"), ("seed", "changed"), ("bypass", False)):
            data = json.loads(c.dumps())
            record = next(row for row in data["events"] if row[0] == "exploration")
            record[-1][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
        data = json.loads(explore(start(), "rest").dumps())
        data["format"] = "lw-40"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_archived_retry_return_and_portable_handover(self):
        with TemporaryDirectory() as folder:
            archive = Archive(Path(folder) / "game.db", "Coast", rules="Scale IX")
            home = archive.start(start())
            go = lambda c: c.exploration.go("low", seed="kelp")
            first = archive.apply(home, "walk", "Take the low path.", go)
            repeated = archive.apply(home, "walk", "Take the low path.", go)
            self.assertEqual(first, repeated)
            self.assertEqual(len(first.session().exploration.history()), 1)
            after = archive.apply(first, "return", "Go back.", lambda c: c.exploration.go("back"),
                                  handover="Home again with the low road mapped.")
            self.assertEqual(after.session().atlas.position("player"), "home")
            self.assertFalse(home.session().exploration.history())
            rules = Path(__file__).resolve().parents[1] / "rules"
            archive.transfer_book(after, Path(folder) / "book", rules_dir=rules)
            restored = open_book(Path(folder) / "book", rules_dir=rules).session()
            self.assertEqual(restored.dumps(), after.session().dumps())
            self.assertEqual(len(explore(restored, "low").exploration.history()), 1)


class JourneyCommands(unittest.TestCase):
    def command(self, *args, error=False):
        from living_wuxia.__main__ import main
        out = StringIO()
        with patch("sys.argv", ["living_wuxia", *map(str, args)]), redirect_stdout(out), \
                redirect_stderr(StringIO()):
            if error:
                with self.assertRaises(SystemExit) as result:
                    main()
                self.assertEqual(result.exception.code, 2)
            else:
                main()
        return out.getvalue()

    def test_through_the_cli_and_back(self):
        with TemporaryDirectory() as folder:
            a, b, d, e = (Path(folder) / file for file in "abde")
            a.write_text(start().dumps())
            view = self.command("--resume", a, "--paths")
            self.assertIn("Cargo 1", view)
            self.assertIn("high", view)
            self.command("--journey", a, "--way", "low", "--world-seed", "kelp",
                         "--carry", 1, 2, "--within", 10, "--save", b)
            self.command("--speak", b, "--say", "The tide was turning.", "--save", d)
            self.command("--journey", d, "--way", "back", "--save", e)
            self.assertIn("Half-Tide Court", self.command("--resume", e))
            self.assertIn("Long Nacre", self.command("--resume", e, "--recall", "journey"))
            self.assertEqual(Chronicle.loads(a.read_text()).now, 0)

    def test_reject_mixed_flags_and_invalid_cargo_without_saving(self):
        with TemporaryDirectory() as folder:
            a, b = (Path(folder) / f for f in "ab")
            a.write_text(start().dumps())
            for args in (("--resume", a, "--way", "high"), ("--journey", a, "--paths"),
                         ("--journey", a, "--way", "low", "--carry", 0, 1),
                         ("--journey", a, "--way", "low", "--within", 1),
                         ("--journey", a, "--way", "gather"), ("--new", "--paths")):
                self.command(*args, "--save", b, error=True)
                self.assertFalse(b.exists())
