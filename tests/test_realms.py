"""Keep the common glossary aligned with the two canonical texts."""

from dataclasses import FrozenInstanceError
from fractions import Fraction
from pathlib import Path
import re
import unittest

from living_wuxia.realms import REALMS, Realm, realm
from living_wuxia.rulebook import rule_text


RULES = Path(__file__).resolve().parents[1] / "rules"


class RealmTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.core = (RULES / "core.txt").read_text(encoding="utf-8")
        cls.chapter = (RULES / "phase-07.txt").read_text(encoding="utf-8")

    def test_order_names_and_families_match_core_section_three(self):
        progression = self.core.split("Cultivation progression:", 1)[1].split(
            "4. INNER WORLD MECHANICS", 1)[0]
        family = None
        expected = []
        for line in progression.splitlines():
            if line.endswith(":"):
                family = line[:-1]
            elif match := re.fullmatch(r"(\d+)\. (.+)", line):
                expected.append((int(match[1]), match[2], family))
        self.assertEqual(len(expected), 20)
        self.assertEqual([(r.rank, r.name, r.family) for r in REALMS[:20]], expected)
        self.assertEqual([r.rank for r in REALMS], list(range(1, 31)))

    def test_original_chapter_and_live_renewal_bands_are_distinct(self):
        headings = re.findall(r"^(VII\.\d+) +\w+ realm — (.+)$", self.chapter, re.M)
        self.assertEqual([(r.section, r.name) for r in REALMS[:20]], headings)

        def years(phrase):
            return 1_000_000 if phrase == "a million" else int(phrase.replace(",", ""))

        for entry in REALMS[:20]:
            with self.subTest(realm=entry.name):
                passage = self.chapter.split("\n" + entry.section + " ", 1)[1].split("\nVII.", 1)[0]
                match = re.search(r"([\d,]+) to ([\d,]+|a million) years", passage)
                band = (years(match[1]), years(match[2])) if match else None
                if entry.rank == 11:
                    self.assertEqual(band, (12_000, 25_000))
                if band:
                    self.assertLessEqual(entry.age_band[1], band[1])
                if entry.age_band:
                    lo, hi = entry.age_band
                    self.assertIn(f"{lo:,} to {hi:,} years", entry.longevity)
                else:
                    self.assertFalse(any(ch.isdigit() for ch in entry.longevity))
        self.assertEqual(sum(r.age_band is not None for r in REALMS), 18)
        self.assertEqual(realm(1).age_band, (90, 110))
        self.assertEqual(realm(11).age_band, (2_000, 3_000))
        self.assertEqual(realm(15).age_band, (50_000, 75_000))

    def test_further_realms_have_live_sections_distinct_from_the_reviewed_edition(self):
        supplement = rule_text("r31")
        self.assertEqual(supplement, rule_text(*(r.section for r in REALMS[20:])))
        for item in REALMS[20:]:
            self.assertEqual(item.family, "Heavens and Origins")
            self.assertIsNone(item.age_band)
            self.assertEqual(item.section, f"R31.{item.rank}")
            page = rule_text(item.section)
            self.assertTrue(page.startswith(f"{item.section}  {item.name}\n"))
            self.assertIn(item.achievement, page)
            self.assertIn(item.limits, page)
            if item.advancement:
                self.assertIn(item.advancement, page)
        self.assertIn("Transcendent Realm", rule_text("VII.22", "R31.21"))
        for reference in ("R31.20", "R31.31", "R31.21.1"):
            with self.assertRaises(ValueError):
                rule_text(reference)

    def test_lookup_is_exact_and_records_are_shared_immutable_values(self):
        self.assertIsInstance(REALMS, tuple)
        for r in REALMS:
            self.assertIsInstance(r, Realm)
            self.assertIs(realm(r.name), r)
            self.assertIs(realm(r.rank), r)
        with self.assertRaises(FrozenInstanceError):
            realm("Inner Seed").name = "Garden"
        with self.assertRaises(TypeError):
            realm("Qi Gathering").age_band[1] = 999
        for bad in (0, -1, 31, True, False, 1.0, Fraction(1), "1", "Body", "body tempering",
                    " Qi Gathering", "World Lord ", "A garden behind the eyes", None, []):
            with self.subTest(value=bad), self.assertRaises(ValueError):
                realm(bad)

    def test_individual_distinctions_and_open_end(self):
        for field in ("achievement", "capability", "limits", "longevity", "question"):
            values = [getattr(r, field) for r in REALMS]
            self.assertTrue(all(value.strip() for value in values))
            self.assertEqual(len(set(values)), 30)
        self.assertTrue(all(r.question.endswith("?") for r in REALMS))
        self.assertTrue(all(r.advancement.strip() for r in REALMS[:-1]))
        self.assertEqual(len({r.advancement for r in REALMS[:-1]}), 29)
        self.assertIsNotNone(realm("Transcendent Realm").advancement)
        self.assertIsNone(realm("Origin Ancestor").advancement)
        self.assertIn("teacher", realm("Meridian Opening").question)
        self.assertIn("withdrawn", realm("Inner Seed").advancement)
        self.assertIn("coordinate", realm("World Core Formation").question)
        self.assertIn("§40", realm("Immortal Realm").limits)
        self.assertIn("clock", realm(20).longevity)
