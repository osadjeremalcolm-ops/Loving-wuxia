"""Exercises of the integrated prompt and everyday decisions across chapters."""

from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from living_wuxia import Archive, Body, Chronicle, open_book, rule_text
from living_wuxia.__main__ import _BALANCE, balance_demo, main
from living_wuxia.bean_lantern import bean_lantern, move
from living_wuxia.bread_rule import two_copies
from living_wuxia.eighty_winters import eighty_winters
from living_wuxia.rice_basin import rice_basin
from living_wuxia.shutter_pin import shutter_pin
from living_wuxia.wet_cord import pass_once, wet_cord
from living_wuxia.willow_day import (
    DAY, INVITATION, PACK, after_refusal, closed_ferry, cross_back, decline, deliver, one_pass,
    second_flag, south_bank, stay, willow_day,
)

RULES = Path(__file__).resolve().parents[1] / "rules"


class RuleBookTests(unittest.TestCase):
    def test_no_shortening_and_every_section_addressable(self):
        combined = rule_text("all").encode()
        pages = [RULES / "core.txt", *sorted(RULES.glob("phase-*.txt"))]
        self.assertEqual(len(pages), 18)
        pages.extend(sorted(RULES.glob("scale-*.txt")))
        self.assertEqual(len(pages), 27)
        end = 0
        for path in pages:
            page = path.read_bytes()
            self.assertEqual(combined.count(page), 1)
            start = combined.index(page)
            self.assertGreaterEqual(start, end)
            end = start + len(page)
        self.assertEqual(end, len(combined))
        headings = rule_text("index").splitlines()
        refs = {s.split()[0].rstrip("."): s for s in headings if s[0].isdigit() or "." in s.split()[0]}
        self.assertEqual(len([ref for ref in refs if not ref.startswith("S")]), 349)
        self.assertEqual({ref for ref in refs if ref.startswith("S")},
                         {f"S{scale}.{i}" for scale in range(1, 7) for i in range(1, 13)}
                         | {f"S7.{i}" for i in range(1, 17)}
                         | {f"S8.{i}" for i in range(1, 22)}
                         | {f"S9.{i}" for i in range(1, 21)})
        self.assertEqual(set(str(i) for i in range(1, 53)), {r for r in refs if r.isdecimal()})
        for ref, line in refs.items():
            self.assertEqual(rule_text(ref).splitlines()[0], line)
        self.assertIn("20. Transcendent Realm", rule_text("3"))
        self.assertNotIn("4. INNER WORLD MECHANICS", rule_text("3"))
        self.assertEqual(rule_text("xvii"), (RULES / "phase-17.txt").read_text())

    def test_lookups_skip_campaign_creation(self):
        for args, fragment in ((["--odds", "11"], "Including partial  65%"),
                               (["--odds", "-1"], "Full or better  100%"),
                               (["--rules", "39", "XVII.4"], "seven terms")):
            with patch("sys.argv", ["lw", *args]), redirect_stdout(StringIO()) as output:
                main()
                self.assertIn(fragment, output.getvalue())
        with TemporaryDirectory() as tmp:
            target = Path(tmp) / "fresh"
            for options in (["--odds", "4", "--save", str(target)],
                            ["--rules", "all", "--save", str(target)],
                            ["--rules", "../private"], ["--rules", "XVII.21"]):
                with patch("sys.argv", ["lw", *options]), redirect_stderr(StringIO()):
                    with self.assertRaises(SystemExit) as error:
                        main()
                    self.assertEqual(error.exception.code, 2)
            self.assertFalse(target.exists())

    def test_all_new_openings_round_trip_with_their_perspective(self):
        self.assertEqual(len(_BALANCE), 18)
        for key in _BALANCE:
            with self.subTest(scene=key), redirect_stdout(StringIO()) as output:
                c = balance_demo(key)
                raw = c.dumps()
                self.assertEqual(Chronicle.loads(raw).scenes.inspect() + "\n", output.getvalue())
                self.assertEqual(Chronicle.loads(raw).dumps(), raw)
                data = json.loads(raw)
                self.assertEqual(data["format"], "lw-17")
                data["format"] = "lw-16"
                with self.assertRaises(ValueError):
                    Chronicle.loads(json.dumps(data))

    def test_explicit_old_edition_uses_earlier_pages_without_accepting_newer_events(self):
        with TemporaryDirectory() as tmp:
            previous = Path(tmp) / "previous"
            previous.mkdir()
            for page in RULES.glob("*.txt"):
                if page.name != "phase-17.txt" and not page.name.startswith("scale-"):
                    (previous / page.name).write_bytes(page.read_bytes())
            book = Archive(Path(tmp) / "old", "The blue bell", rules="XVI")
            p = book.start(bean_lantern(), handover="A bean is on offer.")
            folder = Path(tmp) / "transfer"
            book.transfer_book(p, folder, rules_dir=previous)
            with self.assertRaises(ValueError):
                open_book(folder, rules_dir=RULES)
            self.assertEqual(open_book(folder, rules_dir=RULES, through=16), p)
            args = ["lw", "--resume", str(folder), "--through", "16"]
            with patch("sys.argv", args), redirect_stdout(StringIO()) as out:
                main()
                self.assertEqual(out.getvalue(), p.session().scenes.inspect() + "\n")
            newer = Archive(Path(tmp) / "new", "The ferry", rules="XVII")
            q = newer.start(willow_day(), handover="A blade is on offer.")
            wrong = Path(tmp) / "wrong"
            newer.transfer_book(q, wrong, rules_dir=previous)
            with self.assertRaises(ValueError):
                open_book(wrong, rules_dir=RULES, through=16)
            (folder / "rules" / "phase-16.txt").write_text("An altered rule")
            with self.assertRaises(ValueError):
                open_book(folder, rules_dir=RULES, through=16)

    def test_a_private_book_takes_the_complete_rule_set_and_exact_pending_choice(self):
        with TemporaryDirectory() as tmp:
            a = Archive(Path(tmp) / "ink", "Ink and elbows", rules="XVII")
            p = a.start(willow_day(), handover="The blade is offered. No answer yet.")
            dest = Path(tmp) / "book"
            a.transfer_book(p, dest, rules_dir=RULES)
            self.assertEqual(rule_text("all", rules_dir=dest / "rules"), rule_text("all"))
            self.assertEqual(open_book(dest, rules_dir=RULES), p)
            self.assertEqual(p.session().scenes.resume().last.statement, INVITATION)
            (dest / "rules" / "phase-17.txt").write_text("One changed standard")
            with self.assertRaises(ValueError):
                open_book(dest, rules_dir=RULES)


