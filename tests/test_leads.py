"""XV.2–4 and 11. A person can hear of an opening and still miss it."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.identity import Body
from living_wuxia.warm_handles import call_on_pei, take_shift, warm_handles


class LeadsTests(unittest.TestCase):
    def setUp(self):
        self.c = warm_handles()
        self.l = self.c.leads
        self.offer = self.l.get("handles").offer

    def restored(self):
        raw = self.c.dumps()
        copy = Chronicle.loads(raw)
        self.assertEqual(copy.dumps(), raw)
        return copy

    def rejected(self, fn, *args, **kwargs):
        before = self.c.dumps()
        with self.assertRaises((KeyError, TypeError, ValueError)):
            fn(*args, **kwargs)
        self.assertEqual(self.c.dumps(), before)

    def accept(self, key, body):
        return self.l.encounter(key, body, approach="Ask in person.", outcome="Yes.", accepted=True)

    def test_belief_is_neither_presence_nor_a_reservation(self):
        c, leads = self.c, self.l
        note = leads.interest("handles", "guest", index=0, belief="Probably genuine.",
                              intent="Walk to the kiln.")
        self.assertEqual(note.source, "Pei's notice")
        self.assertEqual(c.atlas.position("guest"), "school")
        self.rejected(take_shift, c, "guest")
        self.assertFalse(leads.accepted("handles"))
        self.assertFalse(leads.meetings("handles"))
        self.assertFalse(c.known("guest", "offer"))
        self.assertEqual(c.markets.balance("potter"), 35)

    def test_local_arrives_first_and_guest_finds_the_stool_taken(self):
        c, leads = self.c, self.l
        self.assertEqual(c.atlas.plan("school", "kiln", actor="guest").arrival, 450)
        call_on_pei(c, "local")
        shift = take_shift(c, "local")
        self.assertEqual((shift.when, shift.local, shift.state), (5, 425, "open"))
        self.assertEqual(leads.state("handles"), "filled")
        self.assertEqual((c.markets.balance("potter"), c.markets.balance("local")), (23, 12))
        call_on_pei(c, "guest")
        self.rejected(take_shift, c, "guest")
        late = leads.encounter("handles", "guest", approach="Knock.", outcome="Li answers.")
        self.assertEqual((late.local, late.state, late.accepted), (455, "filled", False))
        self.assertEqual(c.markets.balance("guest"), 0)
        self.rejected(leads.close, "handles", cause="Double close")
        resumed = self.restored().leads
        self.assertEqual(resumed.accepted("handles"), {"local"})
        self.assertEqual(resumed.meetings("handles"), (shift, late))

    def test_another_history_can_give_the_guest_the_work(self):
        call_on_pei(self.c, "guest")
        self.assertEqual(take_shift(self.c, "guest").local, 450)
        self.assertEqual(self.l.accepted("handles"), {"guest"})
        self.assertFalse(self.l.choices("handles"))
        self.assertEqual(self.c.atlas.position("local"), "lane")
        self.assertEqual(self.restored().markets.balance("guest"), 12)

    def test_a_failed_payment_leaves_the_place_open(self):
        c = self.c
        call_on_pei(c, "local")
        self.rejected(take_shift, c, " potter ")
        c.markets.pay("potter", "seller", 24, "Another bag of clay")
        self.rejected(take_shift, c, "local")
        self.assertEqual(self.l.state("handles"), "open")
        self.assertFalse(self.l.meetings("handles"))

    def test_the_helper_owns_the_pay_even_in_another_body(self):
        c = self.c
        c.people.attach("guest", "shadow", Body("Clay figure"), place="kiln",
                        reason="A spare pair of hands.")
        self.rejected(take_shift, c, "shadow")
        c.people.attend("guest", ("shadow",))
        shift = take_shift(c, " shadow ")
        self.assertEqual((shift.body, shift.observer), ("shadow", "guest"))
        self.assertEqual(c.markets.balance("shadow"), 0)
        self.assertEqual(self.restored().markets.balance("guest"), 12)

    def test_unlimited_entrants_still_means_once_per_person(self):
        c = self.c
        self.l.offer("class", self.offer)
        call_on_pei(c, "guest")
        self.accept("class", "guest")
        c.people.attach("guest", "echo", Body("Echo"), place="kiln", reason="A quiet double")
        c.people.attend("guest", ("echo",))
        self.rejected(self.accept, "class", "echo")
        call_on_pei(c, "local")
        self.accept("class", "local")
        self.assertEqual(self.restored().leads.accepted("class"), {"guest", "local"})
        self.assertEqual(c.markets.balance("potter"), 35)

    def test_subject_index_and_history_survive_changed_news(self):
        c, leads = self.c, self.l
        for who, index in (("potter", 0), ("guest", -1), ("guest", True), ("guest", 1)):
            self.rejected(leads.interest, "handles", who, index=index, belief="Maybe", intent="Go")
        c.advance(2)
        c.tell("guest", "cups", "A passing child", "The handles are all done.")
        c.advance(3)
        first = leads.interest("handles", "guest", index=0, belief="Still possible", intent="Ask")
        next_note = leads.interest("handles", "guest", index=1, belief="Unclear", intent="Wait")
        self.assertEqual((first.received, next_note.received, next_note.when), (0, 2, 5))
        self.assertEqual(next_note.statement, "The handles are all done.")
        self.assertEqual(self.restored().leads.choices("handles", "guest"), (first, next_note))
        self.assertFalse(leads.choices("handles", "local"))
        self.assertEqual(leads.state("handles"), "open")

    def test_exact_window_on_changing_local_clock(self):
        c, leads = self.c, self.l
        call_on_pei(c, "guest")
        leads.offer("afternoon", self.offer, opens=451, closes=Fraction(905, 2))
        self.assertEqual(leads.state("afternoon"), "early")
        self.rejected(self.accept, "afternoon", "guest")
        c.change_rate("town", 2, reason="The wheel accelerates.")
        c.advance(Fraction(1, 2))
        self.assertEqual(leads.state("afternoon"), "open")
        self.assertEqual(self.accept("afternoon", "guest").local, 451)
        c.advance(Fraction(3, 4))
        self.assertEqual(leads.state("afternoon"), "expired")
        self.rejected(self.accept, "afternoon", "potter")
        self.assertEqual(self.restored().leads.state("afternoon"), "expired")

    def test_noon_is_too_late_even_with_an_old_notice(self):
        c = self.c
        c.advance(270)
        call_on_pei(c, "guest")
        self.assertEqual(c.reading("town"), 720)
        self.rejected(take_shift, c, "guest")
        row = self.l.encounter("handles", "guest", approach="Lift the clay.", outcome="Hard.")
        self.assertEqual(row.state, "expired")
        self.assertFalse(self.restored().leads.accepted("handles"))

    def test_a_changed_need_can_branch_and_close_early(self):
        l = self.l
        l.close("handles", cause="The teahouse cancels.")
        self.rejected(l.close, "handles", cause="Again")
        l.offer("bowls", replace(self.offer, purpose="Sell the cups."), previous="handles")
        l.offer("clay", replace(self.offer, purpose="Reclaim the clay."), previous="handles")
        l.offer("glaze", replace(self.offer, purpose="Glaze a sample."), previous="bowls", opens=500)
        self.assertEqual(l.state("glaze"), "early")
        l.close("glaze", cause="No glaze left.")
        resumed = self.restored().leads
        self.assertEqual(resumed.lineage("glaze"), ("handles", "bowls", "glaze"))
        self.assertEqual(resumed.lineage("clay"), ("handles", "clay"))
        self.assertEqual(resumed.closure("handles").cause, "The teahouse cancels.")
        self.assertEqual(resumed.state("glaze"), "closed")
        self.assertEqual(resumed.state("clay"), "open")
        self.assertIsNone(resumed.closure("bowls"))

    def test_agreement_is_live_and_specific_to_those_involved(self):
        c = self.c
        c.social.propose("share", "potter", ("guest", "potter"), "Divide the pots.")
        self.l.offer("divide", replace(self.offer, agreement="share"))
        call_on_pei(c, "guest")
        call_on_pei(c, "local")
        c.social.answer("share", "guest", "accept")
        self.rejected(self.accept, "divide", "guest")
        c.social.answer("share", "potter", "accept")
        self.rejected(self.accept, "divide", "local")
        c.social.answer("share", "guest", "withdraw")
        self.rejected(self.accept, "divide", "guest")
        c.social.answer("share", "guest", "accept")
        self.accept("divide", "guest")
        self.assertEqual(self.restored().leads.accepted("divide"), {"guest"})

    def test_invalid_parent_capacity_terms_window_and_duplicate(self):
        for kw in ({"previous": "other"}, {"places": True}, {"places": 0},
                   {"opens": 500, "closes": 500}, {"opens": -1}):
            self.rejected(self.l.offer, "bad", self.offer, **kw)
        self.rejected(self.l.offer, "bad", replace(self.offer, agreement="missing"))
        self.rejected(self.l.offer, "handles", self.offer)
        self.rejected(self.l.encounter, "handles", "potter", approach="Lift",
                      outcome="Done", accepted=1)

    def test_replay_cannot_award_a_second_place(self):
        call_on_pei(self.c, "local")
        take_shift(self.c, "local")
        call_on_pei(self.c, "guest")
        self.l.encounter("handles", "guest", approach="See Li", outcome="Wait.")
        data = json.loads(self.c.dumps())
        data["events"][-1][-1] = True
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
