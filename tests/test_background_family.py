"""XI.12–13. Which choices bind the household, and which belong to each person?"""

from dataclasses import replace
import json
import unittest

from living_wuxia import Body, Chronicle, Community, Person, Place, Routine
from living_wuxia.background import Ambition
from living_wuxia.background_family import (AnswerFamily, CelebrateMarriage, OfferKinship,
                                             OfferMarriage, RecogniseKin, SeparateMarriage,
                                             SettleHome)
from living_wuxia.lineages import Birth
from living_wuxia.personality import Goal, Temperament


class FamilyTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("valley")
        c.atlas.add_place("ward", Place("valley", "Cliff ward"))
        c.atlas.add_place("hall", Place("valley", "Shrine court", parent="ward"))
        c.atlas.add_place("glen", Place("valley", "Lower glen"))
        c.people.add_community("duan", Community("The Six Orchards", places=("ward",)),
                               reason="The terrace deeds")
        for who in ("han", "lin", "su", "wen", "pc"):
            c.people.add_person(who, Person(who.title(), homes=("glen",), languages=("Reed",)),
                                Body("Human", senses=("hearing", "sight")), place="hall")
        c.households.divide("duan", {"register": "su", "trees": "han"}, evidence="Three seals")
        self.ask = OfferMarriage("lin", "Two courtyards", "No orchard rights",
                                 "Will you marry me?", "Han")
        self.proposal = "activity/ask/1"
        self.yes = AnswerFamily("han", self.proposal, "accept", "Yes.", "Lin", terms=self.ask.terms)
        self.wed = CelebrateMarriage("han", self.proposal, "The two cups touch.")
        self.part = SeparateMarriage("lin", self.proposal, "The halves of the tally are returned.")
        self.foster = OfferKinship("lin", "duan", "foster daughter", "Share winter chores",
                                   "Will you join our table?", "Han")
        self.record = RecogniseKin("duan", "register", "lin", "han", "foster daughter",
                                   "An entry in cinnabar", agreement=self.proposal)
        self.home = SettleHome("ward", leave="glen", house="duan", relative="han",
                               relation="foster daughter")

    def plan(self, key, actor, at, action, **options):
        self.c.background.plan(key, Ambition(actor, "hall", key, (action,)), first=at,
                               reason="The name book opens in autumn.", **options)

    def begin(self, pc="pc"):
        self.c.intervals.begin("work", pc, 18, activity="Copy a poem", limits="Remain in the hall",
                               interrupt_for="A question about the name book")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(raw, self.c.dumps())
        return self.c

    def petition(self):
        self.plan("ask", "han", 1, self.foster)
        self.plan("reply", "lin", 2, replace(self.yes, terms=self.foster.terms))

    def test_terms_reach_only_the_recipient_and_the_ceremony_grants_no_other_right(self):
        c = self.c
        self.plan("ask", "han", 1, self.ask)
        self.plan("reply", "lin", 3, self.yes)
        self.plan("cups", "lin", 5, self.wed, period=1, through=6)
        self.begin()
        self.assertEqual(c.background.run(limit=1).reason, "limit")
        self.assertFalse(c.social.agreed(self.proposal))
        self.assertEqual(c.scenes.received("lin", f"family/{self.proposal}")[0][1].statement,
                         self.ask.terms)
        self.assertFalse(c.known("su"))
        self.assertFalse(c.known("pc"))
        c = self.replay()
        c.background.run()
        row = c.households.match(self.proposal)
        self.assertEqual((row.celebrated, row.residence, row.succession),
                         (5, self.ask.residence, self.ask.succession))
        self.assertEqual(c.background.history("cups")[-1].stalled, 1)
        self.assertEqual(c.people.person("lin").homes, ("glen",))
        self.assertEqual(c.households.holder("duan", "trees"), "han")
        self.assertFalse(c.households.kin("duan", "lin"))
        self.assertFalse(c.social.standing("lin", "han"))
        self.replay()

    def test_an_undecided_answer_can_change_with_no_default_acceptance(self):
        c = self.c
        self.plan("ask", "han", 1, self.ask)
        self.plan("wait", "lin", 2, replace(self.yes, decision="undecided", words="Tomorrow."))
        self.plan("early", "lin", 3, self.wed)
        self.plan("stale", "lin", 4, self.yes)
        self.plan("later", "lin", 5, replace(self.yes, previous="undecided"))
        self.plan("late", "lin", 6, self.wed)
        self.begin()
        c.background.run()
        self.assertEqual([(a.when, a.decision) for a in c.social.answers(self.proposal)],
                         [(1, "accept"), (2, "undecided"), (5, "accept")])
        self.assertEqual(c.households.match(self.proposal).celebrated, 6)
        self.replay()

    def test_refusal_stands_and_identical_terms_cannot_be_spammed(self):
        c = self.c
        self.plan("ask", "han", 1, self.ask, period=4, through=9)
        self.plan("no", "lin", 2, replace(self.yes, decision="decline", words="No."))
        self.plan("stale", "lin", 3, self.yes)
        self.plan("cups", "lin", 4, self.wed)
        self.plan("changed", "han", 6, replace(self.ask, residence="One roof"))
        self.plan("old", "lin", 7, replace(self.yes, proposal="activity/changed/1"))
        self.begin()
        c.background.run()
        self.assertIsNone(c.households.match(self.proposal).celebrated)
        self.assertEqual(c.social.answers(self.proposal)[-1].decision, "decline")
        self.assertEqual(c.background.history("ask")[-1].successes, 1)
        self.assertEqual(len(c.social.answers("activity/changed/1")), 1)
        self.replay()

    def test_proposer_may_withdraw_even_after_the_second_acceptance(self):
        c = self.c
        self.plan("ask", "han", 1, self.ask)
        self.plan("reply", "lin", 2, self.yes)
        self.plan("withdraw", "han", 3, AnswerFamily(
            "lin", self.proposal, "withdraw", "I cannot.", "Han", previous="accept",
            terms=self.ask.terms))
        self.plan("cups", "lin", 4, self.wed)
        self.begin()
        c.background.run()
        self.assertFalse(c.social.agreed(self.proposal))
        self.assertIsNone(c.households.match(self.proposal).celebrated)
        self.assertEqual(c.scenes.received("lin", f"family/{self.proposal}")[-1][1].statement,
                         "I cannot.")
        self.replay()

    def test_wrong_person_private_lookalike_or_changed_terms_cannot_supply_an_answer(self):
        c = self.c
        c.social.propose("private", "han", ("han", "lin"), self.ask.terms)
        c.social.answer("private", "han", "accept")
        self.plan("ask", "han", 1, self.ask)
        self.plan("false", "lin", 2, replace(self.yes, proposal="private"))
        self.plan("wrong", "su", 3, self.yes)
        self.plan("changed", "lin", 4, replace(self.yes, terms=self.ask.words))
        self.plan("guest", "lin", 5, replace(self.yes, guest="su"))
        self.begin()
        c.background.run()
        for key in (self.proposal, "private"):
            self.assertEqual(len(c.social.answers(key)), 1)
        self.replay()

    def test_separation_cannot_rewrite_property_or_start_another_marriage(self):
        c = self.c
        self.plan("ask", "han", 1, self.ask)
        self.plan("reply", "lin", 2, self.yes)
        self.plan("cups", "lin", 3, self.wed)
        self.plan("uninvited", "su", 4, self.part)
        self.plan("leave", "han", 5, self.part, period=1, through=6)
        self.plan("reuse", "lin", 7, self.wed)
        self.begin()
        c.background.run()
        self.assertEqual(c.households.match(self.proposal).ended, 5)
        self.assertEqual(c.background.history("leave")[-1].stalled, 1)
        self.assertTrue(c.background.history("reuse")[0].stalled)
        self.assertEqual(len(c.households.divisions("duan")), 1)
        self.replay()

    def test_sponsor_withdrawal_before_the_ceremony_still_counts(self):
        c = self.c
        terms = dict(residence="Two courtyards", succession="No orchard rights")
        text = c.households.marriage_terms("han", "lin", **terms)
        c.social.propose("pledge", "su", ("su", "han", "lin"), "The common house",
                         consequences=text)
        c.households.negotiate("pledge", "han", "lin", **terms)
        for person in ("su", "han", "lin"):
            c.social.answer("pledge", person, "accept")
        self.plan("cups", "lin", 4, replace(self.wed, proposal="pledge"))
        self.begin()
        c.social.answer("pledge", "su", "withdraw")
        c.background.run()
        self.assertIsNone(c.households.match("pledge").celebrated)
        self.replay()

    def test_protected_guest_receives_only_a_reviewed_offer(self):
        c = self.c
        self.plan("silent", "han", 1, self.ask)
        self.plan("ask", "han", 2, replace(self.ask, review=True))
        self.plan("cups", "han", 3, replace(self.wed, guest="lin"))
        self.begin("lin")
        self.assertEqual(c.background.run().due, ("review/ask/1",))
        self.assertFalse(c.background.history("silent")[0].choice.action)
        c = self.replay()
        self.assertEqual(len(c.social.answers(self.proposal)), 1)
        self.assertEqual(c.background.run().reason, "question")
        c.social.answer(self.proposal, "lin", "accept")
        c.intervals.resolve("review/ask/1", "An answer, not a wedding.")
        c.background.run()
        self.assertIsNone(c.households.match(self.proposal).celebrated)
        self.replay()

    def test_busy_deaf_and_absent_guests_cannot_negotiate(self):
        c = self.c
        c.calendar.add("ring", Routine("valley", "Ring the bell", 2, 2, participants=("lin",)))
        c.people.change_form("wen", Body("Fox", senses=("sight",)), reason="Lost in the fog")
        c.atlas.locate("su", "glen", reason="Home")
        for i, guest in enumerate(("wen", "lin", "su"), 1):
            self.plan(guest, "han", i, replace(self.ask, guest=guest))
        self.begin()
        c.background.run()
        self.assertFalse(c.known("han"))
        self.replay()

    def test_fostering_requires_a_ruling_and_a_separate_move(self):
        c = self.c
        self.petition()
        self.plan("register", "su", 4, self.record)
        self.plan("home", "lin", 3, self.home, period=2, through=5)
        self.begin()
        c.background.run(limit=2)
        self.assertTrue(c.social.agreed(self.proposal))
        self.assertFalse(c.households.kin("duan", "lin"))
        c = self.replay()
        c.background.run()
        self.assertEqual(c.households.kin("duan", "lin")[0].when, 4)
        p = c.people.person("lin")
        self.assertEqual((p.homes, p.households), (("ward",), ("duan",)))
        self.assertEqual(p.languages, ("Reed",))
        self.assertFalse(p.ancestry or p.inherited or c.gifts.held("lin"))
        self.assertEqual(c.households.holder("duan", "trees"), "han")
        self.assertEqual(c.atlas.position("lin"), "hall")
        self.assertIn("lin", c.people.residents("ward"))
        self.assertNotIn("lin", c.people.residents("glen"))
        self.assertEqual(c.background.history("home")[0].stalled, 1)
        self.assertIn("The Six Orchards", c.scenes.speech(self.proposal).words)
        self.replay()

    def test_an_office_transfer_disqualifies_the_former_registrar(self):
        self.petition()
        self.plan("register", "su", 3, self.record)
        self.plan("substitute", "wen", 4, self.record)
        self.begin()
        self.c.background.run(limit=2)
        self.c.households.divide("duan", {"register": "wen"}, evidence="Seal handed over")
        c = self.replay()
        c.background.run()
        self.assertEqual(c.households.kin("duan", "lin")[0].when, 4)
        self.replay()

    def test_declined_or_unrelated_petition_cannot_bind_a_foster_child(self):
        c = self.c
        self.plan("ask", "han", 1, self.foster)
        self.plan("no", "lin", 2, replace(self.yes, terms=self.foster.terms, decision="decline",
                                         words="No."))
        self.plan("register", "su", 3, self.record)
        self.plan("bypass", "su", 4, replace(self.record, agreement=""))
        self.plan("unrelated", "su", 5, replace(self.record, person="wen"))
        self.plan("home", "lin", 6, self.home)
        self.begin()
        c.background.run()
        self.assertFalse(c.households.kin("duan", "lin") or c.households.kin("duan", "wen"))
        self.assertFalse(c.people.person("lin").households)
        self.replay()

    def test_revocation_retires_the_old_petition_without_erasing_its_history(self):
        c = self.c
        self.petition()
        self.plan("record", "su", 3, self.record)
        self.plan("reverse", "su", 4, replace(self.record, agreement="", accepted=False))
        self.plan("reuse", "su", 5, self.record)
        self.plan("move", "lin", 6, self.home)
        self.begin()
        c.background.run()
        rows = c.households.kin_history("duan", "lin", "han", self.record.relation)
        self.assertEqual([e.accepted for e in rows], [True, False])
        self.assertFalse(c.people.person("lin").households)
        self.replay()

    def test_tied_ruling_and_residence_pause_until_the_keeper_orders_them(self):
        c = self.c
        self.petition()
        self.plan("register", "su", 3, self.record)
        self.plan("home", "lin", 3, self.home)
        self.begin()
        stop = c.background.run()
        self.assertIn("kin/4/duan/lin", stop.disputed)
        c.background.act("register", reason="Su reads the entry first.")
        c.background.run()
        self.assertIn("lin", c.people.residents("ward"))
        self.replay()

    def test_a_scheduled_birth_is_a_prerequisite_and_never_inferred_from_a_name(self):
        c = self.c
        baby = Birth("child", Person("New Bud"), Body("Human"), ("han", "lin"))
        c.lineages.schedule("birth", baby, place="hall", first=3, reason="Birth record")
        record = replace(self.record, person="child", relation="child", agreement="", birth="birth")
        self.plan("register", "su", 2, record, period=2, through=4)
        self.begin()
        c.background.run()
        self.assertEqual(c.households.kin("duan", "child")[0].when, 4)
        self.assertEqual(c.background.history("register")[0].stalled, 1)
        self.replay()

    def test_a_cancelled_birth_cannot_be_filled_by_another_person_with_the_same_key(self):
        c = self.c
        baby = Birth("child", Person("New Bud"), Body("Human"), ("han", "lin"))
        c.lineages.schedule("birth", baby, place="hall", first=3, reason="Birth record")
        record = replace(self.record, person="child", relation="child", agreement="", birth="birth")
        self.plan("register", "su", 4, record)
        c.background.cancel("birth", reason="Mistaken report.")
        c.people.add_person("child", Person("New Bud"), Body("Human"), place="hall")
        self.begin()
        c.background.run()
        self.assertFalse(c.households.kin("duan", "child"))
        self.replay()

    def test_an_npc_can_choose_the_answer_using_personal_priorities(self):
        c = self.c
        self.plan("ask", "han", 2, self.ask)
        c.personality.set("lin", Temperament(("freedom", "duty")), reason="Stay on the road")
        no = replace(self.yes, words="I have a boat to catch.", decision="decline")
        c.personality.pursue("choice", "lin", "hall", (
            Goal("Keep travelling", "freedom", (no,)), Goal("Join Han", "duty", (self.yes,)),
        ), first=1, period=2, through=5, reason="Decide after hearing the actual offer.")
        self.begin()
        c.background.run()
        self.assertEqual(c.social.answers(self.proposal)[-1].decision, "decline")
        self.assertEqual(len(c.social.answers(self.proposal)), 2)
        self.assertFalse(c.background.history("choice")[0].choice.action)
        self.replay()

    def test_invalid_plans_and_altered_records(self):
        c = self.c
        raw = c.dumps()
        for act in (
                lambda: replace(self.ask, review=1),
                lambda: replace(self.yes, previous="decline"),
                lambda: replace(self.record, accepted="yes"),
                lambda: replace(self.record, person="han"),
                lambda: self.plan("kin", "han", 3, replace(self.foster, house="missing")),
                lambda: self.plan("wrong", "han", 2, self.home),
                lambda: self.plan("bad", "lin", 2, SettleHome("glen"))):
            with self.assertRaises((KeyError, ValueError, TypeError)):
                act()
            self.assertEqual(c.dumps(), raw)
        self.plan("ask", "han", 2, self.ask)
        self.begin()
        c.background.run()
        data = json.loads(c.dumps())
        entry = next(e for e in data["events"] if e[1:3] == ["act", "ask"])
        entry[-1][0][4] = "A false promise"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_a_vacant_register_cannot_be_replaced_by_any_other_interest(self):
        c = self.c
        self.petition()
        c.households.divide("duan", {"register": None}, evidence="Seal lost")
        self.plan("usurp", "han", 3, replace(self.record, authority="trees"))
        self.begin()
        c.background.run()
        self.assertEqual(c.background.history("usurp")[0].stalled, 1)
        self.assertFalse(c.households.kin("duan", "lin"))
        self.replay()

    def test_a_private_change_of_mind_is_not_a_dissolution(self):
        c = self.c
        self.plan("ask", "han", 1, self.ask)
        self.plan("reply", "lin", 2, self.yes)
        self.plan("cups", "lin", 3, self.wed)
        self.plan("again", "han", 5, replace(self.ask, residence="Winter in town"))
        self.begin()
        c.background.run(limit=3)
        c.social.answer(self.proposal, "lin", "withdraw")
        c = self.replay()
        c.background.run()
        self.assertEqual(c.background.history("again")[0].stalled, 1)
        self.assertIsNone(c.households.match(self.proposal).ended)
        self.replay()

    def test_a_new_adoption_petition_requires_new_assent_after_a_ruling(self):
        c = self.c
        self.petition()
        self.plan("refuse", "su", 3, replace(self.record, accepted=False))
        self.plan("renew", "han", 4, self.foster)
        next_key = "activity/renew/1"
        self.plan("early", "su", 5, replace(self.record, agreement=next_key))
        self.plan("confirm", "lin", 6, replace(self.yes, terms=self.foster.terms, proposal=next_key))
        self.plan("enter", "su", 7, replace(self.record, agreement=next_key))
        self.begin()
        c.background.run(limit=3)
        c = self.replay()
        c.background.run()
        rows = c.households.kin_history("duan", "lin", "han", self.record.relation)
        self.assertEqual([(row.when, row.accepted) for row in rows], [(3, False), (7, True)])
        self.assertEqual(len(c.social.answers(next_key)), 2)
        self.replay()
