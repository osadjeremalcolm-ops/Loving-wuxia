"""The yard offers access to a lesson. The three participants remain independent."""

import unittest

from living_wuxia import Chronicle
from living_wuxia.seven_poles import seven_poles


class SevenPolesTests(unittest.TestCase):
    def setUp(self):
        self.c = seven_poles()

    def test_five_circles_on_the_same_morning(self):
        c = self.c
        self.assertEqual(c.reading("sky"), 540)
        for group, who in (("poles", "shen"), ("lantern", "suyin"), ("snow", "jin"),
                           ("straw", "tao"), ("pursuit", "pei")):
            self.assertTrue(c.people.community(group).sustenance)
            self.assertIn(group, c.people.person(who).communities)
            self.assertIn(who, c.people.present("willowwake"))
        self.assertIn("tao", c.people.residents("white-ox"))
        self.assertEqual(c.culture.circle("poles", "practice judge"), {"shen"})
        self.assertTrue(c.known("pei", "order"))
        self.assertFalse(c.known("guest", "order"))
        self.assertFalse(c.services.quote("petition").possible)
        self.assertTrue(c.services.quote("lesson").possible)
        c.advance(180)
        self.assertFalse(c.services.quote("lesson").possible)
        c.advance(60)
        self.assertTrue(c.services.quote("petition").possible)
        self.assertTrue(c.calendar.active("festival"))
        self.assertFalse(c.calendar.active("festival", 2 * 1440 + 18 * 60))

    def test_an_introduction_is_scoped_and_the_tray_carrier_can_decline(self):
        c = Chronicle.loads(self.c.dumps())
        self.assertEqual(c.dumps(), self.c.dumps())
        self.assertEqual(c.letters.recipients("introduction"), {"shen"})
        record, = c.martial.recognition("poles", "guest", "morning lesson")
        self.assertTrue(record.accepted)
        self.assertEqual(record.sponsor, "tao")
        self.assertFalse(c.martial.recognised("poles", "membership"))
        self.assertFalse(c.people.person("guest").communities)
        offer = c.bouts.get("deck")
        self.assertEqual((offer.status, offer.exchanges), ("offered", ()))
        self.assertEqual([a.source for a in c.known("guest", "deck")], ["Lin", "Tao"])
        answers = c.social.answers(offer.proposal)
        self.assertEqual([(a.person, a.decision) for a in answers],
                         [("lin", "accept"), ("tao", "undecided")])
        c.bouts.answer("deck", "guest", "accept")
        c.bouts.answer("deck", "tao", "decline")
        saved = c.dumps()
        with self.assertRaises(ValueError):
            c.bouts.start("deck", position="Both pupils at the line")
        self.assertEqual(saved, c.dumps())
        self.assertTrue(c.services.quote("lesson").possible)

    def test_a_live_exchange_stays_in_place_until_resolved(self):
        c = self.c
        for who in ("tao", "guest"):
            c.bouts.answer("deck", who, "accept")
        c.bouts.start("deck", position="Tao waits on the near side.")
        c.advance(1)
        bind = c.bouts.exchange("deck", "move", "Lin turns the near hand over.",
                                position="The cloth poles bind. Tao sees a gap by the drum.",
                                witnesses=("suyin",))
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(restored.bouts.get("deck"), bind)
        self.assertEqual(bind.exchanges[0].when, 541)
        self.assertIsNone(bind.winner)
        self.assertFalse(restored.known("suyin", "deck"))
        restored.bouts.answer("deck", "tao", "withdraw")
        with self.assertRaises(ValueError):
            restored.bouts.exchange("deck", "move", "Tao advances.")
        restored.bouts.exchange("deck", "stop", "Tao sets the tray down.")
        self.assertIsNone(restored.bouts.get("deck").winner)
        self.assertEqual(c.bouts.get("deck").status, "live")

    def test_one_signal_two_practices_and_an_untrained_visitor(self):
        m = self.c.martial
        self.assertEqual(m.lineage("lift"), ("staff", "lift"))
        self.assertEqual(m.lineage("turn"), ("staff", "turn"))
        self.assertEqual(m.mastery("lin", "turn"), "Skilled")
        self.assertIsNone(m.mastery("lin", "lift"))
        self.assertEqual(m.evidence("lin", "lift")[0].witnesses, ("shen",))
        self.assertIsNone(m.mastery("guest", "staff"))
        supports = ("cloth pole", "room at the ribs")
        self.assertTrue(m.assess("lin", "turn", conditions=supports).possible)
        self.assertFalse(m.assess("lin", "lift", conditions=supports).possible)
        self.assertEqual(m.assess("shen", "lift", conditions=("cloth pole",)).level, "Expert")

    def test_the_patient_can_walk_to_the_pharmacy(self):
        c = self.c
        self.assertFalse(c.people.responders("care", "yard"))
        walk = c.atlas.plan("yard", "pharmacy", actor="guest")
        self.assertEqual(walk.arrival, 548)
        for leg in walk.legs:
            c.atlas.travel("guest", leg)
        self.assertEqual(c.people.present("pharmacy"), {"guest", "jin"})
        self.assertEqual(c.services.quote("tea", 2).total, 4)
        self.assertFalse(c.known("guest", "custom/second-door"))
        c.culture.learn("guest", "second-door", "Jin", "No fighting past that door.")
        self.assertTrue(c.known("guest", "custom/second-door"))
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())
