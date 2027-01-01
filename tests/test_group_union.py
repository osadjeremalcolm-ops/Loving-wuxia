"""Group compacts need both leadership mandates and every individual signature."""

import unittest

from living_wuxia import Body, Chronicle, Institution, MemberGroup, Opening, Person, Place
from living_wuxia.background import Ambition
from living_wuxia.background_groups import Gather, Join
from living_wuxia.group_union import Compact, Ratify, Seal
from living_wuxia.personality import Goal, Temperament


class CompactTests(unittest.TestCase):
    terms = "Bring the two crews together. Keep the old debts separate."

    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky")
        for place in ("dock", "shore"):
            c.atlas.add_place(place, Place("sky", place.title()))
        for who in ("mei", "jun", "yu", "lin", "mei's brother", "pc"):
            c.people.add_person(who, Person(who.title()), Body("Human", senses=("hearing",)),
                                place="shore" if who == "pc" else "dock")
        self.crews = (("moon", "mei", "jun"), ("pear", "yu", "lin"))
        for i, (group, leader, recruit) in enumerate(self.crews):
            c.groups.prepare(group, Institution(group.title(), "Club", "dock", "Ferry work",
                                                "Fares", "Boatmen", "Oars"), capacity=2 + 2*i)
            self.plan("ask-" + group, leader, 1 + 2*i, Gather(recruit, group, "Row?", leader))
            self.plan("join-" + group, recruit, 2 + 2*i,
                      Join(leader, group, "accept", "Yes", recruit, terms="Row?"))
        self.join = Compact("moon", "oar", "union", self.terms, into="pear")
        self.end = Compact("moon", "oar", "dissolve", self.terms)
        self.yes = Ratify("moon", "oar", "accept", terms=self.terms)
        self.seal = Seal("moon", "oar")

    def plan(self, key, actor, first, action):
        self.c.background.plan(key, Ambition(actor, "dock", key, (action,)), first=first,
                               reason="A winter without fishing")

    def begin(self):
        self.c.intervals.begin("rest", "pc", 40, activity="Mend", limits="Stay ashore",
                               interrupt_for="A summons")

    def reload(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def both_crews(self):
        self.plan("open", "mei", 5, self.join)
        for at, person in enumerate(("yu", "lin", "jun"), start=6):
            self.plan("sign-" + person, person, at, self.yes)
        self.plan("seal", "mei", 9, self.seal)
        self.begin()

    def test_union_preserves_just_one_mandate_and_no_debt_or_knowledge_moves(self):
        c = self.c
        c.markets.fund("jun", 8, "Oyster sales")
        c.social.confide("pool", "mei", "jun", "There are pearls.",
                         understood="The seventh pool", source="Mei")
        self.both_crews()
        c.background.run(limit=6)
        self.assertEqual(c.groups.unions.pending("moon", "oar"), ("jun", "lin"))
        self.assertEqual(c.groups.members("pear"), {"yu", "lin"})
        c = self.reload()
        c.background.run(limit=2)
        self.assertTrue(c.groups.active("moon"))
        self.assertEqual(c.groups.unions.pending("moon", "oar"), ())
        c = self.reload()
        c.background.run()
        self.assertEqual(c.groups.members("pear"), {"mei", "jun", "yu", "lin"})
        self.assertFalse(c.groups.active("moon"))
        self.assertFalse(c.institutions.has("pear", "mei", "appoint"))
        self.assertEqual(c.groups.leader("pear"), "yu")
        self.assertTrue(c.institutions.has("pear", "yu", "appoint"))
        self.assertEqual(c.institutions.history("pear")[-1].action, "union")
        self.assertEqual(c.institutions.history("moon")[-1].related, "pear")
        self.assertEqual(c.groups.unions.get("moon", "oar").sealed, 9)
        self.assertEqual(c.markets.balance("jun"), 8)
        self.assertEqual(c.markets.balance("yu"), 0)
        self.assertFalse(c.known("yu", "pool"))
        self.assertFalse(c.known("pc"))
        self.assertFalse(c.known("mei's brother"))
        for who in ("yu", "lin", "mei", "jun"):
            self.assertEqual(c.known(who, "activity/open/1")[-1].statement,
                             f"Sealed oar. {self.join.effect}")
        self.assertEqual(self.reload().institutions.roles("pear", "jun")[0].agreement,
                         "activity/open/1")

    def test_refusal_wrong_terms_and_withdrawal_do_not_dissolve_the_house(self):
        self.plan("open", "mei", 5, self.end)
        self.plan("old-terms", "jun", 6, Ratify("moon", "oar", "accept", terms="Last spring."))
        self.plan("outsider", "yu", 7, self.yes)
        self.plan("refuse", "jun", 8, Ratify("moon", "oar", "decline", terms=self.terms))
        self.plan("first", "mei", 9, self.seal)
        self.plan("reconsider", "jun", 10, self.yes)
        self.plan("withdraw", "mei", 11, Ratify("moon", "oar", "withdraw", terms=self.terms))
        self.plan("second", "mei", 12, self.seal)
        self.plan("consent", "mei", 13, self.yes)
        self.plan("other", "jun", 14, self.seal)
        self.plan("last", "mei", 15, self.seal)
        self.plan("again", "mei", 16, self.seal)
        self.begin()
        self.c.background.run(limit=14)
        c = self.reload()
        self.assertTrue(c.groups.active("moon"))
        c.background.run()
        for key in ("old-terms", "outsider", "first", "second", "other", "again"):
            self.assertIsNone(c.background.history(key)[0].choice.action)
        self.assertEqual(c.groups.unions.get("moon", "oar").sealed, 15)
        self.assertFalse(c.institutions.members("moon"))
        self.assertTrue(all(post.until == 15 for post in self.reload().institutions.roll("moon")))

    def test_spare_places_for_every_arrival_and_actual_reform(self):
        self.plan("bad", "mei", 5, Compact("moon", "bad", "expand", self.terms, capacity=2))
        self.plan("full", "yu", 6, Compact("pear", "full", "union", self.terms, into="moon"))
        self.plan("open", "mei", 7, Compact("moon", "oar", "expand", self.terms, capacity=4))
        self.plan("sign", "jun", 8, self.yes)
        self.plan("seal", "mei", 9, self.seal)
        self.plan("fits", "yu", 10, Compact("pear", "new", "union", self.terms, into="moon"))
        self.begin()
        self.c.background.run()
        c = self.reload()
        for key in ("bad", "full"):
            self.assertIsNone(c.background.history(key)[0].choice.action)
        self.assertEqual(c.groups.capacity("moon"), 4)
        self.assertEqual(c.institutions.history("moon")[-1].action, "reform")
        self.assertEqual(c.groups.unions.pending("pear", "new"), ("jun", "lin", "mei"))
        self.assertEqual(c.groups.members("moon"), {"mei", "jun"})

    def test_controlled_admissions_and_unnamed_members_block_the_whole_union(self):
        self.both_crews()
        self.c.background.run(limit=8)
        c = self.c
        c.admissions.open("deck", "pear", Opening("member", 8, "trial", "Terms", (),
                                                  "Spring"), by="yu")
        self.assertIsNone(c.background.preview("seal").action)
        c.admissions.close("deck", by="yu", reason="Frozen river")
        self.assertEqual(c.background.preview("seal").action, self.seal)
        c.organisations.census("moon", [MemberGroup("cook", 0, 1, "dock")], source="Register")
        self.assertIsNone(c.background.preview("seal").action)
        c.background.run()
        self.assertTrue(self.reload().groups.active("moon"))
        self.assertEqual(c.groups.members("pear"), {"yu", "lin"})

    def test_one_place_for_a_shared_member_and_identical_terms(self):
        self.plan("open", "mei", 5, Compact("moon", "oar", "union", self.join.effect, into="pear"))
        for at, person in enumerate(("yu", "lin", "jun"), start=6):
            self.plan("sign-" + person, person, at,
                      Ratify("moon", "oar", "accept", terms=self.join.effect))
        self.plan("seal", "mei", 9, self.seal)
        self.begin()
        c = self.c
        c.background.run(limit=4)
        c.institutions.grant("pear", "jun", "member", by="yu", reason="Has two ties")
        c.background.run()
        c = self.reload()
        self.assertEqual(c.institutions.history("pear")[-1].effects, (self.join.effect,))
        self.assertEqual(c.institutions.roles("pear", "jun")[0].reason, "Has two ties")
        self.assertEqual(len(c.institutions.roles("pear", "jun")), 1)
        self.assertEqual(c.groups.history("pear")[-1].action, "union")
        self.assertEqual(c.groups.history("moon")[-1].action, "dissolve")

    def test_union_cannot_promise_to_release_a_separate_office(self):
        self.both_crews()
        c = self.c
        c.background.run(limit=4)
        c.institutions.grant("moon", "jun", "ferryman", by="mei", reason="Remaining contract",
                             duties=("Take children across",))
        c.background.run()
        self.assertIsNone(c.background.history("open")[0].choice.action)
        self.assertTrue(self.reload().groups.active("moon"))

    def test_protected_member_is_not_a_personal_setback(self):
        self.plan("open", "mei", 5, self.end)
        self.plan("accept", "jun", 6, self.yes)
        c = self.c
        c.personality.set("mei", Temperament(("release",)), reason="Ice on the river")
        c.personality.pursue("seal", "mei", "dock",
                              (Goal("End our watch", "release", (self.seal,)),),
                              first=7, reason="Return to the hills")
        self.begin()
        c.background.run(limit=6)
        c.background.protect("jun")
        c.background.run()
        self.assertTrue(self.reload().groups.active("moon"))
        self.assertFalse(c.personality.memory("mei", "End our watch", "setback"))

    def test_same_people_reappointed_cannot_use_the_old_signatures(self):
        self.both_crews()
        self.c.background.run(limit=8)
        c = self.c
        c.institutions.leave("pear", "lin", "member", by="lin", reason="Lost interest")
        c.institutions.grant("pear", "lin", "member", by="yu", reason="Returned")
        self.assertEqual(c.groups.members("pear"), {"yu", "lin"})
        c.background.run()
        self.assertIsNone(c.background.history("seal")[0].choice.action)
        self.assertTrue(self.reload().groups.active("moon"))

    def test_absent_dead_or_protected_signatory_does_not_move(self):
        self.both_crews()
        self.c.background.run(limit=8)
        raw = self.c.dumps()
        for event in ("travel", "death", "player", "exhausted"):
            with self.subTest(event=event):
                c = self.c = Chronicle.loads(raw)
                if event == "travel":
                    c.atlas.locate("jun", "shore", reason="Day off")
                elif event == "death":
                    c.people.set_state("jun", "ended", reason="Last voyage")
                elif event == "player":
                    c.background.protect("jun")
                else:
                    c.forces.engage("jun", "Signal", authority="Gate", willing=True,
                                    until=10, recovery=2)
                c.background.run()
                self.assertIsNone(c.background.history("seal")[0].choice.action)
                self.assertIsNone(c.groups.unions.get("moon", "oar").sealed)
                self.assertEqual(self.reload().groups.members("pear"), {"yu", "lin"})

    def test_smuggled_private_acceptance_never_counts_as_an_attested_signature(self):
        self.plan("open", "mei", 5, self.end)
        self.plan("seal", "mei", 7, self.seal)
        self.begin()
        self.c.background.run(limit=5)
        self.c.social.answer("activity/open/1", "jun", "accept")
        self.assertEqual(self.c.groups.unions.pending("moon", "oar"), ("jun",))
        self.c.background.run()
        self.assertIsNone(self.c.background.history("seal")[0].choice.action)
        self.assertTrue(self.reload().groups.active("moon"))

    def test_claims_against_either_party_stop_for_simultaneous_decisions(self):
        self.plan("open", "mei", 5, self.join)
        self.plan("other", "yu", 5, Compact("pear", "second", "dissolve", self.terms))
        self.begin()
        result = self.c.background.run()
        self.assertEqual(result.reason, "conflict")
        self.assertEqual(result.disputed, ("group/pear",))
        self.assertEqual(self.reload().intervals.due(), result.due)

    def test_malformed_compacts(self):
        for options in (dict(action="union"), dict(action="union", into="moon"),
                        dict(action="annex"), dict(action="dissolve", capacity=2),
                        dict(action="expand", into="pear"), dict(action="expand", capacity=False)):
            with self.subTest(options=options), self.assertRaises(ValueError):
                Compact("moon", "oar", terms=self.terms, **options)
