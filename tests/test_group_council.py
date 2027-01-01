"""A challenge needs the office, the votes and an actual count."""

import json
import unittest

from living_wuxia import Body, Chronicle, Institution, MemberGroup, Opening, Person, Place
from living_wuxia.background import Ambition
from living_wuxia.background_groups import Gather, Join
from living_wuxia.group_council import Back, Challenge, Resolve
from living_wuxia.motives import View
from living_wuxia.personality import Goal, Temperament


class CouncilTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky")
        c.atlas.add_place("bridge", Place("sky", "Jade bridge"))
        c.atlas.add_place("inn", Place("sky", "Wine shop"))
        for who in ("lin", "qiu", "yan", "zhou", "pc"):
            c.people.add_person(who, Person(who.title()), Body("Human", senses=("hearing",)),
                                place="inn" if who == "pc" else "bridge")
        c.groups.prepare("hall", Institution("Reed Lances", "School", "bridge", "Guard the ford",
                                             "Toll", "Villagers", "Vote at the bridge"))
        for who, when in (("qiu", 1), ("yan", 3)):
            words = "Take up our watch?"
            self.plan("ask-" + who, "lin", Gather(who, "hall", words, "Lin"), when)
            self.plan("join-" + who, who, Join("lin", "hall", "accept", "Yes.", who.title(),
                                               terms=words), when + 1)
        c.intervals.begin("errand", "pc", 25, activity="Lunch", limits="Stay in the inn",
                          interrupt_for="A request")
        c.background.run(limit=4)
        self.assertEqual(c.groups.members("hall"), {"lin", "qiu", "yan"})

    def plan(self, key, actor, action, when):
        self.c.background.plan(key, Ambition(actor, "bridge", key, (action,)), first=when,
                               reason="Flood at the crossing")

    def replay(self):
        raw = self.c.dumps()
        c = self.c = Chronicle.loads(raw)
        self.assertEqual(c.dumps(), raw)
        return c

    def majority(self):
        self.plan("runner", "qiu", Challenge("hall", "Raise the bridge"), 5)
        self.plan("backer", "yan", Back("hall", "qiu"), 7)
        self.plan("count", "yan", Resolve("hall"), 10)

    def test_real_transfer_preserves_the_founder_and_unrelated_appointments(self):
        c = self.c
        c.institutions.grant("hall", "lin", "judge", by="lin", reason="Local custom",
                             powers=("hear",))
        self.majority()
        c.background.run(limit=2)
        self.assertEqual(c.groups.council.current("hall").majority, "qiu")
        self.assertEqual(c.groups.leader("hall"), "lin")
        c = self.replay()
        c.background.run()
        self.assertEqual(c.groups.leader("hall"), "qiu")
        result = c.groups.history("hall")[-1]
        self.assertEqual((result.action, result.actor, result.other), ("elect", "qiu", "yan"))
        self.assertEqual(c.groups.members("hall"), {"lin", "qiu", "yan"})
        self.assertTrue(c.institutions.has("hall", "qiu", "appoint"))
        self.assertFalse(c.institutions.has("hall", "lin", "appoint"))
        self.assertTrue(c.institutions.has("hall", "lin", "hear"))
        self.assertFalse(c.known("pc"))
        self.assertEqual(c.known("yan", "activity/runner/1")[0].statement, "Raise the bridge")
        self.assertFalse(c.known("lin", "activity/runner/1"))
        self.assertIsNone(c.groups.council.current("hall"))
        result, = self.replay().groups.council.history("hall")
        self.assertEqual((result.closed, result.winner, result.counted_by), (10, "qiu", "yan"))

    def test_no_majority_during_tie_and_no_automatic_ballot_for_an_absentee(self):
        c = self.c
        self.plan("runner", "qiu", Challenge("hall", "Raise the bridge"), 5)
        self.plan("rival", "lin", Challenge("hall", "Keep the ferry"), 6)
        self.plan("count", "yan", Resolve("hall"), 7)
        self.plan("swap", "lin", Back("hall", "qiu"), 8)
        self.plan("again", "yan", Resolve("hall"), 9)
        self.assertIsNone(c.background.run(limit=3).decisions[-1].choice.action)
        self.assertEqual(c.groups.leader("hall"), "lin")
        self.assertIsNone(c.groups.council.current("hall").majority)
        c = self.replay()
        c.background.run()
        result, = c.groups.council.history("hall")
        self.assertEqual(result.support, {"lin": "qiu", "qiu": "qiu"})
        self.assertEqual(result.winner, "qiu")
        self.assertEqual(len(result.ballots), 3)

    def test_dead_leader_cannot_retain_authority_on_return(self):
        c = self.c
        c.people.set_state("lin", "ended", reason="Drowned in the flood")
        self.assertIsNone(c.groups.leader("hall"))
        self.majority()
        c.background.run()
        c.people.set_state("lin", "active", reason="A river spirit returns the lost")
        c = self.replay()
        self.assertEqual(c.groups.leader("hall"), "qiu")
        self.assertEqual(c.institutions.members("hall", "leader"), {"qiu"})
        self.assertFalse(c.institutions.has("hall", "lin", "appoint"))

    def test_same_names_after_reappointment_cannot_reuse_the_old_majority(self):
        c = self.c
        self.majority()
        c.background.run(limit=2)
        c.institutions.leave("hall", "yan", "member", by="yan", reason="Resigned")
        c.institutions.grant("hall", "yan", "member", by="lin", reason="Readmitted")
        self.assertIsNone(c.groups.council.current("hall"))
        self.plan("restart", "qiu", Challenge("hall", "New charter"), 12)
        self.assertIsNone(c.background.run().decisions[0].choice.action)
        c = self.replay()
        self.assertEqual(c.groups.leader("hall"), "lin")
        self.assertEqual(len(c.groups.council.history("hall")), 2)
        self.assertEqual(c.groups.council.current("hall").support, {"qiu": "qiu"})

    def test_a_protected_incumbent_requires_a_ruling(self):
        c = self.c
        self.majority()
        c.background.run(limit=2)
        c.background.protect("lin")
        self.assertIsNone(c.background.run().decisions[0].choice.action)
        self.assertEqual(self.replay().groups.leader("hall"), "lin")

    def test_protection_is_not_a_remembered_setback_for_the_counter(self):
        c = self.c
        self.plan("runner", "qiu", Challenge("hall", "Raise the bridge"), 5)
        self.plan("backer", "yan", Back("hall", "qiu"), 7)
        c.personality.set("yan", Temperament(("council",)), reason="Clerk")
        c.personality.pursue("count", "yan", "bridge", (
            Goal("Settle the office", "council", (Resolve("hall"),)),
        ), first=8, reason="Tally the votes")
        c.background.run(limit=2)
        c.background.protect("qiu")
        self.assertIsNone(c.background.run().decisions[0].choice.action)
        self.assertFalse(self.replay().personality.memory("yan", "Settle the office", "setback"))

    def test_unnamed_members_cannot_be_ignored_or_counted_as_supporters(self):
        c = self.c
        self.majority()
        c.background.run(limit=2)
        c.organisations.census("hall", (MemberGroup("guard", 0, 20, "bridge"),),
                               source="Additional guards on the roll")
        self.plan("new", "qiu", Challenge("hall", "Call the guards"), 11)
        self.assertFalse(any(d.choice.action for d in c.background.run().decisions))
        self.assertIsNone(self.replay().groups.council.current("hall"))
        self.assertEqual(self.c.groups.leader("hall"), "lin")

    def test_replacing_the_leader_voids_unanswered_offers_and_allows_a_new_one(self):
        c = self.c
        self.majority()
        self.plan("ask", "lin", Gather("zhou", "hall", "Guard the east pier?", "Lin"), 6)
        self.plan("stale", "zhou", Join("lin", "hall", "accept", "Yes.", "Zhou",
                                        terms="Guard the east pier?"), 11)
        self.plan("fresh", "qiu", Gather("zhou", "hall", "Guard the north pier?", "Qiu"), 12)
        self.plan("accept", "zhou", Join("qiu", "hall", "accept", "Yes.", "Zhou",
                                         terms="Guard the north pier?"), 13)
        c.background.run()
        self.assertIsNone(c.background.history("stale")[0].choice.action)
        self.assertFalse(c.social.agreed("activity/ask/1"))
        self.assertTrue(c.social.agreed("activity/fresh/1"))
        role, = self.replay().institutions.roles("hall", "zhou")
        self.assertEqual(role.by, "qiu")

    def test_internal_faction_mandate_depends_on_continuous_parent_membership(self):
        c = self.c
        c.groups.prepare("south", Institution("South Bank", "Faction", "bridge", "Protect trade",
                                               "Dues", "Traders", "Vote by the water"),
                         kind="faction", origin="hall")
        self.plan("ask", "yan", Gather("qiu", "south", "Stand together?", "Yan"), 5)
        self.plan("yes", "qiu", Join("yan", "south", "accept", "Gladly.", "Qiu",
                                     terms="Stand together?"), 6)
        self.plan("new", "qiu", Challenge("south", "Launch a boat"), 7)
        self.plan("vote", "yan", Back("south", "qiu"), 8)
        self.plan("count", "yan", Resolve("south"), 9)
        c.background.run(limit=4)
        self.assertEqual(c.groups.council.current("south").majority, "qiu")
        c.institutions.leave("hall", "qiu", "member", by="lin", reason="Dismissal")
        c.institutions.grant("hall", "qiu", "member", by="lin", reason="Appeal")
        self.assertIsNone(c.background.run().decisions[0].choice.action)
        self.assertEqual(self.replay().groups.leader("south"), "yan")
        self.assertEqual(self.c.groups.leader("hall"), "lin")

    def test_published_opening_cannot_be_bypassed(self):
        c = self.c
        c.admissions.open("trial", "hall", Opening("leader", 1, "Combat", "First touch", (),
                                                  "Yearly meet"), by="lin")
        self.majority()
        self.assertIsNone(c.background.run().decisions[-1].choice.action)
        self.assertEqual(self.replay().groups.leader("hall"), "lin")

    def test_personal_view_selects_a_known_platform_and_rejects_another(self):
        c = self.c
        c.social.record("yan", "qiu", "building", "trust", reason="Patched my roof")
        c.personality.set("yan", Temperament(("safety", "loyalty")), reason="Two causes")
        c.personality.pursue("choose", "yan", "bridge", (
            Goal("New crossing", "safety", (Back("hall", "qiu", "Raise the bridge"),),
                 requires=(View("qiu", "building", "trust"),)),
            Goal("Old crossing", "loyalty", (Back("hall", "lin"),)),
        ), first=8, reason="A need for a reliable passage")
        self.plan("wrong", "yan", Back("hall", "qiu", "Lower the bridge"), 6)
        self.plan("runner", "qiu", Challenge("hall", "Raise the bridge"), 5)
        self.plan("rival", "lin", Challenge("hall", "Keep the ferry"), 7)
        self.plan("count", "yan", Resolve("hall"), 9)
        self.assertIsNone(c.background.run().decisions[1].choice.action)
        self.assertEqual(c.personality.history("choose")[0].motive, "safety")
        self.assertEqual(self.replay().groups.leader("hall"), "qiu")

    def test_unrelated_bystander_cannot_sign_or_count_and_location_is_checked(self):
        c = self.c
        self.plan("outside", "zhou", Challenge("hall", "Leave"), 5)
        self.plan("outside-vote", "zhou", Back("hall", "lin"), 6)
        self.plan("outside-count", "zhou", Resolve("hall"), 7)
        with self.assertRaises(ValueError):
            c.background.plan("far", Ambition("yan", "inn", "Count", (Resolve("hall"),)),
                              first=8, reason="Try from across the river")
        self.assertFalse(any(d.choice.action for d in c.background.run().decisions))
        self.assertFalse(self.replay().groups.council.history("hall"))

    def test_concurrent_contenders_need_priority_and_the_finding_is_verified(self):
        c = self.c
        self.majority()
        self.plan("rival", "lin", Challenge("hall", "Keep the ferry"), 5)
        stop = c.background.run()
        self.assertEqual(stop.reason, "conflict")
        self.assertIn("group/hall", stop.disputed)
        c.background.act("rival", reason="The oldest speaks first")
        c.background.run()
        raw = json.loads(self.replay().dumps())
        count = next(e for e in raw["events"] if e[1:3] == ["act", "count"])
        count[-2]["outcome"] = "Lin holds the bridge."
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(raw))
