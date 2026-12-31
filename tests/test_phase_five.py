"""Phase V scenarios expose the next decision and preserve the private journal."""

from contextlib import redirect_stdout
from io import StringIO
import json
import unittest

from living_wuxia import Chronicle
from living_wuxia.__main__ import blanket_demo, panels_demo, pines_demo, poles_demo
from living_wuxia.summer import little_summer
from living_wuxia.white_pines import PRIZE


class PhaseFiveTests(unittest.TestCase):
    def scene(self, demo):
        text = StringIO()
        with redirect_stdout(text):
            raw = demo().dumps()
        c = Chronicle.loads(raw)
        self.assertEqual(c.dumps(), raw)
        self.assertEqual(json.loads(raw)["format"], "lw-5")
        return text.getvalue(), c

    def test_the_first_martial_event_upgrades_an_existing_journal(self):
        original = little_summer().dumps()
        self.assertEqual(json.loads(original)["format"], "lw-4")
        c = Chronicle.loads(original)
        self.assertEqual(c.dumps(), original)
        c.meetings.create("gift", "A lesson on the quay")
        data = json.loads(c.dumps())
        self.assertEqual(data["format"], "lw-5")
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
        data["format"] = "lw-4"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_the_companion_is_still_deciding(self):
        text, c = self.scene(poles_demo)
        self.assertIn("wait for your word", text)
        self.assertNotIn("spring floods", text)
        self.assertFalse(c.social.agreed(c.bouts.get("deck").proposal))

    def test_loading_rack_uses_the_captains_briefing(self):
        text, c = self.scene(panels_demo)
        self.assertIn("10:00", text)
        self.assertIn("12:30", text)
        self.assertNotIn("hinges", text)
        self.assertIn("hinges", c.escorts.risks("panels")[0])
        self.assertEqual(c.atlas.position("reed"), "willowwake")

    def test_winter_openings_preserve_entry_and_the_last_decision(self):
        text, c = self.scene(pines_demo)
        self.assertIn("Two places", text)
        self.assertFalse(c.meetings.get(PRIZE).locked)
        text, c = self.scene(blanket_demo)
        self.assertIn("Yun · 2", text)
        self.assertNotIn("teaching post", text)
        self.assertEqual(c.bouts.get("afternoon").status, "live")
        self.assertFalse(c.meetings.get(PRIZE).winners)
