"""A household, a school and a public office can each have a different successor."""

from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from living_wuxia import Archive, Chronicle, Injury, explore, new_campaign, open_book
from living_wuxia.sect_council import OPEN


def play(c, actions):
    for item in actions.split():
        way, _, option = item.partition(":")
        view = c.exploration.go(way, option=option)
        if c.turns.current():
            raise AssertionError((item, c.scenes.inspect()))
    return view.moment


def pause(c):
    c.scenes.pause("player", "The gongs fall silent.", location="The compound")


class SectCharterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c = new_campaign(origin="crown", choices=dict(people="eel", coins=100,
                         standing="merchant", training="adept"), seed=4)
        c.exploration.go("low", seed="kelp")
        play(c, "city streets bazaar terrace compound rest")
        cls.gate = c.dumps()
        play(c, "convene")
        cls.open = c.dumps()

    def setUp(self):
        self.c = Chronicle.loads(self.open)
        self.t, = self.c.urban.history()
        self.s, self.j, self.p = (self.t.prefix + "/" + role for role in ("banner", "jade", "swift"))

    def replay(self):
        raw = self.c.dumps()
        with patch("living_wuxia.sect_charters._charter", side_effect=AssertionError("reroll")):
            self.c = Chronicle.loads(raw)
        self.assertEqual(raw, self.c.dumps())
        return self.c

    def reject(self, *actions):
        for action in actions:
            before = self.c.dumps()
            with self.assertRaises(ValueError, msg=action):
                play(self.c, action)
            self.assertEqual(before, self.c.dumps())

    def test_assembly_is_optional_atomic_and_unique(self):
        self.c = c = Chronicle.loads(self.gate)
        self.assertIn("convene", c.exploration.guide())
        self.reject("convene:wrong", "found:sect", "roll:jade", "raise:yard")
        other = explore(c, "convene")
        self.assertEqual(c.dumps(), self.gate)
        self.assertEqual(other.dumps(), self.open)
        self.assertEqual(other.sects.history(), (self.t.hub,))
        self.c = other
        self.reject("convene", "found:house", "found:sect=", "found:clan=" + "x" * 61)
        self.assertIn("Cloud Ladder", other.exploration.go("found", option="sect=Cloud Ladder").moment)
        self.assertEqual(other.markets.balance("player"), 80)
        self.reject("found:clan", "rehearse:jade", "roll:swift")
        self.assertEqual(len(other.sects.schools(self.t.hub)), 3)
        self.replay()

    def test_full_deposit_or_no_charter(self):
        c = self.c
        c.markets.pay("player", "ferryman", 81, "An earlier passage.")
        pause(c)
        self.reject("found:sect")
        self.assertFalse(c.markets.entries(self.s))
        self.assertEqual(len(c.sects.schools(self.t.hub)), 2)

    def test_unwitnessed_report_cannot_cast_a_vote(self):
        c, j = self.c, self.j
        c.tell(j + "-master", j + "/brief", "Anonymous", OPEN)
        pause(c)
        play(c, "terrace " + "wait:1440 " * 4 + "compound")
        self.assertFalse(c.courts.motion(j + "/succession").passed)
        self.assertEqual(c.institutions.members(j, "sect master"), {j + "-archive"})
        self.assertEqual(c.institutions.members(j, "grand elder"), {j + "-master"})
        self.assertFalse(c.institutions.has(j, j + "-master", "appoint"))
        self.reject("rehearse:jade", "advocate:gate")
        self.replay()

    def test_open_motion_and_transfer_are_distinct(self):
        c, j = self.c, self.j
        play(c, "advocate:gate wait:1440")
        self.assertTrue(c.courts.motion(j + "/succession").passed)
        self.assertIn("No transfer", play(c, "council"))
        self.reject("advocate:archive", "rehearse:jade")
        c = self.replay()
        play(c, "terrace " + "wait:1440 " * 3 + "compound")
        self.assertEqual(c.institutions.members(j, "sect master"), {j + "-gate"})
        self.assertIn("Jade Lock", play(c, "rehearse:jade"))
        self.assertNotIn("player", c.institutions.members(j))
        self.assertNotIn("Available treasury", play(c, "roll:jade"))
        self.replay()

    def test_withdrawal_preserves_ballots_without_installing_an_unwilling_elder(self):
        c, j = self.c, self.j
        play(c, "advocate:gate wait:1440")
        c.courts.participate(j + "/access", j + "-gate", "withdraw",
                             interest="Return to teaching.", action="Withdraw candidacy.")
        pause(c)
        play(c, "wait:1440 " * 3)
        self.assertTrue(c.courts.motion(j + "/succession").passed)
        self.assertEqual(c.institutions.members(j, "sect master"), {j + "-master"})
        self.reject("rehearse:jade")
        self.replay()

    def test_rank_comes_from_supported_members_not_the_name(self):
        c, s = self.c, self.s
        c.exploration.go("found", option="sect=Transcendent Sect")
        self.assertEqual(c.sects.review(s).standing, "Unranked")
        self.reject("retain")
        play(c, "raise:yard scout:swift recruit:swift retain")
        report = c.sects.review(s)
        self.assertEqual((report.members, report.pupils, report.watch), (11, 5, 4))
        self.assertEqual(report.standing, "Mortal Sect")
        self.assertIn("Mortal Sect", play(c, "roll roll"))
        self.assertEqual(len(c.institutions.standings(s)), 1)
        self.reject("retain")
        play(c, "wait:1440 " * 4)
        self.assertEqual(c.sects.review(s).standing, "In default")
        play(c, "endow:10 tend")
        self.assertEqual(c.sects.review(s).standing, "Mortal Sect")
        c.exploration.go("disband", option="Transcendent Sect")
        self.assertEqual(c.sects.review(s).standing, "Dissolved")
        self.assertFalse(c.sects.review(s).members)
        self.assertNotIn("rehearse  ·", c.exploration.guide())
        self.replay()

    def test_the_archive_can_pass_before_the_office(self):
        c, s, p = self.c, self.s, self.p
        play(c, "found:clan scout:swift recruit:swift rehearse rehearse")
        self.reject("transmit:swift")
        play(c, "mentor:swift promote:swift transmit:swift")
        self.assertEqual(c.martial.mastery(p, s + "/form"), "Novice")
        self.reject("bequeath:swift")
        play(c, "transmit:swift rest raise:yard mentor:swift mentor:swift promote:swift "
             "mentor:swift mentor:swift mentor:swift promote:swift")
        c = self.replay()
        play(c, "bequeath:swift")
        self.assertEqual(c.households.holder(s, "ancestral seal"), p)
        self.assertEqual(c.households.holder(s, "legacy/" + s + "/manual"), p)
        self.assertEqual(c.institutions.members(s, "sect master"), {"player"})
        self.assertEqual(c.martial.mastery(p, s + "/form"), "Familiar")
        self.assertEqual(c.progression.get(p).rank, 0)
        self.reject("bequeath:swift", "transmit:swift")
        play(c, "handover:swift")
        self.assertEqual(c.institutions.members(s, "sect master"), {p})
        self.assertFalse(c.institutions.has(s, "player", "spend"))
        self.replay()

    def test_research_and_transmission_leave_separate_evidence(self):
        c, s, p = self.c, self.s, self.p
        play(c, "found:sect")
        self.reject("research", "variation")
        play(c, "exchange:cloud exchange:cloud rehearse rehearse raise:vault research")
        self.assertEqual(c.sects.review(s).sources, 2)
        self.assertEqual(c.martial.lineage(s + "/branch"), (s + "/form", s + "/branch"))
        self.assertIsNone(c.martial.mastery("player", s + "/branch"))
        self.reject("research")
        play(c, "variation variation rest scout:swift recruit:swift mentor:swift promote:swift")
        self.reject("variation:swift")
        play(c, "transmit:swift transmit:swift variation:swift")
        self.assertEqual(c.martial.mastery(p, s + "/branch"), "Novice")
        self.assertEqual(len(c.legacies.glimpses(s + "/commentary", p)), 1)
        c.legacies.lose(s + "/commentary", "first rubbing", reason="Water came through the roof.")
        pause(c)
        self.reject("variation:swift")
        self.assertEqual(c.sects.review(s).sources, 1)
        self.assertEqual(c.martial.mastery(p, s + "/branch"), "Novice")
        self.replay()

    def test_avoid_spending_through_the_dawn_review_and_training_while_injured(self):
        c, s = self.c, self.s
        play(c, "found:sect raise:yard scout:swift recruit:swift annex:garden pact:jade rest")
        play(c, "wait:" + str(1820 - int(c.reading("sky"))))
        self.assertEqual(c.markets.balance(s), 9)
        self.reject("retain")
        play(c, "wait:6")
        self.assertEqual(c.markets.balance(s), 6)
        c.endurance.injure("player", "wrist", Injury("wrist", "swollen", "a fall", "weak grip",
                           "strain", "splint", "tomorrow", ("practice",)), evidence="Examined.")
        pause(c)
        self.reject("exercise", "rehearse")
        self.replay()

    def test_reject_wrong_format_and_forged_roll(self):
        raw = self.open
        for old, new in (('"lw-45"', '"lw-44"'), ('"sect_action"', '"background"'),
                         ('"sectwork"', '"streetwork"'), ('"sect_goal"', '"personality"')):
            self.assertIn(old, raw)
            with self.assertRaises(ValueError):
                Chronicle.loads(raw.replace(old, new, 1))
        data = json.loads(raw)
        row = next(e for e in data["events"] if e[0] == "sects")
        row[-1] = ["banner"]
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_cli_transfer_keeps_new_charters_and_the_old_rules_edition(self):
        from living_wuxia.__main__ import main
        with TemporaryDirectory() as d:
            folder = Path(d)
            start, end = folder / "in.json", folder / "out.json"
            start.write_text(self.open)
            args = ["living_wuxia", "--journey", str(start), "--way", "found", "--option",
                    "clan=Cloud Steps", "--save", str(end)]
            with patch("sys.argv", args), redirect_stdout(StringIO()):
                main()
            c = Chronicle.loads(end.read_text())
            book = Archive(folder / "river.db", "River", rules="Scale IX")
            gate = book.start(c, handover="At the teaching gate.")
            rules = Path(__file__).resolve().parents[1] / "rules"
            book.transfer_book(gate, folder / "album", rules_dir=rules)
            loaded = open_book(folder / "album", rules_dir=rules).session()
            self.assertEqual(c.dumps(), loaded.dumps())
            self.assertIn("Cloud Steps", play(loaded, "roll"))
