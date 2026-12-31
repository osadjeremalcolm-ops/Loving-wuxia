"""The keeper's book through Scale IX and its earlier editions."""

from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from living_wuxia import Archive, Census, Chronicle, WORLD_TOTAL, open_book, rule_text
from living_wuxia.examples import reed_sky
from living_wuxia.geography import Place

RULES = Path(__file__).resolve().parents[1] / "rules"


class ScaleBookTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)

    def prior_rules(self, *, scales=0):
        prior = self.home / "prior"
        prior.mkdir()
        pages = [RULES / "core.txt", *RULES.glob("phase-*.txt")]
        pages.extend(RULES / f"scale-{i:02}.txt" for i in range(1, scales + 1))
        for path in pages:
            (prior / path.name).write_bytes(path.read_bytes())
        return prior

    def test_exact_reviewed_prefix_and_distinct_addresses(self):
        previous = rule_text("all", rules_dir=self.prior_rules()).encode()
        self.assertEqual(sha256(previous).hexdigest(),
                         "ebbf9a546ec48071cdcec91739c27a4a38fff1791786de21e5ecfd65d015e9c2")
        first = (RULES / "scale-01.txt").read_bytes()
        second = (RULES / "scale-02.txt").read_bytes()
        third = (RULES / "scale-03.txt").read_bytes()
        fourth = (RULES / "scale-04.txt").read_bytes()
        fifth = (RULES / "scale-05.txt").read_bytes()
        sixth = (RULES / "scale-06.txt").read_bytes()
        seventh = (RULES / "scale-07.txt").read_bytes()
        eighth = (RULES / "scale-08.txt").read_bytes()
        ninth = (RULES / "scale-09.txt").read_bytes()
        scale_one = previous + b"\n\n" + first
        self.assertEqual(sha256(scale_one).hexdigest(),
                         "d3eadf564fbd12c85376d48ff97605ab44e816ae3a8a23e994bbde23f4cdf20d")
        scale_two = scale_one + b"\n\n" + second
        self.assertEqual(sha256(scale_two).hexdigest(),
                         "f5a76bfed1e9de0c6b33387a4f81530ed025d7e15d2050174cb8f9157c392fb0")
        scale_three = scale_two + b"\n\n" + third
        self.assertEqual(sha256(scale_three).hexdigest(),
                         "465e7cd70ecc44df324d48e01c5dd273c917db20ee6148bfd65ecea5140aed67")
        scale_four = scale_three + b"\n\n" + fourth
        self.assertEqual(sha256(scale_four).hexdigest(),
                         "0a8fbd36dfb80b0cbeafdd509b448dac5f54e0935f934a0c61f77a80dc3576c9")
        scale_five = scale_four + b"\n\n" + fifth
        self.assertEqual(sha256(scale_five).hexdigest(),
                         "23d415685263a489653fde3e3b096b800ff50078b7f5fe01ade2947a569a7148")
        scale_six = scale_five + b"\n\n" + sixth
        self.assertEqual(sha256(scale_six).hexdigest(),
                         "50b8b5fce1264bc9144d873fe7771a6f38330f1980f422f9d6760d0e0c4c0ab7")
        scale_seven = scale_six + b"\n\n" + seventh
        self.assertEqual(sha256(scale_seven).hexdigest(),
                         "82546ae6c9436e0ef0e16abb1c11edfc24acb2f873682272740fd85d6472cf45")
        scale_eight = scale_seven + b"\n\n" + eighth
        self.assertEqual(sha256(scale_eight).hexdigest(),
                         "35acbba9885ff4573eabcaddd08f21f9fe57d165b1c6969717a1bff1753425e0")
        self.assertEqual(rule_text("all").encode(), scale_eight + b"\n\n" + ninth)
        self.assertEqual(rule_text("s9").encode(), ninth)
        self.assertEqual(rule_text("s1").encode(), first)
        self.assertEqual(rule_text("s2").encode(), second)
        self.assertEqual(rule_text("s3").encode(), third)
        self.assertEqual(rule_text("s4").encode(), fourth)
        self.assertEqual(rule_text("s5").encode(), fifth)
        self.assertEqual(rule_text("s6").encode(), sixth)
        self.assertEqual(rule_text("s7").encode(), seventh)
        self.assertEqual(rule_text("s8").encode(), eighth)
        self.assertEqual(rule_text("I").encode(), (RULES / "phase-01.txt").read_bytes())
        refs = ("2", "I.2", "s1.2", "II.2", "s2.2", "III.2", "s3.2", "IV.2", "s4.2",
                "V.2", "s5.2", "VI.2", "s6.2", "VII.2", "s7.2", "s7.16",
                "VIII.2", "s8.2", "s8.21", "IX.2", "s9.2", "s9.20")
        self.assertEqual(rule_text(*refs), "\n".join(rule_text(ref.upper()) for ref in refs))
        for ref in ("S1.0", "S1.13", "S1.2.1", "S1/../core", "S2.0", "S2.13",
                    "S3.0", "S3.13", "S4.0", "S4.13", "S5.0", "S5.13", "S6.0",
                    "S6.13", "S7.0", "S7.17", "S8.0", "S8.22", "S9.0", "S9.21", "S10"):
            with self.assertRaises(ValueError):
                rule_text(ref)

    def test_old_seventeen_phase_transfer_requires_explicit_selection(self):
        book = Archive(self.home / "old", "Reeds", rules="XVII")
        point = book.start(Chronicle(), handover="The ferry waits.")
        folder = self.home / "transfer"
        book.transfer_book(point, folder, rules_dir=self.prior_rules())
        with self.assertRaises(ValueError):
            open_book(folder, rules_dir=RULES)
        self.assertEqual(open_book(folder, rules_dir=RULES, through=17), point)

    def test_scale_events_require_scale_rules_even_after_a_manifest_change(self):
        c = Chronicle()
        c.add_world("sky")
        c.cosmos.reed_sky("sky")
        self.check_transfer(c, self.prior_rules(scales=1), 18)

    def test_physical_measurements_require_scale_two_even_after_a_manifest_change(self):
        c = Chronicle()
        c.add_world("sky")
        c.cosmos.reed_sky("sky")
        c.surface.measure("sky")
        self.check_transfer(c, self.prior_rules(scales=2), 19)

    def test_continental_chart_requires_scale_three_even_after_a_manifest_change(self):
        c = Chronicle()
        c.add_world("sky")
        c.cosmos.reed_sky("sky")
        c.surface.measure("sky")
        c.atlas.add_place("loom", Place("sky", "Long Loom"))
        c.regions.register("loom", "major", 61_200_000_000, reason="New chart")
        self.check_transfer(c, self.prior_rules(scales=3), 20)

    def test_population_requires_scale_four_even_after_a_manifest_change(self):
        c = Chronicle()
        c.add_world("sky")
        c.atlas.add_place("surface", Place("sky", "Reed Sky"))
        c.censuses.record("reed-sky", "surface", Census(WORLD_TOTAL), boundary="All habitats",
                          meaning="Usual residents", source="Household rolls")
        c.population.link("reed-sky", source="Reconciled world total")
        self.check_transfer(c, self.prior_rules(scales=4), 21)

    def test_practitioners_require_scale_five_even_after_a_manifest_change(self):
        self.check_transfer(reed_sky(cosmology=True), self.prior_rules(scales=5), 22)

    def test_power_requires_scale_six_even_after_a_manifest_change(self):
        from living_wuxia.reed_race import reed_race

        self.check_transfer(reed_race(), self.prior_rules(scales=6), 23)

    def test_six_harvests_requires_scale_seven_even_after_a_manifest_change(self):
        from living_wuxia.six_harvests import six_harvests

        self.check_transfer(six_harvests(), self.prior_rules(scales=7), 24)

    def test_returning_tide_requires_scale_eight_even_after_a_manifest_change(self):
        from living_wuxia.returning_tide import returning_tide

        self.check_transfer(returning_tide(), self.prior_rules(scales=8), 25)

    def test_square_seal_requires_scale_nine_even_after_a_manifest_change(self):
        from living_wuxia.square_seal import square_seal

        self.check_transfer(square_seal(), RULES, 26)

    def check_transfer(self, c, rules, edition):
        self.assertEqual(json.loads(c.dumps())["format"], f"lw-{edition}")
        book = Archive(self.home / "new", "Reeds", rules=f"Edition {edition}")
        point = book.start(c, handover="The ferry waits.")
        folder = self.home / "transfer"
        book.transfer_book(point, folder, rules_dir=rules)
        if rules != RULES:
            with self.assertRaises(ValueError):
                open_book(folder, rules_dir=RULES)
        else:
            self.assertEqual(open_book(folder, rules_dir=RULES).session().dumps(), c.dumps())
        self.assertEqual(open_book(folder, rules_dir=RULES, through=edition), point)
        self.assertEqual(rule_text("all", rules_dir=folder / "rules"),
                         rule_text("all", rules_dir=rules))
        with self.assertRaises(ValueError):
            open_book(folder, rules_dir=RULES, through=edition - 1)
        scales = folder / "rules"
        scale = edition - 17
        page = scales / f"scale-{scale:02}.txt"
        extra = scales / f"scale-{scale + 1:02}.txt"
        extra.write_text("A different edition")
        with self.assertRaises(ValueError):
            open_book(folder, rules_dir=RULES, through=edition)
        extra.unlink()
        page.write_text("A different sky")
        with self.assertRaises(ValueError):
            open_book(folder, rules_dir=RULES, through=edition)
        page.unlink()
        with self.assertRaises(ValueError):
            open_book(folder, rules_dir=RULES, through=edition)
        manifest = folder / "handover.json"
        data = json.loads(manifest.read_text())
        self.assertEqual(data["files"].pop(), page.name)
        manifest.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "later edition"):
            open_book(folder, rules_dir=RULES, through=edition - 1)
