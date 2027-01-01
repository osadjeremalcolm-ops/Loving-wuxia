"""Walk the real city, exercise each occupation and return through a portable save."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from living_wuxia import Archive, Chronicle, explore, new_campaign, open_book
from living_wuxia.urban_streets import SITES, route_id
from living_wuxia.wayfarer_lands import HOME


def play(c, line):
    for part in line.split():
        way, _, choice = part.partition(":")
        args = {"order": choice} if way == "trial" else {"option": choice}
        c.exploration.go(way, **args)
        if c.turns.current():
            raise AssertionError((way, c.scenes.inspect()))
    return c


def city():
    c = new_campaign(origin="crown", choices=dict(people="eel", coins=100,
                     standing="merchant", training="adept"), seed=4)
    c.exploration.go("low", seed="kelp")
    return play(c, "city")


def pause(c):
    c.scenes.pause("player", "You look down the street.", location=c.atlas.place(
        c.atlas.position("player")).name)


class UrbanLifeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.landing = city().dumps()
        cls.first = play(Chronicle.loads(cls.landing), "streets").dumps()

    def setUp(self):
        self.c = Chronicle.loads(self.first)
        self.town, = self.c.urban.history()

    def reload(self, c):
        raw = c.dumps()
        with patch("living_wuxia.urban_life.generate", side_effect=AssertionError("reroll")):
            new = Chronicle.loads(raw)
        self.assertEqual(new.dumps(), raw)
        return new

    def reject(self, c, way, **kwargs):
        raw = c.dumps()
        with self.assertRaises(ValueError):
            c.exploration.go(way, **kwargs)
        self.assertEqual(c.dumps(), raw)

    def test_all_starts_walk_and_return_without_double_counting(self):
        for i, origin in enumerate(HOME):
            with self.subTest(origin=origin):
                c = new_campaign(origin=origin, seed=i)
                c.exploration.go("low", seed=i)
                play(c, "city")
                hub = c.atlas.position("player")
                before = c.population.report(hub + "/residents").residents
                other = explore(c, "streets")
                self.assertFalse(c.urban.history())
                town, = other.urban.history()
                self.assertEqual(other.atlas.position("player"), town.site("quay"))
                self.assertEqual(town.hub, hub)
                self.assertEqual(len(set(town.site(code) for code in SITES)), 13)
                self.assertTrue(all(other.atlas.contains(hub, town.site(s)) for s in SITES))
                part = other.population.current(hub + "/residents", "neighbourhoods")
                self.assertEqual(sum(dict(part.groups).values()), before.low)
                self.assertEqual(other.population.report(hub + "/residents").residents, before)
                self.assertEqual(play(other, "station").atlas.position("player"), hub)

    def test_invalid_options_are_atomic_and_a_preview_does_not_build(self):
        c = Chronicle.loads(self.landing)
        self.assertIn("streets", c.exploration.guide())
        self.assertEqual(c.dumps(), self.landing)
        for way, args in (("streets", {"limit": 3}), ("streets", {"option": "yes"}),
                          ("streets", {"line": 2}), ("inn", {}), ("deed", {}), ("bid", {"option": "9"}),
                          ("city", {"option": "1"}), ("wait", {"option": "1"})):
            self.reject(c, way, **args)
        self.assertFalse(c.urban.history())
        c.exploration.go("streets", limit=4)
        self.assertEqual(c.urban.history(), (self.town,))
        self.assertEqual(c.atlas.position("player"), self.town.site("quay"))
        self.reload(c)
        for option in ("", "0", "-1", "1441", "3.5", "one", " 5", "9" * 5000):
            self.reject(c, "wait", option=option)
        self.reject(c, "wait", option="10", limit=12)
        for way in ("station", "homes", "guild", "bazaar"):
            self.reject(c, way, option="9")

    def test_conversation_lodging_and_city_return(self):
        c, town = self.c, self.town
        c.turns.respond("river-reply", "Ask the people who own the stalls.")
        topic = town.site("quay") + "/welcome"
        self.assertIn("stalls", c.known(town.prefix + "/wright", topic)[-1].statement)
        old = c.known("player", topic)
        play(c, "inn meal lodge")
        self.assertEqual(c.markets.balance("player"), 93)
        self.assertEqual(c.harvest.available(town.prefix + "/pantry"), 31)
        play(c, "quay homes deed")
        self.assertEqual(c.markets.balance("player"), 45)
        play(c, "quay station capital streets homes")
        second = c.urban.history()[1]
        self.assertEqual(second.size, "seat")
        self.assertNotEqual(second.motif, town.motif)
        self.reject(c, "sleep")
        self.reject(c, "deed")
        play(c, "quay station city streets homes sleep")
        self.assertEqual(c.known("player", topic), old)
        self.assertEqual(len(c.urban.history()), 2)
        self.assertEqual(self.reload(c).households.holder(town.prefix + "/estate", "courtyard title"), "player")

    def test_festival_and_match_persist_across_visits(self):
        c = play(self.c, "stage festival:lantern beans:boat1")
        self.reject(c, "festival", option="drum")
        play(c, "quay stage beans:market2")
        c = play(self.reload(c), "beans:rain1")
        self.assertIn("match is over", c.exploration.guide())
        self.reject(c, "beans", option="rain1")
        play(c, "wait:1440")
        self.reject(c, "festival", option="drum")
        play(c, "beans:rain2")
        self.assertIn("1 of 3", c.exploration.guide())

    def test_scheduled_journeys_are_real_and_bounded(self):
        c, t = self.c, self.town
        porter = t.prefix + "/porter"
        self.assertEqual(c.atlas.position(porter), t.site("quay"))
        c = play(c, "wait:900")
        self.assertEqual(c.atlas.position(porter), t.site("bazaar"))
        play(c, "wait:540")
        self.assertEqual(c.atlas.position(porter), t.site("quay"))
        play(c, "wait:1440 " * 6)
        for dest in ("quay", "bazaar"):
            self.assertEqual(len(c.background.history(porter + "/" + dest)), 5)
        self.reload(c)

    def test_build_trade_review_and_repair_a_landing(self):
        c, t = self.c, self.town
        route = route_id(t, "quay", "bank")
        p, d = t.prefix, c.districts
        self.assertTrue(c.atlas.conditions(route).closed)
        self.reject(c, "bank")
        self.reject(c, "inspect")
        play(c, "sponsor")
        self.assertEqual(c.urban.status(t.hub), "building")
        self.assertEqual(d.free(p + "/subscriptions"), 0)
        self.assertEqual(c.markets.balance(p + "/subscriptions"), 12)
        self.reject(c, "sponsor")
        play(c, "wait:119")
        self.reject(c, "inspect")
        c = play(self.reload(c), "wait:1 inspect")
        self.assertEqual(c.markets.balance(p + "/wright"), 12)
        self.assertEqual(c.urban.status(t.hub), "prosperous")
        self.assertFalse(c.atlas.conditions(route).closed)
        self.assertTrue(c.atlas.reports("player", route)[0].conditions.closed)
        play(c, "bank portage")
        self.assertEqual(c.markets.balance("player"), 94)
        self.assertEqual(c.markets.balance(p + "/bench"), 48)
        self.assertEqual(c.markets.balance(p + "/grain"), 70)
        self.reject(c, "portage")
        play(c, "wait:1440 " * 7)
        self.assertEqual(c.urban.status(t.hub), "declining")
        self.reject(c, "portage")
        play(c, "quay sponsor wait:45 inspect bank portage")
        self.assertEqual(c.markets.balance(p + "/wright"), 16)
        self.assertEqual(c.urban.status(t.hub), "prosperous")
        self.reload(c)

    def test_last_shift_can_finish_exactly_at_inspection_time(self):
        c = play(self.c, "sponsor wait:120 inspect bank")
        # Entering the bank took two minutes at this provincial landing.
        play(c, "wait:1440 " * 6 + "wait:1378")
        self.assertIn("portage", c.exploration.guide())
        play(c, "portage")
        self.assertEqual(c.markets.balance("player"), 94)
        self.assertEqual(c.urban.status(self.town.hub), "declining")
        self.reject(c, "portage")
        self.reload(c)

    def test_destruction_preserves_a_way_out_and_other_claims(self):
        c = play(self.c, "homes deed quay sponsor wait:120 inspect bank")
        t = self.town
        c.urban.damage(t.hub, reason="A drifting barge struck a pier.")
        self.assertEqual(c.urban.status(t.hub), "damaged")
        pause(c)
        self.reject(c, "portage")
        play(c, "terrace")
        self.reject(c, "bank")
        c.urban.damage(t.hub, destroyed=True, reason="The winter flood took the remaining spans.")
        pause(c)
        c = self.reload(c)
        self.assertEqual(c.urban.status(t.hub), "destroyed")
        play(c, "bazaar quay")
        self.reject(c, "bank")
        play(c, "rest sponsor wait:180 inspect homes sleep quay bank")
        self.assertEqual(c.markets.balance(t.prefix + "/wright"), 28)
        self.assertTrue(c.districts.history(t.prefix + "/arcade")[-1].uses)
        self.reload(c)

    def test_player_cannot_certify_absent_builders_or_print_funds(self):
        c, t = self.c, self.town
        play(c, "sponsor wait:120")
        c.atlas.locate(t.prefix + "/wright", t.site("stage"), reason="Left the quay early.")
        pause(c)
        play(c, "inspect")
        self.assertEqual(c.urban.status(t.hub), "surveyed")
        self.assertEqual(c.markets.balance(t.prefix + "/wright"), 12)
        self.reject(c, "inspect")
        self.reject(c, "sponsor")
        self.reject(c, "bank")
        self.reload(c)

    def test_profession_branch_and_licensed_sect_practice(self):
        c = play(self.c, "bazaar terrace guild apprentice observe assist")
        self.reject(c, "commission")
        self.reject(c, "prove", option="other")
        play(c, "prove:wait commission")
        self.assertEqual(c.markets.balance("player"), 108)
        self.assertEqual(c.markets.balance(self.town.prefix + "/bench"), 32)
        self.assertEqual(len(c.professions.portfolio("player")), 4)
        self.reload(c)
        c = play(Chronicle.loads(self.landing), "petition trial:132 accept read streets bazaar terrace")
        rank = c.progression.get("player").rank
        play(c, "compound prepare terrace hall")
        self.assertIn("drill", c.exploration.guide())
        play(c, "drill:cover")
        self.assertIn("second voice", c.scenes.inspect())
        self.assertEqual(c.progression.get("player").rank, rank)
        self.reject(c, "drill", option="cover")
        self.reload(c)

    def test_auction_market_and_watch_consequences_keep_custody(self):
        c, t = self.c, self.town
        play(c, "bazaar auction bid:9 hammer infuse bazaar alley shadow witness")
        self.assertEqual(c.markets.balance("player"), 89)
        self.assertEqual(c.exploration.pack()[0][2], 1)
        source = c.exploration.pack()[0][0]
        c.exploration.go("bazaar", carry=((source, 1),))
        self.assertEqual(c.exploration.pack()[0][2], 1)
        c = play(self.reload(c), "watch report")
        self.assertEqual(c.markets.balance("player"), 91)
        self.reject(c, "report")
        play(c, "bazaar alley")
        self.assertIn("sealed", c.exploration.guide())
        self.reject(c, "shadow")
        self.assertEqual(c.harvest.available(t.prefix + "/incense"), c.harvest.lot(t.prefix + "/incense").quantity)
        self.reload(c)

    def test_integrity_version_and_wrong_journal_family(self):
        raw = play(self.c, "wait:2").dumps()
        self.assertIn('"format": "lw-43"', raw)
        for old, new in (('"lw-43"', '"lw-42"'), ('"streetwork"', '"turn"')):
            with self.assertRaises(ValueError):
                Chronicle.loads(raw.replace(old, new, 1))
        for key in ("seed", "size", "motif", "nation", "language", "hub", "form"):
            data = json.loads(raw)
            event = next(e for e in data["events"] if e[:2] == ["urban", "register"])
            event[2][key] = "wrong"
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))

    def test_cli_and_scale_ix_archive_round_trip(self):
        from living_wuxia.__main__ import main

        def command(*args):
            out = StringIO()
            with patch("sys.argv", ["living_wuxia", *map(str, args)]), redirect_stdout(out), \
                    redirect_stderr(StringIO()):
                main()
            return out.getvalue()

        with TemporaryDirectory() as name:
            folder = Path(name)
            book = Archive(folder / "river.db", "River", rules="Scale IX")
            home = book.start(self.c, handover="At the river steps.")

            def walk(c):
                play(c, "stage festival:drum")

            festival = book.apply(home, "visit", "Help the procession.", walk, handover="At the stage.")
            rules = Path(__file__).resolve().parents[1] / "rules"
            book.transfer_book(festival, folder / "album", rules_dir=rules)
            c = open_book(folder / "album", rules_dir=rules).session()
            self.assertEqual(c.dumps(), festival.session().dumps())
            a, b = folder / "in.json", folder / "out.json"
            a.write_text(c.dumps())
            for args in (("--journey", a, "--way", "beans", "--option", "invalid"),
                         ("--journey", a, "--way", "quay", "--option", "4"),
                         ("--resume", a, "--option", "1")):
                with self.assertRaises(SystemExit):
                    command(*args, "--save", b)
                self.assertFalse(b.exists())
            command("--journey", a, "--way", "beans", "--option", "rain2", "--save", b)
            self.assertIn("Round 1", command("--resume", b))
            self.assertEqual(c.dumps(), a.read_text())
