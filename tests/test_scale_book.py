"""The keeper's book through both scales and its earlier editions."""

from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from living_wuxia import Archive, Chronicle, open_book, rule_text

RULES = Path(__file__).resolve().parents[1] / "rules"


class ScaleBookTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)

    def prior_rules(self, *, scale_one=False):
        prior = self.home / "prior"
        prior.mkdir()
        pages = [RULES / "core.txt", *RULES.glob("phase-*.txt")]
        if scale_one:
            pages.append(RULES / "scale-01.txt")
        for path in pages:
            (prior / path.name).write_bytes(path.read_bytes())
        return prior

    def test_exact_reviewed_prefix_and_distinct_addresses(self):
        previous = rule_text("all", rules_dir=self.prior_rules()).encode()
        self.assertEqual(sha256(previous).hexdigest(),
                         "ebbf9a546ec48071cdcec91739c27a4a38fff1791786de21e5ecfd65d015e9c2")
        first = (RULES / "scale-01.txt").read_bytes()
        second = (RULES / "scale-02.txt").read_bytes()
        scale_one = previous + b"\n\n" + first
        self.assertEqual(sha256(scale_one).hexdigest(),
                         "d3eadf564fbd12c85376d48ff97605ab44e816ae3a8a23e994bbde23f4cdf20d")
        self.assertEqual(rule_text("all").encode(), scale_one + b"\n\n" + second)
        self.assertEqual(rule_text("s1").encode(), first)
        self.assertEqual(rule_text("s2").encode(), second)
        self.assertEqual(rule_text("I").encode(), (RULES / "phase-01.txt").read_bytes())
        self.assertEqual(rule_text("2", "I.2", "s1.2", "II.2", "s2.2"),
                         "\n".join(rule_text(ref) for ref in ("2", "I.2", "S1.2", "II.2", "S2.2")))
        for ref in ("S1.0", "S1.13", "S1.2.1", "S1/../core", "S2.0", "S2.13", "S3"):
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
        self.check_transfer(c, self.prior_rules(scale_one=True), 18)

    def test_physical_measurements_require_scale_two_even_after_a_manifest_change(self):
        c = Chronicle()
        c.add_world("sky")
        c.cosmos.reed_sky("sky")
        c.surface.measure("sky")
        self.check_transfer(c, RULES, 19)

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
