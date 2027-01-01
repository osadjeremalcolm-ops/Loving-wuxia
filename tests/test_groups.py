"""Private offers, actual seats and personal choices between affiliations."""

from dataclasses import replace
import json
import unittest

from living_wuxia import Body, Chronicle, Institution, MemberGroup, Opening, Person, Place
from living_wuxia.background import Ambition, Gather, Join, Leave, Overture, Recount, Scout
from living_wuxia.motives import Affiliation, View
from living_wuxia.personality import Goal, Temperament
from living_wuxia.relationships import Response


class GroupTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky")
        for place in ("yard", "town"):
            c.atlas.add_place(place, Place("sky", place.title()))
        for name in ("yu", "mei", "lin", "ao", "rui", "you", "gone", "deaf"):
            senses = ("sight",) if name == "deaf" else ("hearing",)
            c.people.add_person(name, Person(name.title()), Body("Human", senses=senses),
                                place="town" if name == "gone" else "yard",
                                capacity=2 if name == "you" else 1)
        self.home = Institution("Water Moon", "Brotherhood", "yard", "Escort caravans",
                                "Fares", "Porters", "Choose by open ballot")
        c.groups.prepare("moon", self.home, capacity=3)
        c.groups.prepare("red", replace(self.home, name="Red Rope"), kind="society")
        c.background.protect("you")

    def plan(self, at, who, action, key=None):
        self.c.background.plan(key or f"p{at}", Ambition(who, "yard", f"{who} at {at}", (action,)),
                               first=at, reason="Before the rain.")

    def pair(self, when=1, leader="yu", other="mei", group="moon", *, leave=""):
        words = f"Join {group}?"
        self.plan(when, leader, Gather(other, group, words, leader))
        self.plan(when + 1, other, Join(leader, group, "accept", "Yes.", other,
                                        terms=words, leave=leave))

    def start(self):
        self.c.intervals.begin("rest", "you", 50, activity="Rest", limits="Until the rain",
                               interrupt_for="A visitor")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def test_conversation_changes_the_roll_only_with_both_answers(self):
        c = self.c
        c.relationships.watch("mei", Response("joined", "loyalty", "sworn friend",
                                              "They signed together.", subject="group/moon"))
        c.relationships.watch("yu", Response("accepted", "escort", "partner",
                                             "Mei agreed.", toward="mei", subject="group/moon"))
        self.pair()
        self.start()
        c.background.run(limit=1)
        self.assertFalse(c.groups.active("moon"))
        self.assertFalse(c.groups.members("moon"))
        self.assertFalse(c.social.agreed("activity/p1/1"))
        self.assertEqual(c.relationships.history("mei", "yu")[0].event, "offer")
        c = self.replay()
        c.background.run()
        self.assertTrue(c.social.agreed("activity/p1/1"))
        self.assertEqual(c.groups.members("moon"), {"yu", "mei"})
        self.assertTrue(c.institutions.has("moon", "yu", "appoint"))
        self.assertEqual(c.institutions.roles("moon", "mei")[0].agreement, "activity/p1/1")
        self.assertEqual(c.organisations.report("moon").direct, 2)
        self.assertEqual(c.social.standing("mei", "yu"), {"loyalty": "sworn friend"})
        self.assertEqual(c.social.standing("yu", "mei"), {"escort": "partner"})
        self.assertFalse(self.replay().known("you"))

    def test_scout_uses_own_recent_opinion_without_access_to_hidden_talent(self):
        c = self.c
        for name in ("mei", "lin", "deaf", "gone", "you"):
            c.social.record("yu", name, "tracking", "steady", reason="Caravan trial")
        c.social.record("ao", "yu", "tracking", "steady", reason="One way only")
        self.plan(3, "yu", Scout("moon", "tracking", "steady", "Join?", "Yu"))
        self.start()
        before = c.dumps()
        self.assertIsInstance(c.background.preview("p3").action, Scout)
        self.assertEqual(c.dumps(), before)
        c.social.record("yu", "lin", "tracking", "uncertain", reason="A second look")
        c.background.run()
        self.assertEqual(self.replay().groups.invitation("activity/p3/1").listener, "mei")
        self.assertFalse(any(c.known(w) for w in ("you", "lin", "ao", "deaf", "gone")))

    def test_revised_terms_and_unrelated_speech_cannot_supply_assent(self):
        self.plan(1, "yu", Overture("mei", "group/moon", "Join?", "Yu"))
        reply = Join("yu", "moon", "accept", "All right.", "Mei", terms="Join?")
        self.plan(2, "mei", reply)
        self.plan(3, "yu", Gather("mei", "moon", "Join?", "Yu"))
        self.plan(4, "mei", replace(reply, decision="decline", words="No."))
        self.plan(5, "yu", Gather("mei", "moon", "Join for winter?", "Yu"))
        self.plan(6, "mei", reply)
        self.plan(7, "mei", replace(reply, terms="Join for winter?"))
        self.start()
        self.c.background.run(limit=6)
        self.assertFalse(self.c.groups.active("moon"))
        self.assertEqual([r.action for r in self.c.groups.history("moon")],
                         ["invite", "decline", "invite"])
        c = self.replay()
        c.background.run()
        self.assertTrue(c.social.agreed("activity/p5/1"))
        self.assertFalse(c.social.agreed("activity/p1/1") or c.social.agreed("activity/p3/1"))

    def test_private_answer_and_waiting_do_not_generate_a_place_or_a_setback(self):
        c = self.c
        self.pair()
        c.personality.set("yu", Temperament(("escort",)), reason="Find a reliable guard.")
        c.personality.pursue("again", "yu", "yard", (
            Goal("Ask again", "escort", (Gather("mei", "moon", "For one trip?", "Yu"),)),
        ), first=3, reason="Looking for help.")
        self.start()
        c.background.run(limit=1)
        c.social.answer("activity/p1/1", "mei", "accept")
        c.background.run()
        self.assertFalse(c.groups.active("moon"))
        self.assertEqual(len(c.known("mei", "group/moon")), 1)
        self.assertFalse(self.replay().personality.history("again")[0].setbacks)

    def test_two_offers_compete_and_membership_can_change_a_recruiting_choice(self):
        c = self.c
        self.pair()
        self.pair(3, "ao", "lin", "red")
        self.plan(5, "yu", Gather("rui", "moon", "Guard the road?", "Yu"))
        self.plan(6, "ao", Gather("rui", "red", "Guard the road?", "Ao"))
        c.social.record("rui", "ao", "pay", "reliable", reason="Paid my brother on time.")
        c.personality.set("rui", Temperament(("pay", "friends")), reason="My first wage.")
        c.personality.pursue("choice", "rui", "yard", (
            Goal("Regular wages", "pay", (Join("ao", "red", "accept", "Yes.", "Rui",
                                                terms="Guard the road?"),),
                 requires=(View("ao", "pay", "reliable"),)),
            Goal("A place with Yu", "friends", (Join("yu", "moon", "accept", "Yes.", "Rui",
                                                      terms="Guard the road?"),)),
        ), first=7, reason="Only one evening to spare.")
        self.start()
        c.background.run()
        self.assertEqual(c.groups.affiliations("rui"), ("red",))
        self.assertEqual(len(c.social.answers("activity/p5/1")), 1)
        self.assertTrue(Affiliation("red").evidence(self.replay(), "rui"))

    def test_dual_loyalty_does_not_multiply_authority_or_move_money(self):
        c = self.c
        c.markets.fund("mei", 5, "Pay")
        self.pair()
        self.pair(3, "ao", "mei", "red")
        self.start()
        c.background.run()
        self.assertEqual(c.groups.affiliations("mei"), ("moon", "red"))
        self.assertFalse(c.institutions.has("red", "mei", "appoint"))
        self.assertEqual(self.replay().markets.balance("mei"), 5)

    def test_voluntary_defection_releases_the_old_post_and_primary_tie(self):
        self.pair()
        self.pair(3, "ao", "mei", "red", leave="moon")
        self.start()
        c = self.c
        c.background.run(limit=2)
        c.organisations.affiliate("mei", "moon", evidence="The original company.")
        c.background.run()
        self.assertEqual(c.groups.affiliations("mei"), ("red",))
        self.assertIsNone(c.organisations.primary("mei"))
        self.assertTrue(Affiliation("moon", "departed").evidence(self.replay(), "mei"))

    def test_failed_defection_keeps_both_the_offer_and_the_previous_office(self):
        self.pair()
        self.pair(3, "ao", "lin", "red")
        self.pair(5, "ao", "mei", "red", leave="moon")
        self.start()
        c = self.c
        c.background.run(limit=5)
        c.institutions.grant("moon", "mei", "physician", by="yu", reason="Stay with the sick.")
        c.background.run()
        self.assertEqual(c.groups.affiliations("mei"), ("moon",))
        self.assertEqual(len(c.institutions.roles("moon", "mei")), 2)
        self.assertEqual(len(self.replay().social.answers("activity/p5/1")), 1)

    def test_named_and_unnamed_places_and_managed_admission_count_at_reply(self):
        for mode in ("seats", "exam"):
            self.setUp()
            c = self.c
            self.pair()
            self.pair(3, "yu", "lin")
            self.start()
            c.background.run(limit=3)
            if mode == "seats":
                c.organisations.census("moon", [MemberGroup("cook", 0, 1, "yard")], source="Roll")
            else:
                c.admissions.open("exam", "moon", Opening("member", 1, "trial", "Vow", (), "Dawn"),
                                  by="yu")
            c.background.run()
            self.assertEqual(self.replay().groups.members("moon"), {"yu", "mei"})
            self.assertFalse(c.social.agreed("activity/p3/1"))

    def test_faction_can_form_inside_an_existing_sect_and_report_only_to_a_named_spy(self):
        c = self.c
        c.institutions.found("old", self.home, founder="ao", powers=("appoint",), reason="Charter")
        for name in ("yu", "mei"):
            c.institutions.grant("old", name, "pupil", by="ao", reason="Open class")
        c.groups.prepare("inner", replace(self.home, name="Clear Water"), kind="faction", origin="old")
        self.pair(1, "yu", "mei", "inner")
        self.plan(3, "yu", Gather("lin", "inner", "Join us?", "Yu"))
        self.plan(4, "mei", Recount("ao", "yu", "offer", "tip", "Yu is recruiting.", "Mei",
                                    on_subject="group/inner"))
        self.start()
        c.background.run(limit=3)
        self.assertFalse(c.known("ao"))
        self.assertEqual(c.groups.children("old"), ("inner",))
        self.assertFalse(c.institutions.has("old", "yu", "appoint"))
        c.background.run()
        self.assertEqual(c.known("ao", "tip")[0].statement, "Yu is recruiting.")
        self.assertFalse(self.replay().known("lin"))
        c = self.c
        self.assertTrue(c.institutions.has("inner", "yu", "appoint"))
        c.institutions.leave("old", "yu", "pupil", by="yu", reason="Left the sect.")
        self.assertIsNone(c.groups.leader("inner"))
        self.assertFalse(self.replay().institutions.has("inner", "yu", "appoint"))

    def test_faction_and_other_duties_block_a_parent_departure(self):
        c = self.c
        c.groups.prepare("inner", self.home, kind="faction", origin="moon")
        self.pair()
        self.pair(3, "yu", "mei", "inner")
        self.plan(5, "mei", Leave("moon"))
        self.plan(6, "mei", Leave("inner"))
        self.plan(7, "mei", Leave("moon"))
        self.start()
        c.background.run(limit=5)
        self.assertEqual(c.groups.affiliations("mei"), ("moon", "inner"))
        c.background.run()
        self.assertFalse(self.replay().groups.affiliations("mei"))

    def test_public_decision_cannot_recruit_a_player_even_through_another_body(self):
        c = self.c
        c.people.attach("you", "bird", Body("Crane", senses=("hearing",)),
                        place="yard", reason="A familiar")
        c.people.attend("you", ("you", "bird"))
        self.plan(1, "yu", Gather("bird", "red", "Will you join?", "Yu"))
        self.plan(2, "yu", Gather("gone", "moon", "Join?", "Yu"))
        self.plan(3, "yu", Gather("deaf", "moon", "Join?", "Yu"))
        self.start()
        c.background.run()
        self.assertFalse(c.groups.history("moon") or c.groups.history("red"))
        self.assertFalse(self.replay().known("you"))

    def test_concurrent_founders_require_a_ruling_and_changed_mandate_invalidates_offer(self):
        self.plan(1, "yu", Gather("mei", "moon", "Form?", "Yu"), "a")
        self.plan(1, "lin", Gather("ao", "moon", "Form?", "Lin"), "b")
        self.plan(2, "mei", Join("yu", "moon", "accept", "Yes.", "Mei", terms="Form?"))
        self.plan(3, "ao", Join("lin", "moon", "accept", "Yes.", "Ao", terms="Form?"))
        self.start()
        c = self.c
        self.assertEqual(c.background.run().disputed, ("group/moon",))
        c.background.act("a", reason="Yu spoke first.")
        c.background.run()
        self.assertEqual(self.replay().groups.members("moon"), {"yu", "mei"})

    def test_bad_charters_and_wrong_journal_family_are_rejected(self):
        c = self.c
        before = c.dumps()
        for kw in ({"capacity": 1}, {"capacity": True}, {"origin": "moon"},
                   {"kind": "splinter", "origin": "missing"}, {"kind": "court"}):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                c.groups.prepare("invalid", self.home, **kw)
        self.assertEqual(c.dumps(), before)
        self.pair()
        raw = json.loads(c.dumps())
        self.assertEqual(raw["format"], "lw-30")
        raw["events"][-1][0] = "background"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(raw))
