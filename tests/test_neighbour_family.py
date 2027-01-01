"""A pair of correspondents and a living parent make separate decisions."""

from dataclasses import replace
import unittest

from living_wuxia import Chronicle, new_campaign
from living_wuxia.neighbour_family import details


class NeighbourFamilyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c = new_campaign(origin="crown", choices=dict(people="eel", coins=100,
                         standing="merchant", training="adept"), seed=4)
        c.exploration.go("low", seed="kelp")
        for way in ("city", "streets", "meet"):
            c.exploration.go(way)
        cls.start = c.dumps()

    def setUp(self):
        self.c = Chronicle.loads(self.start)
        self.town, = self.c.urban.history()
        self.elder, self.heir, self.partner, self.house = (
            self.town.prefix + "/" + role for role in ("elder", "heir", "partner", "family"))
        self.match = f"activity/{self.house}/proposal/1"

    def prefer(self, priority):
        profile = self.c.personality.profiles(self.partner)[-1].temperament
        order = (priority, *(k for k in profile.priorities if k != priority))
        self.c.personality.set(self.partner, replace(profile, priorities=order),
                               reason="A personal decision after the last letters arrived.")

    def days(self, n):
        c = self.c
        c.scenes.pause("player", "You watch the river.", location="The quay")
        for _ in range(n):
            c.exploration.go("wait", option="1440")
            self.assertIsNone(c.turns.current())
        raw = c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(raw, self.c.dumps())
        return self.c

    def test_living_parent_passes_only_the_seal_and_marriage_is_separate(self):
        c = self.c
        self.assertEqual(c.lineages.descendants(self.elder), {self.heir: 1})
        self.assertFalse(c.lineages.descent(self.heir).born)
        self.assertEqual(c.households.holder(self.house, "register"), self.elder)
        c = self.days(3)
        for a, b in ((self.heir, self.partner), (self.partner, self.heir)):
            self.assertEqual(c.social.standing(a, b)["courtship"], "courting")
        self.assertTrue(c.social.agreed(self.match))
        self.assertIsNone(c.households.match(self.match).celebrated)
        self.assertEqual(c.households.holder(self.house, "register"), self.elder)
        self.assertFalse(details(c, self.town, self.partner))
        c = self.days(2)
        self.assertIsNotNone(c.households.match(self.match).celebrated)
        self.assertEqual(c.households.holder(self.house, "register"), self.heir)
        self.assertEqual(c.households.holder(self.house, "treasury"), self.elder)
        self.assertFalse(c.households.kin(self.house, self.partner))
        self.assertFalse(c.known("player", "family/" + self.match))
        self.assertIn("spouse", " ".join(details(c, self.town, self.heir)))
        c.households.dissolve(self.match, cause="The pair have chosen separate paths.")
        self.assertIn("ended", " ".join(details(c, self.town, self.partner)))
        self.assertEqual(c.households.holder(self.house, "register"), self.heir)

    def test_priority_change_after_the_offer_can_refuse_without_blocking_succession(self):
        c = self.days(2)
        self.assertEqual(len(c.social.answers(self.match)), 1)
        self.prefer("independence")
        c = self.days(3)
        self.assertEqual(c.social.answers(self.match)[-1].decision, "decline")
        self.assertIsNone(c.households.match(self.match).celebrated)
        self.assertFalse(c.simulation.history(self.house + "/lamps"))
        self.assertEqual(c.households.holder(self.house, "register"), self.heir)

    def test_withdrawal_stops_the_ceremony_and_a_new_ruling_invalidates_a_pending_petition(self):
        c = self.days(3)
        c.social.answer(self.match, self.partner, "withdraw")
        c.households.divide(self.house, {"register": None}, evidence="The name seal was lost.")
        c = self.days(2)
        self.assertIsNone(c.households.match(self.match).celebrated)
        self.assertIsNone(c.households.holder(self.house, "register"))
        self.assertTrue(c.background.history(self.house + "/lamps")[-1].stalled)
        self.assertIsNone(c.background.history(self.house + "/ruling")[-1].choice.action)

    def test_lost_trust_prevents_the_proposal(self):
        self.c.social.record(self.partner, self.heir, "discretion", "distrusted",
                             reason="A broken seal.")
        c = self.days(3)
        reply = c.background.history(self.house + "/reply")[0].choice.action
        self.assertEqual(reply.decision, "decline")
        self.assertFalse(c.simulation.history(self.house + "/proposal"))
        self.assertNotIn("courtship", c.social.standing(self.heir, self.partner))

    def test_an_unpaid_claim_holds_the_seal_but_does_not_stop_the_lamps(self):
        c = self.days(3)
        c.households.owe("bindery", self.house, self.partner, 8, unit="copper",
                         terms="Bind the crew lists.", evidence="Eight lots of thread.")
        c = self.days(2)
        self.assertIsNotNone(c.households.match(self.match).celebrated)
        self.assertEqual(c.households.holder(self.house, "register"), self.elder)
        self.assertEqual(c.households.unpaid(self.house), ("bindery",))
