"""A truthful observation, a finding, and a collected sum are separate things."""

import json
import unittest

from living_wuxia import Chronicle
from living_wuxia.blue_tiles import blue_tiles, first_award, hear_bell, hear_tiler


class Hearings(unittest.TestCase):
    def setUp(self):
        self.c = blue_tiles()
        self.j = self.c.justice

    def rejected(self, fn, *args, **kwargs):
        before = self.c.dumps()
        with self.assertRaises((KeyError, ValueError)):
            fn(*args, **kwargs)
        self.assertEqual(self.c.dumps(), before)

    def test_two_claims_one_event(self):
        self.assertEqual(self.j.related("last bow"), ("rain", "insult"))
        hear_bell(self.c)
        first_award(self.c)
        self.assertIsNone(self.j.due("insult"))
        self.assertEqual(self.j.due("rain"), 30)
        self.assertEqual(self.c.markets.balance("tenant"), 0)
        self.assertFalse(self.c.known("elder", "bell"))
        self.rejected(self.j.decide, "insult", by="elder", finding="Fine", reason="Hearsay",
                      based_on=("sound",))

    def test_missing_evidence_and_negative_indices(self):
        for i in (0, -1, True):
            self.rejected(self.j.enter, "rain", "ghost", recipient="judge", subject="bell",
                          index=i, question="Where?", limits="Echo", admitted=True)

    def test_excluded_proof_is_still_in_the_file(self):
        self.c.tell("judge", "water", "Mirror", "The beam appears whole.")
        self.j.enter("rain", "mirror", recipient="judge", subject="water", index=0,
                     question="Was it broken?", limits="Cannot date the image.", admitted=False)
        self.rejected(self.j.decide, "rain", by="judge", finding="Old damage", reason="Mirror",
                      based_on=("mirror",))
        self.assertFalse(self.j.exhibit("rain", "mirror").admitted)

    def test_an_official_cannot_spend_a_verdict_twice(self):
        hear_bell(self.c)
        first_award(self.c)
        self.rejected(self.j.execute, "rain", by="elder", amount=1, result="No jurisdiction")
        self.j.execute("rain", by="judge", result="No one at the door.")
        self.j.execute("rain", by="judge", amount=30, result="Paid.")
        self.assertEqual(self.j.due("rain"), 0)
        self.assertTrue(self.j.outstanding("rain"))
        self.rejected(self.j.execute, "rain", by="judge", amount=1, result="Extra")
        self.j.execute("rain", by="judge", result="Oilcloth tied.", performed=True)
        self.rejected(self.j.execute, "rain", by="judge", result="Again", performed=True)
        self.assertEqual(Chronicle.loads(self.c.dumps()).dumps(), self.c.dumps())

    def test_stay_and_new_evidence(self):
        hear_bell(self.c)
        first_award(self.c)
        self.j.appeal("rain", by="tenant", grounds="A second room is damp.")
        self.assertIsNone(self.j.due("rain"))
        self.rejected(self.j.execute, "rain", by="judge", amount=10, result="Premature.")
        self.rejected(self.j.decide, "rain", by="clerk", finding="Fine", reason="Earlier bell",
                      based_on=("sound",))
        self.rejected(self.j.appeal, "rain", by="disciple", grounds="Another appeal")
        self.assertFalse(self.c.known("clerk", "bell"))

    def test_refund_after_review_uses_actual_money(self):
        hear_bell(self.c)
        first_award(self.c)
        self.j.execute("rain", by="judge", result="Deposit", amount=20)
        hear_tiler(self.c)
        self.assertEqual(self.j.due("rain"), -8)
        self.rejected(self.j.execute, "rain", by="judge", amount=8, result="Old office")
        self.j.execute("rain", by="clerk", amount=8, result="Refund.")
        c = Chronicle.loads(self.c.dumps())
        self.assertEqual(c.justice.due("rain"), 0)
        self.assertEqual(c.markets.balance("tenant"), 12)
        self.assertEqual(c.markets.balance("disciple"), 28)
        self.assertEqual(c.justice.actions("rain")[-1].paid, -8)
        self.assertEqual(len(c.justice.decisions("rain")), 2)

    def test_overdraw_and_forged_payment(self):
        hear_bell(self.c)
        first_award(self.c)
        self.c.markets.pay("disciple", "porter", 35, "Rent")
        self.rejected(self.j.execute, "rain", by="judge", result="Overdraw", amount=6)
        self.j.execute("rain", by="judge", result="The last coin", amount=5)
        data = json.loads(self.c.dumps())
        data["events"][-1][-2] = 6
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
