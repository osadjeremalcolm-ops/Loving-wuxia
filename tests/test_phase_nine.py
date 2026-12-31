"""CLI disclosures and continuations from earlier phases."""

from contextlib import redirect_stdout
from io import StringIO
import json
import unittest

from living_wuxia import Ability, Chronicle, Gate, Passage, Reserve
from living_wuxia.__main__ import dao_demo
from living_wuxia.expressions import compare_lines, last_thread, red_ink
from living_wuxia.split_fruit import GRAFT, SPLITTING, across_the_gate, split_fruit


class DaoOpenings(unittest.TestCase):
    def test_every_opening_shows_one_perspective_and_replays_exactly(self):
        for name, visible, hidden in (
            ("ladder", "shoes so quiet", "third tile"),
            ("watch", "good chain", "chipped twice"),
            ("rain", "sealed score", "Leave my stave empty"),
            ("clay", "red thread hangs loose", "white seam"),
            ("coat", "two carts", "loose stone"),
            ("ink", "west stairs", "changed the landing"),
            ("flock", "horse behind you", "A second rider"),
            ("guest", "knife lies", "kitchen knife lay loose"),
            ("star", "one unbroken note", "a reef of loose stars"),
            ("thread", "apricot estate", "blue glass"),
        ):
            with self.subTest(name=name):
                text = StringIO()
                with redirect_stdout(text):
                    raw = dao_demo(name).dumps()
                self.assertIn(visible, text.getvalue())
                self.assertNotIn(hidden, text.getvalue())
                self.assertIn(hidden, raw)
                self.assertEqual(json.loads(raw)["format"], "lw-9")
                self.assertEqual(Chronicle.loads(raw).dumps(), raw)

    def test_a_difference_is_not_a_finding_of_guilt(self):
        c = red_ink()
        before = c.dumps()
        with self.assertRaises(ValueError):
            compare_lines(c, "blind", "crossing", 0, 2)
        self.assertEqual(c.dumps(), before)
        self.assertEqual(compare_lines(c, "red", "crossing", 0, 1), (("north", "west"),))
        self.assertFalse(c.known("scribe", "copy"))
        self.assertIn("north", c.known("scribe", "beads")[0].statement)
        self.assertEqual(c.reserves.get("scribe", "ink").amount, 1)
        self.assertFalse(c.arts.active("red"))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_the_estate_never_confers_a_menders_skill(self):
        c = last_thread()
        a = c.arts
        cloth = ("woven", "within reach", "original thread")
        self.assertFalse(c.social.agreed("estate"))
        self.assertTrue(a.assess("thread", "mender", conditions=cloth).possible)
        self.assertFalse(a.assess("thread", "visitor", conditions=cloth).possible)
        self.assertEqual(a.assess("thread", "mender", conditions=cloth[:2]).missing,
                         ("original thread",))
        a.invoke("collar", "thread", "mender", target="Wedding robe", conditions=cloth,
                 duration=0, result="The fold ends at the old scorch.")
        self.assertEqual(c.progression.get("mender").rank, 0)

    def test_a_real_law_can_reach_the_phase_eight_graft_for_one_interval(self):
        old = split_fruit()
        across_the_gate(old)
        raw = old.dumps()
        self.assertEqual(json.loads(raw)["format"], "lw-8")
        c = Chronicle.loads(raw)
        self.assertEqual(c.dumps(), raw)
        d = c.discoveries
        failed = d.trials("split")[-1]
        self.assertEqual(failed.requirements.missing_laws, (SPLITTING,))
        c.link("frost", Passage("vale", "coast"))
        c.gates.open("frost", Gate("orchard", "yard", ("power",)),
                     reason="A new copper wire runs from one tree to the other.")
        c.reserves.set("owner", "frost", Reserve(1, 1, 1), reason="One stored night")
        c.arts.define("graft", Ability(
            "The Borrowed Row", "The orchard keepers", "Pull a wire tight.",
            "One graft at the dyer's wall", "Ripening divides under frost.",
            "One stored night", "The copper must stay whole.", "Heat slackens the wire.",
            "Extend the working to another street.", establishes=(SPLITTING,), conduit="frost",
        ), costs={"frost": 1})
        c.arts.learn("owner", "graft", evidence="Repeated the test on a basin at the scales.")
        c.arts.invoke("night", "graft", "owner", target="Yard", result="Two ripening dates",
                      duration=60)
        self.assertTrue(d.assess("split", "yard", materials=(GRAFT,)).possible)
        c.advance(60)
        self.assertFalse(d.assess("split", "yard", materials=(GRAFT,)).possible)
        self.assertEqual(d.trials("split")[-1], failed)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
        wrong = json.loads(c.dumps())
        wrong["format"] = "lw-8"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(wrong))
