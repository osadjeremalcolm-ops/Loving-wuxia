"""Scale VIII. Comparisons preserve the scope of each roll."""

from fractions import Fraction as F
import unittest

from living_wuxia.census import Count
from living_wuxia.examples import reed_sky
from living_wuxia.institutions import STANDINGS
from living_wuxia.organisation_scale import (
    AFFILIATIONS, KINGDOM_AFFILIATIONS, KINGDOM_CULTIVATORS, KINGDOM_THRESHOLDS,
    ORGANISATIONS, SECT_ROLLS, SECT_SCALES, WILLOWWAKE_PRESENCE, SectRoll,
    organisation_bands, primary_affiliations, sect_bands, sect_estimate, sect_scale,
)
from living_wuxia.realm_map import LONG_LOOM, REED_SKY


class OrganisationScaleTests(unittest.TestCase):
    def test_ten_standings_and_overlapping_comparisons(self):
        self.assertEqual(tuple(s.standing for s in SECT_SCALES), STANDINGS)
        for s in SECT_SCALES:
            self.assertIs(sect_scale(s.standing), s)
            self.assertTrue(s.reach)
            if s.members is not None:
                self.assertLessEqual(s.members.low, s.mean_members)
                self.assertLessEqual(s.mean_members, s.members.high)
                for edge in s.experts:
                    self.assertIn(s.standing, sect_bands(s.mean_members, strongest=edge))
        self.assertEqual(sect_scale("Mortal Sect").hq_km2, (F(1, 1000), 1))
        self.assertEqual(sect_scale("Minor Sect").hq_km2, (F(1, 10), 20))
        self.assertEqual(sect_scale("Great Sect").territory_km2, (10_000, 1_000_000))
        self.assertEqual(sect_bands(15_000, strongest="Inner World Expansion"), ("Great Sect",))
        self.assertEqual(sect_bands(Count(300, 500)), STANDINGS[:3])
        self.assertEqual(sect_bands(300, strongest=0), ("Mortal Sect",))
        self.assertEqual(sect_bands(100_000, strongest=10), STANDINGS[4:7])
        self.assertEqual(sect_bands(10**12, strongest=16), ("Immortal Sect",))
        self.assertEqual(sect_bands(10**12, strongest=17), ())
        self.assertIsNone(sect_scale("Transcendent Sect").members)
        for rank in range(21, 31):
            self.assertEqual(sect_bands(20_000, strongest=rank), ())
        for rank in (-1, False, 1.5, 31, "7"):
            with self.assertRaises(ValueError):
                sect_bands(20_000, strongest=rank)
        with self.assertRaises(ValueError):
            sect_scale("Sect")

    def test_exact_totals_and_unrounded_shares(self):
        sky, loom, kingdom = (SECT_ROLLS[k] for k in ("reed-sky", "long-loom", "kingdom"))
        self.assertEqual((sky.sects, sky.direct), (73_324_127_572, 15_450_520_000_000))
        self.assertEqual((loom.sects, loom.direct), (21_997_238, 4_634_600_000))
        self.assertEqual((sky.cultivators, loom.cultivators), (sum(REED_SKY), sum(LONG_LOOM)))
        self.assertEqual((sky.primary, loom.primary), (9_360_000_000_000, 2_808_000_000))
        self.assertEqual(sky.share, F(39, 500))
        self.assertEqual(loom.share, sky.share)
        self.assertEqual((kingdom.sects, kingdom.direct, kingdom.primary), (2444, 500_000, 300_000))
        self.assertEqual(kingdom.share, F(1, 10))
        self.assertEqual(kingdom.non_primary, 2_700_000)
        self.assertEqual(kingdom.primary, sum(KINGDOM_CULTIVATORS))
        self.assertEqual(kingdom.counts[:4], (2000, 400, 40, 4))
        self.assertEqual(sky.counts[-5:], (120_000, 7200, 360, 12, 0))
        self.assertEqual(loom.counts[-5:], (36, 2, 0, 0, 0))

    def test_invalid_models_cannot_duplicate_people(self):
        self.assertIsNone(SectRoll((0,) * 10, 0, 0).share)
        for counts, people, primary in (
            ((0,) * 9, 0, 0), ((0,) * 10, 2, 1), ((1,) * 10, 100, 0),
            ((1,) + (0,) * 9, 100, 81), ((1,) + (0,) * 9, 40, 41),
        ):
            with self.assertRaises(ValueError):
                SectRoll(counts, people, primary)

    def test_realm_thresholds_and_primary_affiliations_share_one_denominator(self):
        self.assertEqual(tuple(KINGDOM_AFFILIATIONS), tuple(AFFILIATIONS))
        self.assertEqual(KINGDOM_THRESHOLDS, (1, 4, 5, 6, 7, 8))
        self.assertEqual(tuple(map(sum, zip(*KINGDOM_AFFILIATIONS.values()))),
                         (3_000_000, 15_000, 1500, 150, 30, 6))
        for key, counts in KINGDOM_AFFILIATIONS.items():
            self.assertEqual(counts[0], 30_000 * AFFILIATIONS[key])
            self.assertEqual(counts, tuple(sorted(counts, reverse=True)))
        c = reed_sky(cosmology=True)
        before = c.dumps()
        for key in ("reed-sky", "long-loom"):
            known = SECT_ROLLS[key]
            roll = c.practitioners.current(key)
            projection = sect_estimate(roll, model=key)
            self.assertEqual(projection.primary, (known.primary,) * 2)
            self.assertEqual(projection.direct, (known.direct,) * 2)
            self.assertEqual(projection.sects, (known.sects,) * 2)
            self.assertEqual(projection.counts, tuple((n, n) for n in known.counts))
            shares = primary_affiliations(roll)
            self.assertEqual(sum(shares.values()), known.cultivators)
            self.assertEqual(shares["Cultivation and martial sects"], known.cultivators // 10)
            self.assertLess(known.primary, shares["Cultivation and martial sects"])
        self.assertEqual(c.dumps(), before)

    def test_small_and_uncertain_census_preserve_whole_people_or_expectations(self):
        c = reed_sky(cosmology=True)
        town = c.practitioners.current("willowwake")
        self.assertEqual(sum(primary_affiliations(town).values()), 360)
        self.assertEqual(sect_estimate(town).primary, (F(702, 25),) * 2)
        self.assertEqual(WILLOWWAKE_PRESENCE["Recognised Mortal Sects"], Count(1, 3))
        self.assertEqual(WILLOWWAKE_PRESENCE["Visiting cultivation organisations"], "Seasonal")
        small = c.standards.count("willowwake", [3], source="Three teachers")
        self.assertEqual(sum(primary_affiliations(small).values()), 3)
        self.assertEqual(primary_affiliations(small, {"one": 1, "two": 1}), {"one": 2, "two": 1})
        unsure = c.standards.count("willowwake", [Count(3, 5)], source="Partial teacher roll")
        self.assertEqual(sect_estimate(unsure, model="kingdom").primary, (F(3, 10), F(1, 2)))
        with self.assertRaises(ValueError):
            primary_affiliations(unsure)

    def test_other_organisations_keep_units_and_open_ranges(self):
        self.assertEqual({k: len(v) for k, v in ORGANISATIONS.items()},
                         dict(martial=9, academy=9, clan=12, merchant=10, underworld=10, beast=11))
        for family, rows in ORGANISATIONS.items():
            for row in rows:
                self.assertTrue(row.name and row.size and row.basis)
                if isinstance(row.size, Count):
                    self.assertIn(row, organisation_bands(family, row.size))
        self.assertEqual(organisation_bands("academy", 500), ORGANISATIONS["academy"][:2])
        self.assertEqual(organisation_bands("merchant", 10**14), (ORGANISATIONS["merchant"][-2],))
        self.assertEqual(ORGANISATIONS["beast"][8].basis, "independent minds")
        self.assertEqual(ORGANISATIONS["underworld"][6].basis, "active specialists")
        with self.assertRaises(TypeError):
            organisation_bands("clan", True)
        for source in (AFFILIATIONS, KINGDOM_AFFILIATIONS, ORGANISATIONS, SECT_ROLLS,
                       WILLOWWAKE_PRESENCE):
            with self.assertRaises(TypeError):
                source["other"] = 1
