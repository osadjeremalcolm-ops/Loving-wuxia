"""One witness can change a five-person election. No vote answers the shrine keeper."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from living_wuxia import Archive, Chronicle, Institution, open_book
from living_wuxia.background import Ambition, Leave
from living_wuxia.cinder_bell import before_council, cinder_bell


class CinderBellTests(unittest.TestCase):
    def test_the_warning_is_private_in_both_histories_and_changes_one_ballot(self):
        yes, no = cinder_bell(), cinder_bell(believe=False)
        self.assertEqual(yes.known("en", "warning"), no.known("en", "warning"))
        self.assertEqual(yes.personality.goals("fifth"), no.personality.goals("fifth"))
        for c in (yes, no):
            self.assertEqual(c.social.first_outside("tunnel").observer, "zhi")
            self.assertFalse(c.known("en", "tunnel"))
            self.assertFalse(any(c.known(who, "warning") for who in ("lan", "fu", "rou", "keeper")))
            self.assertEqual(c.groups.aims.get("bell", "oil").paid, 6)
            self.assertEqual([c.markets.balance(p) for p in ("fu", "rou", "en")], [1, 1, 6])
            self.assertEqual(len(c.groups.council.history("bell")[0].electorate), 5)
        self.assertEqual(yes.social.standing("en", "lan")["discretion"], "unsafe")
        self.assertEqual(no.social.standing("en", "lan")["discretion"], "trusted")
        a, b = (c.groups.council.history("bell")[0] for c in (yes, no))
        self.assertEqual((a.winner, b.winner), ("rou", "lan"))
        self.assertEqual({p for p in a.electorate if a.support[p] != b.support[p]}, {"en"})

    def test_leader_change_retains_the_faction_and_replaces_the_founders_powers(self):
        c = cinder_bell()
        self.assertTrue(c.institutions.has("bell", "rou", "appoint"))
        self.assertFalse(c.institutions.has("bell", "lan", "appoint"))
        self.assertIn("lan", c.institutions.members("bell", "founder"))
        self.assertEqual(c.groups.children("bell"), ("open",))
        self.assertEqual(c.groups.members("open"), {"rou", "zhi"})
        self.assertFalse(c.groups.active("reed"))
        self.assertIn("ring the bronze bell", c.scenes.resume().last.statement)

    def test_split_is_voluntary_and_preserves_the_original_school_and_its_payments(self):
        c = before_council(believe=False)
        c.background.run(limit=25)
        self.assertEqual(c.now, 25)
        self.assertFalse(c.groups.active("open") or c.groups.active("reed"))
        self.assertEqual(len(c.groups.members("bell")), 5)
        self.assertEqual(len(c.social.answers("activity/part/1")), 1)
        c = Chronicle.loads(c.dumps())
        self.assertEqual(c.background.run().due, ("review/shrine/1",))
        self.assertEqual(c.groups.members("bell"), {"lan", "fu", "en"})
        self.assertEqual(c.groups.members("reed"), {"rou", "zhi"})
        self.assertEqual(c.groups.leader("reed"), "rou")
        branch = c.institutions.history("reed")[-1]
        self.assertEqual((branch.action, branch.related), ("schism", "bell"))
        self.assertEqual(c.institutions.history("open")[-1].action, "dissolve")
        self.assertEqual(sum(c.organisations.report(k).direct for k in ("bell", "reed")), 5)
        self.assertTrue(c.groups.aims.get("bell", "oil").complete)
        self.assertEqual(c.markets.balance("en"), 6)
        self.assertFalse(c.known("rou", "warning"))
        self.assertIn("peach tree", c.known("keeper", "request")[0].statement)

    def test_removed_witness_and_a_fresh_duty_each_change_what_can_happen(self):
        c = before_council()
        c.background.cancel("warn", reason="Zhi keeps quiet.")
        c.background.run()
        self.assertFalse(c.known("en", "warning"))
        self.assertEqual(c.groups.leader("bell"), "lan")
        c = before_council(believe=False)
        c.background.run(limit=25)
        c.institutions.grant("bell", "zhi", "guard", by="lan", reason="On watch.")
        c.background.run()
        self.assertFalse(c.groups.active("reed"))
        self.assertEqual(len(c.groups.members("bell")), 5)
        self.assertEqual(len(c.social.answers("activity/part/1")), 1)
        self.assertFalse(c.known("keeper"))

    def test_missed_contact_does_not_rewrite_the_political_result(self):
        c = before_council(believe=False)
        c.people.lose_body("shadow", reason="The sword goes into its sheath.")
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertTrue(c.groups.active("reed"))
        self.assertFalse(c.known("keeper"))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_reloading_before_and_after_vote_preserves_the_private_request(self):
        for believe in (False, True):
            c = before_council(believe=believe)
            direct = Chronicle.loads(c.dumps())
            direct.background.run()
            for steps in (1, 9, 5, 5, 1, 4, 1):
                c.background.run(limit=steps)
                c = Chronicle.loads(c.dumps())
            c.background.run()
            self.assertEqual(c.dumps(), direct.dumps())
            self.assertEqual(c.background.run().reason, "question")
            self.assertEqual(len(c.known("keeper")), 1)
            self.assertEqual(len(c.social.answers("activity/shrine/1")), 1)
            c.social.answer("activity/shrine/1", "keeper", "decline")
            c.intervals.resolve("review/shrine/1", "The courtyard remains closed.")
            c.intervals.end("Finish the watch.")
            self.assertFalse(Chronicle.loads(c.dumps()).social.agreed("activity/shrine/1"))
            self.assertEqual(c.groups.leader("bell"), "rou" if believe else "lan")

    def test_archive_and_private_preparation_preserve_the_unanswered_scene(self):
        c = cinder_bell()
        before = c.scenes.resume()
        c.groups.prepare("winter", Institution("Winter", "Club", "kiln", "Share food",
                                               "Donations", "Cooks", "An open hearth"))
        c.background.plan("retire", Ambition("fu", "kiln", "Rest", (Leave("bell"),)),
                          first=399, reason="The frost is coming.")
        self.assertEqual(c.scenes.resume(), before)
        with TemporaryDirectory() as tmp:
            archive = Archive(Path(tmp) / "game.db", "Bell", rules="Scale IX")
            point = archive.start(c, handover="Wait for the keeper.")
            book = Path(tmp) / "book"
            rules = Path(__file__).resolve().parents[1] / "rules"
            archive.transfer_book(point, book, rules_dir=rules)
            restored = open_book(book, rules_dir=rules).session()
            self.assertEqual(restored.scenes.resume(), before)
            self.assertEqual(c.dumps(), restored.dumps())

    def test_altered_consequences_cannot_replay(self):
        raw = cinder_bell(believe=False).dumps()
        for change in ("role", "version", "cash", "family", "answer"):
            data = json.loads(raw)
            events = data["events"]
            act = next(e for e in events if e[1:3] == ["act", "road"])
            if change == "role":
                event = next(e for e in act[-1] if e[:2] == ["institution", "grant"])
                event[4] = "leader"
            elif change == "version":
                data["format"] = "lw-29"
            elif change == "cash":
                next(e for e in events if e[1:3] == ["act", "give-fu"])[4]["choice"]["action"]["amount"] = 5
            elif change == "family":
                next(e for e in events if e[0] == "collective")[0] = "personality"
            else:
                next(e for e in act[-1] if e[:2] == ["social", "answer"])[-1] = "decline"
            with self.subTest(change=change), self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
