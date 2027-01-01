"""A demonstrated pace measures expenditures without setting the fight's duration."""

from dataclasses import FrozenInstanceError, replace
from fractions import Fraction as F
import unittest

from living_wuxia import Body, Chronicle, Injury, Pace, Person, Place, REALMS, Reserve, Turning
from living_wuxia.tempo import CombatPace, STYLES, TEMPOS, preview_tempo, sustain_tempo, tempo


def yard(*, rank=3, amount=50, rate=1, outlet=20):
    c = Chronicle()
    c.add_world("river", rate, reading=30)
    c.atlas.add_place("yard", Place("river", "Upper yard"))
    c.people.add_person("yan", Person("Yan"), Body("Human"), place="yard")
    c.progression.establish("yan", rank, basis="Survey at the school", functions=("guard",))
    c.reserves.set("yan", "qi", Reserve(amount, 100, outlet), reason="Rest before the trial")
    c.intervals.begin("test", "yan", 630, activity="Hold the line", limits="Stay at the gate",
                      interrupt_for="Lantern falls")
    return c


GRIP = CombatPace("yan", "qi", "intense", cycle=1, use="sword grip", benchmark="low")
BURN = Injury("hand", "Blister", "A hot hilt", "Cannot close fingers", "Dropped blade",
              "Rest", "Test grip again", blocked=("sword grip",))


