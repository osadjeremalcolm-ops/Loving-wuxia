"""IX.10–11. The skill of the founder and the skill of the watch are distinct."""

import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.martial import MASTERY
from living_wuxia.night_watch import night_watch, watch_lesson


class NightWatchTests(unittest.TestCase):
    def test_mastery_of_the_turn_grants_neither_a_realm_nor_the_branch(self):
        c = night_watch()
        evidence = c.martial.evidence("master", "blanket")
        self.assertEqual(tuple(e.level for e in evidence), MASTERY)
        self.assertEqual(len(set(e.observation for e in evidence)), 8)
        self.assertIn("braced iron fan", evidence[-1].observation)
        self.assertEqual(c.progression.get("master").rank, 2)
        self.assertIsNone(c.martial.mastery("master", "hook"))
        self.assertEqual(c.martial.lineage("hook"), ("blanket", "hook"))
        self.assertEqual(c.paths.lineage("links"), ("rest", "links"))
        self.assertEqual(c.martial.mastery("pupil", "blanket"), "Expert")
        self.assertEqual(c.martial.mastery("pupil", "hook"), "Skilled")
        self.assertFalse(c.martial.recognised("watch", "hook"))

    def test_the_guard_can_handle_rope_the_runner_carries_an_unread_copy(self):
        c = night_watch()
        raw = c.dumps()
        c = Chronicle.loads(raw)
        self.assertEqual(c.dumps(), raw)
        witness = watch_lesson(c, "witness")
        self.assertEqual(len(witness.witnessed), 1)
        self.assertFalse(witness.practice or witness.performances or witness.received)
        runner = watch_lesson(c, "runner")
        self.assertEqual(runner.carrying, ("copy",))
        self.assertFalse(runner.received or runner.witnessed or runner.mastery)
        self.assertFalse(c.known("runner"))
        self.assertIn("wrist loop", c.known("clerk")[0].statement)
        self.assertNotIn("wrist loop", c.known("guard")[0].statement)
        guard = watch_lesson(c, "guard")
        self.assertEqual(guard.received, ("copy",))
        self.assertEqual(guard.mastery, "Familiar")
        self.assertEqual(len(guard.practice), 1)
        self.assertIn("rope", guard.practice[0][1].conditions)
        self.assertIn("rope", guard.performances[0].observation)
        self.assertIsNone(c.martial.mastery("guard", "blanket"))
        self.assertFalse(c.martial.assess("guard", "hook", conditions=("chain",)).possible)
        self.assertEqual(raw, c.dumps())

    def test_reading_a_correction_does_not_improve_the_turn(self):
        c = night_watch()
        c.letters.write("note", "clerk", "lesson", "Leave the wrist loop open.",
                        source="Yin's correction", previous="copy", correction=True)
        c.letters.deliver("note", ("guard",))
        result = c.paths.transmission("guard", "hook", editions=("page", "copy", "note", "note"))
        self.assertEqual(result.received, ("copy", "note"))
        self.assertEqual(result.mastery, "Familiar")
        self.assertEqual(len(result.performances), 1)
        self.assertEqual(c.letters.lineage("note"), ("page", "copy", "note"))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
