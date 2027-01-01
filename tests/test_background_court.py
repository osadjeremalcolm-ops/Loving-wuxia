"""A sitting can survive new rules. A personal warrant may not survive a new reign."""

from dataclasses import replace
import json
import unittest

from living_wuxia import Body, Chronicle, Institution, Person, Place, Polity
from living_wuxia.background import (Ambition, Ballot, BeginWarrant, CountVotes, Recognise, Relay,
                                     ReviewWarrant, ShowLetter, TableMotion, TakeSide, WriteWarrant)
from living_wuxia.personality import Goal, Temperament


class SittingTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("upland", 2, reading=100)
        for place in ("seat", "ford"):
            c.atlas.add_place(place, Place("upland", place))
        for name in ("chair", "liu", "hou", "yan", "pc"):
            c.people.add_person(name, Person(name.title()), Body("Human", senses=("hearing", "sight")),
                                place="seat")
        c.institutions.found("council", Institution(
            "Ford", "Five gates", "seat", "Repair the ford", "Tolls", "Families", "Clay seals"),
            founder="chair", reason="Charter",
            powers=("table", "procedure", "recognise", "appoint", "dismiss", "begin"))
        for name, powers in (("liu", ("east", "west")), ("hou", ("west",)), ("yan", ("crown",))):
            c.institutions.grant("council", name, name, by="chair", reason="Election", powers=powers)
        c.courts.charter("council", Polity("Roll", "Ford", "Erosion", "Acclamation"))
        c.courts.procedure("council", "works", ("east", "west"), by="chair", reason="Two banks")
        self.table = TableMotion("council", "bill", "works", "Build the dam", "Keep the ford")
        self.east = Ballot("council", "bill", "east", "yes", self.table.text)
        self.west = replace(self.east, seal="west")
        self.close = CountVotes("council", "bill", self.table.text)

    def plan(self, key, at, actor, action, **options):
        self.c.background.plan(key, Ambition(actor, "seat", key, (action,)),
                               first=100 + at, reason="Spring meeting", **options)

    def begin(self):
        self.c.intervals.begin("day", "pc", 120, activity="Listen", limits="Stay",
                               interrupt_for="A question")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def test_original_rule_survives_amendment_and_one_delegate_cannot_vote_twice(self):
        self.plan("open", 1, "chair", self.table, period=6, through=107)
        self.plan("east", 2, "liu", self.east)
        self.plan("both", 3, "liu", self.west)
        self.plan("wait", 4, "chair", replace(self.close, wait_for_all=True))
        self.plan("count", 5, "chair", self.close)
        self.plan("late", 6, "hou", self.west)
        self.begin()
        c = self.c
        c.background.run(limit=1)
        c.courts.procedure("council", "works", ("east",), by="chair", reason="Change")
        c.background.run()
        motion = self.replay().courts.motion("bill")
        self.assertEqual((motion.closed, len(motion.votes), motion.needed), (2.5, 1, 1))
        self.assertFalse(motion.passed)
        self.assertEqual(c.known("chair", "ruling/bill")[-1].statement, "Keep the ford")
        self.assertFalse(c.known("liu", "ruling/bill"))
        self.assertFalse(c.known("pc"))

    def test_reconsideration_keeps_history_and_binds_the_text(self):
        self.plan("open", 1, "chair", self.table)
        self.plan("east", 2, "liu", self.east)
        self.plan("replace", 3, "hou", replace(self.west, text="Raise the tolls"))
        self.plan("west", 4, "hou", replace(self.west, choice="abstain"))
        self.plan("again", 5, "hou", self.west, period=1, through=106)
        self.plan("alter", 7, "chair", replace(self.close, text="Spend double"))
        self.plan("count", 8, "chair", self.close)
        self.begin()
        self.c.background.run()
        row = self.replay().courts.motion("bill")
        self.assertEqual([v.choice for v in row.votes], ["yes", "abstain", "yes"])
        self.assertTrue(row.passed)
        self.assertEqual(row.closed, 4)

    def test_lost_office_and_absent_delegate_each_block_their_action(self):
        c = self.c
        self.plan("open", 1, "chair", self.table)
        self.plan("east", 2, "liu", self.east)
        self.plan("west", 3, "hou", self.west)
        self.begin()
        c.background.run(limit=1)
        c.institutions.leave("council", "liu", "liu", by="chair", reason="Recalled")
        c.atlas.locate("hou", "ford", reason="Away")
        c.background.run()
        self.assertFalse(self.replay().courts.motion("bill").votes)

    def test_closure_cannot_silently_outrun_a_simultaneous_ballot(self):
        c = self.c
        self.plan("open", 1, "chair", self.table)
        self.plan("east", 2, "liu", self.east)
        self.plan("west", 3, "hou", self.west)
        self.plan("count", 3, "chair", self.close)
        self.begin()
        self.assertIn("motion/bill", c.background.run().disputed)
        self.assertIsNone(c.courts.motion("bill").closed)
        c.background.act("west", reason="The last voice rang out before the bell.")
        c.background.run()
        self.assertTrue(self.replay().courts.motion("bill").passed)

    def test_protected_delegate_cannot_be_replaced_by_an_autonomous_vote(self):
        c = self.c
        c.courts.move("bill", "council", "works", self.table.text, by="chair", fallback="Wait")
        c.courts.vote("bill", "west", "no", by="hou", reason="Keep the ford")
        c.background.protect("hou")
        c.personality.set("liu", Temperament(("river",)), reason="Keep our trade")
        c.personality.pursue("override", "liu", "seat", (
            Goal("Approve", "river", (self.west,)),), first=102, reason="Change position")
        self.begin()
        c.background.run()
        self.assertEqual(len(self.replay().courts.motion("bill").votes), 1)
        self.assertFalse(c.personality.memory("liu", "Approve", "setback"))

    def test_retabling_on_the_closing_bell_needs_an_explicit_order(self):
        c = self.c
        c.institutions.grant("council", "liu", "speaker", by="chair", reason="Office",
                             powers=("table",))
        self.plan("open", 1, "chair", self.table)
        self.plan("again", 2, "liu", replace(self.table, motion="second"))
        self.plan("close", 2, "chair", self.close)
        self.begin()
        self.assertIn("court/council/works", c.background.run().disputed)
        c.background.act("close", reason="The chair closed the sitting before the next reading.")
        c.background.run()
        self.assertIsNone(self.replay().courts.motion("second").closed)

    def test_people_can_join_oppose_or_leave_after_receiving_a_correction(self):
        c = self.c
        c.courts.organise("boats", "council", "Loss of ferry work")
        join = TakeSide("boats", "join", "Keep our work", "Tie a red ribbon",
                        subject="fees", statement="Tripled")
        c.tell("hou", "fees", "clerk", "Tripled")
        self.plan("join", 1, "hou", join)
        self.plan("late", 2, "liu", join)
        self.plan("leave", 3, "hou", replace(join, stance="withdraw", statement="Cancelled"))
        self.plan("refuse", 4, "yan", TakeSide("boats", "oppose", "More repairs", "Post accounts"))
        self.begin()
        c.background.run(limit=1)
        self.assertEqual(c.courts.movement("boats").participants, {"hou"})
        c.tell("hou", "fees", "clerk", "Cancelled")
        c.background.run()
        result = self.replay().courts.movement("boats")
        self.assertFalse(result.participants)
        self.assertEqual([p.stance for p in result.history], ["join", "withdraw", "oppose"])

    def prepare_warrant(self):
        self.plan("acclaim", 1, "chair", Recognise("council", "yan", 0))
        self.plan("seal", 2, "yan", WriteWarrant("council", "paper", "roof", "Raise the rafters"))
        self.plan("show", 3, "yan", ShowLetter("paper", "chair"))
        self.plan("heir", 4, "yan", ShowLetter("paper", "hou"))
        self.plan("next", 5, "chair", Recognise("council", "hou", 1))
        self.begin()
        self.c.background.run(limit=4)

    def succeed(self):
        c = self.c
        c.institutions.leave("council", "yan", "yan", by="yan", reason="Abdication")
        c.institutions.grant("council", "hou", "ruler", by="chair", reason="Inheritance",
                             powers=("crown",))
        c.background.run(limit=1)
        self.assertEqual(c.courts.status("paper"), "suspended")

    def test_succession_requires_both_confirmation_and_word_at_the_worksite(self):
        self.prepare_warrant()
        self.succeed()
        start = BeginWarrant("council", "paper", "Raise the first rafter")
        self.plan("review", 6, "hou", ReviewWarrant("council", "paper", "confirm"))
        self.plan("early", 7, "chair", start)
        self.plan("tell", 8, "hou", Relay("chair", "review/paper", "Hou"))
        self.plan("begin", 9, "chair", start, period=1, through=110)
        self.c.background.run(limit=2)
        self.assertEqual(self.c.courts.status("paper"), "current")
        self.assertIsNone(self.c.courts.warrant("paper").begun)
        self.replay().background.run()
        result = self.replay().courts.warrant("paper")
        self.assertEqual(result.begun.when, 4.5)
        self.assertEqual(len(result.decisions), 1)
        self.assertEqual(self.c.letters.carrier("paper"), "yan")

    def test_rejection_is_final_and_does_not_rewrite_the_original_letter(self):
        self.prepare_warrant()
        self.succeed()
        self.plan("review", 6, "hou", ReviewWarrant("council", "paper", "cancel"))
        self.plan("undo", 7, "hou", ReviewWarrant("council", "paper", "confirm"))
        self.plan("begin", 8, "chair", BeginWarrant("council", "paper", "Begin"))
        self.c.background.run()
        c = self.replay()
        self.assertEqual(c.courts.status("paper"), "cancelled")
        self.assertEqual(c.known("chair", "roof")[0].statement, "Raise the rafters")
        self.assertFalse(c.known("chair", "review/paper"))

    def test_an_official_cannot_displace_a_living_holder_or_invent_a_letter(self):
        self.prepare_warrant()
        self.plan("false", 6, "chair", ShowLetter("paper", "liu"))
        self.plan("vacant", 7, "chair", Recognise("council", None, 1))
        self.c.background.run()
        c = self.replay()
        self.assertEqual(len(c.courts.reigns("council")), 1)
        self.assertFalse(c.known("liu", "roof"))
        self.assertEqual(c.courts.status("paper"), "current")

    def test_absent_sitting_does_not_create_a_personal_setback(self):
        c = self.c
        c.personality.set("hou", Temperament(("river",)), reason="Protect the ford")
        c.personality.pursue("speech", "hou", "seat", (
            Goal("Approve", "river", (self.west,)),), first=101, reason="Flood season")
        self.begin()
        c.background.run()
        self.assertFalse(self.replay().personality.memory("hou", "Approve", "setback"))

    def test_invalid_or_altered_choices_do_not_replay(self):
        c = self.c
        for call in (lambda: replace(self.east, choice="maybe"),
                     lambda: replace(self.close, wait_for_all=1),
                     lambda: TakeSide("boats", "join", "Wages", "Strike", subject="news"),
                     lambda: Recognise("council", "liu", True)):
            with self.assertRaises((TypeError, ValueError)):
                call()
        self.plan("open", 1, "chair", self.table)
        self.begin()
        c.background.run()
        for change in ("version", "receipt"):
            data = json.loads(c.dumps())
            if change == "version":
                data["format"] = "lw-33"
            else:
                entry = next(e for e in data["events"] if e[1:3] == ["act", "open"])
                entry[-1][0][4] = "A different law"
            with self.subTest(change=change), self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
