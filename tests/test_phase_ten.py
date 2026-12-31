"""Player disclosures, keeper journals and an earlier campaign's first Phase X event."""

from contextlib import redirect_stdout
from io import StringIO
import json
import unittest

from living_wuxia import Body, Chronicle, Person, Safeguard, Support
from living_wuxia.__main__ import heaven_demo
from living_wuxia.dying_star import dying_star, pursuit, reconstruct, shatter


class HeavenOpenings(unittest.TestCase):
    def test_each_opening_limits_its_observer_and_keeps_the_cause_for_replay(self):
        for scene, visible, private in (
            ("terrace", "wooden sandals", "blue heel"),
            ("shrine", "white ox", "blade of her brush"),
            ("orchard", "three rafters", "a burning sandal"),
            ("ferry", "empty under the first snow", "a replacement rudder"),
            ("drum", "bronze pipe", "second gong"),
            ("kiln", "twelve kilns", "hairline crack"),
            ("sixth", "sixth bowl", "bitter orange"),
            ("judge", "clay fish", "hollow oar"),
            ("lantern", "roasted chestnuts", "sliver of their door"),
            ("ghost", "proper stool", "waxed seam"),
        ):
            with self.subTest(scene=scene):
                text = StringIO()
                with redirect_stdout(text):
                    raw = heaven_demo(scene).dumps()
                self.assertIn(visible, text.getvalue())
                self.assertNotIn(private, text.getvalue())
                self.assertIn(private, raw)
                self.assertEqual(Chronicle.loads(raw).dumps(), raw)
                data = json.loads(raw)
                self.assertEqual(data["format"], "lw-10")
                data["format"] = "lw-9"
                with self.assertRaises(ValueError):
                    Chronicle.loads(json.dumps(data))

    def test_last_anchor_lost_closes_a_registered_trace(self):
        c = dying_star()
        c.souls.trace("sai", "listener", basis="The mantle holds her last heat.")
        c.reserves.spend("listener", {"mantle": 4}, reason="All four panels torn away.")
        shatter(c, "listener")
        self.assertEqual(c.people.experience("listener").state, "ended")
        self.assertEqual(Chronicle.loads(c.dumps()).souls.get("sai").state, "gone")

    def test_supported_reconstruction_keeps_the_original_person_and_cost(self):
        c = dying_star()
        c.souls.trace("shen", "caller", basis="The unbroken note.")
        pursuit(c)
        shatter(c, "caller")
        self.assertEqual(c.people.experience("caller").state, "dormant")
        c.advance(3)
        reconstruct(c, "caller", bell="mast")
        c = Chronicle.loads(c.dumps())
        self.assertEqual(c.souls.get("shen").place, "deck")
        self.assertEqual(len(c.souls.history("shen")), 1)
        self.assertEqual(c.reserves.get("caller", "mast").amount, 0)

    def test_new_observer_in_a_phase_nine_save_does_not_inherit_rank_or_reserves(self):
        raw = dying_star().dumps()
        c = Chronicle.loads(raw)
        self.assertEqual(c.dumps(), raw)
        self.assertEqual(json.loads(raw)["format"], "lw-9")
        s = c.souls
        s.trace("note", "caller", basis="A final note can cross a listening shell.")
        s.provide("shell", Support("Listening shell", "The old note still sounds.", place="rim"))
        s.prepare("voice", "note", Safeguard("ghost", "shell", "answer",
                                             "Take the shell as a body.", memories=(0,)))
        s.die("note", cause="The rim collapses.", remains="Cracked stone",
              continuation="A last echo remains.")
        s.intervene("voice", trigger="answer", result="The shell answers.",
                    successor="echo", person=Person("Returning Note"), body=Body("Shell"))
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(json.loads(copy.dumps())["format"], "lw-10")
        self.assertEqual(copy.progression.get("caller").rank, 19)
        with self.assertRaises(KeyError):
            copy.progression.get("echo")
        with self.assertRaises(KeyError):
            copy.reserves.get("echo", "breath")
        self.assertEqual(len(copy.known("echo")), 1)
        self.assertFalse(copy.arts.assess("road", "echo", conditions=("ringing",)).possible)
        self.assertEqual(copy.dumps(), c.dumps())
