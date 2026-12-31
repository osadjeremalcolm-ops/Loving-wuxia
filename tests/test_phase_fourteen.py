"""Civic chapters remain private until an actual witness learns something."""

from contextlib import redirect_stdout
from io import StringIO
import json
import unittest

from living_wuxia import Chronicle
from living_wuxia.__main__ import _POLITICS, politics_demo
from living_wuxia.five_outlines import five_outlines, take_visitor
from living_wuxia.shade_levy import convene, honour_receipt


class PoliticalOpenings(unittest.TestCase):
    def test_point_of_view_and_replay(self):
        samples = (
            ("stakes", "higher ground", "The king died"),
            ("fish", "painted fish", "anchor damage"),
            ("sleep", "nine minutes", "upper glacier"),
            ("plain", "blue wheel", "promised her daughter"),
            ("tiles", "bell stayed quiet", "iron frog"),
            ("arch", "a dry bed", "fifth cart"),
            ("ford", "one building", "wool buyer"),
            ("causeway", "a single afternoon", "buried egg"),
            ("chests", "Twelve pilgrims", "court in exile"),
            ("ribbon", "Three scales", "wheel house"),
            ("song", "Eight notes", "navigate by the chain"),
            ("fires", "Six drums", "revived the rite"),
            ("wagons", "twelve lanterns", "forged his seal"),
            ("roof", "the fourth hour", "the bell rope"),
            ("lake", "a third bowl", "the replacement stroke"),
            ("truce", "eleven halters", "scent of the replacement"),
            ("roll", "a silver tooth", "the third captive"),
            ("kilns", "twenty clay keys", "the kiln is a doorway"),
            ("shelf", "a wrestling match", "the court's last road"),
            ("shade", "Four jaws left", "accept an old robe"),
        )
        self.assertEqual({s[0] for s in samples}, set(_POLITICS))
        for scene, visible, hidden in samples:
            with self.subTest(scene=scene):
                out = StringIO()
                with redirect_stdout(out):
                    raw = politics_demo(scene).dumps()
                self.assertIn(visible, out.getvalue())
                self.assertNotIn(hidden, out.getvalue())
                self.assertIn(hidden, raw)
                self.assertEqual(Chronicle.loads(raw).dumps(), raw)
                data = json.loads(raw)
                self.assertEqual(data["format"], "lw-14")
                data["format"] = "lw-13"
                with self.assertRaises(ValueError):
                    Chronicle.loads(json.dumps(data))

    def test_ferry_hunt_enters_public_record_once(self):
        c = five_outlines()
        take_visitor(c)
        c.hunts.pay("levy", "thread", judgement="The plate matches.")
        old = c.dumps()
        c = Chronicle.loads(old)
        self.assertEqual(c.dumps(), old)
        self.assertEqual(json.loads(old)["format"], "lw-13")
        convene(c)
        honour_receipt(c)
        self.assertEqual(c.justice.due("refund"), 0)
        self.assertEqual(c.districts.free("court"), 320)
        self.assertEqual(c.markets.balance("hunter"), 80)
        self.assertEqual(len(c.hunts.living("reach")), 4)
        with self.assertRaises(ValueError):
            c.hunts.pay("levy", "thread", judgement="The same plate.")
        c.districts.commit("cloth", "court", "tailor", "safe passage", 320,
                           authority="Open vote for eight roofs.")
        c.districts.pay("cloth", 320, receipt="Eight roofs, one still needed.")
        r = Chronicle.loads(c.dumps())
        self.assertEqual(r.markets.balance("tailor"), 320)
        self.assertEqual(r.hunts.living("reach"), c.hunts.living("reach"))
        self.assertEqual(r.dumps(), c.dumps())


    def test_absent_keeper_does_not_project_a_roof_from_another_camp(self):
        from living_wuxia.folded_pavilion import folded_pavilion

        c = folded_pavilion()
        self.assertEqual(c.forces.attending("keeper").place, "east")
        c.atlas.locate("keeper", "west", reason="The guardian carries her away.")
        self.assertIsNone(c.forces.attending("keeper"))
        self.assertTrue(c.forces.busy("keeper", "mountain", 0, 1))
        r = Chronicle.loads(c.dumps())
        self.assertIsNone(r.forces.attending("keeper"))
        self.assertEqual(r.forces.duties("keeper")[0].until, 180)

    def test_latest_statement_and_repeated_hearing(self):
        from living_wuxia.blue_tiles import blue_tiles, hear_bell

        c = blue_tiles()
        c.tell("judge", "bell", "The street", "Lunch is ready.")
        result = hear_bell(c)
        self.assertIn("clapper", result.statement)
        old = c.dumps()
        with self.assertRaises(ValueError):
            hear_bell(c)
        self.assertEqual(c.dumps(), old)


    def test_one_architect_cannot_keep_both_promises(self):
        from living_wuxia.pearskin_ford import frame, pearskin_ford

        c = pearskin_ford()
        c.forces.engage("sawyer", "Guard a timber train", authority="Ox", until=45, willing=True)
        raw = c.dumps()
        with self.assertRaises(ValueError):
            frame(c)
        self.assertEqual(c.dumps(), raw)
        self.assertEqual(c.harvest.available("roof"), 12)
        c.advance(45)
        frame(c)
        c = Chronicle.loads(c.dumps())
        c.add_world("pond", rate=2)
        self.assertTrue(c.districts.busy("sawyer", "pond", 17279, 17280))
        self.assertFalse(c.districts.busy("sawyer", "pond", 17280, 17281))
        with self.assertRaises(ValueError):
            c.forces.engage("sawyer", "Keep watch", authority="Ox", until=90, willing=True)
        c.districts.finish("loft", "Rao leaves the beams on site.", interrupted=True)
        c.forces.engage("sawyer", "Keep watch", authority="Ox", until=90, willing=True)
        self.assertTrue(c.forces.attending("sawyer"))
