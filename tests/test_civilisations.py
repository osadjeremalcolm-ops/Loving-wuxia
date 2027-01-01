"""Real play from district gate through continental travel, return and replay."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from living_wuxia import Archive, Chronicle, explore, new_campaign, open_book
from living_wuxia.demography import CONTINENT_TOTALS, WORLD_TOTAL
from living_wuxia.sovereign_lands import CONTINENT, generate
from living_wuxia.sovereign_trade import offers
from living_wuxia.wayfarer_lands import HOME


def district():
    c = new_campaign(origin="crown", choices=dict(people="eel", coins=100,
                     standing="merchant", training="adept"), seed=4)
    c.exploration.go("low", seed="kelp")
    return c


def play(c, *ways):
    for way in ways:
        c.exploration.go(way)
        if c.turns.current():
            raise AssertionError(c.scenes.inspect())
    return c


class ContinentalTravel(unittest.TestCase):
    def replay(self, c):
        raw = c.dumps()
        with patch("living_wuxia.civilisations.generate", side_effect=AssertionError("rerolled")):
            other = Chronicle.loads(raw)
        self.assertEqual(other.dumps(), raw)
        return other

    def rejected(self, c, way, **options):
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.exploration.go(way, **options)
        self.assertEqual(c.dumps(), before)

    def test_all_origins_reach_the_same_survey_without_relocating_their_town(self):
        for i, origin in enumerate(HOME):
            with self.subTest(origin=origin):
                c = new_campaign(origin=origin, seed=i)
                c.exploration.go("low", seed="kelp")
                before = c.dumps()
                town = c.atlas.position("player")
                self.assertIn("Long Meridian relay", c.exploration.guide())
                self.assertEqual(before, c.dumps())
                city = explore(c, "city")
                self.assertEqual(before, c.dumps())
                realm, = city.civilisations.history()
                self.assertEqual(realm, generate("kelp", 0, realm.language))
                self.assertEqual(city.atlas.position("player"), realm.city)
                self.assertFalse(city.atlas.contains(CONTINENT, town))
                self.assertTrue(city.atlas.contains(CONTINENT, realm.city))
                self.assertNotIn(realm.seed, city.exploration.guide())
                self.assertNotIn(realm.seat_name, city.scenes.inspect())
                self.assertEqual(play(city, "local").atlas.position("player"), town)

    def test_names_and_scales_are_stable_at_each_address(self):
        for seed in ("anise", "lotus", "reed"):
            visited = [generate(seed, i, "Estuary") for i in range(-150, 151)]
            self.assertEqual(len(visited), len({r.name for r in visited}))
            self.assertEqual(set(r.kind for r in visited), {"kingdom", "dynasty", "empire"})
            for r in visited:
                r.validate(seed)
                self.assertEqual(r, generate(seed, r.index, "Estuary"))

    def test_route_limits_dont_found_a_city_and_waiting_counts(self):
        c = district()
        for way, opts in (("city", {"limit": 720}), ("city", {"seed": 1}), ("city", {"line": 2}),
                          ("city", {"order": "312"}), ("local", {}), ("east", {}), ("trial", {})):
            self.rejected(c, way, **opts)
        self.assertEqual(c.civilisations.history(), ())
        start = c.now
        c.exploration.go("city", limit=750)
        self.assertEqual(c.now, start + 750)
        self.rejected(c, "capital", limit=959)
        play(c, "capital")
        self.rejected(c, "east", limit=30)
        self.assertEqual(len(c.civilisations.history()), 1)
        c.atlas.set_claim("nation/0/customs", None, reason="The warden no longer holds the post.")
        c.scenes.pause("player", "The customs office closes.", location="The ferry landing")
        self.rejected(c, "east")
        self.assertFalse(c.known("player", "nation/1/audit"))
        self.assertNotIn("nation/1/seat", c.atlas._places)
        self.replay(c)

    def test_two_distinct_relays_share_one_city_and_keep_their_return_routes(self):
        c = play(district(), "city")
        hub, = c.civilisations.history()
        c.turns.respond("speak-to-local", "Can I see the torn edge?")
        self.assertEqual(c.known(hub.prefix + "/preceptor", hub.city + "/welcome")[-1].statement,
                         "Can I see the torn edge?")
        exchange = c.known("player", hub.city + "/welcome")
        play(c, "local", "rest", "high", "city")
        first, second = c.exploration.history()
        self.assertEqual(c.civilisations.history(), (hub,))
        self.assertEqual(c.known("player", hub.city + "/welcome"), exchange)
        for i, road in enumerate((first, second), 1):
            self.assertIn(f"local --line {i}  ·  {road.town_name}", c.exploration.guide())
        for line in (None, True, -1, 3):
            self.rejected(c, "local", line=line)
        self.assertEqual(explore(c, "local", line=1).atlas.position("player"), first.town)
        self.assertEqual(explore(self.replay(c), "local", line=2).atlas.position("player"), second.town)

    def test_nested_censuses_track_real_people_and_avoid_double_counting(self):
        c = play(district(), "city", "capital", "east", "east", "metropolis")
        states = c.civilisations.history()
        root = c.population.root("sky")
        self.assertEqual(c.population.report(root).residents.low, WORLD_TOTAL)
        self.assertEqual(c.population.report(CONTINENT).unassigned.low + sum(r.population for r in states),
                         CONTINENT_TOTALS["greater"] // 108)
        self.assertEqual(c.regions.get(CONTINENT).area_km2, 510_000_000_000)
        self.assertEqual([r.kind for r in states], ["kingdom", "dynasty", "empire"])
        for r in states:
            national = r.prefix + "/residents"
            cities = c.population.report(national)
            self.assertEqual(cities.unassigned.low, r.population - r.capital - r.provincial - r.centre)
            for site in r.sites:
                key = site + "/residents"
                self.assertEqual(c.population.path(key),
                                 (key, national, CONTINENT, "greater", "continental", root))
                roll = c.practitioners.current(key)
                self.assertEqual(len(roll.cumulative), 30)
                for rank in range(20, 31):
                    self.assertEqual(roll.at(rank).low, 0)
                    self.assertEqual(roll.at(rank).high, 0)
                self.assertIn(r.prefix + "/court", {claim.holder for claim in c.atlas.claims(site).values()})
        last = states[-1]
        teacher = last.prefix + "/master"
        rank = c.progression.get(teacher).rank
        keys = (last.metropolis + "/residents", last.prefix + "/residents")
        before = [c.practitioners.current(k).at(rank).low for k in keys]
        c.progression.change(teacher, "regression", basis="Lasting injury", reason="Lost one realm.",
                             functions=(), surviving=rank - 1)
        for key, count in zip(keys, before):
            self.assertEqual(c.practitioners.current(key).at(rank).low, count - 1)
        self.assertEqual(c.population.report(root).residents.low, WORLD_TOTAL)
        c.scenes.pause("player", "The convoy boards.", location=last.centre_name)
        c = self.replay(c)
        play(c, "capital", "west", "west", "west")
        self.assertEqual(c.civilisations.at(c.atlas.position("player")).index, -1)
        self.assertEqual(c.civilisations.history()[:3], states)

    def test_live_customs_conditions_block_the_border_but_not_the_province(self):
        c = play(district(), "city", "audit")
        paper = "nation/0/tallies"
        self.assertEqual(c.letters.carrier(paper), "player")
        c = play(self.replay(c), "capital", "deliver", "east")
        self.assertEqual(c.courts.motion("nation/0/succession").assents, {"records seal"})
        self.assertFalse(c.known("player", "nation/0/audit"))
        self.assertEqual(c.letters.recipients(paper), {"nation/0/regent"})
        c.diplomacy.end("nation/1/border", "nation/0/court", by="nation/0/ruler", basis="A tariff dispute.")
        for key in ("outward", "inward", "freight"):
            self.assertTrue(c.atlas.conditions("nation/1/" + key).closed)
        c.scenes.pause("player", "Customs posts a notice.", location="Customs hall")
        self.assertIn("closed", c.exploration.guide())
        self.rejected(c, "west")
        c = play(self.replay(c), "city", "capital", "city", "capital")
        self.assertFalse(any(o.stall.endswith("/imports") for o in offers(
            c, c.civilisations.history()[1], "nation/1/seat")))
        self.assertTrue(c.atlas.conditions("nation/1/freight").closed)

    def test_paid_shifts_finite_imports_and_pack_custody(self):
        c = play(district(), "city")
        money = c.markets.balance("player")
        effort = c.reserves.get("player", "stamina").amount
        now = c.now
        play(c, "work")
        self.assertEqual(c.now, now + 90)
        self.assertNotIn("work  ·", c.exploration.guide())
        self.assertEqual(c.markets.balance("nation/0/city/bureau"), 116)
        self.assertEqual(c.markets.balance("player"), money + 4)
        self.assertEqual(c.reserves.get("player", "stamina").amount, effort - 3)
        self.rejected(c, "work")
        play(c, "buy")
        key, name, units = c.exploration.pack()[-1]
        c.exploration.go("capital", carry=((key, units),))
        self.assertEqual(c.exploration.pack()[-1][1:], (name, units))
        play(c, "east", "east", "west")
        peer = c.civilisations.history()[1]
        sale, = [o for o in offers(c, peer, peer.seat) if o.stall.endswith("/imports")]
        before = c.markets.balance("player")
        play(c, "import")
        self.assertEqual(c.markets.balance("player"), before - sale.price)
        self.assertEqual(c.harvest.available(sale.stock), sale.quantity - 1)
        self.assertEqual(self.replay(c).exploration.pack()[-1][1:], (sale.name, 1))

    def test_separate_consent_three_exams_and_a_real_licence(self):
        c = play(district(), "city")
        self.rejected(c, "trial", order="132")
        self.rejected(c, "read")
        play(c, "petition", "accept")
        self.rejected(c, "trial", order="111")
        start = c.now
        c.exploration.go("trial", order="123")
        self.assertEqual(c.now, start + 30)
        self.assertIn("break between", c.scenes.inspect())
        self.assertFalse(c.institutions.roles("nation/0/academy", "player"))
        rank = c.progression.get("player").rank
        for campus, order, role in (("academy", "132", "outer disciple"),
                                    ("archive", "3421", "guest copyist"),
                                    ("inner", "45321", "inner disciple")):
            if campus == "archive":
                play(c, "capital")
            if campus != "academy":
                play(c, "petition")
            c.exploration.go("trial", order=order)
            self.assertFalse(c.institutions.roles("nation/0/" + campus, "player"))
            play(c, "accept")
            self.assertIn("player", c.institutions.members("nation/0/" + campus, role))
            self.assertIn("read  ·", c.exploration.guide())
            play(c, "read")
            c = self.replay(c)
        self.assertEqual(c.progression.get("player").rank, rank)
        self.assertNotIn("sealed corrections", c.scenes.inspect())

    def test_journal_families_and_founding_integrity(self):
        c = play(district(), "city", "work")
        self.assertEqual(json.loads(c.dumps())["format"], "lw-42")
        for field, value in (("index", 7), ("form", "new"), ("kind", "empire"),
                             ("population", 200_000_000), ("city_name", "Lost city"), ("capital", True)):
            data = json.loads(c.dumps())
            founding = next(e for e in data["events"] if e[:2] == ["civilisation", "register"])
            founding[2][field] = value
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
        for old, new in (('"lw-42"', '"lw-41"'), ('"citywork"', '"turn"')):
            with self.assertRaises(ValueError):
                Chronicle.loads(c.dumps().replace(old, new, 1))
        self.replay(c)

    def test_scale_ix_transfer_and_cli_public_paths(self):
        with TemporaryDirectory() as folder:
            from living_wuxia.__main__ import main
            root = Path(folder)
            rules = Path(__file__).resolve().parents[1] / "rules"
            c = play(district(), "city", "petition")
            book = Archive(root / "game.db", "Long Meridian", rules="Scale IX")
            home = book.start(c, handover="At the academy.")
            book.transfer_book(home, root / "book", rules_dir=rules)
            restored = open_book(root / "book", rules_dir=rules).session()
            self.assertEqual(restored.dumps(), c.dumps())
            src, dest = root / "city.json", root / "after.json"
            src.write_text(c.dumps())

            def command(*args):
                out = StringIO()
                with patch("sys.argv", ["living_wuxia", *map(str, args)]), redirect_stdout(out), \
                        redirect_stderr(StringIO()):
                    main()
                return out.getvalue()

            self.assertIn("quartz → lamp", command("--resume", src, "--paths"))
            with self.assertRaises(SystemExit):
                command("--journey", src, "--way", "trial", "--order", "332", "--save", dest)
            self.assertFalse(dest.exists())
            command("--journey", src, "--way", "trial", "--order", "132", "--save", dest)
            self.assertIn("Every join", command("--resume", dest))
            self.assertEqual(src.read_text(), c.dumps())
