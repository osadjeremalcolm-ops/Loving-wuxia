"""XI.5, XI.6 and XI.15. An answer, a licence and an appointment can each change alone."""

from dataclasses import replace
import json
import unittest

from living_wuxia.admissions import Opening, Standard
from living_wuxia.chronicle import Chronicle
from living_wuxia.geography import Place
from living_wuxia.identity import Body, Practice
from living_wuxia.lantern_court import explain_on_map, lantern_court
from living_wuxia.moving_pier import moving_pier, take_oar


class AdmissionsTests(unittest.TestCase):
    def replay(self, c):
        raw = c.dumps()
        clone = Chronicle.loads(raw)
        self.assertEqual(raw, clone.dumps())
        return clone

    def reject(self, c, fn, *args, **kwargs):
        before = c.dumps()
        with self.assertRaises((ValueError, TypeError, KeyError)):
            fn(*args, **kwargs)
        self.assertEqual(c.dumps(), before)
        self.assertEqual(self.replay(c).institutions.roll("court"), c.institutions.roll("court"))

    def accept(self, c, who, *, key=None, post="pay", sponsors=()):
        key = key or who
        offer = c.admissions.invite(key, post, who, by="keeper", sponsors=sponsors)
        c.social.answer(offer.proposal, who, "accept")
        return offer

    def appoint(self, c, key):
        return c.admissions.decide(key, "appoint", by="keeper", reason="The board signs.")

    def test_a_partial_finding_still_stands_when_the_map_fails(self):
        c = lantern_court()
        a = c.admissions
        old, = a.findings("crossing", "xiong")
        self.assertEqual(old.missing, ("teach a false turn",))
        self.assertEqual(old.witnesses, ("reed",))
        self.assertIn("two paid posts", repr(c.known("xiong")))
        self.assertNotIn("the lining of his cap", repr(c.known("xiong")))
        self.accept(c, "xiong")
        reply = explain_on_map(c, accepted=False)
        self.assertEqual(old.missing, reply.missing)
        self.assertIn("actual fork", c.known("xiong", "lesson")[-1].statement)
        self.reject(c, self.appoint, c, "xiong")
        self.assertEqual(a.vacancies("pay"), 2)
        self.assertEqual(self.replay(c).admissions.findings("crossing", "xiong"), (old, reply))

    def test_skill_membership_and_paid_work_are_independent(self):
        c = lantern_court()
        a = c.admissions
        self.assertEqual(len([who for who in ("sui", "mei", "yue", "ren", "xiong")
                              if a.qualified("crossing", who)]), 4)
        c.people.set_practice("xiong", "night guidance", Practice(False, notes="Needs glasses."),
                              reason="His own pair is still broken.")
        explain_on_map(c)
        self.assertTrue(a.qualified("crossing", "xiong"))
        self.assertEqual(c.now, 5)
        self.assertTrue(c.people.practice("xiong", "night guidance").qualified)
        self.assertEqual(c.people.practice("xiong", "night guidance").notes, "Needs glasses.")
        self.assertFalse(c.institutions.has("court", "xiong", "guide"))
        self.assertFalse(c.institutions.members("court", role="inner disciple"))
        self.accept(c, "xiong")
        c.advance(415)
        self.appoint(c, "xiong")
        self.assertEqual(c.reading("wood"), 720)
        self.assertTrue(c.institutions.has("court", "xiong", "guide"))
        self.assertEqual(a.vacancies("pay"), 1)
        self.accept(c, "xiong", post="line", key="new")
        c.advance(1000)
        self.appoint(c, "new")
        roles = self.replay(c).institutions.roles("court", "xiong")
        self.assertEqual([r.role for r in roles], ["outer disciple", "paid guide", "inner disciple"])
        self.assertEqual([r.since for r in roles], [0, 420, 1420])
        self.assertEqual(roles[1].agreement, "admission/xiong")
        self.assertIn("cold watch", roles[1].duties[0])

    def test_no_double_pledge_or_public_bypass_of_a_paid_place(self):
        c = lantern_court()
        a = c.admissions
        for name in ("yue", "sui", "mei"):
            self.accept(c, name)
        self.appoint(c, "yue")
        self.appoint(c, "sui")
        self.assertEqual(a.vacancies("pay"), 0)
        self.reject(c, self.appoint, c, "mei")
        self.reject(c, c.institutions.grant, "court", "mei", "paid guide", by="keeper",
                    reason="An extra copy of the warrant.")
        self.reject(c, a.open, "double", "court", replace(a.opening("pay"), capacity=3),
                    by="keeper")
        self.reject(c, self.appoint, c, "yue")
        c.institutions.leave("court", "yue", "paid guide", by="yue", reason="Last fee paid.")
        self.assertTrue(a.qualified("crossing", "yue"))
        self.assertEqual(a.vacancies("pay"), 1)
        self.appoint(c, "mei")
        self.assertEqual(self.replay(c).institutions.members("court", "paid guide"), {"mei", "sui"})

    def test_a_departed_guide_does_not_silently_release_a_post(self):
        c = lantern_court()
        self.accept(c, "sui")
        self.appoint(c, "sui")
        c.people.set_state("sui", "ended", reason="Lost with the spring crossing.")
        self.assertEqual(c.admissions.vacancies("pay"), 1)
        self.assertFalse(c.institutions.has("court", "sui", "guide"))
        self.assertEqual(self.replay(c).admissions.vacancies("pay"), 1)

    def test_refusal_or_deferral_changes_no_qualification(self):
        c = lantern_court()
        a = c.admissions
        self.accept(c, "yue")
        wait = a.decide("yue", "defer", by="keeper", reason="Await the valley courier.")
        choice = a.decide("yue", "refuse", by="keeper", witnesses=("tutor",),
                          reason="The last crossing needs a second language.",
                          private="Mao has promised the pay to a nephew.")
        self.assertNotIn("nephew", str(c.known("yue")))
        self.assertNotIn("nephew", str(c.known("tutor")))
        self.assertTrue(a.qualified("crossing", "yue"))
        self.assertEqual(a.vacancies("pay"), 2)
        self.reject(c, self.appoint, c, "yue")
        self.assertEqual(self.replay(c).admissions.selections("yue"), (wait, choice))

    def test_complete_agreement_must_still_hold_on_appointment_day(self):
        c = lantern_court()
        a = c.admissions
        offer = self.accept(c, "ren", post="shrine", sponsors=("tutor",))
        self.reject(c, self.appoint, c, "ren")
        c.social.answer(offer.proposal, "tutor", "accept")
        c.social.answer(offer.proposal, "ren", "withdraw")
        self.reject(c, self.appoint, c, "ren")
        self.assertEqual(a.vacancies("shrine"), 1)
        c.social.answer(offer.proposal, "ren", "accept")
        self.appoint(c, "ren")
        self.assertEqual(a.vacancies("pay"), 2)
        self.assertEqual(self.replay(c).admissions.vacancies("shrine"), 0)

    def test_a_new_opening_cannot_spend_an_old_answer(self):
        c = lantern_court()
        a = c.admissions
        self.accept(c, "sui")
        self.accept(c, "yue")
        self.appoint(c, "sui")
        a.close("pay", by="keeper", reason="A new toll funds an extra post.")
        self.reject(c, a.invite, "third", "pay", "mei", by="keeper")
        self.reject(c, a.close, "pay", by="keeper", reason="Twice")
        a.open("winter", "court", replace(a.opening("pay"), capacity=3,
                                         terms="Two shifts for the same pay."), by="keeper")
        self.assertEqual(a.vacancies("winter"), 2)
        self.reject(c, self.appoint, c, "yue")
        self.assertEqual(a.vacancies("pay"), 0)
        self.assertEqual(self.replay(c).admissions.closure("pay")[1], "keeper")

    def test_partial_reassessment_keeps_earlier_evidence(self):
        c = lantern_court()
        a = c.admissions
        old, = a.findings("crossing", "yue")
        new = a.assess("crossing", "yue", by="tutor", evidence="The paired boughs have fallen.",
                       reopen=("teach a false turn",), reason="Teach the new fork to a junior.")
        self.assertEqual(new.missing, ("teach a false turn",))
        self.assertTrue(c.people.practice("yue", "night guidance").qualified)
        self.assertFalse(a.qualified("crossing", "yue"))
        self.reject(c, a.assess, "crossing", "yue", by="tutor",
                    credit=("lead the crossing",), evidence="Repeat", reason="Repeat")
        self.assertEqual(self.replay(c).admissions.findings("crossing", "yue"), (old, new))

    def test_appointments_and_examinations_require_different_authorities(self):
        c = lantern_court()
        a = c.admissions
        self.reject(c, a.assess, "crossing", "xiong", by="keeper", evidence="A map", reason="So")
        self.reject(c, a.invite, "invite", "pay", "xiong", by="tutor")
        self.accept(c, "yue")
        self.reject(c, a.decide, "yue", "appoint", by="tutor", reason="A fine display")
        c.people.set_state("keeper", "dormant", reason="The long sleep starts.")
        self.reject(c, self.appoint, c, "yue")
        self.assertEqual(a.selections("yue"), ())

    def test_invalid_questions_and_missing_witnesses_leave_no_progress(self):
        c = lantern_court()
        a = c.admissions
        for change in ({"credit": ("win a bout",)}, {"reopen": ("teach a false turn",)},
                       {"witnesses": ("lost",)}, {"credit": "teach a false turn"}):
            self.reject(c, a.assess, "crossing", "xiong", by="tutor", evidence="A lamp",
                        reason="A test", **change)
        with self.assertRaises(ValueError):
            Standard("An empty test", (), "None")
        for n in (0, -1, True):
            with self.assertRaises(ValueError):
                Opening("guide", n, "Pay", "A copper", (), "Dawn")
        c.people.link("reed", False, reason="The lesson is interrupted.")
        self.reject(c, explain_on_map, c)
        self.assertEqual(c.now, 0)

    def test_forging_offer_terms_or_inserting_appointment_without_assent_fails(self):
        c = lantern_court()
        self.accept(c, "yue")
        self.appoint(c, "yue")
        for change in ("terms", "answer", "witness", "capacity"):
            with self.subTest(change=change):
                data = json.loads(c.dumps())
                events = data["events"]
                if change == "terms":
                    next(e for e in events if e[:2] == ["social", "proposal"])[5] = "Free work"
                elif change == "answer":
                    events.pop(-2)
                elif change == "witness":
                    events[-1][-2] = ["somebody"]
                else:
                    next(e for e in events if e[:2] == ["admission", "open"])[4]["capacity"] = 0
                with self.assertRaises(ValueError):
                    Chronicle.loads(json.dumps(data))


