"""Decisions, their consequences and the things people keep when they leave."""

from dataclasses import replace
import json
import unittest

from living_wuxia import Chronicle, STANDINGS
from living_wuxia.falling_chestnuts import break_away, falling_chestnuts, read_book, ruling
from living_wuxia.red_eaves import breakfast, close_gate, lower_bars, red_eaves, wet_sleeve
from living_wuxia.small_bells import broaden, inspect, small_bells
from living_wuxia.western_room import consult, offer_copy, walk_interval, western_room


class SchoolTests(unittest.TestCase):
    def reject(self, c, fn, *args, **kwargs):
        old = c.dumps()
        with self.assertRaises((ValueError, TypeError, KeyError)):
            fn(*args, **kwargs)
        self.assertEqual(old, c.dumps())

    def replay(self, c):
        saved = c.dumps()
        restored = Chronicle.loads(saved)
        self.assertEqual(restored.dumps(), saved)
        return restored

    def test_gate_order_requires_a_porter_and_does_not_release_guests(self):
        c = red_eaves()
        i = c.institutions
        self.assertFalse(i.has("eaves", "gate", "release"))
        self.assertTrue(i.has("eaves", "host", "release"))
        d = close_gate(c)
        self.assertIsNone(d.carried_out)
        self.assertIsNotNone(c.atlas.plan("town", "court"))
        self.assertNotIn("owes his sister", str(c.known("cook")))
        self.reject(c, i.implement, "gate", by="gate", outcome="Lower the bars")
        self.reject(c, close_gate, c)
        c.people.set_state("watch", "dormant", reason="Fell asleep")
        self.reject(c, lower_bars, c)
        c.people.set_state("watch", "active", reason="The cart wakes him")
        lower_bars(c)
        self.reject(c, lower_bars, c)
        self.assertIsNone(c.atlas.plan("town", "court"))
        self.assertIsNone(c.atlas.plan("court", "town"))
        self.reject(c, breakfast, c)
        c.advance(10)
        breakfast(c)
        self.reject(c, breakfast, c)
        c = self.replay(c)
        self.assertEqual(c.institutions.decision("gate").by_whom, "watch")
        self.assertEqual(c.harvest.available("rice"), 10)

    def test_a_shortfall_leaves_the_meal_open(self):
        c = red_eaves()
        c.harvest.use("rice", 11, reason="A caravan arrives before dawn.")
        c.advance(10)
        self.reject(c, breakfast, c)
        self.assertTrue(c.calendar.active("breakfast"))
        self.assertEqual(c.harvest.available("rice"), 49)

    def test_instruction_overlap_and_a_pupil_leaving_one_role_only(self):
        c = red_eaves()
        self.reject(c, wet_sleeve, c, straight=True)
        c.advance(70)
        wet_sleeve(c, straight=False)
        self.assertIn("wrist locked", c.known("pupil", "wrist")[0].statement)
        wet_sleeve(c, straight=True)
        self.assertEqual(len(c.martial.evidence("pupil", "palm")), 2)
        self.assertIsNone(c.martial.mastery("pupil", "palm"))
        i = c.institutions
        self.reject(c, i.leave, "eaves", "pupil", "outer", by="gate", reason="Anger")
        i.leave("eaves", "pupil", "outer", by="pupil", reason="Full-time dye work",
                surviving=("Keep paying for the damaged robe.",))
        self.assertEqual([r.role for r in i.roles("eaves", "pupil")], ["direct pupil of Ran"])
        self.reject(c, i.leave, "eaves", "pupil", "outer", by="ran", reason="Again")
        self.assertEqual(len(self.replay(c).martial.evidence("pupil", "palm")), 2)

    def test_courtesy_rank_and_a_dormant_or_deceased_elder(self):
        c = red_eaves()
        i = c.institutions
        args = ("eaves", "watch", "marshal")
        self.reject(c, i.grant, *args, by="host", reason="Favour")
        self.assertFalse(i.has("eaves", "pupil", "teach"))
        for state in ("dormant", "ended"):
            c.people.set_state("ran", state, reason="Seclusion" if state == "dormant" else "Death")
            self.assertFalse(i.has("eaves", "ran", "appoint"))
            self.reject(c, i.grant, *args, by="ran", reason="An inscription")
        self.assertNotIn("ran", i.members("eaves"))
        self.assertEqual(i.roll("eaves")[0].person, "ran")
        self.assertIn("cook", self.replay(c).institutions.members("eaves"))

    def test_claims_and_evidence_are_dated_separately(self):
        c = red_eaves()
        i = c.institutions
        self.assertEqual(len(STANDINGS), 10)
        args = dict(evaluator="Dyers", field="Winter refuge")
        self.reject(c, i.assess, "eaves", "Immortal Realm", **args, evidence=("A guest",))
        self.reject(c, i.assess, "eaves", "Immortal Sect", **args, evidence=())
        evidence = ["A banner at the city fair"]
        i.assess("eaves", "Immortal Sect", kind="boast", evidence=evidence, **args)
        evidence.clear()
        c.advance(70)
        i.assess("eaves", "Minor Sect", evidence=("Fed the pass last winter.",),
                 effects=("The cloth loan is renewed.",), **args)
        opinions = self.replay(c).institutions.standings("eaves")
        self.assertEqual([x.local for x in opinions], [350, 420])
        self.assertEqual(opinions[0].evidence, ("A banner at the city fair",))
        self.assertFalse(c.known("pupil"))

    def test_fair_hearing_and_an_unsupported_punishment(self):
        c = falling_chestnuts()
        self.reject(c, read_book, c)
        c.advance(60)
        read_book(c)
        self.assertNotIn("Three years of horse hire", str(c.known("pupil")))
        decision = ruling(c, uphold=True)
        self.assertEqual(len(decision.evidence), 2)
        self.assertIn("pupil", c.institutions.members("house"))
        self.reject(c, c.institutions.implement, "fair", by="aunt", outcome="Dismissed")
        c.institutions.leave("house", "pupil", "outer", by="head", reason=decision.result)
        c.institutions.implement("fair", by="head", outcome="The head strikes the name.")
        c.advance(45)
        self.reject(c, read_book, c)
        self.assertEqual(self.replay(c).martial.mastery("pupil", "dance"), "Skilled")
        self.assertIsNone(c.martial.mastery("pupil", "pole"))

    def test_schism_requires_real_consent_people_and_provisions(self):
        c = falling_chestnuts()
        self.reject(c, break_away, c)
        for person in ("teacher", "pupil"):
            c.social.answer("school", person, "accept")
        poor = self.replay(c)
        poor.harvest.use("nuts", 1, reason="One old debt is called in early.")
        self.reject(poor, break_away, poor)
        break_away(c)
        self.reject(c, break_away, c)
        c = self.replay(c)
        i = c.institutions
        self.assertEqual(i.history("house")[-1].related, "stable")
        self.assertNotIn("teacher", i.members("house"))
        self.assertEqual(i.members("stable"), {"teacher", "pupil"})
        self.assertEqual(c.harvest.available("nuts"), 16)
        self.assertEqual(c.harvest.available("share"), 4)
        self.assertEqual(c.martial.mastery("pupil", "dance"), "Skilled")
        self.assertFalse(i.has("stable", "pupil", "teach"))

    def test_reform_and_dissolution_leave_external_obligations_intact(self):
        c = falling_chestnuts()
        i = c.institutions
        old = i.get("house")
        details = dict(by="head", reason="New roof", effects=("The children meet indoors.",))
        self.reject(c, i.revise, "house", old, action="union", related="house", **details)
        self.reject(c, i.revise, "house", old, action="schism", **details)
        i.revise("house", replace(old, seat="stable"), action="reform", **details)
        self.assertEqual(i.history("house")[0].profile, old)
        i.revise("house", i.get("house"), action="dissolve", by="head", reason="No tutors.",
                 effects=("The breeders can still claim the pots.",))
        self.assertFalse(i.active("house"))
        self.assertFalse(i.members("house"))
        self.reject(c, i.grant, "house", "breeder", "tutor", by="head", reason="Attempt")
        self.assertEqual(self.replay(c).harvest.available("nuts"), 20)

    def test_service_scope_and_what_reached_the_client(self):
        c = small_bells()
        j = c.commissions
        self.reject(c, broaden, c)
        c.atlas.set_budget("shepherd", "walk", 30, reason="Before leaving")
        inspect(c)
        self.assertEqual(c.now, 12)
        self.assertEqual(c.atlas.budgets("shepherd")["walk"], 18)
        self.assertFalse(c.known("client", "echo"))
        self.reject(c, broaden, c)
        c.atlas.travel("junior", c.atlas.plan("ledge", "ridge", actor="junior").legs[0])
        expanded = broaden(c)
        original = j.get("chime").warrants[0]
        c.social.answer("second", "client", "accept")
        kwargs = dict(by="maker", agreement="second", reason="The evidence changes the job.")
        self.reject(c, j.amend, "chime", expanded, **kwargs)
        c.social.answer("second", "junior", "accept")
        self.reject(c, j.amend, "chime", replace(expanded, risk="No risk"), **kwargs)
        j.amend("chime", expanded, **kwargs)
        self.reject(c, j.amend, "chime", expanded, **kwargs)
        j.report("chime", "junior", "client", via="The fitter", account="The fitting is sound.")
        self.assertNotIn("cliff", str(c.known("client")))
        self.assertEqual(j.get("chime").warrants[0], original)
        self.assertEqual(j.get("chime").work[0].witnesses, ("junior", "shepherd"))
        self.reject(c, j.close, "chime", by="junior", outcome="Done", judgement="Trust me")
        j.close("chime", by="maker", outcome="disputed", judgement="Wait for a safe walk.",
                verified=("The original pin turns.",))
        self.reject(c, j.record, "chime", "ridge", "More work")
        j.report("chime", "shepherd", "maker", via="Returned letter", account="One path is safe.")
        job = self.replay(c).commissions.get("chime")
        self.assertEqual(job.outcome, "disputed")
        self.assertEqual(len(job.reports), 2)

    def test_no_unwilling_volunteer_or_change_of_client(self):
        c = small_bells()
        j = c.commissions
        original = j.get("chime").warrants[0].brief
        crew = ("shepherd",)
        self.reject(c, j.assign, "rain", "hall", crew, original, by="maker", reason="Hurry",
                    duty="inspect the wind chime")
        c.social.propose("team", "client", ("junior", "client", "shepherd"), original.terms())
        kwargs = dict(by="maker", agreement="team", reason="New offer")
        self.reject(c, j.assign, "rain", "hall", crew, original, **kwargs)
        for who in ("junior", "client", "shepherd"):
            c.social.answer("team", who, "accept")
        self.reject(c, j.assign, "rain", "hall", crew, replace(original, client="junior"), **kwargs)
        j.assign("rain", "hall", crew, original, **kwargs)
        self.assertIsNotNone(self.replay(c).commissions.get("rain"))

    def test_absence_and_short_travel_budget(self):
        c = small_bells()
        c.atlas.set_budget("shepherd", "walk", 11, reason="Old injury")
        self.reject(c, inspect, c)
        c.atlas.set_budget("shepherd", "walk", 30, reason="After resting")
        inspect(c)
        self.reject(c, c.commissions.record, "chime", "ledge", "The note moves",
                    witnesses=("client",))
        self.assertEqual(len(self.replay(c).commissions.get("chime").work), 1)

    def test_evidence_is_distinct_from_a_working_method_and_publication(self):
        c = western_room()
        consult(c, "reader")
        consult(c, "musician")
        self.reject(c, walk_interval, c, follow_breath=True)
        c.social.answer("pair", "reed", "accept")
        self.assertFalse(walk_interval(c, follow_breath=False).success)
        self.reject(c, offer_copy, c)
        self.assertTrue(walk_interval(c, follow_breath=True).success)
        self.reject(c, walk_interval, c, follow_breath=True)
        self.assertEqual(c.discoveries.lineage("breath"), ("screen", "breath"))
        self.assertFalse(c.known("tutor", "interval"))
        sheet = offer_copy(c)
        self.assertIn("paired wages", sheet.statement)
        self.assertIn("Silver Mouth", sheet.statement)
        c.letters.deliver("sheet", ("tutor",))
        self.assertFalse(c.known("xiong", "interval"))
        c.social.answer("pair", "sui", "withdraw")
        check = c.discoveries.assess("breath", "yard", body="reed", materials=("wick", "reed screen"))
        self.assertFalse(check.possible)
        self.assertTrue(self.replay(c).discoveries.trials("breath")[-1].success)

    def test_tampered_authority_cannot_be_replayed(self):
        c = red_eaves()
        close_gate(c)
        raw = json.loads(c.dumps())
        raw["events"][-1][4] = "cook"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(raw))
