"""VIII.14–15. Two histories and three very different exports."""

import unittest

from living_wuxia import Chronicle
from living_wuxia.split_fruit import (GRAFT, RED, SPLITTING, THREAD, across_the_gate,
                                      split_fruit)

_YEAR = 365 * 1440


class SplitFruitTests(unittest.TestCase):
    def test_country_has_its_own_history_and_unsettled_claims(self):
        c = split_fruit()
        raw = c.dumps()
        c = Chronicle.loads(raw)
        self.assertEqual(c.dumps(), raw)
        self.assertEqual(c.reading("coast"), 10 * _YEAR)
        self.assertEqual(c.reading("vale"), 60 * _YEAR)
        self.assertEqual([r.local_time for r in c.censuses.history("bank")],
                         [0, 24 * _YEAR, 60 * _YEAR])
        self.assertEqual([r.totals.residents.low for r in c.censuses.history("bank")],
                         [41, 78, 154])
        history = c.interiors.history("vale")
        self.assertEqual([r.local // _YEAR for r in history], [0, 0, 1, 3, 24, 60, 60])
        self.assertEqual(history[-1].profile.governments, ("pickers",))
        self.assertEqual([r.record.name for r in c.people.community_history("pickers")],
                         ["The Nine Baskets", "The Two Banks", "The Country of Two Ripenings"])
        self.assertEqual(set(c.atlas.claims("scales", "harvest")), {"fruit", "stones"})
        self.assertFalse(c.social.agreed("sixth"))
        self.assertIn("one jar", c.known("painter", "offer")[0].statement)
        self.assertIn("second half", c.known("factor", "sixth")[0].statement)
        self.assertFalse(c.known("owner"))

    def test_two_uses_of_an_abundant_pigment(self):
        for exports, childhood, institution in ((False, "painted story", "lends one painter"),
                                                (True, "soot", "second weighing")):
            with self.subTest(exports=exports):
                c = split_fruit(exports=exports)
                self.assertIn(childhood, c.people.person("painter").upbringing[0])
                self.assertIn(institution, c.people.community("pickers").institutions[0])
                self.assertEqual(c.discoveries.lineage("dye"), ("split", "hinge", "grind", "dye"))
                self.assertEqual(c.discoveries.lineage("stitch"), ("split", "hinge", "stitch"))
                self.assertEqual(c.discoveries.get("stitch").discovery.originator, "painter")
                self.assertEqual(c.people.experience("grafter").state, "ended")

    def test_finished_dye_survives_but_frost_alone_cannot_repeat_the_split(self):
        c = split_fruit()
        across_the_gate(c)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
        d = c.discoveries
        self.assertEqual(d.trials("dye")[0].materials, (RED,))
        self.assertTrue(d.trials("dye")[0].success)
        here, abroad = d.trials("split")
        self.assertTrue(here.success)
        self.assertFalse(abroad.success)
        self.assertEqual(abroad.materials, (GRAFT,))
        self.assertEqual(abroad.requirements.missing, (SPLITTING,))
        self.assertIn("whole fruit", abroad.outcome)
        self.assertNotIn(SPLITTING, repr(c.known("dyer")))
        red, painter, branch = c.gates.history("basket")
        self.assertEqual((red.unit, painter.detail, branch.unit), ("jar", "painter", "branch"))
        self.assertEqual(branch.entry - red.entry, _YEAR)
        self.assertEqual([e.local // _YEAR for e in c.interiors.history("vale")[-2:]], [66, 72])
        self.assertEqual([a.person for a in c.social.answers("sixth")], ["keeper", "factor"])
        for name in ("red", "branch"):
            self.assertEqual(c.harvest.lot(name).quantity, 0)
            self.assertEqual(c.harvest.lot("delivered-" + name).quantity, 0)
        raw = c.dumps()
        with self.assertRaises(ValueError):
            across_the_gate(c)
        self.assertEqual(c.dumps(), raw)

    def test_a_rider_learns_the_painter_gets_credit_and_the_factor_keeps_a_coin(self):
        c = split_fruit(exports=True)
        self.assertEqual(c.martial.recognised("pickers", "stitch"), {"painter"})
        self.assertFalse(c.martial.recognised("riders", "stitch"))
        self.assertTrue(c.discoveries.assess("stitch", "scales", body="painter",
                                              materials=(THREAD,)).possible)
        across_the_gate(c)
        failed, taught = c.discoveries.trials("stitch")
        self.assertEqual(failed.requirements.missing_skill, ("stitch",))
        self.assertTrue(taught.success)
        self.assertEqual(c.training.get("sleeve").spent, 420)
        self.assertEqual(c.discoveries.assess("stitch", "yard", body="rider").missing,
                         (THREAD,))
        self.assertEqual(c.people.specialists("stitch"), {"painter", "rider"})
        self.assertEqual(c.martial.recognised("riders", "stitch"), {"painter"})
        self.assertEqual(c.atlas.position("painter"), "scales")
        self.assertIn("Mo Jin takes one copper", c.fact("fee"))
        self.assertFalse(c.known("owner"))
        self.assertFalse(c.social.agreed("sixth"))
