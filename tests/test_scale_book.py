"""The revised keeper's book and the last edition before Scale I."""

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

    def prior_rules(self):
        prior = self.home / "prior"
        prior.mkdir()
        for path in (RULES / "core.txt", *RULES.glob("phase-*.txt")):
            (prior / path.name).write_bytes(path.read_bytes())
        return prior

    def test_exact_reviewed_prefix_and_distinct_addresses(self):
        previous = rule_text("all", rules_dir=self.prior_rules()).encode()
        self.assertEqual(sha256(previous).hexdigest(),
                         "ebbf9a546ec48071cdcec91739c27a4a38fff1791786de21e5ecfd65d015e9c2")
        scale = (RULES / "scale-01.txt").read_bytes()
        self.assertEqual(rule_text("all").encode(), previous + b"\n\n" + scale)
        self.assertEqual(rule_text("s1").encode(), scale)
        self.assertEqual(rule_text("I").encode(), (RULES / "phase-01.txt").read_bytes())
        self.assertEqual(rule_text("2", "I.2", "s1.2"),
                         "\n".join(rule_text(ref) for ref in ("2", "I.2", "S1.2")))
        for ref in ("S1.0", "S1.13", "S1.2.1", "S1/../core", "S2"):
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
        book = Archive(self.home / "new", "Reeds", rules="Scale I")
        point = book.start(c, handover="The ferry waits.")
        folder = self.home / "transfer"
        book.transfer_book(point, folder, rules_dir=RULES)
        self.assertEqual(open_book(folder, rules_dir=RULES).session().dumps(), c.dumps())
        self.assertEqual(open_book(folder, rules_dir=RULES, through=18), point)
        with self.assertRaises(ValueError):
            open_book(folder, rules_dir=RULES, through=17)
        scales = folder / "rules"
        page = scales / "scale-01.txt"
        extra = scales / "scale-02.txt"
        extra.write_text("A different edition")
        with self.assertRaises(ValueError):
            open_book(folder, rules_dir=RULES)
        extra.unlink()
        page.write_text("A different sky")
        with self.assertRaises(ValueError):
            open_book(folder, rules_dir=RULES)
        page.unlink()
        with self.assertRaises(ValueError):
            open_book(folder, rules_dir=RULES)
        manifest = folder / "handover.json"
        data = json.loads(manifest.read_text())
        self.assertEqual(data["files"].pop(), page.name)
        manifest.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            open_book(folder, rules_dir=RULES, through=17)
