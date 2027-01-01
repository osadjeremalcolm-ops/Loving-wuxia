"""Keeper-supplied circumstances must work through a saved draft and ordinary play."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from living_wuxia import Archive, CharacterDraft, Chronicle, new_campaign, new_draft, open_book
from living_wuxia.__main__ import main
from living_wuxia.origin_regions import REGIONS
from living_wuxia.save_files import read_journal


def cli(*args):
    with patch("sys.argv", ["living_wuxia", *map(str, args)]), redirect_stdout(StringIO()) as out:
        main()
        return out.getvalue()


class CharacterScenarioTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_three_locks_and_no_free_advantages(self):
        preview = self.root / "boy.draft.json.gz"
        save = self.root / "camp.json"
        result = cli("--create", "--choose", "age", "15", "--choose", "gender", "Male",
                     "--choose", "birth", "cultivation-clan", "--seed", "76552250",
                     "--fill", "--save", preview)
        self.assertIn("Winter Pollen Clan", result)
        self.assertNotIn("Root Quality", result)
        before = preview.read_bytes()
        cli("--create", preview, "--enter", "--save", save)
        self.assertEqual(preview.read_bytes(), before)
        self.assertIn("0 copper", cli("--resume", save, "--panel", "overview"))
        c = Chronicle.loads(read_journal(save))
        self.assertEqual(c.lives.current("player")["people"], "fox")
        self.assertEqual(c.markets.entries("player"), ())
        self.assertEqual(c.progression.get("player").rank, 0)
        self.assertEqual(c.organisations.report("birth-clan").direct, 64)

    def test_only_the_local_clan_name_depends_on_district(self):
        d = new_draft(choices=dict(age=15, gender="Male", birth="cultivation-clan"))
        d.fill(seed="spring")
        first = d.facts()
        ticket = next(lo for key, lo, hi in d.reroll_ranges("origin") if key != first["origin"])
        d.reroll("origin", ticket=ticket, reason="Choose a different district.")
        self.assertIn("clan", d.remaining())
        self.assertEqual(d.facts()["clan_size"], first["clan_size"])
        self.assertEqual(d.facts()["quality"], first["quality"])
        d = CharacterDraft.loads(d.dumps()).fill(seed="spring")
        self.assertNotEqual(d.facts()["clan"], first["clan"])
        self.assertEqual(d.facts()["birth"], first["birth"])
        self.assertEqual(d.start().longevity.exposure("player").age, 15)

    def test_partial_draft_supported_with_explicit_names_and_one_impression(self):
        d = new_draft(origin="sky")
        d.choose("arrival", "transmigrated")
        d.choose("memory", "I remember a stone bridge at night.")
        d = CharacterDraft.loads(d.dumps())
        d.choose("founding", "ruined-sect")
        d.choose("school", "Cloud Strait")
        c = d.fill(seed="night").start()
        stories = [a for a in c.known("player") if a.statement == d.facts()["memory"]]
        self.assertEqual(len(stories), 1)
        self.assertEqual(c.institutions.get("founding").name, "Cloud Strait")
        self.assertEqual(c.scenes.resume().company, ())
        self.assertFalse(c.known("player", "morning"))
        self.assertFalse(c.known("player", "history"))

    def test_no_unbound_or_misleading_detail_before_entry(self):
        for choices in (dict(memory="A river"), dict(clan="Han"), dict(school="Sky"),
                        dict(arrival="rebirth"), dict(founding="rich"), dict(birth="ruler"),
                        dict(birth="cultivation-clan", clan_size=True)):
            with self.subTest(choices=choices), self.assertRaises(ValueError):
                new_draft(origin="sky", choices=choices)
        with self.assertRaises(ValueError):
            new_draft(origin="tern", choices=dict(birth="cultivation-clan"))
        path = self.root / "none"
        with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
            cli("--new", "--choose", "arrival", "rebirth", "--save", path)
        self.assertFalse(path.exists())

    def test_founders_reach_the_market_and_return_on_recorded_roads(self):
        for origin in REGIONS:
            with self.subTest(origin=origin):
                c = new_campaign(origin=origin, choices=dict(people="human", age=21, gender="Male",
                    arrival="transmigrated", founding="ruined-sect", standing="common"), seed=4)
                a = Archive(self.root / (origin + ".db"), origin, rules="IX")
                point = a.start(c, handover="The charter is still wet.")
                self.assertIn("market  ·", c.exploration.guide())
                self.assertNotIn("The keeper's own tool", c.panels.folio())
                away = a.play(point, "a", "journey", way="market").point
                self.assertEqual(away.session().atlas.position("player"), "market")
                self.assertNotIn("East roof", away.session().panels.render("sect"))
                rested = a.play(away, "b", "journey", way="rest").point
                back = a.play(rested, "c", "journey", way="grounds",
                              handover="Back in the outer court.").point
                self.assertEqual(back.session().atlas.position("player"), "beyond")
                self.assertIn("East roof", back.session().panels.render("sect"))
                self.assertEqual(a.load(0), point)
                self.assertEqual(len(back.session().souls.recollections("player")), 1)
                self.assertEqual(back.session().organisations.report("founding").direct, 1)
                self.assertEqual(Archive(a.path, origin, rules="IX").load(), back)
                if origin == "quince":
                    target = self.root / "book"
                    rules = Path(__file__).resolve().parents[1] / "rules"
                    a.transfer_book(back, target, rules_dir=rules)
                    self.assertEqual(open_book(target, rules_dir=rules), back)
                    self.assertIn("Verified lw-48", cli("--resume", target, "--verify"))
