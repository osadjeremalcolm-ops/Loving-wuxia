"""The player chooses their own promises. Residents remember and form separate views."""

import unittest

from living_wuxia import Chronicle, new_campaign


class NeighbourSocialTests(unittest.TestCase):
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
        self.cast = self.c.neighbours.residents(self.town.hub)
        self.courier = self.cast["courier"]

    def go(self, way, option="courier"):
        result = self.c.exploration.go(way, option=option)
        self.assertIsNone(self.c.turns.current())
        return result

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)

    def test_two_watches_need_a_gap_and_an_oath_needs_fresh_assent(self):
        c = self.c
        who = self.courier
        raw = c.dumps()
        with self.assertRaisesRegex(ValueError, "talk"):
            self.go("swear")
        self.assertEqual(raw, c.dumps())
        self.go("talk")
        self.go("lendhand")
        self.go("lendhand")
        self.assertEqual(c.social.standing(who, "player")["friendship"], "acquaintance")
        self.go("swear")
        key = c.relationships.history(who, "player")[-1].origin.removeprefix("speech/")
        self.assertEqual([a.decision for a in c.social.answers(key)], ["accept", "decline"])
        self.assertFalse(c.social.agreed(key))
        self.go("wait", "1440")
        self.go("lendhand")
        self.assertEqual(c.social.standing(who, "player")["friendship"], "friend")
        self.assertFalse(c.social.standing("player", who))
        self.assertFalse(c.social.agreed(key))
        self.go("swear")
        key = c.relationships.history(who, "player")[-1].origin.removeprefix("speech/")
        self.assertTrue(c.social.agreed(key))
        circle = self.town.prefix + "/lanterns"
        kin, = c.households.kin(circle, who)
        self.assertEqual((kin.person, kin.relative, kin.relation), ("player", who, "sworn sibling"))
        self.assertEqual(c.network.contacts("player", aspect="sworn kin", view="sibling",
                                           mutual=True), (who,))
        with self.assertRaisesRegex(ValueError, "already sworn"):
            self.go("swear")
        self.replay()
        self.go("part")
        self.assertFalse(self.c.households.kin(circle, who))
        self.assertEqual(self.c.social.standing(who, "player")["friendship"], "friend")
        self.replay()

    def test_riddles_and_free_answers_are_remembered_without_creating_a_promise(self):
        who = self.courier
        self.go("talk")
        line = self.go("rivalry")
        self.assertIn("river", line.last.statement)
        self.assertEqual(line.render().count(line.last.statement), 1)
        self.assertEqual(self.c.social.standing(who, "player")["rivalry"], "riddle rivals")
        words = "Would you accept a shadow?"
        self.c.turns.respond("my-riddle", words)
        self.replay()
        self.assertIn(words, self.go("talk").last.statement)
        self.assertNotIn(words, self.go("talk").last.statement)
        self.assertNotIn("sworn kin", self.c.social.standing(who, "player"))
        self.replay()

    def test_unspoken_opinion_does_not_unlock_a_personal_apology(self):
        from living_wuxia.neighbour_social import guide
        self.go("talk")
        before = guide(self.c, self.town, "player", self.courier)
        self.c.social.record(self.courier, "player", "friendship", "grudge",
                             reason="They were blamed for a loss at the ferry.")
        self.assertEqual(before, guide(self.c, self.town, "player", self.courier))
        self.c.scenes.pause("player", "The tide turns.", location="The quay")
        with self.assertRaisesRegex(ValueError, "outstanding insult"):
            self.go("apologise")

    def test_household_testimony_is_delayed_local_and_distinct_from_experience(self):
        elder, heir, partner = (self.cast[k] for k in ("elder", "heir", "partner"))
        self.go("homes", "")
        self.go("talk", "elder")
        self.go("mock", "elder")
        self.assertIn("straw dummy", self.go("talk", "elder").last.statement)
        self.assertEqual(self.c.social.standing(elder, "player")["friendship"], "grudge")
        self.go("wait", "54")
        self.assertFalse(self.c.social.standing(heir, "player"))
        self.replay()
        self.go("wait", "2")
        c = self.c
        incident = c.relationships.history(elder, "player")[1]
        report, = c.relationships.history(heir, "player")
        self.assertEqual((report.origin, report.witness, report.event),
                         (incident.origin, elder, "report"))
        self.assertFalse(c.known("player", report.subject))
        self.assertFalse(c.social.standing(partner, "player"))
        self.assertEqual(c.social.standing(heir, "player"), {"ward reputation": "scornful"})
        self.assertIn("sharp tongue", self.go("talk", "heir").last.statement)
        self.assertIn("heard", self.go("rivalry", "heir").last.statement)
        self.go("apologise", "elder")
        self.assertEqual(c.social.standing(elder, "player")["friendship"], "guarded")
        self.assertEqual(c.social.standing(heir, "player")["ward reputation"], "scornful")
        self.go("wait", "61")
        self.assertEqual(c.social.standing(heir, "player")["ward reputation"], "contrite")
        self.go("lendhand", "elder")
        self.go("wait", "1440")
        self.go("lendhand", "elder")
        self.assertEqual(c.social.standing(elder, "player")["friendship"], "friend")
        self.assertIn("pass", self.go("swear", "elder").last.statement)
        self.go("wait", "61")
        self.assertEqual(c.social.standing(heir, "player")["ward reputation"], "steadfast")
        self.replay()
