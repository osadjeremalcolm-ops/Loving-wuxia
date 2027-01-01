"""The draft on the table, news that it passed, and three different reasons for peace."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia import Body, Chronicle, Compact, Institution, Mandate, Person, Place, Polity, WarAim
from living_wuxia.background import Ambition, Ballot, CountVotes, Relay, TableMotion
from living_wuxia.background_diplomacy import (CommitAim, EndTreaty, InspectTreaty, Negotiate,
                                               SignTreaty, WeighReports, WithdrawAim, knows_accord)
from living_wuxia.personality import Goal, Temperament


class EmbassyTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("delta", 2, reading=100)
        for site in ("bank", "isle"):
            c.atlas.add_place(site, Place("delta", site.title()))
        for who in ("wu", "li", "yu", "jin", "pc"):
            c.people.add_person(who, Person(who.title()), Body("Human", senses=("hearing", "sight")),
                                place="bank")
        for party, who in (("boats", "wu"), ("herons", "li"), ("temple", "yu")):
            c.institutions.found(party, Institution(
                party.title(), "Council", "bank", "Safe passage", "Rent", "Bank", "By tide"),
                founder=who, powers=("war", "passage", "table", "procedure", "appoint"),
                reason="Spring")
        self.words = "Keep one lane open for the dead."
        self.text = Compact(self.words, ("bank",), ("hearse",), "Count oars", "Pay ferry costs",
                            requires=("funeral flag",), exceptions=("armed",))
        self.seats = (Mandate("boats", "passage", "One open lane", "Keep cargo moving", "No fee"),
                      Mandate("herons", "passage", "No hunters", "Safe nests", "Open water"))
        self.draft = Negotiate("oars", "li", self.text, self.seats)
        self.first = SignTreaty("oars", "boats", self.words, "River charter")
        self.last = SignTreaty("oars", "herons", self.words, "Wing council")
        self.relay = Relay("wu", "accord/oars", "Li")
        self.aim = WarAim("Guard the bank", "A landing of our own", "Common access",
                          "Hunters", ("reed cutters",), "Two boats", "Deliver the mourners")
        self.entry = CommitAim("water", "boats", self.aim, "signal", "Closed")
        self.exit = WithdrawAim("water", "boats", "accord/oars", self.words, agreement="oars")

    def plan(self, key, at, who, action, **options):
        self.c.background.plan(key, Ambition(who, "bank", key, (action,)), first=100 + at,
                               reason="Before the funeral", **options)

    def begin(self):
        self.c.intervals.begin("watch", "pc", 130, activity="Wait", limits="At the bank",
                               interrupt_for="A request")

    def papers(self):
        self.plan("draft", 2, "wu", self.draft)
        self.plan("first", 3, "wu", self.first)
        self.plan("last", 4, "li", self.last)

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def test_each_delegate_signs_independently_and_only_the_last_knows_immediately(self):
        self.papers()
        self.plan("tell", 6, "li", self.relay)
        self.begin()
        c = self.c
        c.background.run(limit=1)
        self.assertEqual(c.diplomacy.pending("oars"), ("boats", "herons"))
        for name in ("wu", "li"):
            self.assertEqual(c.scenes.received(name, "treaty/oars")[-1][1].statement, self.words)
        self.assertFalse(c.known("pc"))
        c = self.replay()
        c.background.run(limit=2)
        self.assertTrue(knows_accord(c, "li", "oars"))
        self.assertFalse(knows_accord(c, "wu", "oars"))
        self.assertTrue(c.diplomacy.covers("oars", "bank", "hearse", conditions=("funeral flag",)))
        self.assertFalse(c.diplomacy.covers("oars", "bank", "hearse", conditions=("funeral flag", "armed")))
        c.background.run()
        self.assertTrue(knows_accord(self.replay(), "wu", "oars"))
        self.assertFalse(c.known("yu"))

    def test_draft_may_precede_a_needed_vote_but_silence_never_ratifies(self):
        c = self.c
        c.courts.charter("boats", Polity("Election", "Both banks", "Dry season", "Lots"))
        c.courts.procedure("boats", "passage", ("passage",), by="wu", reason="River charter")
        seats = (replace(self.seats[0], motion="way"), self.seats[1])
        self.plan("table", 1, "wu", replace(self.draft, seats=seats))
        self.plan("sign", 2, "wu", self.first, period=2, through=104)
        c.courts.move("way", "boats", "passage", self.words, by="wu", fallback="Close")
        self.begin()
        c.background.run(limit=2)
        self.assertFalse(c.diplomacy.signatures("oars"))
        c.courts.vote("way", "passage", "yes", by="wu", reason="A lane")
        c.courts.close("way", by="wu", reason="Only one seal")
        c = self.replay()
        c.background.run()
        self.assertEqual(c.diplomacy.pending("oars"), ("herons",))

    def test_a_delegate_needs_an_actual_report_of_the_chairs_ruling(self):
        c = self.c
        c.courts.charter("boats", Polity("Election", "Both banks", "Dry season", "Lots"))
        c.courts.procedure("boats", "passage", ("passage",), by="wu", reason="River charter")
        c.institutions.grant("boats", "jin", "chair", by="wu", powers=("procedure",),
                             reason="The delegate must leave for the crossing")
        seats = (replace(self.seats[0], motion="way"), self.seats[1])
        self.plan("propose", 1, "wu", TableMotion("boats", "way", "passage", self.words, "Close"))
        self.plan("draft", 2, "wu", replace(self.draft, seats=seats))
        self.plan("vote", 3, "wu", Ballot("boats", "way", "passage", "yes", self.words))
        self.plan("close", 4, "jin", CountVotes("boats", "way", self.words))
        self.plan("sign", 5, "wu", self.first, period=2, through=107)
        self.plan("ruling", 6, "jin", Relay("wu", "ruling/way", "Jin"))
        self.begin()
        c.background.run(limit=5)
        self.assertTrue(c.courts.motion("way").passed)
        self.assertFalse(c.diplomacy.signatures("oars"))
        c = self.replay()
        c.background.run()
        self.assertEqual(self.replay().diplomacy.pending("oars"), ("herons",))

    def test_missing_motion_and_recalled_envoy_leave_no_draft_or_conversation(self):
        c = self.c
        seats = (replace(self.seats[0], motion="missing"), self.seats[1])
        self.plan("table", 1, "wu", replace(self.draft, seats=seats))
        self.plan("again", 2, "wu", self.draft)
        self.begin()
        c.background.run(limit=1)
        c.institutions.leave("herons", "li", "founder", by="li", reason="Recall")
        c.background.run()
        self.assertFalse(c.known("wu"))
        self.assertFalse(c.known("li"))
        with self.assertRaises(KeyError):
            self.replay().diplomacy.get("oars")

    def test_guest_must_be_present_and_free_to_negotiate(self):
        self.plan("table", 1, "wu", self.draft)
        self.plan("again", 3, "wu", self.draft)
        self.begin()
        c = self.c
        c.atlas.locate("li", "isle", reason="Spring")
        c.background.run(limit=1)
        c.atlas.locate("li", "bank", reason="Autumn")
        c.background.protect("li")
        c.background.run()
        self.assertFalse(self.replay().known("li"))

    def test_new_wording_and_a_correction_block_old_signatures(self):
        self.plan("draft", 1, "wu", self.draft)
        self.plan("wrong", 2, "li", replace(self.last, wording="All boats shall pass."))
        self.plan("former", 3, "wu", self.first)
        self.plan("right", 4, "li", self.last)
        self.begin()
        c = self.c
        c.background.run(limit=1)
        c.tell("wu", "treaty/oars", "Clerk", "The clause has been withdrawn.")
        c.background.run(limit=2)
        c.institutions.leave("herons", "li", "founder", by="li", reason="Recall")
        c.background.run()
        self.assertFalse(self.replay().diplomacy.signatures("oars"))

    def test_third_party_must_receive_the_text_after_the_draft_exists(self):
        c = self.c
        c.tell("yu", "treaty/oars", "Fortune teller", self.words)
        extra = Mandate("temple", "passage", "No offerings", "Keep alms", "Bury boatmen")
        self.draft = replace(self.draft, seats=(*self.seats, extra))
        self.papers()
        self.plan("prophecy", 6, "yu", replace(self.first, party="temple"), period=2, through=108)
        self.plan("deliver", 7, "li", Relay("yu", "treaty/oars", "Li"))
        self.begin()
        c.background.run(limit=4)
        self.assertEqual(c.diplomacy.pending("oars"), ("temple",))
        c.background.run()
        self.assertTrue(knows_accord(self.replay(), "yu", "oars"))

    def test_one_delegate_cannot_sign_for_both_parties(self):
        c = self.c
        c.institutions.grant("herons", "wu", "deputy", by="li", powers=("passage",), reason="Help")
        self.plan("draft", 1, "wu", self.draft)
        self.plan("one", 2, "wu", self.first)
        self.plan("two", 3, "wu", self.last)
        self.begin()
        c.background.run()
        self.assertEqual(self.replay().diplomacy.pending("oars"), ("herons",))

    def test_simultaneous_seals_need_an_explicit_ruling_on_the_order(self):
        self.plan("draft", 1, "wu", self.draft)
        self.plan("first", 2, "wu", self.first)
        self.plan("last", 2, "li", self.last)
        self.begin()
        c = self.c
        self.assertIn("treaty/oars", c.background.run().disputed)
        c.background.act("last", reason="Herons have the first seal")
        c.background.run()
        self.assertTrue(knows_accord(self.replay(), "wu", "oars"))

    def test_delayed_start_and_expiry_use_exact_reference_time(self):
        self.draft = replace(self.draft, opens=Fraction(5, 2), closes=Fraction(7, 2))
        self.papers()
        self.plan("tell", 5, "li", self.relay)
        self.begin()
        c = self.replay()
        c.background.run(limit=3)
        self.assertEqual(c.diplomacy.state("oars"), "waiting")
        self.assertFalse(knows_accord(c, "li", "oars"))
        c.background.run(limit=1)
        self.assertTrue(knows_accord(c, "wu", "oars"))
        c.background.run()
        self.assertEqual(self.replay().diplomacy.state("oars"), "expired")
        self.assertFalse(knows_accord(c, "li", "oars"))

    def test_inspection_and_effective_exit_need_local_proof_and_own_authority(self):
        self.papers()
        c = self.c
        inspect = InspectTreaty("oars", "herons", "toll", "Twice the fare", "Overcharge", "Hearing")
        self.plan("check", 5, "li", inspect, period=2, through=111)
        self.plan("exit", 10, "li", EndTreaty("oars", "herons", "inspection/oars",
                  "Overcharge", "The compensation deadline passed"))
        self.begin()
        c.background.run(limit=4)
        self.assertFalse(c.diplomacy.record("oars"))
        c.tell("li", "toll", "Collector", "Twice the fare")
        c = self.replay()
        c.background.run()
        self.assertEqual(len(c.diplomacy.record("oars")), 1)
        self.assertEqual(c.diplomacy.termination("oars").by, "li")
        self.assertEqual(self.replay().diplomacy.state("oars"), "ended")
        self.assertFalse(c.known("wu", "inspection/oars"))

    def test_a_coalition_partner_can_remain_after_one_party_settles(self):
        c = self.c
        self.papers()
        c.tell("wu", "signal", "Scouts", "Closed")
        self.plan("war", 1, "wu", self.entry)
        self.plan("exit", 5, "wu", self.exit, period=2, through=107)
        self.plan("tell", 6, "li", self.relay)
        c.diplomacy.commit("water", "temple", self.aim, cause="No alms")
        self.begin()
        c.background.run(limit=5)
        self.assertEqual(set(c.diplomacy.engaged("water")), {"boats", "temple"})
        c = self.replay()
        c.background.run()
        self.assertEqual(c.diplomacy.engaged("water"), ("temple",))
        self.assertEqual(self.replay().diplomacy.history("water", "boats")[-1].settled, "oars")

    def test_wrong_party_or_revision_cannot_reuse_a_settlement(self):
        self.papers()
        c = self.c
        self.plan("news", 5, "li", Relay("yu", "accord/oars", "Li"))
        self.plan("wrong", 6, "yu", replace(self.exit, party="temple"))
        self.plan("old", 7, "yu", replace(self.exit, party="temple", revision=2, agreement=""))
        c.diplomacy.commit("water", "temple", self.aim, cause="No alms")
        self.begin()
        c.background.run()
        self.assertTrue(knows_accord(c, "yu", "oars"))
        self.assertEqual(self.replay().diplomacy.engaged("water"), ("temple",))

    def test_revise_one_aim_after_a_new_report_then_leave_unilaterally(self):
        c = self.c
        c.tell("wu", "signal", "Scouts", "Closed")
        self.plan("war", 1, "wu", self.entry, period=2, through=105)
        change = replace(self.entry, revision=1, evidence="Ford open",
                         aim=replace(self.aim, sought="Winter passage"))
        self.plan("revise", 2, "wu", change)
        self.plan("leave", 4, "wu", WithdrawAim("water", "boats", "signal", "Ford open", revision=2))
        self.begin()
        c.background.run(limit=1)
        c.tell("wu", "signal", "Scooper", "Ford open")
        c.background.run()
        first, second, peace = self.replay().diplomacy.history("water", "boats")
        self.assertEqual((first.aim, second.aim, peace.settled), (self.aim, change.aim, "unilateral"))

    def test_private_aims_and_keeper_facts_are_not_received_evidence(self):
        c = self.c
        c.establish("signal", "Closed")
        c.tell("jin", "signal", "Scouts", "Closed")
        c.personality.set("wu", Temperament(("safety",)), reason="Prevent fire")
        c.personality.pursue("war", "wu", "bank", (
            Goal("Hold the bank", "safety", (self.entry,)),), first=101, reason="Before dark")
        self.plan("pretend", 2, "jin", self.entry)
        self.begin()
        c.background.run()
        self.assertFalse(self.replay().diplomacy.engaged("water"))
        self.assertFalse(c.personality.memory("wu", "Hold the bank", "setback"))

    def test_copied_dispatches_keep_one_origin_and_later_correction_displaces_the_brief(self):
        c = self.c
        c.letters.write("bell", "li", "alarm", "They are coming", source="Bell")
        c.letters.write("copy", "li", "alarm", "They are coming", previous="bell", source="Drum")
        c.letters.write("new", "li", "alarm", "Pilgrims", previous="bell", correction=True,
                        source="Pilots")
        read = WeighReports("alarm", ("bell", "copy"), "Two reports", "Close the quay")
        self.plan("read", 1, "wu", read, period=2, through=105)
        self.plan("war", 4, "wu", replace(self.entry, subject="briefing/alarm", evidence=read.action))
        self.plan("correct", 6, "wu", replace(read, editions=("bell", "copy", "new"),
                                             action="Welcome the pilgrims"))
        self.begin()
        c.letters.deliver("bell", ("wu",))
        c.background.run(limit=1)
        self.assertFalse(c.diplomacy.briefings("wu"))
        c.letters.deliver("copy", ("wu",))
        c.background.run(limit=1)
        self.assertEqual(c.diplomacy.briefings("wu")[0].origins, ("bell",))
        c.letters.deliver("new", ("wu",))
        c = self.replay()
        c.background.run()
        self.assertFalse(c.diplomacy.engaged("water"))
        self.assertFalse(c.known("pc"))
        briefings = self.replay().diplomacy.briefings("wu")
        self.assertEqual(len(briefings), 2)
        self.assertEqual(briefings[-1].origins, ("bell", "new"))

    def test_an_unseen_correction_does_not_erase_a_mistaken_first_decision(self):
        c = self.c
        c.letters.write("bell", "li", "alarm", "They are coming", source="Bell")
        c.letters.write("new", "li", "alarm", "Pilgrims", previous="bell", correction=True,
                        source="Pilots")
        c.letters.deliver("bell", ("wu",))
        c.letters.deliver("new", ("yu",))
        read = WeighReports("alarm", ("bell",), "I trust the bell", "Close the quay")
        self.plan("read", 1, "wu", read)
        c.personality.set("wu", Temperament(("safety",)), reason="Protect the quay")
        entry = replace(self.entry, subject="briefing/alarm", evidence=read.action)
        c.personality.pursue("war", "wu", "bank", (
            Goal("Hold the bank", "safety", (entry,)),), first=102, reason="Before dark")
        self.begin()
        c.background.run()
        self.assertEqual(self.replay().diplomacy.engaged("water"), ("boats",))
        self.assertEqual(c.diplomacy.history("water", "boats")[0].cause, read.action)
        self.assertFalse(c.known("yu", "briefing/alarm"))
        self.assertTrue(c.personality.memory("wu", "Hold the bank", "success"))

    def test_invalid_plans_and_modified_receipts_fail_closed(self):
        c = self.c
        for operation in (lambda: replace(self.draft, seats=self.seats[:1]),
                          lambda: replace(self.draft, seats=(self.seats[0], self.seats[0])),
                          lambda: replace(self.draft, opens=2, closes=2),
                          lambda: replace(self.entry, revision=True),
                          lambda: replace(self.exit, revision=0)):
            with self.assertRaises(ValueError):
                operation()
        self.papers()
        self.begin()
        c.background.run()
        data = json.loads(c.dumps())
        act = next(row for row in data["events"] if row[1:3] == ["act", "draft"])
        draft = next(row for row in act[-1] if row[:2] == ["diplomacy", "draft"])
        draft[3]["exceptions"] = []
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
