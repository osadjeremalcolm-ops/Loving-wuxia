"""Scale VIII. A military estimate alone can neither protect a bank nor spend qi."""

from fractions import Fraction
import json
import unittest

from living_wuxia import (Body, Census, Change, Chronicle, Command, Count, Injury,
                          Objective, Person, Place, Reserve, Standing)
from living_wuxia.musters import (FORMATIONS, KINGDOM_ARMY, MILITARY_RATES, ArmyRoll,
                                  formation, invoke_formation, military, military_roll)


class ArmyTests(unittest.TestCase):
    def test_disjoint_kingdom_strength_and_exact_upper_ranks(self):
        plan = military(30_000_000, "example")
        self.assertEqual(plan.standing, Count(KINGDOM_ARMY.total))
        self.assertEqual(plan.reserves, Count(450_000))
        self.assertEqual(plan.total, Count(600_000))
        self.assertEqual(KINGDOM_ARMY.conventional, 120_000)
        self.assertEqual(KINGDOM_ARMY.cultivators, 30_000)
        self.assertEqual(KINGDOM_ARMY.ranks, (22_000, 6_000, 1_700, 270, 27, 3) + (0,) * 24)
        self.assertEqual(KINGDOM_ARMY.at_least("Inner Seed"), 30)
        self.assertEqual(KINGDOM_ARMY.groups(3, minimum=6), 1)
        self.assertEqual(KINGDOM_ARMY.groups(3, minimum=7), 0)
        self.assertEqual([s.participants for s in FORMATIONS[:4]],
                         [Count(3, 12), Count(10, 50), Count(50, 500), Count(500, 5000)])
        self.assertTrue(all(s.participants is None for s in FORMATIONS[4:]))

    def test_rates_bounds_and_huge_surveys(self):
        for name, a, b, d, e in (("typical", 3, 10, 10, 30), ("commercial", 1, 3, 5, 10),
                                 ("agricultural", 3, 7, 10, 20),
                                 ("expansionist", 7, 15, 20, 40),
                                 ("militarised", 10, 30, 30, 70),
                                 ("frontier", 20, 50, 50, 150)):
            self.assertIn(name, MILITARY_RATES)
            roll = military(Count(1_000, 2_000), name)
            self.assertEqual((roll.standing, roll.reserves), (Count(a, 2 * b), Count(d, 2 * e)))
            self.assertEqual(roll.total, Count(a + d, 2 * (b + e)))
        self.assertEqual(military(1).total, Count(0, 1))
        self.assertEqual(military(0).total, Count(0))
        self.assertEqual(military(10**25 + 1, "example").total,
                         Count(2 * 10**23, 2 * 10**23 + 1))

    def test_changes_in_residence_do_not_enlist_visitors(self):
        c = Chronicle()
        c.add_world("sky")
        c.atlas.add_place("bank", Place("sky", "East bank"))
        c.censuses.record("valley", "bank", Census(10_000, absent=10), boundary="Valley",
                          meaning="Usual residents", source="Home roll")
        c.population.link("valley", source="The valley court")
        self.assertEqual(military_roll(c, "valley", "example").standing, Count(50))
        c.censuses.project("valley", Change(settled=2_000, day_visitors=5_000),
                           source="New tenant households")
        before = c.dumps()
        self.assertEqual(military_roll(c, "valley", "example").standing, Count(60))
        self.assertEqual(before, c.dumps())

    def test_no_fractional_posts_or_impossible_ranks(self):
        for n in (True, -2, Fraction(1, 2), 1.5):
            with self.assertRaises((TypeError, ValueError)):
                military(n)
            with self.assertRaises(ValueError):
                ArmyRoll(40, (n,))
        with self.assertRaises(ValueError):
            ArmyRoll(1, [0] * 31)
        with self.assertRaises(ValueError):
            KINGDOM_ARMY.groups(0)
        with self.assertRaises(ValueError):
            KINGDOM_ARMY.at_least(0)


def watch():
    c = Chronicle()
    c.add_world("sky", 3)
    c.atlas.add_place("ford", Place("sky", "The last ford"))
    c.atlas.add_place("inn", Place("sky", "The inn"))
    for name in ("north", "south"):
        c.forces.commission(name, Command("Yan", "Hold the bank", "One tide", "At the bell",
                                          "Flood", "Ferries"), promised=20_000)
    c.forces.muster("north", ("red", "blue", "boat"), "ford", reason="First watch")
    c.forces.muster("south", ("green", "rope"), "ford", reason="Relief")
    c.forces.ask("bank", Objective("ford", "Can the ferry land?", ("north", "south"),
                                  "Keep the crossing open."))
    for person in ("qin", "lin", "wen"):
        c.people.add_person(person, Person(person), Body("Human"), place="ford")
        c.progression.establish(person, 2, basis="Boat practice", functions=("braid",))
        c.reserves.set(person, "qi", Reserve(5, 5, 3), reason="Fresh watch")
        c.forces.engage(person, "braid", authority="Yan", until=30, willing=True, recovery=5)
    return c


