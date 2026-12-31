"""The Warm Ford school carries only real classes between annual calls."""

import unittest

from living_wuxia import Body, Chronicle, Person, Place, Practice
from living_wuxia.examples import reed_sky
from living_wuxia.ford_school import ASSISTANT, SKILL, SchoolYear, found_school, school_year
from living_wuxia.lifetime_scale import YEAR


class FordSchoolTests(unittest.TestCase):
    def setUp(self):
        c = self.c = reed_sky(cosmology=True)
        c.atlas.add_place("ford", Place("sky", "Warm Ford", parent="middle-reach"))
        c.people.add_person("tao", Person("Tao", homes=("ford",)), Body("Human"), place="ford")
        c.progression.establish("tao", 5, basis="A seed preserves the morning frost.")
        found_school(c, "tao")

    def step(self, year, places=6, war=False):
        c = self.c
        c.advance(YEAR)
        if war:
            c.forces.engage("tao", "watch", authority="Crown", until=c.now + 60, willing=True)
        before = c.now
        result = school_year(c, year, tutor="tao", places=places)
        self.assertEqual(c.now, before)
        self.assertEqual(c.organisations.report("reeds").direct, result.enrolled + 2)
        return result

    def test_six_full_years_then_departure_without_new_funding(self):
        self.assertEqual(self.step(1), SchoolYear(6, 0, 0, 6))
        for year in range(2, 6):
            self.assertEqual(self.step(year, 0), SchoolYear(0, 0, 0, 6))
        self.assertEqual(self.step(6, 0), SchoolYear(0, 0, 0, 6))
        self.assertEqual(self.c.organisations.report("reeds").ranks[1:3], (3, 3))
        self.c = Chronicle.loads(self.c.dumps())
        self.assertEqual(self.step(7, 0), SchoolYear(0, 6, 3, 0))
        self.assertEqual(self.step(8, 0), SchoolYear(0, 0, 0, 0))

    def test_war_and_absent_substitute_affect_intake_and_trial(self):
        self.assertEqual(self.step(1, war=True), SchoolYear(2, 0, 0, 2))
        self.assertEqual(self.c.rosters.get("reed trial 1").allocation.workers, (ASSISTANT,))
        self.assertEqual(self.step(2, 1).admitted, 1)
        for year in range(3, 6):
            self.step(year)
        self.c.people.set_practice(ASSISTANT, SKILL, Practice(True, teaching=True),
                                   reason="Su Yin is caring for her father.")
        self.assertEqual(self.step(6, war=True), SchoolYear(0, 0, 0, 21))
        self.assertEqual(self.step(7), SchoolYear(6, 2, 0, 25))

    def test_two_centuries_of_intermittent_teaching_balance_after_reload(self):
        admitted = graduated = 0
        for year in range(1, 241):
            result = self.step(year, year % 7, war=year % 4 == 0)
            admitted += result.admitted
            graduated += result.graduated
            self.assertEqual(result.enrolled, admitted - graduated)
            self.assertLessEqual(result.enrolled, 36)
            self.assertLessEqual(result.advanced, result.graduated)
        replay = Chronicle.loads(self.c.dumps())
        self.assertEqual(replay.longevity.exposure(ASSISTANT).age, 268)
        self.assertEqual(replay.organisations.history("reeds"), self.c.organisations.history("reeds"))
