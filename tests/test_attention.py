"""Phase III.13 control, local perception and independence examples."""

from dataclasses import FrozenInstanceError, asdict
from itertools import combinations
import json
import unittest

from living_wuxia.attention import Attachment, Mind


class AttentionTests(unittest.TestCase):
    def setUp(self):
        self.maker = Mind(
            (Attachment("yard", passive=True), Attachment("clay")),
            focus=("clay",),
        ).direct("clay", "gripping tile")

    def test_tile_maker_can_speak_or_adjust_but_keeps_her_grip(self):
        talking = self.maker.attend(("yard",))
        self.assertTrue(talking.can_direct("yard"))
        self.assertFalse(talking.can_direct("clay"))
        self.assertFalse(talking.can_sense("clay"))
        self.assertEqual(talking.attachment("clay").hold, "gripping tile")
        with self.assertRaises(ValueError):
            talking.direct("clay", "caught second tile")
        with self.assertRaises(ValueError):
            talking.direct("clay", None)
        free = talking.attend(("clay",)).direct("clay", None)
        self.assertIsNone(free.attachment("clay").hold)
        self.assertEqual(self.maker.attachment("clay").hold, "gripping tile")

    def test_noise_reaching_ordinary_ears_needs_no_control_of_the_yard(self):
        self.assertFalse(self.maker.can_direct("yard"))
        self.assertTrue(self.maker.can_sense("yard"))
        self.assertTrue(self.maker.can_sense("clay"))
        resting = self.maker.attend(())
        self.assertTrue(resting.can_sense("yard"))
        self.assertFalse(resting.can_sense("clay"))
        self.assertFalse(resting.link("yard", False).can_sense("yard"))
        self.assertEqual(resting.focus, ())

    def test_severed_copper_line_and_restoration_are_separate_from_refocusing(self):
        broken = self.maker.link("clay", False)
        self.assertEqual(broken.focus, ())
        self.assertFalse(broken.can_sense("clay"))
        self.assertEqual(broken.attachment("clay").hold, "gripping tile")
        with self.assertRaises(ValueError):
            broken.attend(("clay",))
        with self.assertRaises(ValueError):
            broken.direct("clay", None)
        slipped = broken.settle("clay", None)
        self.assertIsNone(slipped.attachment("clay").hold)
        self.assertFalse(slipped.attachment("clay").connected)
        restored = broken.attend(("yard",)).link("clay", True)
        self.assertEqual(restored.focus, ("yard",))
        self.assertFalse(restored.can_direct("clay"))
        self.assertEqual(restored.attend(("clay",)), self.maker)

    def test_concurrent_focus_survives_losing_only_one_channel(self):
        mind = Mind(capacity=2)
        for body in ("first", "second", "third"):
            mind = mind.attach(Attachment(body))
        self.assertEqual(mind.focus, ())
        for size in range(3):
            for selection in combinations(("first", "second", "third"), size):
                self.assertEqual(mind.attend(selection).focus, selection)
        with self.assertRaisesRegex(ValueError, "capacity"):
            mind.attend(("first", "second", "third"))
        both = mind.attend(("first", "second")).direct("second", "bow raised")
        result = both.link("first", False).direct("second", "bow lowered")
        self.assertEqual(result.focus, ("second",))
        self.assertEqual(result.attachment("second").hold, "bow lowered")
        self.assertEqual(result.attend(("second", "third")).capacity, 2)

    def test_independent_singers_share_no_future_control(self):
        pair = Mind((Attachment("inside"), Attachment("outside")), ("inside", "outside"), 2)
        continuing, new = pair.direct("outside", "bowing").separate("outside")
        self.assertEqual(continuing.focus, ("inside",))
        self.assertEqual(continuing.capacity, 2)
        self.assertEqual(new, Mind((Attachment("outside", hold="bowing"),), ("outside",)))
        with self.assertRaises(KeyError):
            continuing.direct("outside", "returning")
        with self.assertRaises(KeyError):
            new.can_sense("inside")
        self.assertIsNone(new.direct("outside", None).attachment("outside").hold)
        self.assertIsNone(continuing.attachment("inside").hold)
        self.assertEqual(pair.focus, ("inside", "outside"))

    def test_independence_can_follow_disconnection_and_leave_a_bodiless_mind(self):
        old = Mind((Attachment("puppet", False, "standing"),))
        self.assertFalse(old.can_direct("puppet"))
        remaining, new = old.separate("puppet")
        self.assertEqual(remaining, Mind())
        self.assertTrue(new.can_direct("puppet"))
        self.assertEqual(new.attachment("puppet").hold, "standing")
        self.assertFalse(old.attachment("puppet").connected)

    def test_control_requires_membership_and_unambiguous_identifiers(self):
        for op in (
            lambda: self.maker.attend(("unknown",)),
            lambda: self.maker.can_direct("unknown"),
            lambda: self.maker.link("unknown", True),
            lambda: self.maker.settle("unknown", None),
            lambda: self.maker.separate("unknown"),
        ):
            with self.assertRaises(KeyError):
                op()
        with self.assertRaises(ValueError):
            self.maker.attach(Attachment(" clay "))
        with self.assertRaises(ValueError):
            Mind(self.maker.bodies, ("yard", " yard "), capacity=2)
        with self.assertRaises(ValueError):
            self.maker.attend(("clay", "yard"))
        self.assertEqual(self.maker.attachment(" clay ").body, "clay")

    def test_invalid_datatypes_and_empty_holds(self):
        for invalid in (False, True, "1", 1.0, None):
            with self.assertRaises(TypeError):
                Mind(capacity=invalid)
        for invalid in (0, -1):
            with self.assertRaises(ValueError):
                Mind(capacity=invalid)
        for invalid in (0, 1, None, "false", []):
            with self.assertRaises(TypeError):
                Attachment("body", passive=invalid)
            with self.assertRaises(TypeError):
                self.maker.link("yard", invalid)
        for invalid in ("", " ", 7, True):
            with self.assertRaises(ValueError):
                Attachment(invalid)
            with self.assertRaises(ValueError):
                self.maker.direct("clay", invalid)
        for value in ("clay", {"clay"}, None):
            with self.assertRaises(TypeError):
                self.maker.attend(value)
        with self.assertRaises(TypeError):
            self.maker.attach("unknown")

    def test_immutable_snapshot_and_json_round_trip(self):
        bodies = list(self.maker.bodies)
        focus = list(self.maker.focus)
        saved = Mind(bodies, focus)
        bodies.clear()
        focus.clear()
        self.assertEqual(saved, self.maker)
        with self.assertRaises(FrozenInstanceError):
            saved.capacity = 2
        with self.assertRaises(FrozenInstanceError):
            saved.attachment("clay").hold = None
        data = json.loads(json.dumps(asdict(saved)))
        restored = Mind([Attachment(**row) for row in data["bodies"]],
                        data["focus"], data["capacity"])
        self.assertEqual(saved, restored)