class FormationTests(unittest.TestCase):
    def setUp(self):
        self.c = watch()
        self.people = {"red": "qin", "blue": "lin", "green": "wen"}
        self.action = dict(needed=3, function="braid", until=30, minimum=2,
                           costs={"qi": Fraction(3, 2)})

    def plan(self, **options):
        return formation(self.c, "bank", self.people, **{**self.action, **options})

    def commit(self, **options):
        return invoke_formation(self.c, "bank", self.people, answer="The rope held.",
                                reason="All three twisted the flood into a line.",
                                consequence="The villagers cross.", **{**self.action, **options})

    def reject(self, **options):
        before = self.c.dumps()
        with self.assertRaises(ValueError):
            self.commit(**options)
        self.assertEqual(self.c.dumps(), before)

    def test_shared_feasibility_does_not_add_people_or_guarantee_success(self):
        c = self.c
        before = c.dumps()
        report = self.plan()
        self.assertEqual((report.present, report.available, report.shortfall), (5, 5, 0))
        self.assertEqual(report.ready, ("qin", "lin", "wen"))
        self.assertEqual(c.forces.history("bank"), ())
        self.assertEqual(c.dumps(), before)
        turn = self.commit()
        saved = Chronicle.loads(c.dumps())
        self.assertEqual(saved.dumps(), c.dumps())
        self.assertEqual(saved.forces.history("bank"), (turn,))
        self.assertEqual(saved.now, 0)
        for person in self.people.values():
            self.assertEqual(saved.reserves.get(person, "qi").amount, Fraction(7, 2))
        self.assertEqual(saved.known("qin"), ())

    def test_replay_requires_the_actual_people_and_roll_marks(self):
        self.commit()
        self.people.clear()
        data = json.loads(self.c.dumps())
        self.assertEqual(data["format"], "lw-25")
        self.assertEqual(Chronicle.loads(self.c.dumps()).dumps(), self.c.dumps())
        record = data["events"][-1]
        self.assertEqual(record[:2], ["organisation", "formation"])
        record[3]["absent"] = record[3].pop("green")
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_a_single_champion_still_has_to_be_on_the_field(self):
        self.people = {"red": "qin"}
        self.assertEqual(self.plan(needed=1).shortfall, 0)
        self.assertEqual(self.plan().shortfall, 2)
        self.c.atlas.locate("qin", "inn", reason="Carried to shelter")
        self.assertEqual(self.plan(needed=1).shortfall, 1)
        self.reject(needed=1)

    def test_roll_changes_and_injury_block_reliance(self):
        c = self.c
        c.forces.account("north", ["red"], Standing("present", "ford", unavailable="Eating"),
                         evidence="Off watch")
        c.forces.account("north", ["blue"], Standing("missing"), evidence="Lost sight")
        c.endurance.injure("wen", "arm", Injury("Arm", "Blood", "Fall", "Lost grip", "Shock",
                                               "Bind", "Dawn", blocked=("braid",)), evidence="Fall")
        result = self.plan()
        self.assertEqual((result.present, result.available, result.shortfall), (4, 3, 3))
        self.reject()

    def test_actual_commitment_function_and_expiry(self):
        c = self.c
        self.reject(function="signal")
        self.reject(until=31)
        c.progression.change("lin", "damage", basis="Broken arm", reason="Crush", functions=())
        c.progression.influence("lesson", "lin", "aid", ("braid",), source="Master", duration=10)
        self.assertEqual(self.plan(until=10).shortfall, 0)
        self.assertEqual(self.plan(until=11).shortfall, 1)
        c.forces.release("qin", by="Yan", reason="Released")
        self.assertEqual(self.plan(until=10).shortfall, 1)
        c.progression.influence("curse", "wen", "seal", ("braid",), source="Enemy")
        self.assertEqual(self.plan(until=10).shortfall, 2)
        self.reject()
        c.advance(30)
        self.assertEqual(self.plan(until=31).shortfall, 3)

    def test_no_partial_charges_or_duplicate_person(self):
        c = self.c
        self.reject(costs={})
        self.reject(costs={"qi": 4})
        self.reject(needed=2)
        self.reject(minimum=3)
        self.reject(costs={"unknown": 1})
        self.reject(until=0)
        self.reject(needed=True)
        self.people["green"] = "qin"
        self.reject()
        self.people["green"] = "wen"
        c.reserves.spend("wen", {"qi": 3}, reason="First throw")
        c.reserves.spend("wen", {"qi": 2}, reason="Second throw")
        self.assertEqual(self.plan().ready, ("qin", "lin"))
        self.reject()
