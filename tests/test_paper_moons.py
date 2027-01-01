"""The same two NPCs, one different opinion, and a decision reserved for the player."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from living_wuxia import Chronicle, Place
from living_wuxia.archives import Archive, open_book
from living_wuxia.paper_moons import before_festival, paper_moons


class PaperMoonsTests(unittest.TestCase):
    def test_same_rank_distinct_techniques_costs_and_questions(self):
        loud, quiet = paper_moons(), paper_moons(boast=False)
        for c in (loud, quiet):
            self.assertEqual([c.progression.get(who).rank for who in ("yao", "bo")], [3, 3])
            self.assertEqual(c.harvest.balance("leaf").used, 1)
            self.assertEqual([c.markets.balance(who) for who in ("yao", "wu")], [2, 3])
            self.assertEqual(c.reserves.get("yao", "qi").amount, 2)
            self.assertTrue(c.standards.report("lamp").met)
            self.assertEqual(len(c.known("keeper")), 1)
            self.assertEqual(c.background.run().due, ("review/contest/1",))
            self.assertFalse(c.endurance.active("bo"))
        self.assertEqual(loud.progression.get("bo").functions, ("divided flame",))
        self.assertEqual(quiet.progression.get("bo").functions, ("steady flame",))
        self.assertEqual([c.markets.balance("bo") for c in (loud, quiet)], [3, 5])
        self.assertEqual([c.reserves.get("bo", "qi").amount for c in (loud, quiet)], [1, 2])
        self.assertIn("two flames", loud.scenes.resume().last.statement)
        self.assertIn("outside lane", quiet.scenes.resume().last.statement)
        self.assertFalse(quiet.known("bo", "crossing/ember"))
        self.assertEqual(len(loud.known("bo", "crossing/ember")), 1)

    def test_after_a_failed_attempt_reconsider_options_without_forgetting_the_first_step(self):
        c = before_festival()
        c.background.run(limit=8)
        self.assertEqual(c.now, 31)
        self.assertEqual(c.cultivation.outlook("wick").blockers, ("backwash",))
        self.assertEqual(c.training.get("wick").completed, ("light",))
        self.assertEqual(c.reserves.get("bo", "qi").amount, 1)
        self.assertIn("activity/attempt/1", c.endurance.active("bo"))
        self.assertFalse(c.known("keeper"))
        c = Chronicle.loads(c.dumps())
        c.background.run()
        self.assertEqual([type(d.choice.action).__name__ for d in c.background.history("attempt")],
                         ["Cross", "Mend", "Reflect", "Recuperate", "Rehearse", "Cross"])
        self.assertEqual([d.successes for d in c.background.history("attempt")], [0] * 5 + [1])
        course = c.cultivation.outlook("wick")
        self.assertEqual(course.retained, ("Leave one channel free for the return",))
        self.assertEqual([r.outcome for r in course.attempts], ["failure", "success"])
        self.assertEqual(len(c.endurance.history("bo", "activity/attempt/1")), 2)
        self.assertEqual(c.markets.balance("lin"), 2)

    def test_no_clinician_no_second_crossing_even_with_insight(self):
        c = before_festival()
        c.atlas.add_place("boat", Place("valley", "Last ferry"))
        c.atlas.locate("lin", "boat", reason="The boatman calls for help.")
        self.assertEqual(c.background.run().reason, "endpoint")
        saved = Chronicle.loads(c.dumps())
        self.assertEqual(saved.progression.get("bo").rank, 2)
        self.assertTrue(saved.endurance.active("bo"))
        self.assertTrue(saved.training.get("wick").retained)
        self.assertEqual(saved.markets.balance("bo"), 5)
        self.assertFalse(saved.known("keeper"))

    def test_no_sale_no_boast_and_no_race_to_imitate_the_sister(self):
        c = before_festival()
        c.background.cancel("buy", reason="Yao needs to pay the rent.")
        c.background.run()
        self.assertEqual(c.markets.balance("yao"), 5)
        self.assertEqual(c.harvest.balance("leaf").spoiled, 1)
        self.assertEqual(c.progression.get("yao").rank, 2)
        self.assertFalse(c.known("bo", "crossing/ember"))
        self.assertEqual(c.progression.get("bo").functions, ("steady flame",))
        self.assertIn("outside lane", c.known("keeper")[0].statement)

    def test_each_decision_replays_identically_and_player_can_refuse(self):
        for boast in (True, False):
            c = before_festival(boast=boast)
            direct = Chronicle.loads(c.dumps())
            direct.background.run()
            for _ in range(20):
                report = c.background.run(limit=1)
                c = Chronicle.loads(c.dumps())
                if report.due == ("review/contest/1",):
                    break
            self.assertEqual(c.dumps(), direct.dumps())
            c.social.answer("activity/contest/1", "keeper", "decline")
            c.intervals.resolve("review/contest/1", "The current is too dangerous.")
            c.intervals.end("Close the race.")
            self.assertFalse(Chronicle.loads(c.dumps()).social.agreed("activity/contest/1"))

    def test_archive_preserves_a_pending_question_and_the_private_evidence(self):
        c = paper_moons()
        with TemporaryDirectory() as folder:
            db = Archive(Path(folder) / "game.db", "Ferry", rules="Scale IX")
            point = db.start(c, handover="Bo awaits a ruling.")
            book = Path(folder) / "book"
            rules = Path(__file__).resolve().parents[1] / "rules"
            db.transfer_book(point, book, rules_dir=rules)
            restored = open_book(book, rules_dir=rules).session()
            self.assertEqual(restored.scenes.resume(), c.scenes.resume())
            self.assertEqual(restored.dumps(), c.dumps())

    def test_downgrading_the_journal_or_changing_the_attempt_is_detected(self):
        raw = paper_moons().dumps()
        for change in ("version", "ruling", "form", "injury", "credit"):
            data = json.loads(raw)
            events = data["events"]
            attempt = next(e for e in events if e[1:3] == ["act", "attempt"])
            trial = next(e for e in events if e[:3] == ["cultivation", "prepare", "spark"])[3]
            if change == "version":
                data["format"] = "lw-30"
            elif change == "ruling":
                trial["findings"][0]["changes"] = "Nothing went wrong"
            elif change == "form":
                trial["form"] += 1
            elif change == "injury":
                attempt[-1].remove(next(e for e in attempt[-1] if e[0] == "endurance"))
            else:
                attempt[4]["successes"] = 1
            with self.subTest(change=change), self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
