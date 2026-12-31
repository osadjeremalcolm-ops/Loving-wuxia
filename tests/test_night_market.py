"""XI.16. Same clock, different opportunities."""

from itertools import product
import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.night_market import market_season, night_market
from living_wuxia.routines import Routine
from living_wuxia.seasons import DAY


class NightMarketTests(unittest.TestCase):
    def replay(self, c):
        raw = c.dumps()
        restored = Chronicle.loads(raw)
        self.assertEqual(restored.dumps(), raw)
        return restored

    def test_changing_the_lens_and_covering_the_stall_are_different_favours(self):
        for glass, relief in product((False, True), repeat=2):
            with self.subTest(glass=glass, relief=relief):
                c = night_market()
                self.assertIn("finger in the flour", str(c.known("sui")))
                self.assertNotIn("inside the pepper jar", str(c.known("sui")))
                c.social.answer("flour", "sui", "accept")
                market_season(c, glass=glass, relief=relief)
                c = self.replay(c)
                t = c.training
                self.assertEqual(bool(c.gifts.expressions("xiong")), glass)
                self.assertEqual(c.gifts.holder("night"), "jian")
                self.assertEqual("lens" in t.blockers("landing"), not glass)
                self.assertEqual("stall" in t.blockers("landing"), not relief)
                self.assertEqual(t.get("landing").spent, 720 if glass and relief else 0)
                self.assertEqual("fit" in t.get("lenses").completed, glass)
                self.assertEqual(c.calendar.routine("market").participants,
                                 ("ping",) if relief else ("xiong",))
                self.assertIn("teach the turn to Reed", t.get("landing").remaining)
                self.assertFalse(c.admissions.qualified("crossing", "xiong"))
                self.assertEqual(c.admissions.vacancies("pay"), 1)
                self.assertEqual(t.get("ink").completed, ("write a key", "a stranger reads it"))
                self.assertEqual(t.get("knocks").spent, 540)
                self.assertTrue(c.known("sui", "reader"))
                self.assertFalse(c.known("xiong", "reader"))
                self.assertNotIn("inside the pepper jar", str(c.known("sui")))
                self.assertIn("teaching", c.social.standing("yue", "sui"))

    def test_refusal_preserves_friendship_and_allows_private_study(self):
        c = night_market()
        prior = c.social.standing("yue", "sui")
        c.social.answer("flour", "sui", "decline")
        market_season(c, glass=False, relief=True)
        self.assertEqual(self.replay(c).social.standing("yue", "sui"), prior)
        self.assertEqual(c.training.get("ink").completed, ("write a key",))
        self.assertEqual(c.training.get("ink").spent, 360)
        self.assertEqual(c.training.get("knocks").remaining, ("test a listener",))
        self.assertTrue(c.known("sui", "pottery"))
        self.assertFalse(c.known("sui", "reader"))

    def test_another_duty_and_a_cancelled_evening_do_not_count_as_practice(self):
        c = night_market()
        before = c.now
        c.change_rate("wood", 2, "Spring enters through the lower gate.")
        c.calendar.cancel("market", 19 * 60, reason="Rain through the roof.")
        c.calendar.add("errand", Routine("wood", "Visit a sick uncle", 19 * 60 + 5 * DAY, 20,
                                         participants=("xiong",)))
        c.social.answer("flour", "sui", "accept")
        market_season(c, glass=True, relief=True)
        self.assertEqual(c.now - before, (90 * DAY + 60) // 2)
        self.assertEqual(c.training.get("landing").spent, 16 * 40)
        self.assertEqual(c.training.get("ink").spent, 360 + 17 * 20)
        self.assertEqual(c.training.blockers("landing"), ())
        self.replay(c)

    def test_no_implicit_answer_and_no_out_of_date_replay(self):
        for case in ("no answer", "elsewhere", "clash", "later", "already played"):
            with self.subTest(case=case):
                c = night_market()
                if case != "no answer":
                    c.social.answer("flour", "sui", "accept")
                if case == "elsewhere":
                    c.atlas.locate("grinder", "yard", reason="Another offer.")
                if case == "clash":
                    c.calendar.add("call", Routine("wood", "House call", 19 * 60, 30,
                                                   participants=("yue",)))
                if case == "later":
                    c.advance(5)
                if case == "already played":
                    market_season(c, glass=False, relief=False)
                before = c.dumps()
                with self.assertRaises(ValueError):
                    market_season(c, glass=True, relief=True)
                self.assertEqual(c.dumps(), before)
