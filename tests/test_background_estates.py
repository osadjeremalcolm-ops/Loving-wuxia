"""A house can survive its founder. Its offices, debts and kin ties have distinct histories."""

from dataclasses import replace
import json
import unittest

from living_wuxia import Body, Chronicle, Community, Crop, Person, Place
from living_wuxia.background import Ambition
from living_wuxia.background_estates import ClaimRight, JudgeRight, PayHouseDebt, VacateRight
from living_wuxia.lineages import Passing
from living_wuxia.personality import Goal, Temperament


class EstateTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("falls")
        for place in ("hall", "mill"):
            c.atlas.add_place(place, Place("falls", place))
        c.people.add_community("song", Community("Silk Song", places=("hall",)),
                               reason="The river terraces")
        for name in ("elder", "scribe", "mei", "lu", "su", "worker", "player"):
            c.people.add_person(name, Person(name.title()), Body("Human", senses=("hearing",)),
                                place="hall")
        h = c.households
        h.divide("song", {"land": "elder", "rites": None, "treasury": "su",
                          "succession": "scribe"}, evidence="The four seals")
        h.recognise("song", "mei", "elder", "foster child", evidence="The white book")
        self.claim = ClaimRight("song", "land", "elder", "scribe", "I tended the northern bank.",
                                relative="elder", relation="foster child")
        self.judge = JudgeRight("song", "land", "elder", "mei", "activity/claim/1",
                                "The northern bank is yours.")
        self.vacate = VacateRight("song", "land", "elder", "The seal is returned.")
        self.payment = PayHouseDebt("loan", "worker", 4)

    def plan(self, key, when, who, action, **kwargs):
        self.c.background.plan(key, Ambition(who, "hall", key, (action,)), first=when,
                               reason="The household hearing", **kwargs)

    def hearing(self, *, ended=True, grant=True, clear=False):
        if ended:
            self.c.people.set_state("elder", "ended", reason="Winter fever")
        self.plan("claim", 1, "mei", self.claim)
        self.plan("judge", 3, "scribe", replace(self.judge, grant=grant, clear=clear))

    def begin(self, pc="player"):
        self.c.intervals.begin("day", pc, 16, activity="Watch the river", limits="Stay here",
                               interrupt_for="A visitor")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def owe(self, crop=False):
        c = self.c
        c.households.owe("loan", "song", "worker", 6, unit="basket" if crop else "copper",
                         terms="Pay the pickers", evidence="The account book",
                         crop="first" if crop else None)
        c.markets.fund("su", 10, "Su's own balance")
        if crop:
            c.harvest.reap("first", Crop("Pears", "basket", "hall", "su", 2, 4, "Song",
                                         "Workers", "Su", "Winter pay", "Hatch", shelf_life=9))

    def test_foster_child_receives_one_right_after_a_second_independent_decision(self):
        self.owe()
        self.hearing()
        self.begin()
        c = self.c
        c.background.run(limit=1)
        self.assertEqual(c.households.holder("song", "land"), "elder")
        self.assertFalse(c.social.agreed("activity/claim/1"))
        c = self.replay()
        c.background.run()
        self.assertTrue(c.households.can_act("song", "land", "mei", place="hall"))
        self.assertTrue(c.social.agreed("activity/claim/1"))
        self.assertIsNone(c.households.holder("song", "rites"))
        self.assertEqual(c.households.holder("song", "treasury"), "su")
        self.assertEqual(c.households.unpaid("song"), ("loan",))
        self.assertEqual(c.known("mei", "right/4/song/land")[-1].statement, self.judge.evidence)
        self.assertFalse(c.known("player", "right/4/song/land"))
        self.assertFalse(c.gifts.held("mei"))
        self.replay()

    def test_dormancy_is_not_death_and_other_offices_cannot_displace_the_living(self):
        self.hearing(ended=False)
        c = self.c
        self.plan("oust", 2, "scribe", self.vacate)
        c.people.set_state("elder", "dormant", reason="Deep practice")
        self.begin()
        c.background.run()
        self.assertEqual(c.households.holder("song", "land"), "elder")
        self.assertFalse(c.background.history("claim")[0].choice.action)
        self.assertFalse(c.background.history("oust")[0].choice.action)
        self.assertFalse(c.known("scribe", "right/4/song/land"))
        self.replay()

    def test_a_death_and_a_claim_in_one_minute_need_an_explicit_order(self):
        self.hearing(ended=False)
        c = self.c
        c.souls.trace("lantern", "elder", basis="The founder's memorial flame")
        c.lineages.schedule("passing", Passing("elder", "lantern", "Stone cairn"),
                            place="hall", first=1, reason="The old wound reopens.")
        self.begin()
        self.assertIn("person/elder", c.background.run().disputed)
        self.assertEqual(c.people.experience("elder").state, "active")
        c.background.act("passing", reason="The flame goes out before the hearing.")
        c = self.replay()
        c.background.run()
        self.assertEqual(c.households.holder("song", "land"), "mei")
        self.replay()

    def test_a_protected_predecessor_keeps_the_undivided_estate_even_after_death(self):
        self.hearing()
        c = self.c
        c.background.protect("elder")
        self.plan("vacate", 5, "scribe", self.vacate)
        self.begin()
        c.background.run()
        self.assertEqual(c.households.holder("song", "land"), "elder")
        self.assertFalse(c.known("scribe", "right/4/song/land"))
        self.replay()

    def test_holder_can_pass_the_right_while_alive(self):
        self.plan("claim", 1, "mei", replace(self.claim, guest="elder"))
        self.plan("judge", 2, "elder", self.judge)
        self.begin()
        self.c.background.run()
        c = self.replay()
        self.assertEqual(c.people.experience("elder").state, "active")
        self.assertEqual(c.households.holder("song", "land"), "mei")

    def test_living_abdication_and_a_later_appointment_into_a_real_vacancy(self):
        self.plan("vacate", 1, "elder", self.vacate)
        self.plan("claim", 2, "mei", replace(self.claim, predecessor=""))
        self.plan("judge", 3, "scribe", replace(self.judge, predecessor=""))
        self.begin()
        self.c.background.run(limit=1)
        self.assertIsNone(self.c.households.holder("song", "land"))
        self.replay().background.run()
        self.assertEqual(self.replay().households.holder("song", "land"), "mei")

    def test_special_executor_overrides_general_even_when_vacant(self):
        self.hearing()
        c = self.c
        c.households.divide("song", {"succession/land": None}, evidence="Seal missing")
        self.plan("vacate", 5, "scribe", self.vacate)
        self.begin()
        c.background.run(limit=2)
        self.assertFalse(c.background.history("claim")[0].choice.action)
        c.households.divide("song", {"succession/land": "scribe"}, evidence="Seal recovered")
        c.background.run()
        self.assertIsNone(self.replay().households.holder("song", "land"))

    def test_decline_is_final_for_this_application_and_does_not_create_a_grant(self):
        self.hearing(grant=False)
        self.plan("again", 4, "scribe", self.judge)
        self.plan("repeat", 5, "mei", self.claim)
        self.begin()
        self.c.background.run()
        c = self.replay()
        self.assertEqual(c.social.answers("activity/claim/1")[-1].decision, "decline")
        self.assertEqual(c.households.holder("song", "land"), "elder")
        self.assertFalse(c.background.history("again")[0].choice.action)
        self.assertFalse(c.background.history("repeat")[0].choice.action)

    def test_tie_or_authority_revoked_and_reinstated_invalidates_the_old_application(self):
        self.hearing()
        self.begin()
        self.c.background.run(limit=1)
        for right in ("land", "succession", "tie", "consent"):
            c = Chronicle.loads(self.c.dumps())
            if right == "tie":
                for accepted in (False, True):
                    c.households.recognise("song", "mei", "elder", "foster child",
                                           evidence="New evidence", accepted=accepted)
            elif right == "consent":
                c.social.answer("activity/claim/1", "mei", "withdraw")
            elif right == "land":
                c.households.divide("song", {"land": "lu"}, evidence="Annulled deed")
            else:
                for who in ("lu", "scribe"):
                    c.households.divide("song", {"succession": who}, evidence="Changed authority")
            c.background.run()
            self.assertFalse(c.background.history("judge")[0].choice.action)
            self.assertNotEqual(c.households.holder("song", "land"), "mei")
            self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_hearing_another_interest_does_not_cancel_the_first(self):
        self.hearing()
        self.begin()
        self.c.background.run(limit=1)
        self.c.households.divide("song", {"rites": "lu"}, evidence="Kept the bell")
        self.c.background.run()
        c = self.replay()
        self.assertEqual(c.households.holder("song", "rites"), "lu")
        self.assertEqual(c.households.holder("song", "land"), "mei")

    def test_competing_branches_need_a_ruling_and_cannot_grant_the_land_twice(self):
        self.hearing()
        self.plan("second", 2, "lu", replace(self.claim, relative="", relation="",
                                          evidence="I hold the deed."))
        self.plan("other", 3, "scribe", replace(self.judge, guest="lu", petition="activity/second/1"))
        self.begin()
        c = self.c
        self.assertIn("right/4/song/land", c.background.run().disputed)
        c = self.replay()
        c.background.act("other", reason="The witnessed deed takes priority.")
        c.background.run()
        self.assertEqual(c.households.holder("song", "land"), "lu")
        self.assertFalse(c.social.agreed("activity/claim/1"))
        self.assertEqual(len(c.households.divisions("song")), 2)
        self.replay()

    def test_a_different_petition_or_private_proposal_cannot_substitute(self):
        self.hearing()
        self.begin()
        c = self.c
        c.background.run(limit=1)
        c.social.propose("activity/other/1", "mei", ("mei", "scribe"), self.claim.evidence,
                         consequences=c.social.proposal(self.judge.petition).consequences)
        c.social.answer("activity/other/1", "mei", "accept")
        for action in (replace(self.judge, guest="lu"), replace(self.judge, right="rites"),
                       replace(self.judge, petition="activity/other/1")):
            self.assertFalse(action.prompt(c, "scribe"))

    def test_player_party_cannot_be_spoken_for_or_deprived_of_an_interest(self):
        self.hearing(ended=False)
        self.plan("offer", 2, "mei", replace(self.claim, guest="elder"))
        self.plan("abdicate", 4, "elder", self.vacate)
        self.begin("elder")
        self.c.background.run()
        c = self.replay()
        self.assertEqual(c.households.holder("song", "land"), "elder")
        self.assertFalse(c.known("elder", "right/4/song/land"))
        self.assertFalse(c.background.history("offer")[0].choice.action)
        self.assertFalse(c.background.history("abdicate")[0].choice.action)

    def test_full_payment_before_hearing_can_release_a_conditional_grant(self):
        self.owe()
        self.hearing(clear=True)
        self.plan("part", 2, "su", self.payment)
        self.plan("final", 3, "su", replace(self.payment, quantity=2))
        self.begin()
        c = self.c
        self.assertIn("family-claim/loan", c.background.run().disputed)
        self.assertEqual(c.households.claim("loan").remaining, 2)
        self.assertFalse(c.background.preview("judge").action)
        c.background.act("final", reason="The cashier pays before the hearing.")
        c = self.replay()
        c.background.run()
        self.assertEqual(c.households.holder("song", "land"), "mei")
        self.assertEqual(c.markets.balance("su"), 4)
        self.assertEqual(c.markets.balance("worker"), 6)
        self.assertFalse(c.households.unpaid("song"))
        self.replay()

    def test_payment_limits_respect_reserves_authority_recipient_and_total(self):
        self.owe()
        c = self.c
        c.markets.fund("lu", 100, "Harbour savings")
        self.plan("wrong", 1, "lu", self.payment)
        self.plan("reserve", 2, "su", replace(self.payment, keep=7))
        self.plan("first", 3, "su", self.payment)
        self.plan("too-much", 4, "su", self.payment)
        self.plan("more", 5, "su", replace(self.payment, quantity=2))
        self.begin()
        c.background.run(limit=4)
        c.households.divide("song", {"pay/loan": "lu"}, evidence="The cashier changes")
        c.background.run()
        self.assertEqual(c.markets.balance("worker"), 4)
        self.assertEqual(c.markets.balance("lu"), 100)
        self.assertEqual(c.households.claim("loan").remaining, 2)
        self.replay()

    def test_pledged_stock_needs_a_real_fresh_share_and_cannot_be_recycled(self):
        self.owe(crop=True)
        c = self.c
        action = replace(self.payment, stock="first")
        self.plan("fruit", 2, "su", action)
        self.plan("split", 5, "su", replace(action, quantity=2, stock="returned"))
        self.plan("expired", 9, "su", replace(action, quantity=2))
        self.begin()
        c.background.run(limit=1)
        receipt = c.households.claim("loan").payments[0].receipt
        self.assertEqual(receipt, "activity/fruit/1")
        self.assertEqual(c.harvest.lot(receipt).holder, "worker")
        c.harvest.allocate(receipt, "returned", 2, holder="su", reason="Return a share")
        self.replay().background.run()
        c = self.replay()
        self.assertEqual(c.households.claim("loan").remaining, 2)
        self.assertEqual(c.harvest.lot("first").quantity, 4)
        self.assertFalse(c.background.history("split")[0].choice.action)
        self.assertEqual(c.markets.balance("worker"), 0)

    def test_player_goods_and_player_receipts_are_reserved(self):
        self.owe(crop=True)
        c = self.c
        self.plan("fruit", 1, "su", replace(self.payment, stock="first"))
        self.begin("worker")
        c.background.run()
        self.assertEqual(c.harvest.lot("first").quantity, 8)
        self.assertEqual(c.households.claim("loan").remaining, 6)
        self.replay()

    def test_a_personal_goal_waits_for_the_actual_petition(self):
        c = self.c
        c.people.set_state("elder", "ended", reason="Winter fever")
        c.personality.set("scribe", Temperament(("fairness",)), reason="Hear both sides")
        c.personality.pursue("judge", "scribe", "hall", (
            Goal("Hear Mei", "fairness", (self.judge,), target=1),
        ), first=1, period=2, through=5, reason="Open the court")
        self.plan("claim", 2, "mei", self.claim)
        self.begin()
        c.background.run()
        self.assertFalse(c.background.history("judge")[0].choice.action)
        self.assertEqual(c.households.holder("song", "land"), "mei")
        self.replay()

    def test_invalid_keys_parties_and_amounts_do_not_write(self):
        self.owe()
        c = self.c
        raw = c.dumps()
        for fn in (lambda: replace(self.claim, relative=""), lambda: replace(self.payment, quantity=0),
                   lambda: replace(self.vacate, predecessor=""), lambda: replace(self.judge, grant=1),
                   lambda: self.plan("pay", 2, "su", replace(self.payment, guest="mei")),
                   lambda: self.plan("bad", 2, "su", replace(self.payment, stock="first")),
                   lambda: self.plan("bad", 3, "elder", self.claim)):
            with self.assertRaises((ValueError, TypeError)):
                fn()
            self.assertEqual(c.dumps(), raw)

    def test_changed_division_or_cash_receipt_breaks_replay(self):
        self.owe()
        self.hearing()
        self.plan("pay", 2, "su", self.payment)
        self.begin()
        self.c.background.run()
        for key, book in (("judge", "household"), ("pay", "market")):
            data = json.loads(self.c.dumps())
            act = next(e for e in data["events"] if e[1:3] == ["act", key])
            row = next(e for e in act[-1] if e[0] == book)
            row[-1] = "Changed evidence"
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
