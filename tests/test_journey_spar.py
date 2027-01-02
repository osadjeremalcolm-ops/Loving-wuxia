"""The home instructor offers one lesson. Both sides spend real time and effort."""

from unittest import TestCase
from unittest.mock import patch

from living_wuxia import Chronicle, start_world


def household():
    return start_world(seed=4, blueprint=dict(age=15, people="human", site="home", stamina=15,
                       clan={"kind": "cultivation"}, sect={"kind": "disciple"}))


class JourneySparTests(TestCase):
    def test_explicit_invitation_and_withdrawal(self):
        c = household()
        self.assertNotIn("spar --option", c.exploration.guide())
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.exploration.go("spar")
        self.assertEqual(c.dumps(), before)
        key = c.exploration.offer_spar("sect")
        self.assertIn("first touch", c.scenes.resume().moment)
        self.assertIn("spar --option sect", c.exploration.guide())
        self.assertFalse(c.social.agreed(key))
        c.social.answer(key, "sect/teacher", "withdraw")
        c.scenes.pause("player", "The teacher has a visitor.", location="Home")
        self.assertNotIn("spar --option", c.exploration.guide())
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.exploration.go("spar", option="sect")
        self.assertEqual(c.dumps(), before)

    def test_competing_duties_and_multiple_invitations(self):
        c = household()
        clan = c.exploration.offer_spar("birth-clan")
        sect = c.exploration.offer_spar("sect")
        with self.assertRaises(ValueError):
            c.exploration.go("spar")
        c.forces.engage("sect/teacher", "watch", authority="guard", until=15, willing=True)
        c.scenes.pause("player", "The watch calls.", location="Home")
        self.assertIn("spar --option birth-clan", c.exploration.guide())
        self.assertNotIn("spar --option sect", c.exploration.guide())
        with self.assertRaises(ValueError):
            c.exploration.go("spar", option="sect")
        self.assertFalse(c.social.agreed(sect))
        self.assertFalse(c.social.agreed(clan))

    def test_first_miss_can_be_resumed_and_touch_closes_lesson(self):
        c = household()
        key = c.exploration.offer_spar("birth-clan")
        teacher = "birth-clan/teacher"
        before = {who: c.reserves.get(who, "stamina").amount for who in ("player", teacher)}
        with patch("living_wuxia.combat.randbelow", return_value=0):
            c.exploration.go("spar", option="birth-clan")
        self.assertTrue(c.social.agreed(key))
        self.assertFalse(c.combat.get(key).closed)
        self.assertEqual(len(c.combat.get(key).history), 1)
        self.assertGreater(c.now, 0)
        for who, amount in before.items():
            self.assertLess(c.reserves.get(who, "stamina").amount, amount)
            self.assertFalse(c.endurance.active(who))
        c = Chronicle.loads(c.dumps())
        self.assertIn("Continue with", c.exploration.guide())
        with patch("living_wuxia.combat.randbelow", return_value=19):
            c.exploration.go("spar")
        self.assertTrue(c.combat.get(key).closed)
        self.assertEqual(len(c.combat.get(key).history), 2)
        self.assertNotIn("spar --option", c.exploration.guide())
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
        with self.assertRaises(ValueError):
            c.exploration.go("spar")
