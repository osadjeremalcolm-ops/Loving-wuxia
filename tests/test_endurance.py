"""XVII.8–10. One clock, several costs, and no unearned healing or verdict."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia.bell_silk import bell_silk
from living_wuxia.chronicle import Chronicle
from living_wuxia.endurance import Injury, Pace
from living_wuxia.geography import Place
from living_wuxia.identity import Body, Person
from living_wuxia.intervals import Turning
from living_wuxia.reed_screen import ALONE, FED, reed_screen, reed_watch
from living_wuxia.reserves import Reserve
from living_wuxia.wind_steps import wind_steps


class SustainedWork(unittest.TestCase):
    def restored(self, c):
        text = c.dumps()
        saved = Chronicle.loads(text)
        self.assertEqual(saved.dumps(), text)
        return saved

    def unchanged(self, c, fn, *args, **kwargs):
        text = c.dumps()
        with self.assertRaises((KeyError, TypeError, ValueError)):
            fn(*args, **kwargs)
        self.assertEqual(text, c.dumps())

    def test_courier_count_charges_once(self):
        c = self.restored(wind_steps())
        self.assertEqual(c.now, 51)
        rows = c.reserves.history("courier", "wind")
        self.assertEqual([row.reserve.amount for row in rows], [8, 7, 6, 4, 3, 5])
        self.assertEqual([row.kind for row in rows], ["set", "spend", "spend", "spend",
                                                       "sustain", "sustain"])
        self.assertEqual([r.when for r in rows[-2:]], [11, 51])
        self.assertEqual(c.scenes.resume("courier").clock, "08:50")
        self.unchanged(c, c.reserves.spend, "courier", {"wind": 4}, reason="Four in a breath.")
        self.assertEqual(len(c.channels.uses("courier")), 3)

    def test_wheel_work_whole_or_split_reaches_same_result(self):
        for parts in (1, 3, 8):
            c = reed_watch()
            for i in range(parts):
                result = c.endurance.step(str(i), FED, until=300 + (i + 1) * 120 // parts,
                                          reason="Not a single change of tempo.")
            self.assertTrue(result.boundary.endpoint)
            self.assertFalse(result.depleted)
            self.assertEqual((c.now, c.reading("lake"), c.intervals.current().elapsed),
                             (120, 420, 120))
            self.assertEqual(c.people.experience("keeper").elapsed, 120)
            rows = c.reserves.history("keeper", "screen")
            self.assertEqual((sum(r.consumed for r in rows), sum(r.yielded for r in rows),
                              rows[-1].reserve.amount), (24, 16, 4))
            self.restored(c)

    def test_no_free_continuation_when_the_feed_stops(self):
        c = self.restored(reed_screen())
        self.assertEqual(c.reserves.get("keeper", "screen").amount, 8)
        self.unchanged(c, c.endurance.step, "more", ALONE, reason="No answer yet.")
        self.assertEqual(c.known("archer", "screen")[-1].statement,
                         "The curtain still spans the steps.")
        self.assertFalse(c.known("archer", "line"))
        c.intervals.resume("Keep covering the steps.")
        before = c.dumps()
        forecast = c.endurance.preview(ALONE)
        self.assertEqual(c.dumps(), before)
        self.assertEqual((forecast.boundary.when, forecast.boundary.duration), (100, 40))
        self.assertEqual(forecast.depleted, (("keeper", "screen"),))
        self.assertEqual(c.endurance.step("more", ALONE, reason="No wheel."), forecast)
        self.assertEqual(c.reading("lake"), 400)
        self.unchanged(c, c.endurance.step, "again", ALONE, reason="No cover left.")
        self.assertEqual(self.restored(c).endurance.get("more"), forecast)

    def test_scheduled_interruption_and_exact_tie_at_the_limit(self):
        c = reed_watch()
        c.intervals.schedule("runner", Turning("lake", 360, "Relief arrives", "Can they help?"))
        c.intervals.schedule("drum", Turning("lake", 360, "Drum sounds", "Did relief hear?"))
        self.assertEqual(c.intervals.intersections(59), (59, ()))
        self.assertEqual(c.intervals.intersections(60), (60, ("drum", "runner")))
        result = c.endurance.step("alone", ALONE, reason="No wheel today.")
        self.assertEqual(result.boundary.due, c.intervals.due())
        self.assertEqual(result.depleted, (("keeper", "screen"),))
        self.assertFalse(result.boundary.endpoint)
        self.assertEqual(c.intervals.intersections(1), (0, ("drum", "runner")))
        self.unchanged(c, c.endurance.step, "rest", replace(ALONE, draw=0, restore=1),
                       reason="The relief still has a decision.")
        self.restored(c)

    def test_intersections_outside_a_delegated_span(self):
        c = Chronicle()
        c.add_world("lake")
        c.add_world("star", 7)
        c.intervals.schedule("sign", Turning("star", 5, "Return", "Look up?"))
        self.assertEqual(c.intervals.intersections(1), (Fraction(5, 7), ("sign",)))
        self.unchanged(c, c.intervals.intersections, -1)
        self.unchanged(c, c.endurance.step, "turn", FED, reason="No span.")
        self.assertEqual(c.now, 0)

    def test_two_clocks_one_duration_even_after_a_rate_change(self):
        c = reed_watch()
        c.add_world("inside", 2, parent="lake")
        c.atlas.add_place("fan", Place("inside", "Folded fan"))
        c.people.add_person("child", Person("Reed"), Body("Spirit"), place="fan")
        c.reserves.set("child", "ink", Reserve(3, 3, 1), reason="A full brush.")
        ink = Pace("child", "ink", 1, draw=1)
        self.assertEqual(c.endurance.preview(FED, ink).boundary.duration, Fraction(3, 2))
        c.change_rate("inside", 7, "The fan opens.")
        result = c.endurance.step("fan", FED, ink, reason="Elsewhere the ink is running out.")
        self.assertEqual(c.now, Fraction(3, 7))
        self.assertEqual(c.reading("inside"), 3)
        self.assertEqual(c.people.experience("child").elapsed, 3)
        self.assertEqual(result.depleted, (("child", "ink"),))
        self.assertEqual(result.flows[0].after, 12 - Fraction(1, 35))
        self.assertEqual(result.flows[1].elapsed, 3)
        self.restored(c)

    def test_direct_feed_can_match_or_exceed_current_load(self):
        c = reed_watch()
        c.reserves.set("keeper", "lamp", Reserve(0, 4, 2, condition="Cracked"),
                       reason="The last watch left it empty.")
        light = Pace("keeper", "lamp", 2, draw=1, restore=1)
        steady = c.endurance.step("low", FED, light, reason="A tiny flame.", until=320)
        self.assertFalse(steady.depleted)
        self.assertEqual(steady.flows[1].after, 0)
        extra = c.endurance.step("high", FED, replace(light, restore=2),
                                 reason="An hour and forty minutes of oil.")
        self.assertEqual(extra.flows[1].after, 4)
        self.assertEqual(extra.flows[1].overflow, 46)
        self.assertEqual(c.reserves.get("keeper", "lamp").condition, "Cracked")
        self.restored(c)

    def test_no_repeated_payment_or_extension_of_consent(self):
        c = reed_watch()
        self.unchanged(c, c.endurance.step, "x", FED, reason="Too long.", until=421)
        self.unchanged(c, c.endurance.step, "x", FED, reason="Zero.", until=300)
        self.unchanged(c, c.endurance.step, "x", FED, FED, reason="Twice.")
        c.endurance.step("x", FED, reason="An hour.", until=360)
        c = self.restored(c)
        self.unchanged(c, c.endurance.step, "x", FED, reason="An hour.")
        self.assertEqual(c.reserves.get("keeper", "screen").amount, 8)
        self.assertEqual(c.now, 60)

    def test_invalid_last_demands_leave_every_balance_intact(self):
        c = reed_watch()
        c.reserves.set("potter", "soul", Reserve(5, 5, 2, innate=True), reason="Five seasons.")
        soul = Pace("potter", "soul", 60, draw=1)
        for bad in (soul, replace(soul, pool="other"), replace(soul, body="gone"),
                    replace(soul, draw=3, restore=3, consequence="Still too much.")):
            self.unchanged(c, c.endurance.step, "supply", FED, bad, reason="Last effort.")
            self.assertEqual(c.now, 0)
            self.assertEqual(c.reserves.get("keeper", "screen").amount, 12)
            self.assertEqual(c.intervals.current().elapsed, 0)
        c.endurance.step("supply", FED, replace(soul, consequence="Lose two seasons."),
                         reason="The last of the clay spirits protects the queue.")
        last = self.restored(c).reserves.history("potter", "soul")[-1]
        self.assertEqual((last.reserve.amount, last.consequence), (3, "Lose two seasons."))

    def test_limits_apply_to_real_uses_and_to_later_work(self):
        c = wind_steps()
        before = c.endurance.history("courier", "vent")[0]
        c.reserves.recover("courier", "wind", 3, reason="Further rest.")
        blocked = Pace("courier", "wind", 1, draw=1, uses=("left bank",))
        c.intervals.begin("try", "courier", 531, activity="Check balance.", limits="Grounded.",
                          interrupt_for="Bad air.")
        self.unchanged(c, c.endurance.step, "test", blocked, reason="Bank left.")
        c.endurance.require("courier", "straight glide")
        self.unchanged(c, c.endurance.injure, "courier", "vent", before.injury, evidence="Twice.")
        c.endurance.reassess("courier", "vent", replace(before.injury, care="New seams."),
                             evidence="Aunt Feng has sewn the lining.")
        self.unchanged(c, c.endurance.require, "courier", "left bank")
        c.endurance.reassess("courier", "vent", None, evidence="A grounded fill holds.")
        c.endurance.step("test", blocked, reason="Bank left.")
        self.assertFalse(c.endurance.active("courier"))
        self.assertEqual(len(self.restored(c).endurance.history("courier", "vent")), 3)
        self.unchanged(c, c.endurance.reassess, "courier", "vent", None, evidence="Again.")

    def test_lost_body_or_ended_life_keeps_earlier_work_only(self):
        c = reed_watch()
        c.people.attach("keeper", "shell", Body("Clay"), place="mill", reason="A made body.")
        c.reserves.set("shell", "paint", Reserve(1, 1, 1), reason="Fresh.")
        c.people.lose_body("shell", reason="Shattered.")
        self.unchanged(c, c.endurance.step, "x", FED, Pace("shell", "paint", 1, draw=1),
                       reason="Paint.")
        c.people.set_state("keeper", "ended", reason="The curtain fails.")
        self.unchanged(c, c.endurance.step, "x", FED, reason="Late.")
        self.restored(c)

    def test_inactive_person_can_rest_but_cannot_act_deliberately(self):
        c = reed_watch()
        c.reserves.set("potter", "breath", Reserve(1, 3, 1), reason="Hauling clay.")
        c.people.set_state("potter", "dormant", reason="Asleep.")
        recover = Pace("potter", "breath", 60, restore=1)
        self.unchanged(c, c.endurance.step, "x", FED, replace(recover, uses=("chant",)),
                       reason="Chant.")
        c.endurance.step("x", FED, recover, reason="Sleep through the assault.")
        self.assertEqual(c.reserves.get("potter", "breath").amount, 3)
        self.restored(c)

    def test_third_morning_is_still_open(self):
        c = self.restored(bell_silk())
        self.assertEqual(c.now, 2910)
        self.assertEqual(c.reserves.get("singer", "breath").amount, Fraction(29, 2))
        self.assertEqual(c.reserves.get("drummer", "breath").amount, 14)
        self.assertTrue(c.intervals.current().paused)
        self.assertEqual(c.bouts.get("bells").status, "paused")
        self.assertIsNone(c.bouts.get("bells").winner)
        self.assertFalse(c.known("drummer", "string"))
        self.unchanged(c, c.endurance.require, "singer", "high trill")
        c.endurance.require("singer", "low note", "speak")
        self.assertEqual(c.bouts.exchange("bells", "concede", "A dance.", actor="singer").winner,
                         "drummer")

    def test_replay_checks_boundary_and_minimum_format(self):
        data = json.loads(reed_screen().dumps())
        self.assertEqual(data["format"], "lw-17")
        row = next(x for x in data["events"] if x[:2] == ["endurance", "step"])
        for index, value in ((-1, []), (-2, "61"), (-3, "foo"), (2, "")):
            old = row[index]
            row[index] = value
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
            row[index] = old
        data["format"] = "lw-16"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_ordinary_intervals_and_reserves_still_use_earlier_format(self):
        c = reed_watch()
        c.intervals.step(until=315)
        c.reserves.spend("keeper", {"screen": 1}, reason="One release.")
        self.assertEqual(json.loads(c.dumps())["format"], "lw-16")
        self.assertEqual(self.restored(c).reading("lake"), 315)

    def test_invalid_rates_and_incomplete_conditions_are_rejected(self):
        for item in ({"per": 0}, {"per": True}, {"draw": 0, "restore": 0}, {"draw": 3.0},
                     {"restore": -1}, {"uses": ("a", "a")}, {"draw": 0, "consequence": "x"}):
            with self.assertRaises((TypeError, ValueError)):
                replace(FED, **item)
        with self.assertRaises(ValueError):
            Injury("Wing", "Hiss", "Crosswind", "Cannot glide.", "Tear", "A pin", "")
