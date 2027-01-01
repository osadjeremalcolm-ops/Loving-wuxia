"""NPC invitations and aid require two real people and leave real receipts."""

from dataclasses import asdict, replace
import unittest

from living_wuxia import Body, Chronicle, Person, Place, PublicFund
from living_wuxia.background import Ambition
from living_wuxia.background_social import Overture, Respond, Support
from living_wuxia.personality import Goal, Temperament


class InitiativeTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sound", 2)
        c.atlas.add_place("dock", Place("sound", "Orchid Pier"))
        c.atlas.add_place("yard", Place("sound", "Rope Yard"))
        for who in ("mei", "lin", "hao", "jin", "pc"):
            body = Body("Human", senses=("sight",) if who == "jin" else ("hearing",))
            c.people.add_person(who, Person(who.title()), body,
                                place="yard" if who == "pc" else "dock")
        c.markets.fund("mei", 12, "Boat fares")
        self.ask = Overture("lin", "watch", "Take the dawn watch with me?", "Mei")
        self.yes = Respond("mei", "watch", "accept", "Meet me here at dawn.", "Lin")
        self.give = Support("lin", 7, "Lamp oil", keep=5)
        self.first = "activity/ask/1"

    def plan(self, key, actor, action, first, **repeat):
        self.c.background.plan(key, Ambition(actor, "dock", "Watch over the boats", (action,)),
                               first=first, reason="A rough night", **repeat)

    def begin(self):
        self.c.intervals.begin("wait", "pc", 20, activity="Make ropes", limits="Stay in yard",
                               interrupt_for="A summons")

    def replay(self):
        raw = self.c.dumps()
        c = self.c = Chronicle.loads(raw)
        self.assertEqual(c.dumps(), raw)
        return c

    def test_only_an_independent_reply_can_complete_the_arrangement(self):
        c = self.c
        self.plan("ask", "mei", self.ask, 2)
        self.plan("answer", "lin", self.yes, 6)
        self.begin()
        self.assertIsNone(self.yes.lookup(c, "lin"))
        self.assertEqual(c.background.run(limit=1).when, 1)
        self.assertEqual(c.relationships.offers("lin", "mei", "watch"), (self.first,))
        self.assertEqual([a.person for a in c.social.answers(self.first)], ["mei"])
        self.assertFalse(c.social.agreed(self.first))
        self.assertEqual(c.scenes.received("lin", "watch")[0][1].statement, self.ask.words)
        self.assertIn(self.ask.words, self.yes.prompt(c, "lin"))
        c = self.replay()
        self.assertEqual(self.yes.lookup(c, "lin"), self.first)
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertEqual([a.when for a in c.social.answers(self.first)], [1, 3])
        self.assertTrue(c.social.agreed(self.first))
        self.assertTrue(c.relationships.answered(self.first))
        self.assertIsNone(self.yes.lookup(c, "lin"))
        self.assertEqual(c.scenes.received("mei", "watch")[0][1].statement, self.yes.words)
        self.assertEqual(c.known("pc"), ())
        self.assertEqual(c.known("hao"), ())
        self.assertEqual(c.forces.duties("lin"), ())
        self.assertTrue(self.replay().social.agreed(self.first))

    def test_repetition_and_silence_do_not_get_a_reply(self):
        self.plan("ask", "mei", self.ask, 2, period=2, through=6)
        self.plan("press", "mei", replace(self.ask, words="The night watch, then?"), 7)
        self.begin()
        report = self.c.background.run()
        self.assertEqual([d.choice.index for d in report.decisions], [0, None, None, None])
        c = self.replay()
        self.assertEqual(c.relationships.offers("lin", "mei", "watch"), (self.first,))
        self.assertEqual(len(c.scenes.received("lin", "watch")), 1)
        self.assertEqual(len(c.social.answers(self.first)), 1)
        self.assertFalse(c.social.agreed(self.first))

    def test_an_unanswered_offer_is_never_a_personal_setback(self):
        c = self.c
        c.personality.set("mei", Temperament(("company",)), reason="Prefers a shared watch.")
        c.personality.pursue("ask", "mei", "dock", (Goal("Seek company", "company",
                              (self.ask,)),), first=2, period=2, through=8, review_after=1,
                              reason="A long dawn watch")
        self.begin()
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertEqual(c.personality.memory("mei", "Seek company", "setback"), ())
        self.assertEqual(c.personality.memory("mei", "Seek company", "success"), (self.first,))
        self.assertEqual(len(self.replay().known("lin", "watch")), 1)

    def test_decline_and_new_terms_do_not_reuse_old_consent(self):
        changed = "Help me patch the boats instead?"
        self.plan("ask", "mei", self.ask, 1)
        self.plan("decline", "lin", replace(self.yes, decision="decline", words="No."), 2)
        self.plan("repeat", "mei", self.ask, 3)
        self.plan("patch", "mei", replace(self.ask, words=changed), 4)
        self.plan("stale", "lin", replace(self.yes, terms=self.ask.words), 5)
        self.plan("unspecified", "lin", self.yes, 6)
        self.plan("consider", "lin", replace(self.yes, terms=changed, decision="undecided",
                                            words="Let me sleep on it."), 7)
        self.begin()
        actions = self.c.background.run().decisions
        self.assertEqual([d.choice.index for d in actions], [0, 0, None, 0, None, None, 0])
        c = self.replay()
        second = "activity/patch/1"
        self.assertEqual(c.relationships.offers("lin", "mei", "watch"), (self.first, second))
        self.assertEqual(c.social.answers(self.first)[-1].decision, "decline")
        self.assertEqual(c.social.answers(second)[-1].decision, "undecided")
        self.assertFalse(c.social.agreed(second))
        self.assertIsNone(replace(self.yes, terms=changed).lookup(c, "lin"))

    def test_a_private_decision_is_not_a_spoken_answer(self):
        c = self.c
        amended = replace(self.ask, words="Perhaps after sundown?")
        self.plan("ask", "mei", self.ask, 1)
        self.plan("amend", "mei", amended, 2, period=1, through=3)
        self.begin()
        c.background.run(limit=1)
        c.social.answer(self.first, "lin", "decline")
        c = self.replay()
        self.assertFalse(c.relationships.answered(self.first))
        self.assertFalse(amended.prompt(c, "mei"))
        self.assertIsNone(c.background.run(limit=1).decisions[0].choice.action)
        self.assertEqual(c.scenes.received("mei", "watch"), ())
        c.social.answer(self.first, "mei", "withdraw")
        self.assertTrue(amended.prompt(c, "mei"))
        self.assertEqual(c.background.run().decisions[0].choice.action, amended)
        self.assertEqual(len(self.replay().relationships.offers("lin", "mei", "watch")), 2)

    def test_fake_label_private_proposal_and_hearsay_have_no_authority(self):
        c = self.c
        c.social.propose("pact", "mei", ("mei", "lin"), self.ask.words,
                         consequences="A ritual binding.")
        c.social.answer("pact", "mei", "accept")
        c.scenes.say("pact", "mei", "watch", self.ask.words, source="Mei", to=("lin",))
        c.tell("lin", "watch", "Mei", self.ask.words)
        self.plan("imposter", "hao", self.ask, 1)
        self.plan("reply", "lin", self.yes, 2)
        self.begin()
        self.assertIsNone(c.background.run().decisions[-1].choice.action)
        self.assertEqual(c.relationships.offers("lin", "mei", "watch"), ())
        self.assertEqual(len(c.social.answers("pact")), 1)
        self.assertEqual(len(c.social.answers("activity/imposter/1")), 1)
        self.assertIsNone(self.yes.lookup(self.replay(), "lin"))

    def test_withdrawal_and_reserved_guests_stop_automatic_business(self):
        c = self.c
        self.plan("ask", "mei", self.ask, 1)
        self.plan("reply", "lin", self.yes, 2)
        self.plan("aid", "mei", self.give, 3)
        self.plan("offer", "mei", replace(self.ask, subject="ferry"), 4)
        self.begin()
        c.background.run(limit=1)
        c.social.answer(self.first, "mei", "withdraw")
        self.assertIsNone(self.yes.lookup(c, "lin"))
        c.background.protect("lin")
        report = c.background.run()
        self.assertEqual([d.choice.index for d in report.decisions], [None, None, None])
        self.assertEqual(c.markets.balance("mei"), 12)
        self.assertEqual(c.social.answers(self.first)[-1].decision, "withdraw")
        self.assertEqual(len(self.replay().known("lin")), 1)

    def test_a_handover_or_negotiation_waits_for_the_guests_duty_and_recovery(self):
        c = self.c
        c.forces.engage("lin", "Hold floodgate", authority="dock", willing=True,
                        until=3, recovery=2)
        self.plan("early", "mei", self.ask, 1)
        self.plan("aid", "mei", self.give, 8)
        self.plan("ask", "mei", self.ask, 10)
        self.plan("reply", "lin", self.yes, 11, period=3, through=14)
        self.begin()
        first = c.background.run(limit=3)
        self.assertEqual([d.choice.index for d in first.decisions], [None, None, 0])
        self.assertEqual((c.now, c.markets.balance("lin")), (5, 0))
        c.forces.engage("mei", "Raise gate", authority="dock", willing=True,
                        until=6, recovery=1)
        c = self.replay()
        last = c.background.run()
        self.assertEqual([d.choice.index for d in last.decisions], [None, 0])
        self.assertEqual([a.when for a in self.replay().social.answers(self.first)], [5, 7])

    def test_no_overwriting_an_answer_if_speech_key_is_occupied(self):
        c = self.c
        self.plan("ask", "mei", self.ask, 1)
        self.begin()
        c.background.run(limit=1)
        before = c.dumps()
        with self.assertRaises(ValueError):
            self.yes.apply(c, "lin", "dock", self.first, "Crowded")
        self.assertEqual(c.dumps(), before)

    def test_two_proposals_require_priority_when_one_person_is_addressed(self):
        self.plan("ask", "mei", self.ask, 2)
        self.plan("ask-too", "hao", replace(self.ask, source="Hao"), 2)
        self.begin()
        stop = self.c.background.run()
        self.assertEqual((stop.reason, stop.disputed), ("conflict", ("person/lin",)))
        self.assertEqual(self.c.known("lin"), ())
        self.c.background.act("ask-too", reason="Hao got there first.")
        self.c.background.run()
        c = self.replay()
        self.assertEqual([a.source for a in c.known("lin")], ["Hao", "Mei"])
        self.assertEqual(self.yes.lookup(c, "lin"), self.first)
        self.assertEqual(replace(self.yes, guest="hao").lookup(c, "lin"), "activity/ask-too/1")

    def test_support_respects_a_reserve_and_creates_no_debt(self):
        self.plan("aid", "mei", self.give, 1, period=2, through=3)
        self.begin()
        report = self.c.background.run()
        self.assertEqual([d.choice.index for d in report.decisions], [0, None])
        c = self.replay()
        self.assertEqual((c.markets.balance("mei"), c.markets.balance("lin")), (5, 7))
        gift, = c.markets.entries("lin")
        self.assertEqual((gift.payer, gift.recipient, gift.amount, gift.reason),
                         ("mei", "lin", 7, "Lamp oil"))
        self.assertEqual(c.known("pc"), ())

    def test_accounts_protected_and_public_are_off_limits(self):
        c = self.c
        for protected in ({"lin"}, {"mei"}):
            self.assertTrue(self.give.blocked(c, "mei", "dock", protected))
        for name in ("lin", "mei"):
            c.districts.open(name, PublicFund("dock", "bank"))
            before = c.dumps()
            with self.assertRaises(ValueError):
                self.give.apply(c, "mei", "dock", "aid", "Emergency")
            self.assertEqual(c.dumps(), before)
        self.assertTrue(replace(self.give, guest="hao").blocked(c, "mei", "dock", ()))

    def test_presence_ownership_hearing_and_valid_actions(self):
        c = self.c
        for action in (self.ask, self.yes, self.give):
            self.assertEqual(type(action)(**asdict(action)), action)
            with self.assertRaises(ValueError):
                replace(action, guest="mei").validate(c, "mei", "dock")
            self.assertTrue(replace(action, guest="pc").blocked(c, "mei", "dock", ()))
        self.assertTrue(replace(self.ask, guest="jin").blocked(c, "mei", "dock", ()))
        self.assertTrue(self.ask.blocked(c, "jin", "dock", ()))
        c.people.set_state("lin", "dormant", reason="Asleep")
        self.assertTrue(self.give.blocked(c, "mei", "dock", ()))
        for option in (dict(amount=0), dict(amount=True), dict(keep=-1), dict(reason=" ")):
            with self.assertRaises(ValueError):
                replace(self.give, **option)
        for option in (dict(decision="withdraw"), dict(words=" "), dict(terms=False)):
            with self.assertRaises(ValueError):
                replace(self.yes, **option)