class MovingPierTests(unittest.TestCase):
    def test_take_the_lesson_and_the_job_without_claiming_a_bed(self):
        c = moving_pier()
        a = c.admissions
        self.assertIn("one empty bed", str(c.known("applicant")))
        self.assertNotIn("a third fin", str(c.known("applicant")))
        self.assertFalse(a.qualified("intake", "applicant"))
        c.roots.answer("swing", "accept")
        take_oar(c)
        self.assertTrue(a.qualified("intake", "applicant"))
        self.assertEqual(len(c.roots.history("applicant")), 1)
        self.assertEqual(c.roots.report("still").interpretation, "No visible intake at rest.")
        self.assertNotIn("a third fin", str(c.known("examiner")))
        c.social.answer(a.offer("berth").proposal, "applicant", "decline")
        c.social.answer(a.offer("work").proposal, "applicant", "accept")
        with self.assertRaises(ValueError):
            a.decide("berth", "appoint", by="keeper", reason="New evidence.")
        a.decide("work", "appoint", by="keeper", reason="A lesson before breakfast.")
        self.assertEqual(a.vacancies("bed"), 1)
        self.assertEqual(c.institutions.members("lake", "day tutor"), {"applicant"})
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_a_witness_can_disagree_with_the_mirror_keeper(self):
        c = moving_pier()
        c.roots.answer("swing", "accept")
        finding = take_oar(c, recognised=False)
        self.assertIn("review", finding.private)
        self.assertNotIn("review", str(c.known("applicant")))
        self.assertIn("crescent", str(c.known("examiner")))
        self.assertFalse(c.admissions.qualified("intake", "applicant"))
        self.assertTrue(c.roots.report("swing"))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_no_forced_exam_waived_skill_or_absent_witness(self):
        for case in ("decline", "absent", "blind", "asleep", "unqualified"):
            with self.subTest(case=case):
                c = moving_pier()
                c.roots.answer("swing", "decline" if case == "decline" else "accept")
                if case == "absent":
                    c.atlas.add_place("house", Place("lake", "Boat house"))
                    c.atlas.locate("examiner", "house", reason="The examiner goes home.")
                if case == "blind":
                    c.people.change_form("examiner", Body("Blindfolded"), reason="Love of wagers.")
                if case == "asleep":
                    c.people.set_state("keeper", "dormant", reason="Rest")
                if case == "unqualified":
                    c.social.answer(c.admissions.offer("berth").proposal, "applicant", "accept")
                before = c.dumps()
                with self.assertRaises(ValueError):
                    if case == "unqualified":
                        c.admissions.decide("berth", "appoint", by="keeper", reason="A waiver")
                    else:
                        take_oar(c)
                self.assertEqual(c.dumps(), before)
