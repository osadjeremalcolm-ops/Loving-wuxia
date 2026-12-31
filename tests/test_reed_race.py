"""A shorter line and earlier evidence change a live, consensual spar."""

from dataclasses import replace
from fractions import Fraction as F
import json
import unittest

from living_wuxia import Chronicle, Injury, Turning
from living_wuxia.reed_race import START, read_the_heel, reed_race, straight_race, take_the_float


class ReedRaceTests(unittest.TestCase):
    def test_straight_race_only_previews_a_late_response(self):
        c = reed_race()
        before = c.dumps()
        self.assertEqual(json.loads(before)["format"], "lw-23")
        self.assertTrue(c.social.agreed(c.bouts.get("reed").proposal))
        self.assertEqual(c.scenes.player(), "fei")
        self.assertIn("yellow thread", c.scenes.inspect())
        self.assertIn("mirror", c.scenes.inspect(topic="thread"))
        self.assertNotIn("mirror", c.scenes.recall("qiu", "thread")[-1].statement)
        self.assertNotIn("milliseconds", c.scenes.inspect())
        preview = straight_race(c)
        self.assertEqual(preview.margin_us, -22_000)
        self.assertEqual(preview.elapsed_us, 122_000)
        self.assertEqual(c.dumps(), before)

    def test_costs_first_exchange_and_pending_choice_survive_replay(self):
        opening = reed_race().dumps()
        for choose, margin, remaining, clue in (
                (read_the_heel, 8_000, 3, "dry boards"),
                (take_the_float, 14_000, 1, "rolling back")):
            with self.subTest(branch=choose.__name__):
                c = Chronicle.loads(opening)
                point = choose(c)
                result = c.power.race_result("rush")
                self.assertEqual(result.margin_us, margin)
                self.assertIn("You reach the reed first", point.moment)
                self.assertEqual(point.local - START, F(result.elapsed_us, 60_000_000))
                self.assertEqual(c.reserves.get("fei", "stamina").amount, remaining)
                self.assertEqual(c.reserves.get("wen", "qi").amount, 4)
                self.assertIn(clue, c.scenes.inspect(topic="reed"))
                self.assertFalse(c.known("qiu", "reed"))
                self.assertIn("Neither knot", c.scenes.inspect())
                raw = c.dumps()
                clone = Chronicle.loads(raw)
                self.assertEqual(clone.dumps(), raw)
                self.assertEqual(clone.scenes.resume("fei"), point)
                self.assertEqual(clone.power.race_result("rush"), result)
                bout = clone.bouts.get("reed")
                self.assertEqual((bout.status, bout.outcome, bout.winner), ("live", None, None))
                self.assertEqual([e.action for e in bout.exchanges], ["move"])
                for repeat in (read_the_heel, take_the_float):
                    with self.assertRaises(ValueError):
                        repeat(clone)
                self.assertEqual(clone.dumps(), raw)

    def test_individual_reaction_evidence_changes_the_scene_without_settling_the_knot(self):
        data = json.loads(reed_race().dumps())
        reaction = next(e for e in data["events"] if e[:3] == ["power", "calibrate", "read"])
        for delay, marker in ((58_000, "together"), (60_000, "Wen reaches the reed first")):
            reaction[6] = str(delay)
            c = Chronicle.loads(json.dumps(data))
            c.change_rate("sky", 2, reason="Double local pace")
            c.scenes.pause("fei", "Wen crouches.", location="Low practice yard")
            start = c.now
            point = read_the_heel(c)
            self.assertIn(marker, point.moment)
            self.assertEqual(point.local - START, 2 * (c.now - start))
            self.assertIsNone(c.bouts.get("reed").winner)

    def test_no_reserve_or_bout_changes_after_a_failed_start(self):
        for problem in ("withdrawal", "judge away", "pause", "blocked", "short", "seal",
                        "blindfold", "interruption"):
            c = reed_race()
            if problem == "withdrawal":
                c.bouts.answer("reed", "wen", "withdraw")
            elif problem == "judge away":
                c.atlas.locate("qiu", "quay", reason="A summons to the pier")
            elif problem == "pause":
                c.bouts.exchange("reed", "pause", "A splinter in the float")
            elif problem == "blocked":
                c.endurance.injure("fei", "ankle", Injury(
                    "Ankle", "Swelling", "A slip", "Cannot balance", "A fall",
                    "Rest", "Before resuming", blocked=("balance",)), evidence="Unsteady on the beam")
            elif problem == "short":
                c.reserves.spend("fei", {"stamina": 2}, reason="A longer warm-up")
            elif problem == "seal":
                c.progression.influence("seal", "fei", "seal", ("ankle return",), source="Foot binding")
            elif problem == "blindfold":
                c.people.change_form("fei", replace(c.people.body("fei"), senses=("hearing",)),
                                     reason="A blindfold drill")
            else:
                c.intervals.schedule("stop", Turning("sky", START + F(1, 1_200),
                                                     "A warning bell", "Does Qiu call a halt?"))
            c.scenes.pause("fei", "Wen waits on the line.", location="Low practice yard")
            before = c.dumps()
            with self.subTest(problem=problem), self.assertRaises(ValueError):
                take_the_float(c)
            self.assertEqual(c.dumps(), before)
            self.assertEqual(c.reading("sky"), START)
            if problem in ("blocked", "short", "seal"):
                read_the_heel(c)
                self.assertEqual(c.power.race_result("rush").margin_us, 8_000)
