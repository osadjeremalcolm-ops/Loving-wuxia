"""XI.10. A team mark and a privately offered job have different owners."""

import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.identity import Body
from living_wuxia.spare_hands import invite, passage, spare_hands


def ready():
    c = spare_hands()
    c.bouts.answer("pavilion", "blade", "accept")
    c.bouts.start("pavilion", position="Sun at the shallow bank.")
    return c


class SpareHandsTests(unittest.TestCase):
    def reject(self, c, operation, *args, **kwargs):
        old = c.dumps()
        with self.assertRaises(ValueError):
            operation(*args, **kwargs)
        self.assertEqual(c.dumps(), old)

    def replay(self, c):
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(copy.dumps(), c.dumps())
        return copy

    def test_one_companion_can_decline_a_round_the_captains_want(self):
        c = spare_hands()
        self.reject(c, c.bouts.start, "pavilion", position="In the stream")
        c.bouts.answer("pavilion", "blade", "accept")
        c.bouts.start("pavilion", position="In the stream")
        c.bouts.answer("pavilion", "dyer", "withdraw")
        self.reject(c, passage, c, ribbon_taken=True, detail="A snatch.", scout=True)
        self.assertFalse(c.known("scout", "outward"))
        c.bouts.exchange("pavilion", "stop", "Zhen leaves the water.")
        self.assertIsNone(self.replay(c).bouts.get("pavilion").winner)

    def test_a_split_and_the_local_rest_interval(self):
        c = ready()
        result = passage(c, ribbon_taken=False, detail="Pi lifts the sagging corner.")
        self.assertEqual(result.result, "Sun")
        c.change_rate("brook", 2, reason="The festival clock runs in double time.")
        c.advance(3)
        self.reject(c, passage, c, ribbon_taken=False, detail="Too early.")
        c.advance(1)
        c = self.replay(c)
        self.assertEqual(passage(c, ribbon_taken=False, detail="Zhen braces.").result, "Heron")
        self.assertEqual(c.bouts.get("pavilion").outcome, "draw")
        award = c.institutions.decision("sashes")
        self.assertEqual(award.result, "One day each")
        self.assertIsNone(award.carried_out)
        self.assertIn("Heron", c.known("vendor", "return")[0].statement)
        self.reject(c, passage, c, ribbon_taken=True, detail="A third round.")
        self.replay(c)

    def test_tear_overrides_the_ribbon_and_the_loser_can_get_work(self):
        c = ready()
        passage(c, ribbon_taken=True, detail="Heron pulls the ribbon clear.", scout=True)
        c.advance(8)
        passage(c, ribbon_taken=True, torn_by="blade", detail="A sleeve tears the return roof.")
        self.assertEqual(c.bouts.get("pavilion").winner, "cousin")
        self.assertEqual(c.institutions.decision("sashes").result, "Heron")
        self.assertFalse(c.known("scout", "return"))
        invite(c, "porter", reason="Kept a hand under the sagging roof.")
        self.assertFalse(c.social.agreed("escort"))
        self.assertIn("glass passenger", c.known("porter", "escort")[0].statement)
        self.assertFalse(c.known("blade", "escort"))
        self.assertFalse(c.known("cousin", "escort"))
        self.assertEqual(c.social.standing("scout", "porter")["escort"], "Worth an offer")
        c.social.answer("escort", "porter", "decline")
        self.assertFalse(self.replay(c).social.agreed("escort"))

    def test_no_witness_no_spontaneous_offer(self):
        c = ready()
        c.people.change_form("scout", Body("Darkness"), reason="A shutter comes down")
        self.reject(c, passage, c, ribbon_taken=True, scout=True, detail="The scout can't see.")
        self.reject(c, passage, c, ribbon_taken=True, torn_by="scout", detail="Interference")
        passage(c, ribbon_taken=True, detail="A tug on the pole.")
        self.reject(c, invite, c, "blade", reason="Hearsay")

    def test_hearing_and_the_marshals_powers_are_checked_separately(self):
        c = ready()
        c.people.set_state("vendor", "dormant", reason="A long nap.")
        passage(c, ribbon_taken=True, torn_by="dyer", detail="A corner comes away.")
        self.assertFalse(c.known("vendor", "outward"))
        self.assertEqual(c.institutions.decision("outward").result, "Sun")
        c.advance(8)
        c.institutions.leave("parade", "judge", "founder", by="judge", reason="Resigns.")
        self.reject(c, passage, c, ribbon_taken=True, detail="An unjudged run.")
        self.assertEqual(self.replay(c).bouts.get("pavilion").status, "live")