class TempoTests(unittest.TestCase):
    def replay(self, c):
        original = c.dumps()
        clone = Chronicle.loads(original)
        self.assertEqual(clone.dumps(), original)
        self.assertEqual(c.now, clone.now)
        self.assertEqual(c.reserves.history("yan", "qi"), clone.reserves.history("yan", "qi"))
        return clone

    def reject(self, c, fn, *args, **kwargs):
        original = c.dumps()
        with self.assertRaises((TypeError, ValueError, KeyError)):
            fn(*args, **kwargs)
        self.assertEqual(c.dumps(), original)

    def test_all_thirty_realms_and_no_universal_calendar_above_weeks(self):
        self.assertEqual(tuple(t.rank for t in TEMPOS), tuple(range(1, 31)))
        for r in REALMS:
            t = tempo(r.name)
            self.assertIs(t, tempo(r.rank))
            self.assertTrue(t.intense and t.prolonged and t.recovery)
            self.assertEqual(t.intense_minutes is None, r.rank > 13)
            self.assertEqual(t.prolonged_minutes is None, r.rank > 10)
        self.assertEqual(tempo(1).intense_minutes, (5, 15))
        self.assertEqual(tempo(5).prolonged_minutes, (720, 2880))
        self.assertEqual(tempo(10).prolonged_minutes, (2 * 10080, 8 * 10080))
        self.assertEqual(tempo(13).intense_minutes, (2 * 10080, 8 * 10080))
        self.assertEqual(tempo(20).prolonged, "Potentially beyond ordinary time")
        with self.assertRaises(FrozenInstanceError):
            tempo(3).rank = 4
        for bad in (0, True, 31, "Unknown"):
            with self.assertRaises(ValueError):
                tempo(bad)

    def test_half_store_runs_for_half_a_benchmark_on_the_actual_clock(self):
        c = yard(rate=2)
        original = c.dumps()
        preview = preview_tempo(c, GRIP)
        self.assertEqual(preview.boundary.duration, 5)
        self.assertEqual(preview.flows[0].elapsed, 10)
        self.assertEqual(preview.depleted, (("yan", "qi"),))
        self.assertEqual(c.dumps(), original)
        self.assertEqual(sustain_tempo(c, "hold", GRIP, reason="Wind at the gate"), preview)
        self.assertEqual(self.replay(c).endurance.get("hold"), preview)
        self.assertEqual(c.reading("river"), 40)
        self.assertEqual(c.reserves.get("yan", "qi").amount, 0)
        self.reject(c, sustain_tempo, c, "extra", GRIP, reason="No reserve")

    def test_live_rank_and_actual_output_are_rechecked_before_spending(self):
        c = yard()
        long = replace(GRIP, intensity="prolonged", benchmark="high")
        self.assertEqual(preview_tempo(c, long).boundary.duration, 240)
        c.progression.change("yan", "regression", surviving=2, functions=("guard",),
                             basis="Collapsed circulation", reason="A wound")
        self.assertEqual(preview_tempo(c, long).boundary.duration, 120)
        self.reject(c, sustain_tempo, c, "burst", replace(GRIP, cycle=3),
                    reason="Outlet too narrow")
        self.reject(c, sustain_tempo, c, "duplicate", long, GRIP, reason="Same pool twice")
        result = sustain_tempo(c, "line", long, reason="Guarding through noon")
        self.assertEqual(result.boundary.duration, 120)
        self.assertEqual(self.replay(c).endurance.get("line"), result)

    def test_same_realm_styles_can_have_different_limits_and_restoration(self):
        self.assertEqual([(r.capacity, r.output, r.cost, r.recovery) for r in STYLES.values()],
                         [(2000, 80, 40, 12), (800, 300, 60, 5), (1200, 120, 20, 10)])
        c = yard()
        paces = []
        for key, style in STYLES.items():
            c.reserves.set("yan", key, style.reserve(), reason="Illustrative store")
            paces.append(style.pace("yan", key, cycle=2, use="stance", recovering=True))
        self.assertEqual(preview_tempo(c, *paces).boundary.duration, 32)
        c.intervals.schedule("lantern", Turning("river", 35, "Wick fails", "Can Yan see?"))
        result = sustain_tempo(c, "wind", *paces, reason="A ward renewed between gusts")
        self.assertEqual(result.boundary.due, ("lantern",))
        self.assertEqual([f.after for f in result.flows], [1960, 675, 1200])
        self.assertEqual(self.replay(c).endurance.get("wind"), result)
        self.reject(c, sustain_tempo, c, "again", *paces, reason="A ruling is due")

    def test_injury_blocks_an_action_and_refilling_cannot_clear_it(self):
        c = yard()
        c.endurance.injure("yan", "burn", BURN, evidence="An open hand")
        self.reject(c, sustain_tempo, c, "hold", GRIP, reason="Cannot close fingers")
        rest = Pace("yan", "qi", per=1, restore=STYLES["control"].recovery)
        result = sustain_tempo(c, "sit", rest, reason="In the shade", until=36)
        self.assertEqual((result.flows[0].after, result.flows[0].overflow), (100, 10))
        copy = self.replay(c)
        self.assertEqual(copy.endurance.active("yan"), {"burn": BURN})
        self.reject(copy, preview_tempo, copy, GRIP)
        copy.endurance.reassess("yan", "burn", None, evidence="Full grip demonstrated")
        self.assertEqual(preview_tempo(copy, GRIP).boundary.duration, 20)

    def test_borrowed_function_ends_at_its_last_source_with_no_free_extra_time(self):
        c = yard(rate=2)
        borrowed = replace(GRIP, function="lantern ward", restore=1)
        self.reject(c, preview_tempo, c, borrowed)
        for length in (1, 3):
            c.progression.influence(str(length), "yan", "aid", ("lantern ward",),
                                    source="A visiting elder", duration=length)
        self.reject(c, preview_tempo, c, borrowed, until=631)
        self.assertEqual(preview_tempo(c, borrowed).boundary.local, 36)
        c.progression.influence("ban", "yan", "seal", ("lantern ward",), source="A rival")
        self.reject(c, sustain_tempo, c, "hold", borrowed, reason="Suppressed")
        c.progression.end("ban", reason="Rival withdraws")
        paid = sustain_tempo(c, "hold", borrowed, reason="Use the elder's ward")
        self.assertEqual(paid.boundary.duration, 3)
        self.assertEqual((paid.flows[0].drawn, paid.flows[0].restored), (30, 6))
        copy = self.replay(c)
        self.reject(copy, preview_tempo, copy, borrowed)
        self.assertEqual(preview_tempo(copy, replace(GRIP, function="guard")).boundary.duration, F(13, 5))

    def test_apex_requires_actual_time_and_can_take_a_fractional_cycle(self):
        c = yard(rank=20)
        self.reject(c, preview_tempo, c, GRIP)
        chosen = replace(GRIP, benchmark=700, cycle=F(1, 2))
        first = sustain_tempo(c, "still", chosen, reason="Sustain the passage", until=31)
        self.assertEqual(first.flows[0].drawn, F(1, 7))
        self.reject(c, sustain_tempo, c, "still", chosen, reason="Already paid")
        self.assertEqual(preview_tempo(c, chosen).boundary.duration, 349)
        self.assertEqual(self.replay(c).endurance.get("still"), first)
        for bad in ({"cycle": 0}, {"restore": True}, {"intensity": "wild"},
                    {"benchmark": "infinite"}, {"benchmark": 2.5}, {"benchmark": 0}):
            self.reject(c, replace, chosen, **bad)
