"""A title, a practical achievement, a teaching post and a pledge are independent."""

import unittest
from dataclasses import replace

from living_wuxia import Body, Chronicle, Community, Person
from living_wuxia.martial import Art, MASTERY
from living_wuxia.white_pines import white_pines


class MartialTests(unittest.TestCase):
    def setUp(self):
        self.c = white_pines()
        self.m = self.c.martial

    def test_full_ladder_and_a_failed_variation(self):
        m = self.m
        self.assertEqual(MASTERY, ("Novice", "Familiar", "Skilled", "Expert", "Mastered",
                                   "Perfected", "Grandmaster", "Transcendent"))
        base = Art("Laundry Line", "Cross shifting supports", "Load the foot as a line tightens",
                   "Step and release", "Boards and cloth lines", "Taut supports",
                   "Slack lines cannot take the load", supports=("board", "taut rope"))
        m.teach("line", base, origin="Washerwomen working on the river")
        m.demonstrate("guest", "line", "Crossed with a basket on the familiar route.",
                      level="Skilled", witnesses=("haejin",))
        m.teach("pulse", replace(base, name="Another's pulse", senses=("pulse sense",),
                                traits=("force control",), supports=("opposing pulse",)),
                parent="line", origin="A new footfall heard in a rival's step")
        failed = m.demonstrate("guest", "pulse", "The pulse faded before the foot came down.")
        self.assertIsNone(failed.level)
        self.assertIsNone(m.mastery("guest", "pulse"))
        self.assertEqual(m.lineage("pulse"), ("line", "pulse"))
        self.assertEqual(m.mastery("guest", "line"), "Skilled")
        self.assertFalse(self.c.known("haejin"))
        self.assertTrue(m.assess("guest", "line", conditions=("taut rope",)).possible)
        self.assertFalse(m.assess("guest", "pulse", conditions=("opposing pulse",)).possible)

        self.c.advance(200)
        self.c.people.change_form("guest", Body("Spirit", senses=("pulse sense",),
                                  traits=("force control",)), reason="Another vessel")
        m.demonstrate("guest", "pulse", "Crossed the hall on a rival's rhythm.",
                      level="Transcendent")
        self.assertFalse(m.assess("guest", "pulse").possible)
        self.assertTrue(m.assess("guest", "pulse", conditions=("opposing pulse",)).possible)
        self.assertEqual(m.evidence("guest", "pulse")[0], failed)
        self.assertEqual(m.evidence("guest", "pulse")[1].when, 200)
        self.assertFalse(self.c.people.specialists("pulse"))
        self.assertEqual(self.c.dumps(), Chronicle.loads(self.c.dumps()).dumps())

    def test_an_ordinary_teacher_and_a_name_that_outlives_its_context(self):
        m = self.m
        self.assertEqual(m.mastery("mari", "balance"), "Grandmaster")
        self.assertEqual(self.c.people.body("mari").form, "Human")
        self.assertFalse(m.assess("mari", "balance").possible)
        self.assertTrue(m.assess("mari", "balance", conditions=("contact",)).possible)
        self.assertEqual(self.c.people.specialists("wrestling", teaching=True), {"mari"})
        self.assertIsNone(m.mastery("jisu", "balance"))
        self.assertEqual(m.assess("im", "gate", conditions=("shaft",)).missing_supports,
                         ("known gate", "tested resonance"))
        self.assertTrue(m.assess("im", "gate", conditions=("tested resonance", "shaft")).possible)
        self.assertFalse(m.assess("dal", "gate", conditions=("shaft", "known gate")).possible)

    def test_local_recognition_is_scoped_and_no_global_ban_follows(self):
        c, m = self.c, self.m
        c.people.add_community("actors", Community("Winter theatre"), reason="On tour")
        m.recognise("actors", "runner", "watch", accepted=True,
                    source="Stage manager", reason="Protected the wardrobe")
        m.recognise("winter", "runner", "watch", accepted=False,
                    source="Valley council", reason="Missed the call")
        self.assertFalse(m.recognised("winter", "watch"))
        self.assertEqual(m.recognised("actors", "watch"), {"runner"})
        self.assertEqual(m.recognition("winter", "runner", "watch")[0].sponsor, "keeper")
        self.assertTrue(c.atlas.plan("mat", "pass", actor="runner"))
        self.assertFalse(c.known("guest"))
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_thanks_do_not_make_a_vow_and_a_truce_does_not_imply_friendship(self):
        c, m = self.c, self.m
        c.social.record("dal", "yun", "rivalry", "Still angry", reason="A winter dispute")
        c.social.propose("truce", "keeper", ("dal", "yun"), "Safe passage until the thaw.",
                         consequences="No binding formation. The host offers to witness.")
        m.obligation("truce", cause="A watchman died crossing the pass", witnesses=("keeper",),
                     limits="Travel on the eastern road", fulfilment="Both households cross")
        m.interpret("truce", "dal", "Includes the cousins", reason="Old road custom")
        m.interpret("truce", "yun", "Named travellers only", reason="Family instructions")
        c.social.answer("truce", "dal", "accept")
        c.social.answer("truce", "yun", "decline")
        self.assertFalse(c.social.agreed("truce"))
        c.advance(10)
        c.social.answer("truce", "yun", "accept")
        self.assertTrue(c.social.agreed("truce"))
        self.assertEqual(c.social.standing("dal", "yun")["rivalry"], "Still angry")
        resumed = Chronicle.loads(c.dumps())
        self.assertEqual(resumed.martial.terms("truce").witnesses, ("keeper",))
        self.assertEqual(len(resumed.martial.positions("truce")), 2)
        self.assertEqual(resumed.dumps(), c.dumps())

    def test_invalid_records_are_atomic_and_a_second_body_must_be_controlled(self):
        c, m = self.c, self.m
        c.people.attach("im", "echo", Body("Clay"), place="mat", reason="New hands")
        saved = c.dumps()
        for attempt in (
            lambda: m.assess("echo", "gate"),
            lambda: m.teach("new", m.teaching("gate").art, parent="absent", origin="Fable"),
            lambda: m.teach("gate", m.teaching("gate").art, origin="Fable"),
            lambda: m.recognise("winter", "im", "shelter", accepted=1, source="host", reason="bad"),
            lambda: m.obligation("missing", cause="Story", limits="One road", fulfilment="A coin"),
            lambda: m.demonstrate("dal", "balance", "False", level="Immortal Realm"),
            lambda: m.demonstrate("dal", "balance", "Missing", witnesses=("junior",)),
        ):
            with self.assertRaises((KeyError, ValueError, TypeError)):
                attempt()
            self.assertEqual(c.dumps(), saved)
        c.people.separate("echo", Person("The Other"), share_memories=True, reason="New mind")
        self.assertIsNone(m.mastery("echo", "gate"))
