"""Observer boundaries, previous households and continued live orders."""

from contextlib import redirect_stdout
from io import StringIO
import json
import unittest

from living_wuxia import Chronicle
from living_wuxia.__main__ import trade_demo
from living_wuxia.dawn_basket import dawn_basket, first_load, last_six, second_load
from living_wuxia.duan_orchards import duan_orchards
from living_wuxia.winter_geese import winter_geese


class TradeOpenings(unittest.TestCase):
    def test_openings_keep_discoveries_private_and_replay(self):
        for scene, visible, hidden in (
            ("sword", "480 cash", "spare 520"),
            ("wages", "five days", "stove repair"),
            ("lamp", "240 each", "lens order"),
            ("silk", "two stained bolts", "lining the coffins"),
            ("jar", "deposit of 40", "last winter at home"),
            ("geese", "next bathers", "theatre buyer"),
            ("antler", "black seam", "hollow core"),
            ("soundings", "old tide diary", "lifted the harbour"),
            ("reed", "Enough for one attempt", "damp cord"),
            ("broth", "Four pears", "the stutter"),
            ("fish", "You won in one move", "cavalry tutor"),
            ("lamps", "tune six", "Blue ash"),
            ("cups", "three places", "split hinge"),
            ("song", "sing over cold porcelain", "lost her first note"),
            ("clappers", "Ten pairs", "root hair"),
            ("receipt", "Five minutes", "unbroken gold band"),
        ):
            with self.subTest(scene=scene):
                out = StringIO()
                with redirect_stdout(out):
                    raw = trade_demo(scene).dumps()
                self.assertIn(visible, out.getvalue())
                self.assertNotIn(hidden, out.getvalue())
                self.assertIn(hidden, raw)
                self.assertEqual(Chronicle.loads(raw).dumps(), raw)
                data = json.loads(raw)
                self.assertEqual(data["format"], "lw-12")
                data["format"] = "lw-11"
                with self.assertRaises(ValueError):
                    Chronicle.loads(json.dumps(data))

    def test_keep_existing_orchard_claims_when_the_family_opens_a_cash_account(self):
        raw = duan_orchards().dumps()
        self.assertEqual(json.loads(raw)["format"], "lw-11")
        c = Chronicle.loads(raw)
        self.assertEqual(c.dumps(), raw)
        c.markets.fund("duan", 100, "A cash gift.")
        c.markets.pay("duan", "worker", 40, "A day's loading.")
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(copy.markets.balance("duan"), 60)
        self.assertEqual(copy.harvest.balance("first"), duan_orchards().harvest.balance("first"))
        self.assertEqual(copy.households.claim("winter"), duan_orchards().households.claim("winter"))

    def test_workshop_can_resume_after_each_crossing(self):
        c = dawn_basket()
        first_load(c)
        c = Chronicle.loads(c.dumps())
        last_six(c)
        c.gates.close("basket", reason="The pin snaps.")
        c.advance(721)
        c = Chronicle.loads(c.dumps())
        original = c.dumps()
        with self.assertRaises(ValueError):
            second_load(c)
        self.assertEqual(original, c.dumps())
        self.assertEqual(c.workshops.sale("tea").accepted, 9)
        self.assertEqual(c.workshops.stock("cups"), 9)
        self.assertEqual(c.workshops.sale("tea").owed, 180)

    def test_workmanship_and_obligations_survive_together(self):
        c = Chronicle.loads(winter_geese().dumps())
        self.assertEqual(c.creation.get("sample").finish.quality, 4)
        self.assertFalse(c.creation.proven("sample"))
        self.assertEqual(c.markets.outstanding("screen"), 60)
        self.assertEqual(c.professions.get("grain").person, "paper")
        self.assertEqual(c.harvest.balance("pith").used, 1)
        self.assertFalse(c.known("painter", "actor"))


    def test_the_treasury_window_and_the_wrong_repair(self):
        from living_wuxia.sunset_receipt import mend_in_place, read_shadow, sunset_receipt
        c = sunset_receipt()
        with self.assertRaises(ValueError):
            read_shadow(c)
        c.advance(5)
        read_shadow(c)
        mend_in_place(c, shaded=False)
        c = Chronicle.loads(c.dumps())
        self.assertEqual(c.creation.get("receipt").finish.quality, 5)
        self.assertFalse(c.creation.proven("receipt"))
        self.assertFalse(c.known("collector", "skyline"))
        self.assertTrue(c.known("mender", "skyline"))
        with self.assertRaises(ValueError):
            read_shadow(c)

    def test_the_last_instant_of_the_treasury_window_is_excluded(self):
        from living_wuxia.sunset_receipt import mend_in_place, read_shadow, sunset_receipt
        c = sunset_receipt()
        c.advance(13)
        mend_in_place(c, shaded=False)
        with self.assertRaises(ValueError):
            read_shadow(c)
        c.advance(1432)
        read_shadow(c)
        self.assertTrue(Chronicle.loads(c.dumps()).creation.proven("receipt"))
