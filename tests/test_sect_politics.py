"""The charter's powers, funded watches and signed terms govern local conflict."""

import unittest

from living_wuxia import Chronicle, new_campaign
from living_wuxia.sect_estate import facilities, territory
from living_wuxia.sect_politics import allies, watch


def play(c, path):
    for item in path.split():
        way, _, option = item.partition(":")
        scene = c.exploration.go(way, option=option)
        if c.turns.current():
            raise AssertionError((item, scene.render()))
    return scene


class SectPoliticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c = new_campaign(origin="crown", choices=dict(people="eel", coins=100,
                         standing="merchant", training="adept"), seed=4)
        c.exploration.go("low", seed="kelp")
        play(c, "city streets bazaar terrace compound rest convene")
        cls.npc = c.dumps()
        play(c, "found:sect")
        cls.start = c.dumps()

    def setUp(self):
        self.c = Chronicle.loads(self.start)
        self.town, = self.c.urban.history()
        self.jade, self.ember, self.banner = (self.town.prefix + "/" + side
                                               for side in ("jade", "ember", "banner"))
        self.water = self.town.prefix + "/water-dispute"

    def replay(self, c):
        journal = c.dumps()
        restored = Chronicle.loads(journal)
        self.assertEqual(journal, restored.dumps())
        return restored

    def reject(self, c, action):
        journal = c.dumps()
        with self.assertRaises(ValueError):
            play(c, action)
        self.assertEqual(journal, c.dumps())

    def test_no_banner_needed_for_an_independent_levy(self):
        c = Chronicle.loads(self.npc)
        play(c, "wait:1440")
        self.assertEqual(c.diplomacy.engaged(self.water), (self.jade, self.ember))
        self.assertEqual(watch(c, self.jade), 3)
        for command in c.forces.objective(self.water).commands:
            self.assertEqual(c.forces.tally(command).ready, 3)
            self.assertEqual(c.markets.balance(command), 3)
        c = self.replay(c)
        play(c, "wait:1440 wait:1440")
        self.assertFalse(c.diplomacy.engaged(self.water))
        self.assertEqual(len(c.forces.history(self.water)), 1)
        self.assertEqual(watch(c, self.ember), 0)
        for command in c.forces.objective(self.water).commands:
            self.assertEqual(c.forces.tally(command).discharged, 3)
        self.replay(c)

    def test_mediation_prevents_a_levy_and_does_not_pledge_a_school(self):
        c = self.c
        cash = c.markets.balance(self.banner)
        play(c, "mediate")
        self.assertEqual(c.markets.balance(self.banner), cash - 5)
        treaty, = c.diplomacy.between(self.ember, self.jade)
        self.assertEqual(len(c.diplomacy.signatures(treaty)), 2)
        self.assertFalse(allies(c, self.banner))
        self.reject(c, "mediate")
        play(c, "wait:1440 wait:1440 wait:1440")
        self.assertFalse(c.diplomacy.history(self.water, self.jade))
        self.assertFalse(c.diplomacy.history(self.water, self.ember))
        self.replay(c)

    def test_lookout_can_turn_the_tide_but_cannot_conscript_its_ally(self):
        c = self.c
        play(c, "pact:jade")
        self.assertEqual(allies(c, self.banner), (self.jade,))
        self.assertEqual(allies(c, self.jade), (self.banner,))
        self.reject(c, "campaign:jade")
        self.reject(c, "pact:ember")
        play(c, "wait:1440 wait:1440")
        self.assertFalse(c.diplomacy.history(self.water, self.banner))
        self.assertNotIn("ridge", territory(c, self.ember))
        self.assertNotIn("kiln", facilities(c, self.ember))
        self.assertIn("court", territory(c, self.ember))
        self.replay(c)

    def test_armistice_has_two_seals_and_actual_reparation(self):
        c = self.c
        initial = c.markets.balance(self.ember)
        cash = c.markets.balance(self.banner)
        self.reject(c, "campaign:mine")
        play(c, "campaign:ember")
        dispute = self.ember + "/banner-dispute"
        self.assertEqual(c.diplomacy.engaged(dispute), (self.banner, self.ember))
        self.assertEqual(c.markets.balance(self.ember), initial - 3)
        self.reject(c, "parley:jade")
        self.reject(c, "campaign:jade")
        c = self.replay(c)
        play(c, "parley:ember")
        self.assertEqual(c.markets.balance(self.ember), initial)
        self.assertEqual(c.markets.balance(self.banner), cash - 6)
        treaty, = c.diplomacy.between(self.banner, self.ember)
        self.assertFalse(allies(c, self.banner))
        for party in (self.banner, self.ember):
            self.assertEqual(c.diplomacy.history(dispute, party)[-1].settled, treaty)
        self.assertFalse(c.diplomacy.engaged(dispute))
        self.reject(c, "campaign:ember")
        self.replay(c)

    def test_one_levy_and_a_recall_leave_no_duplicated_rolls(self):
        c = self.c
        play(c, "campaign:jade withdrawal:jade")
        self.assertFalse(c.diplomacy.engaged(self.jade + "/banner-dispute"))
        self.reject(c, "campaign:jade")
        self.reject(c, "sortie:jade")
        play(c, "campaign:ember sortie:ember")
        dispute = self.ember + "/banner-dispute"
        self.assertEqual(len(c.forces.history(dispute)), 1)
        self.assertFalse(c.diplomacy.engaged(dispute))
        self.reject(c, "sortie:ember")
        self.replay(c)

    def test_visitor_cannot_purchase_a_signature_from_an_empty_watch(self):
        c = self.c
        cash = c.markets.balance(self.banner)
        c.markets.pay(self.jade, "repairs", c.markets.spendable(self.jade), "Lost to flood.")
        c.scenes.pause("player", "You inspect the sluice.", location="Compound")
        self.assertIn("declines", play(c, "pact:jade").moment)
        self.assertEqual(c.markets.balance(self.banner), cash)
        self.assertFalse(allies(c, self.banner))
        self.reject(c, "campaign:jade")
        self.replay(c)


    def test_dissolution_releases_both_watches_and_the_lookout_pact(self):
        c = self.c
        play(c, "pact:jade campaign:ember")
        self.assertEqual(watch(c, self.banner), 3)
        treaty, = c.diplomacy.between(self.banner, self.jade)
        c.exploration.go("disband", option=c.institutions.get(self.banner).name)
        self.assertIsNone(c.turns.current())
        self.assertEqual(c.diplomacy.state(treaty), "ended")
        self.assertFalse(allies(c, self.jade))
        for school in (self.ember, self.banner):
            self.assertEqual(watch(c, school), 0)
        self.replay(c)

    def test_prior_commitment_and_absence_block_an_agreement(self):
        c = self.c
        due = c.intervals.next_at(self.jade + "/sluice")
        play(c, "wait:" + str(int(due - c.reading("sky") - 5)))
        self.reject(c, "pact:jade")
        c.atlas.locate(self.ember + "-master", self.town.site("inn"), reason="Going for supper.")
        c.scenes.pause("player", "One seal is missing.", location="Compound")
        self.reject(c, "pact:ember")
        self.replay(c)
