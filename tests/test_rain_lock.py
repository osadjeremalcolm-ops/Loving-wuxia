"""The lock key, the River Ear and the family debt travel by different routes."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from living_wuxia import Census, Chronicle, YEAR
from living_wuxia.archives import Archive, open_book
from living_wuxia.rain_lock import before_lock, rain_lock


class RainLockTests(unittest.TestCase):
    def test_one_copper_changes_the_appointment_and_the_question(self):
        for short in (True, False):
            c = rain_lock(short=short)
            self.assertEqual(c.now, 20 * YEAR + 15)
            self.assertEqual(c.households.holder("xie", "key"), "grand" if short else "yun")
            self.assertFalse(c.households.can_act("xie", "key", "grand"))
            self.assertEqual(c.households.can_act("xie", "key", "yun"), not short)
            self.assertEqual(c.households.holder("xie", "river boats"), "bo")
            self.assertEqual(c.households.claim("clay").remaining, 9 if short else 0)
            self.assertEqual(c.markets.balance("bo"), 8 if short else 0)
            self.assertEqual(c.markets.balance("potter"), 0 if short else 9)
            self.assertEqual(c.legacies.remaining("tiles"), 1 if short else 0)
            self.assertEqual(c.legacies.understood("tiles", "yun"), set() if short else {"opening"})
            self.assertIn("warn the farmers" if short else "turn the key", c.scenes.resume().last.statement)
            self.assertEqual(len(c.social.answers("activity/claim/1")), 1 if short else 2)
            self.assertEqual(c.background.run().due, ("review/request/1",))
            self.assertEqual(len(c.social.answers("activity/request/1")), 1)

    def test_the_gift_skips_a_generation_without_creating_an_office(self):
        for short in (True, False):
            c = rain_lock(short=short)
            self.assertEqual(c.lineages.ancestors("fei"), {"bo": 1, "lan": 1, "grand": 2})
            self.assertFalse(c.lineages.ancestors("yun"))
            self.assertEqual(c.lineages.descendants("grand", living=True), {"bo": 1, "fei": 2})
            self.assertEqual([(r.person, r.distance, r.state) for r in c.lineages.bloodline("old-ear")],
                             [("grand", 0, "ended"), ("bo", 1, "absent"), ("fei", 2, "expressed")])
            self.assertEqual(c.gifts.expressions("fei"), {"hear the undertow"})
            self.assertFalse(c.gifts.held("yun"))
            self.assertFalse(c.gifts.held("bo"))
            self.assertEqual(c.reserves.get("fei", "qi").amount, 1)
            self.assertFalse(c.legacies.admitted("tiles", "fei", "opening"))
            self.assertFalse(c.households.can_act("xie", "key", "fei"))
            self.assertFalse(c.known("keeper", "awakening/fei-ear"))
            self.assertNotIn("River Ear", c.scenes.inspect())

    def test_the_genealogy_and_the_gate_roll_count_different_things(self):
        c = rain_lock()
        self.assertEqual([x.totals for x in c.censuses.history("village")],
                         [Census(n, overnight_guests=4) for n in (310, 311, 310)])
        self.assertEqual(c.people.person("fei").development, "Adult")
        self.assertEqual(c.people.experience("fei").elapsed, 20 * YEAR + 15)
        self.assertEqual(c.souls.get("zhen").state, "gone")
        self.assertEqual(c.households.kin("xie", "yun")[0].relation, "adopted daughter")
        self.assertEqual(c.lives.current("fei")["descent/fei-ear"], "carried")

    def test_repaying_in_time_works_but_does_not_rewrite_a_past_ruling(self):
        for late in (False, True):
            c = before_lock(short=True)
            c.background.run(limit=4 if late else 3)
            c.markets.fund("bo", 1, "A late ferry passenger.")
            c.background.run()
            self.assertEqual(c.households.holder("xie", "key"), "grand" if late else "yun")
            self.assertEqual(c.markets.balance("bo"), 9 if late else 0)
            self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_a_changed_tie_blocks_a_grant_even_when_the_workers_are_paid(self):
        c = before_lock()
        c.background.run(limit=3)
        c.households.recognise("xie", "yun", "bo", "adopted daughter", accepted=False,
                               evidence="A branch challenges the seal.")
        c.background.run()
        self.assertFalse(c.households.unpaid("xie"))
        self.assertEqual(c.households.holder("xie", "key"), "grand")
        self.assertEqual(c.legacies.remaining("tiles"), 1)
        self.assertFalse(c.social.agreed("activity/claim/1"))
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_loss_after_admission_does_not_confer_knowledge(self):
        c = before_lock()
        c.background.run(limit=6)
        self.assertTrue(c.legacies.admitted("tiles", "yun", "opening"))
        c.legacies.lose("tiles", "opening", reason="Flood water cracks the glaze.")
        c.background.run()
        self.assertTrue(c.households.can_act("xie", "key", "yun"))
        self.assertFalse(c.legacies.understood("tiles", "yun"))
        self.assertIn("warn the farmers", c.background.history("request")[0].choice.action.words)
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_save_after_every_decision_and_keep_the_players_answer_open(self):
        for short in (True, False):
            c = before_lock(short=short)
            direct = Chronicle.loads(c.dumps())
            direct.background.run()
            for _ in range(15):
                stop = c.background.run(limit=1)
                c = Chronicle.loads(c.dumps())
                if stop.reason == "question":
                    break
            self.assertEqual(c.dumps(), direct.dumps())
            c.social.answer("activity/request/1", "keeper", "decline")
            c.intervals.resolve("review/request/1", "The ferry stays here.")
            c.intervals.end("Secure the rope.")
            self.assertFalse(Chronicle.loads(c.dumps()).social.agreed("activity/request/1"))

    def test_the_archive_restores_both_the_unanswered_question_and_private_line(self):
        c = rain_lock()
        self.assertEqual(json.loads(c.dumps())["format"], "lw-36")
        with TemporaryDirectory() as path:
            db = Archive(Path(path) / "record.db", "Gate", rules="Scale IX")
            first = db.start(c, handover="Yun is at the ferry.")
            book = Path(path) / "book"
            rules = Path(__file__).resolve().parents[1] / "rules"
            db.transfer_book(first, book, rules_dir=rules)
            loaded = open_book(book, rules_dir=rules).session()
            self.assertEqual(loaded.scenes.resume(), c.scenes.resume())
            self.assertEqual(loaded.lineages.bloodline("old-ear"), c.lineages.bloodline("old-ear"))
            self.assertEqual(loaded.dumps(), c.dumps())
