"""A quiet evening has a cost. A pleasant sound can be its whole reward."""

from dataclasses import replace
import unittest

from living_wuxia import Chronicle
from living_wuxia.green_stones import green_stones, listen, spin


def next_pass(c):
    window = c.calendar.next("pass")
    c.advance(c.reference_duration("stones", window.start - c.reading("stones")))


class GreenStonesTests(unittest.TestCase):
    def test_the_pair_sound_without_intervention_and_the_cause_remains_private(self):
        c = green_stones()
        self.assertFalse(c.people.bodies_in("stones"))
        self.assertEqual(len(c.known("owner", "stones")), 2)
        self.assertIn("ribbon of air", c.fact("song"))
        before = c.dumps()
        with self.assertRaises(ValueError):
            listen(c)
        self.assertEqual(c.dumps(), before)
        next_pass(c)
        self.assertEqual(listen(c), (1, 2))
        entry = c.interiors.get("stones")
        self.assertEqual(entry.cause, c.fact("song"))
        self.assertNotIn("ribbon of air", c.known("owner")[-1].statement)
        self.assertFalse(c.known("owner", "song"))
        self.assertEqual(c.reserves.get("owner", "qi").amount, 5)
        copy = Chronicle.loads(c.dumps())
        with self.assertRaises(ValueError):
            listen(copy)
        self.assertEqual(copy.dumps(), c.dumps())

    def test_real_evenings_carry_across_a_save_and_the_chord_recurs(self):
        c = green_stones()
        before = c.progression.get("owner")
        for number in range(3, 8):
            entry = spin(c, number)
            self.assertEqual(entry.when, (number - 3) * 1440 + 180)
            self.assertEqual(entry.local, entry.when * 6)
            self.assertEqual(c.reserves.get("owner", "qi").amount, 7 - number)
            c.advance(1440 - 180)
            c = Chronicle.loads(c.dumps())
        all_seven = tuple(range(1, 8))
        self.assertEqual(listen(c), all_seven)
        saved = c.dumps()
        with self.assertRaises(ValueError):
            spin(c, 7)
        self.assertEqual(c.dumps(), saved)
        c.advance(5 * 1440)
        self.assertEqual(listen(c), all_seven)
        self.assertIn("Seven notes", c.interiors.get("stones").change)
        self.assertEqual(c.progression.get("owner"), before)
        self.assertEqual(c.atlas.position("owner"), "bench")
        self.assertFalse(c.people.bodies_in("stones"))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_a_reversal_can_silence_the_close_pair_or_bring_another_voice(self):
        c = green_stones()
        spin(c, 1)
        next_pass(c)
        self.assertFalse(listen(c))
        spin(c, 1)
        c.advance(1440 - 180)
        spin(c, 6)
        next_pass(c)
        self.assertEqual(listen(c), (1, 2, 6))
        self.assertEqual(len(c.interiors.habitat_history("rim")), 4)

    def test_the_cost_is_paid_in_coastal_time_and_the_turn_is_reversible(self):
        c = green_stones()
        c.change_rate("coast", 2, "The outer tide turns")
        c.change_rate("stones", 3, "The hoop slows")
        entry = spin(c, 4)
        self.assertEqual((entry.when, entry.local), (90, 540))
        self.assertEqual(c.people.experience("owner").active, 180)
        c.advance((1440 - 180) // 2)
        spin(c, 4)
        next_pass(c)
        self.assertEqual(listen(c), (1, 2))

    def test_invalid_attempts_never_take_time_or_power(self):
        for stone in (False, 0, 8, 3.0):
            c = green_stones()
            raw = c.dumps()
            with self.assertRaises(ValueError):
                spin(c, stone)
            self.assertEqual(c.dumps(), raw)
        for prevent in (
            lambda c: c.people.attend("owner", ()),
            lambda c: c.people.set_state("owner", "dormant", reason="Asleep"),
            lambda c: c.people.change_form("owner", replace(c.people.body("owner"), senses=()),
                                           reason="Inward touch has faded"),
            lambda c: c.progression.influence("rest", "owner", "seal", ("turn a stone",),
                                               source="A teacher's seal"),
            lambda c: c.advance(1),
            lambda c: c.calendar.cancel("quiet", 18 * 60, reason="The mill must run tonight."),
            lambda c: c.interiors.release("stones", support="Silver", reason="Left in a hoop"),
        ):
            c = green_stones()
            prevent(c)
            before = c.dumps()
            with self.assertRaises(ValueError):
                spin(c, 5)
            self.assertEqual(c.dumps(), before)
