"""Local knowledge, names, households and rites across changing circumstances."""

from dataclasses import replace
import unittest

from living_wuxia import Chronicle, Custom, Community
from living_wuxia.summer import little_summer


class CultureTests(unittest.TestCase):
    def setUp(self):
        self.c = little_summer()
        self.k = self.c.culture

    def test_household_chores_and_memorials_survive_change(self):
        c, k = self.c, self.k
        for role, who in (("key", "nan"), ("rent", "father"), ("care", "reader")):
            k.assign("regulars", role, who, active=True, reason="Winter arrangement")
        c.people.set_state("father", "ended", reason="Last breath witnessed")
        k.assign("regulars", "memorial", "father", active=True, reason="Chosen by the family")
        self.assertFalse(c.known("guest"))
        self.assertEqual(k.circle("regulars", "rent"), {"father"})
        c.tell("nan", "loss", "Family", "Luo died at dawn.")
        k.assign("regulars", "rent", "father", active=False, reason="Death confirmed")
        k.assign("regulars", "rent", "reader", active=True, reason="Agreed for one month")
        self.assertFalse(c.known("reader", "loss"))
        self.assertEqual(k.circle("regulars", "rent"), {"reader"})
        self.assertEqual(k.circle("regulars", "key"), {"nan"})
        self.assertEqual(k.circle("regulars", "memorial"), {"father"})
        self.assertEqual(len(k.duties("regulars", "rent")), 3)
        c.people.set_state("father", "active", reason="Recognised at the name board")
        self.assertEqual(k.circle("regulars", "rent"), {"reader"})
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_name_context_and_permission_do_not_spread(self):
        c, k = self.c, self.k
        k.introduce("guest", "nan", "home", "Little Brush", source="Aunt", permitted=False)
        k.introduce("guest", "nan", "work", "Keeper Hua", source="Signboard")
        self.assertFalse(k.addresses("guest", "nan", "home")[-1].permitted)
        self.assertIsNone(k.addresses("guest", "nan", "work")[-1].permitted)
        self.assertFalse(k.addresses("reader", "nan", "home"))
        k.introduce("guest", "nan", "home", "Little Brush", source="Nan", permitted=True)
        copy = Chronicle.loads(c.dumps())
        self.assertEqual([x.permitted for x in copy.culture.addresses("guest", "nan", "home")],
                         [False, True])
        self.assertEqual(len(copy.known("guest", "address")), 3)
        self.assertFalse(copy.known("reader", "address"))

    def test_changing_custom_keeps_the_first_rite_and_separate_beliefs(self):
        c, k = self.c, self.k
        c.people.add_community("oar", Community("Keepers of the Empty Oar"), reason="Bowl by the pier")
        rite = Custom("oar", "rite", "Set a bowl by the water", materials=("bowl", "wick", "oil"))
        k.record("lamp", rite, source="Rescue house")
        k.record("belief", Custom("oar", "personal belief", "The river can hear us", holder="nan"),
                 source="Nan's private journal")
        k.learn("guest", "lamp", "A sailor", "They carry a bowl to the pier.")
        self.assertFalse(c.known("guest", "custom/belief"))
        observed = k.hold_rite("dusk", "lamp", "harbour", participants=("reader", "nan"),
                               supplied=("bowl", "wick"), intention="Remember the missing",
                               observed="The lamp stayed dark.")
        self.assertEqual(observed.missing, ("oil",))
        with self.assertRaises(KeyError):
            c.fact("miracle")
        c.advance(60)
        k.record("lamp", replace(rite, materials=("bowl",)), source="Winter rationing")
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(copy.culture.rite("dusk"), observed)
        self.assertEqual(copy.culture.history("lamp")[-1].when, 60)
        self.assertEqual(copy.culture.rite("dusk").missing, ("oil",))
        self.assertEqual(copy.dumps(), c.dumps())
        self.assertNotIn("oil", repr(copy.known("guest")))

    def test_rejected_records_leave_no_knowledge(self):
        k = self.k
        k.record("cuff", Custom("regulars", "fashion", "Blue cuff"), source="Market")
        saved = self.c.dumps()
        for operation in (
            lambda: k.assign("regulars", "key", "nan", active=1, reason="wrong flag"),
            lambda: k.assign("unknown", "key", "nan", active=True, reason="missing"),
            lambda: k.introduce("guest", "nan", "home", "Nan", source=" ", permitted=False),
            lambda: k.learn("guest", "missing", "A", "B"),
            lambda: k.record("unknown", Custom("regulars", "opinion", "Lovely", "missing"),
                             source="Shop"),
            lambda: k.hold_rite("gift", "cuff", "summer", participants=("lost",),
                                supplied=(), intention="Joy", observed="Rain"),
        ):
            with self.assertRaises((TypeError, ValueError, KeyError)):
                operation()
            self.assertEqual(self.c.dumps(), saved)
