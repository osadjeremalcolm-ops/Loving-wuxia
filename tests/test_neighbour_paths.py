"""A crossing and a first wage require separate evidence from the resident's own work."""

import unittest

from living_wuxia import Chronicle, Count, Injury, new_campaign
from living_wuxia.neighbour_paths import details


class NeighbourPathsTests(unittest.TestCase):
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
        self.pupil, self.worker, self.guild, self.master = (
            self.town.prefix + "/" + k for k in ("seeker", "artisan", "bench", "foreman"))
        self.skill = self.c.institutions.get(self.guild).teaching

    def days(self, n):
        c = self.c
        c.scenes.pause("player", "Watch the tide.", location="The quay")
        for _ in range(n):
            c.exploration.go("wait", option="1440")
            self.assertIsNone(c.turns.current())
        raw = c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(raw, self.c.dumps())
        return self.c

    def test_technique_evidence_precedes_one_census_transfer(self):
        pupil, form = self.pupil, self.pupil + "/form"
        roll = self.town.hub + "/residents"
        initial = self.c.practitioners.current(roll)
        self.assertIsNone(self.c.martial.mastery(pupil, form))
        c = self.days(3)
        self.assertEqual([e.level for e in c.martial.evidence(pupil, form)], ["Novice", "Familiar"])
        self.assertEqual(c.training.get(pupil + "/practice").spent, 90)
        self.assertEqual(c.progression.get(pupil).rank, 0)
        self.assertEqual(c.practitioners.current(roll).at(1), initial.at(1))
        c = self.days(4)
        self.assertEqual(c.progression.get(pupil).rank, 1)
        self.assertIn(c.martial.teaching(form).art.name, c.progression.available(pupil))
        self.assertEqual(len(c.progression.results(pupil)), 1)
        self.assertEqual(c.practitioners.current(roll).at(1), initial.at(1) + Count(1))
        self.assertEqual(c.practitioners.current(roll).others, initial.others - Count(1))
        self.assertIsNone(c.intervals.next_at(pupil + "/crossing"))
        self.assertIn("Body Tempering", details(c, self.town, pupil)[0])
        self.assertFalse(c.known("player", "crossing/" + pupil + "/practice"))

    def test_an_injury_delays_the_evidence_instead_of_awarding_time_credit(self):
        hurt = Injury("Side", "Bruising", "Fall", "Pain under load", "Strain", "Rest",
                      "After sleep", blocked=("practice",))
        self.c.endurance.injure(self.pupil, "strain", hurt, evidence="Unable to brace.")
        c = self.days(2)
        self.assertFalse(c.martial.evidence(self.pupil, self.pupil + "/form"))
        self.assertEqual(c.training.get(self.pupil + "/practice").spent, 0)
        self.assertTrue(c.personality.memory(self.pupil, "Control the movement", "setback"))
        c.endurance.reassess(self.pupil, "strain", None, evidence="Cleared to resume.")
        self.assertEqual(self.days(3).progression.get(self.pupil).rank, 0)
        self.assertEqual(self.days(2).progression.get(self.pupil).rank, 1)

    def test_only_witnessed_work_wins_a_share_of_the_existing_orders(self):
        a, guild = self.worker, self.guild
        cash = self.c.markets.balance(guild)
        wages = self.c.markets.balance(a)
        c = self.days(3)
        self.assertIn(a, c.institutions.members(guild, "apprentice"))
        self.assertFalse(c.institutions.has(guild, a, "take orders"))
        c = self.days(1)
        self.assertNotIn(a, c.institutions.members(guild, "apprentice"))
        self.assertTrue(c.institutions.has(guild, a, "take orders"))
        self.assertIn(a, c.people.specialists(self.skill, among=(a,)))
        self.assertEqual(c.markets.balance(a), wages)
        self.assertIn("Journeyman", details(c, self.town, a)[0])
        c = self.days(3)
        records = [c.professions.get(k) for k in c.professions.portfolio(a, self.skill)]
        self.assertEqual([r.lesson.mode for r in records],
                         ["observed", "assisted", "independent", "independent"])
        self.assertTrue(all(r.witnesses == (self.master,) for r in records))
        self.assertEqual(c.training.get(guild + "/" + a).spent, 150)
        self.assertEqual(c.markets.balance(guild), cash - 8)
        self.assertEqual(c.markets.balance(a), wages + 8)
        self.assertIsNone(c.intervals.next_at(a + "/order"))

    def test_absent_instructor_and_empty_purse_have_distinct_consequences(self):
        c = self.c
        c.atlas.locate(self.master, self.town.site("quay"), reason="Inspect a delivery.")
        c.markets.pay(self.guild, "shipper", c.markets.spendable(self.guild), "Materials.")
        c = self.days(1)
        self.assertFalse(c.institutions.roles(self.guild, self.worker))
        c.atlas.locate(self.master, self.town.site("guild"), reason="Resume teaching.")
        c = self.days(5)
        self.assertIn(self.worker, c.institutions.members(self.guild, "journeyman"))
        self.assertEqual(len(c.professions.portfolio(self.worker, self.skill)), 3)
        self.assertTrue(c.personality.memory(self.worker, "Earn a first paid order", "setback"))
        c.markets.pay("shipper", self.guild, 8, "Refund on unused materials.")
        c = self.days(1)
        self.assertEqual(len(c.professions.portfolio(self.worker, self.skill)), 4)
        self.assertEqual(c.markets.balance(self.guild), 0)