class WillowTests(unittest.TestCase):
    def test_watch_only_has_the_actual_bill_and_does_not_accept(self):
        c = willow_day()
        self.assertEqual(c.scenes.inspect(purse=True), "09:20  ◇  27 coppers")
        self.assertEqual(c.atlas.position("pupil"), "yard")
        self.assertEqual(c.scenes.resume().last.statement, INVITATION)
        self.assertEqual([(e.when - DAY, e.amount) for e in c.markets.entries("pupil")],
                         [(480, 32), (480, 3), (510, 2)])
        self.assertEqual(c.intervals.span("watch").elapsed, 30)
        self.assertEqual(c.intervals.history("first")[0].when, DAY + 540)
        self.assertFalse(c.social.agreed("second"))
        self.assertEqual(c.markets.ware("blade").holder, "cousin")
        self.assertIsNone(c.martial.mastery("pupil", "heel"))
        self.assertEqual(c.martial.lineage("heel"), ("flag", "heel"))
        self.assertTrue(c.known("pupil", "heel"))
        self.assertFalse(c.known("seller", "second"))
        self.assertFalse(c.known("pupil", "printer"))
        self.assertNotIn("Two folds", c.scenes.inspect(topic="heel"))

    def test_return_and_delivery_are_different(self):
        c = Chronicle.loads(south_bank().dumps())
        self.assertEqual(c.scenes.inspect(purse=True), "09:45  ◇  25 coppers")
        self.assertEqual(c.atlas.position("pupil"), "willowwake")
        self.assertEqual(c.directions.pending("morning"), ())
        self.assertEqual(c.markets.balance("crew"), 4)
        for key in PACK:
            self.assertEqual(c.markets.ware(key).holder, "pupil")
            self.assertEqual(c.markets.ware(key).place, "willowwake")
        received = deliver(c)
        self.assertTrue(received.on_time)
        self.assertEqual(received.local_return, DAY + 595)
        self.assertEqual(c.markets.ware("parcel").holder, "seller")
        self.assertEqual(c.markets.ware("staff").holder, "pupil")
        self.assertEqual(c.markets.ware("staff").owner, "aunt")
        self.assertFalse(c.known("seller", "second"))
        self.assertFalse(c.known("pupil", "printer"))
        before = c.dumps()
        with self.assertRaises(ValueError):
            deliver(c)
        self.assertEqual(c.dumps(), before)

    def test_flood_both_directions_no_charge_or_instant_message(self):
        c = closed_ferry()
        self.assertEqual(c.scenes.inspect(purse=True), "09:25  ◇  27 coppers")
        self.assertTrue(c.atlas.conditions("ferry").closed)
        self.assertTrue(c.atlas.conditions("ferry-return").closed)
        self.assertFalse(c.known("seller", "flood"))
        self.assertEqual(c.intervals.next_at("print"), DAY + 720)
        self.assertIsNotNone(c.keeping.current("parcel"))
        with self.assertRaises(ValueError):
            cross_back(c)

    def test_teacher_can_refuse_and_watching_is_still_free(self):
        c = willow_day()
        stay(c, teacher_agrees=False)
        self.assertFalse(c.social.agreed("second"))
        self.assertFalse(c.keeping.history("blade"))
        with self.assertRaises(ValueError):
            one_pass(c, face=20)
        after_refusal(c)
        cross_back(c)
        self.assertEqual(c.scenes.inspect(purse=True), "09:45  ◇  25 coppers")

    def test_one_action_one_cost_and_evidence_for_only_the_attempted_rhythm(self):
        for face in range(1, 21):
            c = second_flag()
            self.assertTrue(c.social.agreed("second"))
            self.assertEqual(c.markets.ware("blade").holder, "pupil")
            decision = one_pass(c, face=face)
            self.assertEqual(decision.success, face >= 12)
            self.assertEqual(c.reserves.get("pupil", "legs").amount, 3)
            self.assertEqual(c.markets.ware("blade").holder, "cousin")
            self.assertEqual(c.scenes.inspect(purse=True), "09:30  ◇  27 coppers")
            self.assertIsNone(c.martial.mastery("pupil", "heel"))
            stats = c.standards.report("line")
            self.assertEqual((stats.attempts, stats.held), (1, int(face >= 12)))
            self.assertEqual(stats.tested, ("slow",))
            self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
            with self.assertRaises(ValueError):
                one_pass(c, face=20)

    def test_changed_route_or_recipient_cannot_partly_spend_a_turn(self):
        for kind in ("diversion", "unheard", "missing", "lent", "delayed"):
            c = willow_day()
            if kind == "diversion":
                decline(c)
                c.atlas.revise_route("ferry-return", replace(c.atlas.route("ferry-return"),
                                     destination="yard"), reason="Landing lost")
                action = cross_back
            elif kind == "unheard":
                c = south_bank()
                c.people.change_form("pupil", Body("Human", senses=("sight",)), reason="Silence")
                action = deliver
            elif kind == "missing":
                c.atlas.locate("other", "shop", reason="Already gone")
                action = decline
            elif kind == "lent":
                c.keeping.entrust("blade", "cousin", "other", terms="Borrow it instead")
                def action(scene):
                    stay(scene, teacher_agrees=True)
            else:
                c.atlas.set_route_conditions("down", delay=8, reason="Cattle")
                action = decline
            c.scenes.pause("pupil", "The wind shifts.", location="Willowwake", last="second")
            before = c.dumps()
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                action(c)
            self.assertEqual(c.dumps(), before)

    def test_repeated_archive_request_does_not_roll_pay_or_deliver_again(self):
        with TemporaryDirectory() as tmp:
            book = Archive(Path(tmp) / "ferry", "First flag", rules="XVII")
            initial = book.start(willow_day())
            def home(c):
                decline(c)
                cross_back(c)
                deliver(c)
            done = book.apply(initial, "r1", "Return the block", home)
            self.assertEqual(book.apply(initial, "r1", "Return the block", home), done)
            self.assertEqual(len(done.session().keeping.history("parcel")), 1)
            self.assertEqual(done.session().markets.balance("crew"), 4)
            self.assertIsNotNone(initial.session().keeping.current("parcel"))


