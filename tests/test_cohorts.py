"""Scale V. Creation draws, local comparisons and the keeper's evidence."""

from fractions import Fraction as F
import unittest

from living_wuxia import Body, Chronicle, Person, Place, ROOT_GRADES, SpiritRoot
from living_wuxia.cohorts import BLOODLINE, CONSTITUTIONS, GENERATIONS, ROOTS, TALENT, Cohort


class CohortTests(unittest.TestCase):
    def test_root_counts_are_cumulative_and_retain_rare_tickets(self):
        projected = ROOTS.project(120_000_000_000_000)
        self.assertEqual(tuple(projected), ROOT_GRADES)
        self.assertEqual(tuple(projected.values()), (
            120_000_000_000_000, 72_000_000_000_000, 24_000_000_000_000,
            1_200_000_000_000, 24_000_000_000, 240_000_000, 2_400_000,
            24_000, 240, 6))
        self.assertEqual(ROOTS.project(360)["Earth"], F(9, 125))
        self.assertEqual(ROOTS.weights()[-2:], (("Immortal", 39), ("Primordial", 1)))

    def test_family_and_constitution_exceptions_stay_individual(self):
        self.assertEqual(tuple(BLOODLINE.project(10_000_000).values()),
                         (10_000_000, 2_000_000, 200_000, 10_000, 500, 5))
        self.assertEqual(tuple(CONSTITUTIONS.project(100_000_000_000_000).values()),
                         (10**14, 10**12, 10**11, 10**10, 10**8, 10**6, 10**4, 100, 1))
        self.assertEqual(tuple(TALENT.project(100_000_000_000_000).values()),
                         (10**14, 25 * 10**12, 10**13, 10**12, 10**11, 10**10,
                          10**9, 10**8, 10**7, 10**6, 10**4, 100, 1))

    def test_every_grade_is_counted_once_in_the_draw(self):
        for group in (ROOTS, TALENT, CONSTITUTIONS, BLOODLINE):
            weights = group.weights()
            total = sum(n for _, n in weights)
            projection = group.project(total)
            at_least = 0
            for grade, n in reversed(weights):
                self.assertGreater(n, 0)
                self.assertIs(type(n), int)
                at_least += n
                self.assertEqual(projection[grade], at_least)

    def test_generation_only_affects_the_chosen_tail(self):
        ordinary = TALENT.project(10_000)
        changed = TALENT.project(10_000, generation="golden", threshold="Genius", factor=5)
        self.assertEqual((changed["Genius"], changed["Great genius"]), (5, F(1, 2)))
        self.assertEqual(changed["Exceptional talent"], ordinary["Exceptional talent"])
        self.assertEqual(TALENT.project(10_000), ordinary)
        self.assertNotIn("Exceptional talent", dict(TALENT.weights(
            generation="golden", threshold="Genius", factor=10)))
        for era, bounds in GENERATIONS.items():
            for factor in bounds:
                context = dict(generation=era, threshold="Continental genius", factor=factor)
                bins = dict(TALENT.weights(**context))
                self.assertEqual(TALENT.project(10**10, **context)["Continental genius"], factor)
                self.assertTrue(all(n > 0 for n in bins.values()))
                self.assertEqual(F(bins["Era-defining genius"], sum(bins.values())),
                                 F(1, 10**14) * factor)

    def test_absence_in_a_local_table_survives_a_golden_generation(self):
        local = Cohort("Bellmakers in one family",
                       (("Ancestry", 1), ("Bell sense", F(1, 8)), ("Silent hearing", 0)))
        bins = local.weights(generation="golden", threshold="Bell sense", factor=3)
        self.assertEqual(bins, (("Ancestry", 5), ("Bell sense", 3)))
        self.assertEqual(local.project(8)["Silent hearing"], 0)

    def test_invalid_cohort_or_generation_leaves_no_draw(self):
        for rows in ((), (("A", F(1, 2)),), (("A", 1), (" A", 1)),
                     (("A", 1), ("B", F(1, 3)), ("C", F(1, 2)))):
            with self.assertRaises(ValueError):
                Cohort("Bad data", rows)
        c = Chronicle()
        c.lives.begin("yun", "School", concept="A first lesson")
        saved = c.dumps()
        for era, grade, factor in (
            ("golden", "Genius", 2), ("golden", None, 5), ("ordinary", "Genius", True),
            ("golden", "Typical or below", 3), ("golden", "Unknown", 3),
            ("great golden", "Genius", 30), ("ordinary", "Genius", 1.0),
            ("exceptional convergence", "Genius", 1),
        ):
            with self.assertRaises((TypeError, ValueError)):
                TALENT.weigh(c.lives, "yun", field="Sword", pool="New students",
                             generation=era, threshold=grade, factor=factor)
            self.assertEqual(c.dumps(), saved)
        with self.assertRaises(ValueError):
            ROOTS.project(-1)

    def test_real_creation_uses_saved_bins_and_discloses_nothing_by_default(self):
        c = Chronicle()
        c.add_world("sky")
        c.atlas.add_place("loft", Place("sky", "Silk loft"))
        c.lives.begin("lin", "Island cultivators", concept="Winder of singing silk")
        roots = ROOTS.weigh(c.lives, "lin", field="Root Quality", pool="Island cultivators")
        grade = c.lives.draw("lin", "Root Quality", ticket=roots.total).value
        self.assertEqual(grade, "Primordial")
        c.lives.enter("lin", Person("Lin"), Body("Human"), place="loft", reason="First shift")
        self.assertEqual(c.roots.history("lin"), ())
        c.roots.set_root("lin", SpiritRoot(("Sound",), grade, "Coarse", "A ringing cord"),
                         cause="The keeper resolved the first echo")
        saved = c.dumps()
        c = Chronicle.loads(saved)
        self.assertEqual(c.dumps(), saved)
        self.assertEqual(c.lives.table("lin", "Root Quality"), roots)
        self.assertEqual(c.roots.root("lin").grade, grade)
        self.assertFalse(c.known("lin"))
        self.assertFalse(c.lives.lines("lin"))
        with self.assertRaises(KeyError):
            c.progression.get("lin")
        with self.assertRaises(ValueError):
            TALENT.weigh(c.lives, "lin", field="Song", pool="All winders")

    def test_reroll_only_retires_affected_fields(self):
        c = Chronicle()
        c.lives.begin("lin", "Boathouse apprentices", concept="A pole maker")
        c.lives.weigh("lin", "School", (("East", 1), ("West", 1)), basis="Two offers")
        c.lives.draw("lin", "School", ticket=1)
        table = TALENT.weigh(c.lives, "lin", field="Ferrywork", generation="golden",
                             threshold="Genius", factor=5, depends=("School",),
                             pool="East ferry apprentices aged 13 to 16 after one year")
        self.assertIn("Genius or higher ×5", table.basis)
        self.assertIn("East ferry", table.basis)
        self.assertIsNone(table.census)
        other = TALENT.weigh(c.lives, "lin", field="Painting", pool="Young sign painters")
        self.assertNotEqual(other.weights, table.weights)
        c = Chronicle.loads(c.dumps())
        c.lives.draw("lin", "Painting", ticket=1)
        ticket = table.total - table.total // 2000 + 1
        self.assertEqual(c.lives.draw("lin", "Ferrywork", ticket=ticket).value, "Genius")
        revision = c.lives.draw("lin", "School", ticket=2, reroll="The player asked")
        self.assertEqual(revision.invalidated, ("Ferrywork",))
        self.assertEqual(c.lives.current("lin"), {"School": "West", "Painting": "Typical or below"})
        self.assertEqual(Chronicle.loads(c.dumps()).lives.history("lin"), c.lives.history("lin"))
