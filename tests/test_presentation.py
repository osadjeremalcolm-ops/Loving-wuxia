"""Read a scene from the player's side and compare only authorised readings."""

from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction
from html.parser import HTMLParser
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from living_wuxia import Archive, Chronicle, Clause, Design, Finish, Step, new_campaign
from living_wuxia.__main__ import main
from living_wuxia.lives import _GROUPS
from living_wuxia.markets import Ware
from living_wuxia.oven_snow import QUESTION, oven_snow
from living_wuxia.panel_layout import Panel, Section, cells, meter
from living_wuxia.pine_pass import ASCENT, before_ascent, pine_pass
from living_wuxia.presentation import VIEWS
from living_wuxia.turns import Say
from living_wuxia.wayfarer_lands import HOME


def cli(*args):
    buf = StringIO()
    with patch("sys.argv", ["living_wuxia", *map(str, args)]), redirect_stdout(buf), redirect_stderr(buf):
        main()
    return buf.getvalue()


class Pages(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.controls, self.labels, self.tags = set(), [], [], []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        attrs = dict(attrs)
        if "id" in attrs:
            assert attrs["id"] not in self.ids
            self.ids.add(attrs["id"])
        if tag == "input":
            self.controls.append(attrs)
        if tag == "label":
            self.labels.append(attrs["for"])
        assert not any(field.startswith("on") for field in attrs)
        assert "src" not in attrs
        assert "href" not in attrs or attrs["href"].startswith("#")


class PresentationTests(TestCase):
    def test_full_record_menu_and_individual_sections_across_all_origins(self):
        for n, origin in enumerate(HOME):
            c = new_campaign(origin=origin, seed=n)
            raw = c.dumps()
            original = c.lives.panel("player", classic=True)
            book = c.panels.book()
            self.assertTrue(set(book).issubset(VIEWS))
            sections = book["character"].sections
            for i, (title, fields) in enumerate(_GROUPS):
                section = sections[i]
                self.assertEqual(section.title, title)
                self.assertTrue(set(fields) <= {key for key, _ in section.rows})
                self.assertIn(title, c.panels.render("character", page=i + 1))
            for name in VIEWS:
                for width in (28, 42, 96):
                    self.assertLessEqual(max(map(cells, c.panels.render(name, width=width).splitlines())),
                                         width, (origin, name))
            self.assertEqual(c.panels.book(), Chronicle.loads(raw).panels.book())
            self.assertEqual(original, c.lives.panel("player", classic=True))
            self.assertEqual(raw, c.dumps())

    def test_width_wide_names_combining_marks_and_fractional_pools(self):
        name = "雲" * 60 + "姚" + "a\u0301" * 60 + "🍂"
        panel = Panel("Wayfarer", name, "14:28", (Section("At the gate", (("Name", name),)),))
        text = panel.render(width=28)
        self.assertIn("姚", text)
        self.assertEqual(text.count("雲"), 120)
        self.assertIn("3/2 of 8", meter(Fraction(3, 2), 8))
        self.assertTrue(all(cells(line) <= 28 and not line.strip().startswith("\u0301")
                            for line in text.splitlines()))
        for args in (dict(page=0), dict(page=2), dict(width=27), dict(width=97), dict(page=True)):
            with self.assertRaises(ValueError):
                panel.render(**args)

    def test_custody_is_not_ownership_and_paper_is_never_opened(self):
        c = oven_snow()
        c.markets.register("staff", Ware("Ash staff", "Worn haft", "room", "nan", "nan"),
                           "Private source.")
        c.keeping.entrust("staff", "nan", "guest", terms="Keep it dry.", before=1080)
        c.markets.register("knife", Ware("Hidden knife", "Sharp", "room", "nan", "nan"),
                           "An older loan.")
        c.letters.hand_over("charcoal", "guest")
        c.scenes.pause("guest", "A sheet changes hands.", location="North room")
        text = c.panels.render("inventory")
        self.assertIn("Worn haft", text)
        self.assertIn("In your keeping", text)
        self.assertIn("Under 50 min", text)
        self.assertIn("Keep it dry.", text)
        self.assertIn("Papers carried", text)
        self.assertFalse(c.letters.deliveries("charcoal"))
        for fragment in ("Hidden knife", "Private source", "whale", "whisper", QUESTION):
            self.assertNotIn(fragment, c.panels.folio())

    def test_maker_can_read_quality_and_power_but_the_buyer_needs_evidence(self):
        c = oven_snow()
        c.creation.plan("wire", "guest", Design("Lantern hook", "The market", ("Hold",),
                                               "Bend wire.", "Pliers"))
        c.creation.finish("wire", Finish("Hook", "Hidden marks", quality=4,
                                         power="Earth", limits=("Keep dry",)))
        c.creation.offer("wire", "Bronze hook", "Bright", reason="Day's work")
        c.scenes.pause("guest", "At the bench.", location="North room")
        record = c.panels.render("inventory")
        self.assertIn("Excellent", record)
        self.assertIn("Earth", record)
        self.assertIn("Keep dry", record)
        self.assertNotIn("Hidden marks", record)
        c.markets.fund("nan", 5, "Wages")
        c.markets.sell("wire", "guest", "nan", 2, "A new hook.")
        c.scenes.pause("nan", "A gift.", location="North room")
        result = c.panels.render("inventory")
        self.assertIn("Bronze hook", result)
        self.assertNotIn("Earth", result)

    def test_receipt_tracks_a_purchase_without_disclosing_future_steps(self):
        c = before_ascent()
        c.scenes.pause("qiu", "At the counter.", location="Shop")
        first = c.dumps()
        mark = c.panels.mark()
        self.assertIsNone(c.panels.changes(mark))
        c.turns.play(ASCENT, limit=1)
        raw = c.dumps()
        receipt = c.panels.changes(mark)
        content = receipt.render()
        self.assertIn("15 → 6 copper", content)
        self.assertIn("Camellia pill  ·  0 → 3", content)
        self.assertNotIn("Stamina", content)
        self.assertNotIn("Master Xue", content)
        self.assertEqual(receipt, Chronicle.loads(raw).panels.changes(Chronicle.loads(first)))
        self.assertEqual(c.panels.present(mark), content + "\n\n" + c.scenes.resume().render())
        self.assertEqual(c.dumps(), raw)

    def test_wrong_branch_or_viewpoint_never_produces_a_receipt(self):
        c = oven_snow()
        old = c.panels.mark()
        other = Chronicle.loads(c.dumps())
        with self.assertRaises(ValueError):
            other.panels.changes(old)
        c.continuity.remember("left")
        other.continuity.remember("right")
        with self.assertRaises(ValueError):
            c.panels.changes(other)
        c.scenes.pause("nan", "Another view.", location="Market")
        with self.assertRaises(ValueError):
            c.panels.changes(old)

    def test_dialogue_with_no_material_change_needs_no_panel(self):
        c = oven_snow()
        before = c.panels.mark()
        words = "What time is the baker leaving?"
        c.turns.plan("ask", "guest", "Keep my reason private",
                     (Step(Clause("quote", words, listener="nan"), Say("oven", "Lin")),),
                     limits="Only these words.")
        stop = c.turns.play("ask")
        self.assertEqual(stop.render(), c.panels.present(before))
        self.assertNotIn(words, c.panels.folio())
        self.assertNotIn("Keep my reason", c.panels.folio())

    def test_question_reminder_and_in_transit_load_follow_real_time(self):
        c = pine_pass()
        self.assertIn("2 min", c.panels.render("overview"))
        self.assertIn("ask, accept or decline", c.panels.render("quests"))
        c.continuity.remember("seal rubbing", after=5)
        before = c.panels.mark()
        c.requests.turn("ask", "Is this for your sister?")
        self.assertIn("Question asked", c.panels.render("quests"))
        c.requests.clarify("Yes.")
        self.assertIn("Clarified", c.panels.render("overview"))
        c.requests.turn("accept", "All right.", advance=True)
        self.assertIn("7 min", c.panels.render("overview"))
        self.assertIn("In transit", c.panels.render("inventory"))
        self.assertIn("Shown", c.panels.render("quests"))
        self.assertNotIn("Purse", c.panels.changes(before).render())
        c = Chronicle.loads(c.dumps())
        c.requests.play_on()
        self.assertIn("In hand", c.panels.render("inventory"))
        self.assertNotIn("Step 4", c.panels.render("overview"))

    def test_export_navigation_hostile_text_and_no_journal(self):
        c = oven_snow()
        c.tell("guest", "note", "The porter", "<script>alert(1)</script> & \"go\"")
        c.lives.pin("guest", "NPC · Coat", "note", index=0, evidence="rumour")
        c.scenes.pause("guest", "He lowers his voice.", location="Oven")
        raw = c.dumps()
        doc = c.panels.folio()
        self.assertIn("&lt;script&gt;", doc)
        self.assertIn("Rumour", doc)
        self.assertNotIn("missing visitor", doc)
        self.assertNotIn("whale", doc)
        self.assertNotIn("charcoal", doc)
        tree = Pages()
        tree.feed(doc)
        self.assertNotIn("script", tree.tags)
        self.assertEqual({i["id"] for i in tree.controls}, set(tree.labels))
        self.assertEqual(sum("checked" in i for i in tree.controls), 1)
        for n, page in enumerate(c.panels.book().values(), 1):
            self.assertIn(page.title, doc)
            self.assertIn(f"part{n}", tree.ids)
            self.assertIn(f"#v{n}:checked~article #part{n}", doc)
        self.assertEqual(raw, c.dumps())

    def test_cli_cannot_overwrite_or_advance_an_inspection(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            a, b, path = root / "a.json", root / "b.json", root / "page.html"
            self.assertIn("AT A GLANCE", cli("--new", "--seed", 4, "--panel", "auto", "--save", a))
            first = a.read_bytes()
            view = cli("--journey", a, "--way", "low", "--panel", "auto", "--save", b)
            self.assertIn("CHANGES", view)
            receipt = cli("--resume", b, "--panel", "changes", "--since", a)
            self.assertTrue(view.startswith(receipt.strip()))
            self.assertIn("Foundation", cli("--resume", b, "--panel", "character", "--page", 1))
            self.assertIn("CULTIVATOR STATUS", cli("--resume", b, "--record", "classic"))
            cli("--resume", b, "--folio", path)
            doc = path.read_text()
            self.assertIn("Living Wuxia", doc)
            for args in (("--resume", a, "--folio", path), ("--resume", a, "--folio", a),
                         ("--resume", b, "--keeper", "--panel", "overview"),
                         ("--resume", b, "--panel", "overview", "--page", 12),
                         ("--journey", a, "--way", "low", "--panel", "inventory",
                          "--page", 999, "--save", root / "invalid.json")):
                with self.assertRaises(SystemExit):
                    cli(*args)
            self.assertFalse((root / "invalid.json").exists())
            self.assertEqual(a.read_bytes(), first)
            self.assertEqual(path.read_text(), doc)

    def test_handover_and_journal_show_identical_panels(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            c = pine_pass()
            c.continuity.remember("Chen", after=5)
            store = Archive(root / "path.db", "Pass", rules="Scale IX")
            start = store.start(c, handover="On the steps.")
            store.transfer_book(start, root / "album", rules_dir=Path(__file__).resolve().parents[1] / "rules")
            for name in ("character", "inventory", "quests", "npc"):
                self.assertEqual(cli("--resume", root / "album", "--panel", name).strip(),
                                 c.panels.render(name))
