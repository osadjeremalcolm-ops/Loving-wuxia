import json
import unittest
from dataclasses import replace

from living_wuxia.chronicle import Chronicle
from living_wuxia.geography import Place
from living_wuxia.identity import Body
from living_wuxia.red_ferry import cancel_sailing, red_ferry, swear


class ReadingTests(unittest.TestCase):
    def test_unavailable_participants_cannot_complete_a_quayside_scene(self):
        for scene, parties, listeners in (
            (cancel_sailing, ("pilot", "guide"), ("guide",)),
            (swear, ("guide", "pilot", "parent"), ("pilot", "parent")),
        ):
            for who in parties:
                for issue in ("absent", "ended", "dormant", "disconnected", "deaf"):
                    if issue == "deaf" and who not in listeners:
                        continue
                    with self.subTest(scene=scene.__name__, who=who, issue=issue):
                        c = red_ferry()
                        for party in ("guide", "parent"):
                            c.social.answer("passage", party, "accept")
                        if issue == "absent":
                            c.atlas.add_place("town", Place("river", "The upper town"))
                            c.atlas.locate(who, "town", reason="Visits the market")
                        elif issue == "disconnected":
                            c.people.link(who, False, reason="The channel breaks.")
                        elif issue == "deaf":
                            c.people.change_form(who, Body("Human", senses=("sight",)),
                                                 reason="A spell silences the quay.")
                        else:
                            c.people.set_state(who, issue, reason="A sudden illness")
                        before = c.dumps()
                        with self.assertRaises(ValueError):
                            scene(c)
                        self.assertEqual(c.dumps(), before)
                        self.assertEqual(c.known("guide", "sailing"), ())
                        self.assertTrue(c.readings.current("reed"))
                        self.assertTrue(c.readings.current("shell"))

    def test_common_root_divergent_meanings_and_independent_witness(self):
        c = red_ferry()
        readings = c.readings
        slip, shell = (readings.get(k).reading for k in ("reed", "shell"))
        self.assertEqual(slip.observation, shell.observation)
        self.assertNotEqual(slip.interpretation, shell.interpretation)
        self.assertEqual(readings.sources(("reed", "shell")), ("winter roll",))
        new = replace(slip, sources=("deckhand", "winter roll"), interpretation="The boat waits.")
        readings.cast("third", "reed", new, horizon=90, costs={"breath": 1})
        self.assertEqual(readings.sources(("reed", "shell", "third")), ("winter roll", "deckhand"))
        self.assertEqual(len(c.known("guide", "ferry")), 2)
        self.assertNotIn("winter roll", str(c.known("guide")))
        self.assertNotIn("replacement rudder", str(c.known("guide")))
        self.assertEqual(c.known("parent"), ())
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_price_paid_once_and_failed_attempts_leave_no_trace(self):
        c = red_ferry()
        r = c.readings
        item = r.get("reed")
        self.assertEqual(item.costs, (("breath", 1),))
        self.assertEqual(c.reserves.get("reed", "breath").amount, 1)
        before = c.dumps()
        for key, cost, horizon in (("reed", 1, 90), ("again", 2, 90), ("again", 1, 0)):
            with self.assertRaises(ValueError):
                r.cast(key, "reed", item.reading, horizon=horizon, costs={"breath": cost})
        with self.assertRaises(ValueError):
            replace(item.reading, sources=())
        self.assertEqual(c.dumps(), before)
        r.cast("again", "reed", item.reading, horizon=90, costs={"breath": 1})
        self.assertEqual(Chronicle.loads(c.dumps()).reserves.get("reed", "breath").amount, 0)
        with self.assertRaises(ValueError):
            r.cast("last", "reed", item.reading, horizon=90, costs={"breath": 1})

    def test_cancelled_crossing_changes_conditional_forecast_only(self):
        c = red_ferry()
        old = c.readings.get("reed")
        with self.assertRaises(ValueError):
            c.readings.intervene("reed", "sunset", change="Late clouds")
        cancel_sailing(c)
        for key in ("reed", "shell"):
            self.assertFalse(c.readings.current(key))
            event, = c.readings.get(key).interventions
            self.assertEqual(event.condition, "morning sailing")
        self.assertEqual(old.reading, c.readings.get("reed").reading)
        self.assertEqual(old.interventions, ())
        self.assertEqual(len(c.known("guide", "sailing")), 1)
        with self.assertRaises(ValueError):
            c.readings.intervene("reed", "morning sailing", change="Again")
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_fixed_image_survives_intervention_until_local_horizon(self):
        c = red_ferry(fixed=True)
        cancel_sailing(c)
        c.change_rate("river", 2, "Time quickens on the river.")
        c.advance(119)
        self.assertTrue(c.readings.current("reed"))
        c.advance(1)
        self.assertFalse(c.readings.current("reed"))
        self.assertFalse(Chronicle.loads(c.dumps()).readings.current("shell"))

    def test_late_interventions_and_tampered_saves_are_rejected(self):
        c = red_ferry()
        c.advance(240)
        with self.assertRaises(ValueError):
            c.readings.intervene("shell", "morning sailing", change="Late notice")
        raw = json.loads(c.dumps())
        event = next(e for e in raw["events"] if e[:2] == ["reading", "cast"])
        event[4]["fixed"] = "yes"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(raw))
