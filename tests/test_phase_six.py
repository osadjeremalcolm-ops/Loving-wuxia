"""Scenes, different ways of inhabiting a body, and the boundary with earlier journals."""

from contextlib import redirect_stdout
from dataclasses import replace
from io import StringIO
import json
import unittest

from living_wuxia import Chronicle, Current, Reserve
from living_wuxia.__main__ import anatomy_demo
from living_wuxia.furnace import CINDERS, COOL, WARM, last_coals
from living_wuxia.opera_mask import ONE_VOICE, ROLL_CALL, opera_mask
from living_wuxia.white_pines import last_bout


class PhaseSixTests(unittest.TestCase):
    def test_an_old_bout_stays_readable_when_an_injury_becomes_relevant(self):
        original = last_bout().dumps()
        self.assertEqual(json.loads(original)["format"], "lw-5")
        c = Chronicle.loads(original)
        self.assertEqual(c.dumps(), original)
        c.reserves.set("dal", "stamina", Reserve(1, 5, 2, condition="Shaking hand"),
                       reason="A taxing throw attempt")
        raw = c.dumps()
        resumed = Chronicle.loads(raw)
        self.assertEqual(resumed.dumps(), raw)
        self.assertEqual(resumed.bouts.get("afternoon").status, "live")
        self.assertEqual(resumed.reserves.get("dal", "stamina").condition, "Shaking hand")
        data = json.loads(raw)
        self.assertEqual(data["format"], "lw-6")
        data["format"] = "lw-5"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_only_the_characters_opening_is_printed(self):
        for scene, public, hidden in (
            ("roads", "4 of 6", "hinged"),
            ("clay", "Water", "Sound"),
            ("coals", "coal cart", "Heaven"),
            ("pearl", "Keep the pearl", "sheep"),
            ("mask", "own voice", "signatures"),
        ):
            out = StringIO()
            with redirect_stdout(out):
                saved = anatomy_demo(scene).dumps()
            self.assertIn(public, out.getvalue())
            self.assertNotIn(hidden, out.getvalue())
            self.assertIn(hidden, saved)
            self.assertEqual(json.loads(saved)["format"], "lw-6")
            self.assertEqual(Chronicle.loads(saved).dumps(), saved)

    def test_both_can_fire_a_cup_but_only_one_gathers_scattered_heat(self):
        c = last_coals()
        for actor in ("junior", "senior"):
            normal = c.channels.preview(actor, (WARM,), conditions=("visible glaze",),
                                        costs={"heat": 2})
            self.assertTrue(normal.possible)
            self.assertFalse(c.channels.preview(actor, (CINDERS,)).possible)
        conditions = ("live embers", "scattered heat")
        self.assertTrue(c.channels.preview("junior", (CINDERS,), conditions=conditions).possible)
        self.assertFalse(c.channels.preview("senior", (CINDERS,), conditions=conditions).possible)
        self.assertEqual(c.martial.mastery("junior", "glaze"), "Familiar")
        self.assertEqual(c.martial.mastery("senior", "glaze"), "Expert")
        root = c.roots.root("senior")
        c.roots.set_root("senior", replace(root, grade="Primordial"),
                         cause="Encounter with the first fire", signs="Ash turns clear")
        self.assertFalse(c.channels.preview("senior", (CINDERS,), conditions=conditions).possible)
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_more_intake_cannot_widen_the_shared_feed(self):
        c = last_coals()
        r, h = c.reserves, c.channels
        r.intake("junior", "heap", 6, source="Last basket of coals")
        r.refine("junior", "heap", "heat", 6, method="Tend the coals until they cool")
        self.assertEqual(r.get("junior", "heat").amount, 8)
        terms = dict(costs={"heat": 2, "focus": 1}, conditions=("visible glaze",))
        both = h.preview("junior", (WARM, COOL), **terms)
        self.assertEqual(both.issues, ("feed can carry 2, asked for 4",))
        before = c.dumps()
        with self.assertRaises(ValueError):
            h.use("junior", (WARM, COOL), reason="Try both", **terms)
        self.assertEqual(before, c.dumps())
        h.set("junior", "second", h.get("junior", "feed"),
              reason="After training a second passage to the fork")
        separate = replace(COOL, path=("second", "cool"))
        h.use("junior", (WARM, separate), reason="Fire and scent stay apart", **terms)
        self.assertEqual(r.get("junior", "heat").amount, 6)
        self.assertEqual(r.get("junior", "focus").amount, 3)
        gift = c.gifts.get("furnaces")
        c.gifts.change("furnaces", replace(gift, dormant="Repairing a chamber"), reason="Crack")
        self.assertFalse(h.preview("junior", (WARM, separate), **terms).possible)
        self.assertTrue(h.preview("junior", (WARM,), **terms).possible)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_lacquer_injury_spares_one_voice_and_an_actor_can_take_the_other(self):
        c = opera_mask()
        h = c.channels
        crowd = ("remembering audience",)
        self.assertFalse(h.preview("mask", (ROLL_CALL,), conditions=crowd).possible)
        self.assertFalse(h.preview("mask", (ONE_VOICE,)).possible)
        h.use("mask", (ONE_VOICE,), conditions=crowd, costs={"breath": 1},
              reason="Ning takes the answering part")
        c.reserves.recover("mask", "breath", 1, reason="Another actor lends breath")
        self.assertFalse(h.preview("mask", (ROLL_CALL,), conditions=crowd).possible)
        self.assertEqual(c.reserves.get("mask", "breath").amount, 3)
        self.assertFalse(c.known("mask", "tickets"))
        self.assertEqual(Chronicle.loads(c.dumps()).channels.get("mask", "names").limit, 0)

    def test_a_path_must_be_ordered(self):
        with self.assertRaises(TypeError):
            Current({"mouth", "names"}, 1)
