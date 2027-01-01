"""Learning from someone else's conduct without knowing their private motives."""

from dataclasses import replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from living_wuxia import (Archive, Body, Chronicle, Community, Crop, Person, Place, Practice,
                          Service, Terms, open_book)
from living_wuxia.background import (Ambition, Disclose, Invite, Overture, Purchase, Recount,
                                     Rehearse, Relay, Respond, Support)
from living_wuxia.motives import View
from living_wuxia.personality import Goal, Temperament
from living_wuxia.relationships import Response
from living_wuxia.split_oar import split_oar


class RelationshipsTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky")
        c.atlas.add_place("gate", Place("sky", "Cloud gate"))
        c.atlas.add_place("inn", Place("sky", "Guest rooms"))
        for who in ("jun", "mei", "su", "jie", "lan", "pc", "away"):
            c.people.add_person(who, Person(who.title()), Body("Human", senses=("hearing",)),
                                place="inn" if who == "away" else "gate")
        c.markets.fund("mei", 30, "Wages")
        c.background.protect("pc")

    def begin(self):
        self.c.intervals.begin("bell", "pc", 100, activity="Mind the gate",
                               limits="Stay here", interrupt_for="A visitor")

    def plan(self, key, actor, time, action, *, period=None):
        self.c.background.plan(key, Ambition(actor, "gate", key, (action,)), first=time,
                               period=period, reason="Before the bell")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def test_independent_aspects_no_chain_and_real_repair(self):
        c = self.c
        c.social.record("jun", "mei", "friendship", "wary", reason="Old feud")
        c.social.record("jun", "mei", "racing", "rival", reason="Fastest boats")
        c.relationships.watch("jun", Response(
            "aid", "friendship", "open to talking", "An unexpected kindness",
            toward="mei", previous="wary"))
        c.relationships.watch("jun", Response(
            "aid", "friendship", "friend", "She kept coming back",
            toward="mei", previous="open to talking", after=2))
        c.relationships.watch("jun", Response(
            "aid", "loyalty", "will help", "A friend in need",
            when=(View("mei", "friendship", "open to talking"),)))
        self.plan("gift", "mei", 5, Support("jun", 3, "Repairs"), period=5)
        self.begin()
        c.background.run(limit=1)
        self.assertEqual(c.social.standing("jun", "mei"),
                         {"friendship": "open to talking", "racing": "rival"})
        c = self.replay()
        c.background.run(limit=1)
        self.assertEqual(c.social.standing("jun", "mei")["loyalty"], "will help")
        self.assertEqual(c.social.standing("jun", "mei")["friendship"], "open to talking")
        c.background.run(limit=1)
        self.assertEqual(c.social.standing("jun", "mei")["friendship"], "friend")
        self.assertFalse(c.social.standing("mei", "jun"))
        change, = c.relationships.history("jun", "mei")[-1].shifts
        self.assertEqual(change.causes, ("action/activity/gift/2", "action/activity/gift/3"))
        self.assertEqual(self.replay().network.pair("jun", "mei").last_initiator, "mei")

    def test_stale_help_does_not_survive_a_manual_reversal_or_an_expired_window(self):
        c = self.c
        watch = Response("aid", "trust", "steady", "A pattern of help",
                         previous=None, after=2, within=5, gap=5)
        c.relationships.watch("jun", watch)
        for at in (1, 10, 13, 18):
            self.plan(f"gift-{at}", "mei", at, Support("jun", 1, "Rope"))
        self.begin()
        c.background.run(limit=1)
        c.social.record("jun", "mei", "trust", "shaken", reason="Other evidence")
        c.background.run(limit=2)
        self.assertEqual(c.social.standing("jun", "mei")["trust"], "shaken")
        c = self.replay()
        c.background.run()
        change, = c.relationships.history("jun", "mei")[-1].shifts
        self.assertEqual(change.previous, "shaken")
        self.assertEqual(change.causes, ("action/activity/gift-13/1", "action/activity/gift-18/1"))
        self.assertEqual(self.replay().markets.balance("jun"), 4)

    def test_unwatch_resets_partial_evidence_and_never_reverses_a_view(self):
        c = self.c
        rule = Response("aid", "loyalty", "steadfast", "Twice helped", after=2)
        c.relationships.watch("jun", rule)
        self.plan("bread", "mei", 1, Support("jun", 1, "Bread"), period=3)
        self.begin()
        c.background.run(limit=1)
        c.relationships.unwatch("jun", rule, reason="Left the school")
        c.relationships.watch("jun", rule)
        c.background.run(limit=1)
        self.assertFalse(c.social.standing("jun", "mei"))
        c.background.run(limit=1)
        c.relationships.unwatch("jun", rule, reason="Retired")
        self.assertEqual(self.replay().social.standing("jun", "mei"), {"loyalty": "steadfast"})

    def test_real_lesson_and_exhausted_tutor_leave_different_marks(self):
        c = self.c
        c.people.set_practice("mei", "fan", Practice(True, teaching=True, available=True),
                              reason="Teaches the willow fan")
        c.training.begin("fan", "jun", "Cut a falling leaf")
        c.relationships.watch("jun", Response(
            "lesson", "instruction", "trusted mentor", "A patient teacher", subject="fan", after=2))
        c.relationships.watch("mei", Response(
            "student", "instruction", "promising", "Noticed the turn", toward="jun"))
        self.plan("leaf", "jun", 10, Rehearse("fan", "turn", 5, tutor="mei", skill="fan"),
                  period=10)
        self.begin()
        c.background.run(limit=1)
        self.assertFalse(c.social.standing("jun", "mei"))
        c.forces.engage("mei", "Signal", authority="Gate", willing=True, until=18, recovery=2)
        c.background.run(limit=1)
        self.assertEqual(len(c.relationships.history("jun", "mei")), 1)
        c.background.run(limit=1)
        pair = self.replay().network.pair("jun", "mei")
        self.assertEqual(pair.outward.standing["instruction"], "trusted mentor")
        self.assertEqual(pair.inward.standing["instruction"], "promising")
        self.assertEqual(c.training.get("fan").spent, 10)

    def test_sale_and_customer_trigger_only_on_a_completed_handover(self):
        c = self.c
        c.harvest.reap("lot", Crop("Pear", "fruit", "gate", "jun", 1, 1,
                                  "Gate", "Jun", "Jun", "Market", "Windfall"))
        c.services.set("stall", Service("gate", "Pear", 2, provider="jun"), reason="Price")
        c.relationships.watch("jun", Response("customer", "trade", "pays", "Paid on delivery"))
        c.relationships.watch("mei", Response("sale", "trade", "fair", "Local price", subject="stall"))
        self.plan("order", "mei", 1, Purchase("stall", "jun", "lot", 1, 2), period=2)
        self.begin()
        c.background.run(limit=2)
        self.assertEqual(len(c.relationships.history("mei", "jun")), 1)
        self.assertEqual(c.network.contacts("jun", aspect="trade", mutual=True), ("mei",))
        self.assertEqual(self.replay().markets.balance("jun"), 2)

    def test_family_can_quarrel_and_reconcile_without_granting_authority(self):
        c = self.c
        c.people.add_community("house", Community("Fan family"), reason="Register")
        c.households.recognise("house", "jun", "mei", "sister", evidence="Birth")
        c.households.divide("house", {"purse": "mei"}, evidence="The elder holds the funds")
        c.relationships.watch("jun", Response("speech", "home", "grudge", "The insult",
                                             toward="mei", subject="fan", words="Go away."))
        c.relationships.watch("jun", Response("speech", "home", "wary truce", "An apology",
                                             previous="grudge", subject="fan", words="Stay."))
        c.scenes.say("first", "mei", "fan", "Go away.", source="Mei", to=("su",))
        self.assertFalse(c.social.standing("jun", "mei"))
        c.scenes.say("second", "mei", "fan", "Go away.", source="Mei", witnesses=("jun",), recognised_by=("jun",))
        self.assertEqual(c.social.standing("jun", "mei")["home"], "grudge")
        c = self.replay()
        c.scenes.say("third", "mei", "fan", "Stay.", source="Mei", to=("jun",), recognised_by=("jun",))
        pair = self.replay().network.pair("jun", "mei", house="house")
        self.assertEqual(pair.outward.standing, {"home": "wary truce"})
        self.assertEqual(pair.kin[0].relation, "sister")
        self.assertFalse(pair.inward.standing)
        self.assertFalse(c.households.can_act("house", "purse", "jun"))
        self.assertFalse(c.known("pc"))

    def bout(self, name, outcome, winner=None):
        c = self.c
        c.bouts.challenge(name, "jun", "mei", Terms(
            "gate", "Tournament", "First touch", "Fans", "Blades", "Bruises", "A title", "su"))
        for who in ("jun", "mei"):
            c.bouts.answer(name, who, "accept")
        c.bouts.start(name, position="Opposite ends")
        c.bouts.exchange(name, outcome, "Fan to the wrist", actor=winner)

    def test_live_result_reaches_opponents_but_a_paper_ruling_does_not(self):
        c = self.c
        for who in ("jun", "mei", "jie"):
            c.relationships.watch(who, Response("loss", "competition", "rival", "Narrow loss"))
            c.relationships.watch(who, Response("win", "skill", "worthy opponent", "Close match"))
            c.relationships.watch(who, Response("draw", "practice", "seek rematch", "Even match"))
        self.bout("ruling", "ruling", "mei")
        self.assertFalse(c.relationships.history("jun", "mei"))
        self.bout("fan", "win", "mei")
        self.assertEqual(c.social.standing("jun", "mei"), {"competition": "rival"})
        self.assertEqual(c.social.standing("mei", "jun"), {"skill": "worthy opponent"})
        self.bout("rematch", "draw")
        self.assertFalse(self.replay().network.contacts("jie"))
        self.assertEqual(c.network.contacts("jun", aspect="practice", mutual=True), ("mei",))

    def secret(self):
        c = self.c
        c.social.confide("seal", "jun", "mei", "Keep the east seal hidden.",
                         understood="An old debt", source="Jun", circle=("lan",))
        c.social.record("jun", "mei", "discretion", "trusted", reason="Childhood friend")
        c.social.record("jun", "mei", "medicine", "skilled", reason="Saved my hand")
        c.social.record("jun", "su", "testimony", "reliable", reason="Truth at a cost")
        c.relationships.watch("jun", Response(
            "report", "discretion", "betrayed", "Su heard Mei repeat the confidence",
            toward="mei", previous="trusted", via="su", subject="warning",
            when=(View("su", "testimony", "reliable"),)))
        self.plan("leak", "mei", 5, Disclose("su", "seal", "Mei"))
        self.plan("warn", "su", 15, Recount("jun", "mei", "disclosure", "warning",
                                           "Mei told me about your seal.", "Su", on_subject="seal"))

    def test_betrayal_travels_only_by_a_real_witness_and_changes_a_later_plan(self):
        self.secret()
        c = self.c
        c.personality.set("jun", Temperament(("friend", "safety")), reason="An old friendship")
        c.personality.pursue("boat", "jun", "gate", (
            Goal("Bring Mei", "friend", (Overture("mei", "boat", "Come along?", "Jun"),),
                 requires=(View("mei", "discretion", "trusted"),)),
            Goal("Request a guard", "safety", (Invite(
                "pc", "guard", "Can you watch the door?", "Jun"),)),
        ), first=20, reason="Pack for the crossing")
        self.begin()
        self.assertFalse(c.background.preview("warn").action)
        self.assertEqual(c.background.run(limit=1).when, 5)
        self.assertEqual(c.social.first_outside("seal").observer, "su")
        self.assertIsInstance(c.background.preview("boat").action, Overture)
        self.assertFalse(c.known("jun", "warning"))
        self.assertEqual(c.social.standing("jun", "mei")["discretion"], "trusted")
        c = self.replay()
        self.assertEqual(c.background.run().due, ("review/boat/1",))
        self.assertEqual(c.social.standing("jun", "mei"),
                         {"discretion": "betrayed", "medicine": "skilled"})
        memory, = c.relationships.history("jun", "mei")
        self.assertEqual((memory.witness, memory.origin), ("su", "action/activity/leak/1"))
        self.assertEqual(memory.event, "report")
        self.assertEqual(c.personality.history("boat")[0].motive, "safety")
        self.assertFalse(c.known("pc", "seal") or c.known("pc", "warning"))
        self.assertEqual([r.subject for r in c.known("pc")], ["guard"])
        self.assertFalse(self.replay().known("lan", "seal"))

    def test_untrusted_testimony_is_heard_without_forcing_a_grudge(self):
        self.secret()
        c = self.c
        c.social.record("jun", "su", "testimony", "doubtful", reason="A disputed wager")
        self.plan("echo", "su", 25, Recount("jun", "mei", "disclosure", "warning",
                                           "Did you hear me?", "Su"))
        self.begin()
        c.background.run()
        self.assertEqual(len(c.known("jun", "warning")), 1)
        self.assertEqual(c.social.standing("jun", "mei")["discretion"], "trusted")
        self.assertIsNone(self.replay().background.history("echo")[0].choice.action)

    def test_no_breach_without_an_original_confidant_and_local_witness(self):
        self.secret()
        c = self.c
        with self.assertRaises(ValueError):
            self.plan("wrong", "jie", 1, Disclose("su", "seal", "Jie"))
        with self.assertRaises(ValueError):
            self.plan("inside", "mei", 2, Disclose("lan", "seal", "Mei"))
        with self.assertRaises(ValueError):
            self.plan("invent", "su", 3, Recount("jun", "mei", "report", "seal", "Rumour", "Su"))
        self.plan("far", "mei", 1, Disclose("away", "seal", "Mei"))
        self.plan("protected", "mei", 2, Disclose("pc", "seal", "Mei"))
        self.plan("normal", "mei", 3, Relay("jie", "seal", "Mei"))
        self.plan("copy", "mei", 6, Disclose("su", "seal", "Mei"))
        self.plan("fake", "jie", 9, Recount("jun", "mei", "disclosure", "warning",
                                            "Someone told me.", "Jie"))
        self.begin()
        c.background.run()
        for key in ("far", "protected", "normal", "copy", "fake"):
            self.assertIsNone(c.background.history(key)[0].choice.action)
        self.assertEqual([d.observer for d in self.replay().social.trace("seal")], ["mei", "su"])

    def test_firsthand_word_can_start_a_chain_without_inheriting_the_judgement(self):
        c = self.c
        c.relationships.follow("jun")
        c.relationships.watch("su", Response("report", "temper", "unsafe", "Jun's warning",
                                             toward="mei", via="jun", subject="temper"))
        c.scenes.say("first", "mei", "silk", "I burned the silk.", source="Mei", to=("jun",), recognised_by=("jun",))
        self.plan("testify", "jun", 1, Recount("su", "mei", "speech", "temper",
                                              "Mei ruined our batch.", "Jun"))
        self.begin()
        c.background.run()
        self.assertFalse(c.social.standing("jun", "mei"))
        self.assertEqual(c.social.standing("su", "mei"), {"temper": "unsafe"})
        self.assertFalse(c.known("su", "silk"))
        self.assertEqual(self.replay().known("su", "temper")[0].statement, "Mei ruined our batch.")

    def test_protected_observer_retains_choices_and_no_witness_is_invented(self):
        c = self.c
        with self.assertRaises(ValueError):
            c.relationships.watch("pc", Response("aid", "loyalty", "eager", "Gift"))
        c.relationships.watch("jun", Response("speech", "honour", "offended", "Insult"))
        c.background.protect("jun")
        c.scenes.say("call", "mei", "insult", "Coward!", source="Mei", to=("jun", "pc"),
                     recognised_by=("jun", "pc"))
        self.assertFalse(c.relationships.history("jun", "mei"))
        self.assertFalse(c.social.standing("jun", "mei"))
        self.assertFalse(c.social.standing("pc", "mei"))
        self.assertEqual(self.replay().known("pc")[0].statement, "Coward!")

    def test_private_metadata_and_sealed_handover_preserve_the_exact_scene(self):
        c = self.c = split_oar()
        before = c.scenes.resume()
        c.relationships.follow("mother")
        c.relationships.watch("tan", Response("speech", "care", "concerned", "A warning",
                                             subject="storm", toward="mother"))
        self.assertEqual(self.replay().scenes.resume(), before)
        self.assertEqual(json.loads(c.dumps())["format"], "lw-29")
        with TemporaryDirectory() as tmp:
            archive = Archive(Path(tmp) / "game.db", "Oar", rules="Scale IX")
            point = archive.start(c, handover="Let the clerk answer.")
            rules = Path(__file__).resolve().parents[1] / "rules"
            book = Path(tmp) / "book"
            archive.transfer_book(point, book, rules_dir=rules)
            saved = open_book(book, rules_dir=rules)
            self.assertEqual(saved, point)
            self.assertEqual(saved.session().scenes.resume(), before)

    def test_replay_recomputes_thresholds_and_witnesses(self):
        c = self.c
        c.relationships.watch("jun", Response("speech", "kin", "angry", "The insult"))
        c.scenes.say("line", "mei", "fan", "Leave.", source="Mei", to=("jun",), recognised_by=("jun",))
        raw = c.dumps()
        for change in ("witness", "view", "cause", "missing", "kind", "format"):
            data = json.loads(raw)
            event = data["events"][-1]
            if change == "witness":
                event[3][0]["who"] = "jie"
            elif change == "view":
                event[-1][-1][5] = "forgiven"
            elif change == "cause":
                event[3][0]["shifts"][0]["causes"] = []
            elif change == "missing":
                event[-1].pop()
            elif change == "kind":
                event[-1][0][1] = "infer"
            else:
                data["format"] = "lw-28"
            with self.subTest(change=change), self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))

    def test_invalid_rules_fail_before_registration(self):
        c = self.c
        good = Response("aid", "friendship", "friend", "An old custom")
        c.relationships.watch("jun", good)
        before = c.dumps()
        for edit in ({"after": 0}, {"after": True}, {"within": -1}, {"gap": 1.5},
                     {"within": 2, "gap": 3, "after": 2}, {"via": "su"}, {"toward": "jun"},
                     {"when": (object(),)}, {"event": "read mind"}, {"subject": 123}, {}):
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                c.relationships.watch("jun", replace(good, **edit))
        self.assertEqual(c.dumps(), before)

    def test_two_witnesses_cannot_spend_the_same_incident_on_two_steps(self):
        c = self.c
        for previous, view in (("", "wary"), ("wary", "hostile")):
            c.relationships.watch("jun", Response(
                "report", "standing", view, "A fresh boast about theft", previous=previous,
                toward="mei", subject="warning"))
        c.scenes.say("single", "mei", "fan", "I stole it.", source="Mei",
                     to=("su", "jie"), recognised_by=("su", "jie"))
        c.scenes.say("again", "mei", "fan", "Another one!", source="Mei",
                     to=("jie",), recognised_by=("jie",))
        for speaker, at, incident in (("su", 5, "single"), ("jie", 10, "single"),
                                      ("jie", 15, "again")):
            self.plan(f"account-{at}", speaker, at, Recount(
                "jun", "mei", "speech", "warning", "Mei boasted.", speaker.title(),
                on_subject="fan", origin=f"speech/{incident}"))
        self.begin()
        c.background.run(limit=2)
        c = self.replay()
        self.assertEqual(c.social.standing("jun", "mei")["standing"], "wary")
        first, second = c.relationships.history("jun", "mei")
        self.assertEqual((first.witness, second.witness), ("su", "jie"))
        self.assertEqual(first.origin, second.origin)
        self.assertFalse(second.shifts)
        c.background.run()
        self.assertEqual(self.replay().social.standing("jun", "mei")["standing"], "hostile")

    def test_different_disclosure_does_not_license_a_specific_accusation(self):
        c = self.c
        c.social.confide("seal", "jun", "mei", "Hide the seal.",
                         understood="Keep it hidden", source="Jun")
        c.social.confide("dinner", "jie", "mei", "There is a surprise dinner.",
                         understood="The feast is a secret", source="Jie")
        self.plan("leak", "mei", 5, Disclose("su", "dinner", "Mei"))
        self.plan("warn", "su", 10, Recount(
            "jun", "mei", "disclosure", "warning", "Mei showed me the seal.", "Su",
            on_subject="seal"))
        self.begin()
        c.background.run()
        self.assertEqual(c.social.first_outside("dinner").observer, "su")
        self.assertIsNone(c.social.first_outside("seal"))
        self.assertIsNone(c.background.history("warn")[0].choice.action)
        self.assertFalse(self.replay().known("jun", "warning"))

    def test_recognising_a_masked_speaker_is_distinct_from_hearing_their_words(self):
        c = self.c
        for who in ("jun", "jie"):
            c.relationships.watch(who, Response("speech", "temper", "angry", "Threat",
                                                toward="mei", subject="fan"))
        c.scenes.say("masked", "mei", "fan", "Go.", source="Masked rider", to=("jun",))
        self.assertEqual(c.known("jun", "fan")[0].statement, "Go.")
        self.assertFalse(c.relationships.history("jun", "mei"))
        before = c.dumps()
        for who in ("away", "su", "mei"):
            with self.subTest(who=who), self.assertRaises(ValueError):
                c.scenes.say("known", "mei", "fan", "Go!", source="Masked rider",
                             to=("jun",), recognised_by=(who,))
            self.assertEqual(c.dumps(), before)
        c.scenes.say("known", "mei", "fan", "Go!", source="Masked rider", to=("jun",),
                     witnesses=("jie",), recognised_by=("jun",))
        c = self.replay()
        self.assertEqual(c.social.standing("jun", "mei"), {"temper": "angry"})
        self.assertEqual(c.known("jie", "fan")[0].statement, "Go!")
        self.assertFalse(c.relationships.history("jie", "mei"))
        self.assertFalse(c.social.standing("jie", "mei"))