class ConsequenceTests(unittest.TestCase):
    def test_single_bout_point_at_the_first_full_result(self):
        for face in range(1, 21):
            c = wet_cord()
            self.assertNotIn("three bouts", c.scenes.inspect())
            self.assertEqual(c.rulings.attempt("touch").threshold, 13)
            result = pass_once(c, face=face)
            self.assertEqual(c.bouts.get("cord").winner, "little" if face >= 13 else "blue")
            self.assertEqual(result.margin, face - 13)
            self.assertEqual(c.rulings.consequence("touch"), c.scenes.resume().last.statement)
            self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
            with self.assertRaises(ValueError):
                pass_once(c, face=20)

    def test_partial_holds_shutter_without_accepting_more_work(self):
        c = shutter_pin()
        self.assertEqual(c.rulings.result("pin").margin, -1)
        self.assertEqual(c.markets.ware("latch").condition, c.rulings.consequence("pin"))
        self.assertEqual(c.scenes.resume().clock, "18:20")
        self.assertEqual(c.markets.balance("fitter"), 0)
        self.assertIn("Stay", c.scenes.inspect())

    def test_an_appraisal_preserves_wear_and_knowledge(self):
        c = rice_basin()
        self.assertTrue(c.scenes.ground("potter", "basin").opinions)
        self.assertFalse(c.scenes.ground("cook", "basin").opinions)
        self.assertNotIn("river mirror", c.scenes.inspect(topic="basin"))
        self.assertEqual(c.keeping.current("basin").condition, c.markets.ware("basin").condition)
        self.assertEqual(c.markets.ware("basin").owner, "gran")

    def test_a_roof_and_the_next_eighty_years_are_separate_questions(self):
        c = eighty_winters()
        self.assertIsNone(c.rulings.result("collapse").face)
        self.assertEqual(c.reserves.get("visitor", "bearing").amount, 1)
        self.assertFalse(c.arts.active("save"))
        self.assertFalse(c.districts.history("timber"))
        self.assertFalse(c.districts.history("stone"))

    def test_continue_a_real_phase_sixteen_journal_without_reopening_the_game(self):
        original = bean_lantern().dumps()
        self.assertEqual(json.loads(original)["format"], "lw-16")
        c = Chronicle.loads(original)
        move(c, choice="Wake the baker with the cooked bean.")
        before = c.markets.ware("parcel")
        two_copies(c)
        self.assertEqual(json.loads(c.dumps())["format"], "lw-17")
        self.assertEqual(c.markets.ware("parcel"), before)
        self.assertEqual(c.letters.lineage("lid"), ("slip", "lid"))
        self.assertNotEqual(c.letters.edition("lid").statement, c.letters.edition("slip").statement)
        self.assertEqual(c.letters.recipients("lid"), {"librarian"})
        self.assertNotIn("walks first", c.scenes.inspect(topic="bakery"))
        self.assertEqual(len(c.leads.meetings("play")), 1)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
