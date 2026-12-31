"""Every opening starts with one observer. Every private choice survives replay."""

from contextlib import redirect_stdout
from io import StringIO
import json
import unittest

from living_wuxia import Chronicle, Institution, Opening
from living_wuxia.__main__ import sect_demo
from living_wuxia.duan_orchards import cross_at_dawn, duan_orchards
from living_wuxia.lantern_court import lantern_court
from living_wuxia.western_terrace import retire, western_terrace
from living_wuxia.winter_roads import bring_lan, winter_roads


class InstitutionalOpenings(unittest.TestCase):
    def test_observer_and_journal(self):
        for scene, visible, hidden in (
            ("eaves", "Thirty visitors", "clear pocket"),
            ("pier", "one empty bed", "a third fin"),
            ("court", "two paid posts", "the lining of his cap"),
            ("market", "finger in the flour", "inside the pepper jar"),
            ("verse", "something scuffs twice", "split mulberry"),
            ("rooms", "six chambers", "snow-moth"),
            ("bells", "loud note", "new quarry face"),
            ("hands", "paper pavilion", "a glass passenger"),
            ("chestnuts", "reserved turn", "Three years of horse hire"),
            ("orchards", "Twelve baskets", "a second buyer"),
            ("silk", "blood key", "also means shelter"),
            ("roads", "three lamps", "chipped tooth"),
        ):
            with self.subTest(scene=scene):
                out = StringIO()
                with redirect_stdout(out):
                    raw = sect_demo(scene).dumps()
                self.assertIn(visible, out.getvalue())
                self.assertNotIn(hidden, out.getvalue())
                self.assertIn(hidden, raw)
                self.assertEqual(Chronicle.loads(raw).dumps(), raw)
                data = json.loads(raw)
                self.assertEqual(data["format"], "lw-11")
                data["format"] = "lw-10"
                with self.assertRaises(ValueError):
                    Chronicle.loads(json.dumps(data))

    def test_old_gods_can_teach_after_retirement_without_their_office(self):
        raw = western_terrace().dumps()
        self.assertEqual(json.loads(raw)["format"], "lw-10")
        c = Chronicle.loads(raw)
        self.assertEqual(c.dumps(), raw)
        c.social.answer("watch", "cobbler", "accept")
        c.advance(720)
        retire(c)
        c.institutions.found("shoes", Institution(
            "The Two Soles", "A cobbler's yard", "steps", "Teach shoe repair.",
            "Old Ji's tools", "The post runners", "Dance in the new shoes.",
        ), founder="cobbler", powers=("teach",), reason="The family supplies leather.")
        c = Chronicle.loads(c.dumps())
        self.assertTrue(c.institutions.has("shoes", "cobbler", "teach"))
        self.assertEqual(c.heaven.holder("paths"), "deputy")
        self.assertFalse(c.heaven.powers("cobbler", "steps"))
        self.assertFalse(c.institutions.has("shoes", "deputy", "teach"))

    def test_an_offer_of_work_cannot_become_a_wedding_agreement(self):
        c = lantern_court()
        offer = c.admissions.invite("job", "pay", "sui", by="keeper", sponsors=("yue",))
        original = c.dumps()
        with self.assertRaises(ValueError):
            c.households.negotiate(offer.proposal, "sui", "yue", residence="Market",
                                   succession="First child")
        self.assertEqual(c.dumps(), original)

    def test_an_old_receipt_cannot_pay_a_later_pledge_in_the_same_minute(self):
        c = duan_orchards()
        for who in ("heir", "sister", "worker"):
            c.social.answer("cross", who, "accept")
        cross_at_dawn(c)
        c.harvest.allocate("first", "before", 1, holder="worker", reason="A sale.")
        c.households.owe("new", "duan", "worker", 1, unit="basket", crop="first",
                         terms="One more basket", evidence="Correction to the deed")
        c = Chronicle.loads(c.dumps())
        original = c.dumps()
        with self.assertRaises(ValueError):
            c.households.settle("new", 1, evidence="Misfiled receipt", receipt="before")
        self.assertEqual(c.dumps(), original)
        c.harvest.allocate("first", "after", 1, holder="worker", reason="On the new deed.")
        self.assertEqual(c.households.settle("new", 1, evidence="New deed",
                                             receipt="after").remaining, 0)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_a_new_requirement_prevents_the_applicant_wasting_a_journey(self):
        c = winter_roads()
        for who in ("lan", "steward"):
            c.social.answer("relief", who, "accept")
        c.admissions.open("exam", "court", Opening(
            "relief guide", 1, "Exam", "Only by invitation", (), "Tonight",
        ), by="steward")
        original = c.dumps()
        with self.assertRaises(ValueError):
            bring_lan(c)
        self.assertEqual(c.dumps(), original)
        self.assertEqual(c.atlas.position("lan"), "market")
