"""The GM's next meaningful decision can be a reserve level or a change of circumstances."""

import json
from fractions import Fraction as F
from unittest import TestCase

from living_wuxia import Chronicle, Turning
from tests.test_regeneration import damage
from tests.test_sustained import river, cast, hold


class ReviewTests(TestCase):
    def replay(self, c):
        d = Chronicle.loads(c.dumps())
        self.assertEqual(d.combat._stretches, c.combat._stretches)
        self.assertEqual(c.dumps(), d.dumps())
        return d

    def test_all_realms_stop_at_exact_share_of_an_actual_store(self):
        for rank in range(1, 31):
            with self.subTest(rank=rank):
                c = river(rank, rate=2)
                pool = "stamina" if rank == 1 else "qi"
                terms = dict(intensity="prolonged", review_at=(("yu", pool, 99),))
                before = c.dumps()
                proposed = hold(c, duration=200000, preview=True, **terms)
                self.assertEqual(c.dumps(), before)
                row = hold(c, duration=200000, **terms)
                self.assertEqual(proposed, row)
                self.assertEqual(row.stops, (f"yu · {pool} at 99%",))
                self.assertEqual(row.elapsed, c.now * 2)
                store = c.reserves.get("yu", pool)
                self.assertEqual(store.amount, store.capacity * F(99, 100))
                self.assertFalse(c.combat.get("river").history)
                self.assertFalse(c.combat.get("river").closed)
                self.replay(c)

    def test_two_days_one_event_same_as_two_holds(self):
        c = river(9)
        split = Chronicle.loads(c.dumps())
        terms = dict(intensity="prolonged", review_at=(("yu", "qi", 90), ("bo", "qi", 90)))
        size = len(c._journal)
        r = hold(c, duration=7 * 1440, **terms)
        self.assertEqual(len(c._journal), size + 1)
        self.assertEqual(r.elapsed, 2 * 1440)
        self.assertEqual(r.stops, ("yu · qi at 90%", "bo · qi at 90%"))
        self.assertFalse(hold(split, duration=1440, **terms).stops)
        hold(split, "dusk", duration=6 * 1440, **terms)
        self.assertEqual(split.now, c.now)
        for b in "yu", "bo":
            self.assertEqual(c.energy.profile(b), split.energy.profile(b))
        self.replay(c)

    def test_stage_support_and_healing_beat_a_later_budget(self):
        for kind in "stage", "repair", "intervention":
            c = river(16)
            cast(c)
            c.sustained.maintain("river", "rain", mode="autonomous", units=12,
                                 review_after=10, evidence="The wings turn")
            if kind == "repair":
                damage(c)
                c.regeneration.begin("repair", "yu", "arm", evidence="Moult")
            if kind == "intervention":
                c.intervals.schedule("tide", Turning("sky", F(1, 60), "Flood water", "Withdraw?"))
            r = hold(c, "watch", duration=2 * 1440, review_at=(("yu", "qi", 85),))
            self.assertEqual(r.elapsed * 60, {"stage": 10, "repair": F(1, 5), "intervention": 1}[kind])
            self.assertEqual(r.stops, ({"stage": "rain · stage review", "repair": "repair",
                                        "intervention": "tide"}[kind],))
            self.replay(c)

    def test_renewal_and_metered_technique_share_the_same_limit(self):
        c = river(15)
        c.renewal_flow.connect("yu", evidence="Open circulation")
        cast(c)
        c.sustained.maintain("river", "rain", units=6, evidence="Six ribbons")
        r = hold(c, duration=1440, review_at=(("yu", "qi", 70), ("bo", "stamina", 50)))
        self.assertEqual(r.stops, ("yu · qi at 70%",))
        store = c.energy.profile("yu")
        self.assertEqual(store.amount, store.capacity * F(7, 10))
        self.assertTrue(any(item.restored for item in r.effort.flows))
        self.replay(c)

    def test_invalid_and_already_passed_choices_reject_before_spending(self):
        c = river(9)
        hold(c, duration=1440, intensity="prolonged")
        before = c.dumps()
        for points in ((("yu", "qi", 99),), (("yu", "qi", True),), (("yu", "qi", 0),),
                       (("yu", "gold", 45),), (("absent", "qi", 45),),
                       (("bo", "qi", 40), ("bo", "qi", 60))):
            with self.assertRaises(ValueError):
                hold(c, "after", duration=1440, review_at=points)
            self.assertEqual(before, c.dumps())
        hold(c, "after", duration=1440, review_at=(("yu", "qi", 70),))
        for change in ("elapsed", "version"):
            data = json.loads(c.dumps())
            if change == "elapsed":
                data["events"][-1][-2] = "0"
            else:
                data["format"] = "lw-54"
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
