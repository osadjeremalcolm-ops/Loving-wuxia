"""Scale VI costs in a live turn and under a keeper's shared watch."""

from dataclasses import replace
from fractions import Fraction as F
from unittest import TestCase

from living_wuxia import (Body, Chronicle, CombatPace, Injury, Pace, Person, Place,
                          Reserve, Turning, new_campaign, tempo)


def post(c, name, rank, *, rate=1, amount=50):
    c.add_world(name, rate, reading=10)
    c.atlas.add_place(name, Place(name, "Gate"))
    c.people.add_person(name, Person(name), Body("Human"), place=name)
    c.progression.establish(name, rank, basis="Last season at the gate")
    c.reserves.set(name, "stamina", Reserve(amount, 100, 10), reason="After climbing the steps")


def watch(c):
    c.intervals.begin("watch", "lan", 100, activity="Keep guard", limits="Hold the gate",
                      interrupt_for="Arrival of the relief")


def spring(training):
    return new_campaign(origin="crown", seed=4, choices={"people": "eel", "training": training,
                                                        "standing": "merchant", "coins": 100})


LINE = CombatPace("lan", "stamina", "intense", cycle=1, use="guard", benchmark="low")
SORE = Injury("foot", "Limp", "Twisted ankle", "Cannot shift weight", "Fall",
              "Support", "Review at dawn", blocked=("guard",))


class CombatBalanceTests(TestCase):
    def test_every_realm_keeps_its_own_durations_or_needs_individual_evidence(self):
        for rank in range(1, 21):
            c = Chronicle()
            post(c, "lan", rank)
            before = c.dumps()
            for intensity in ("intense", "prolonged"):
                bounds = getattr(tempo(rank), intensity + "_minutes")
                with self.subTest(rank=rank, intensity=intensity):
                    if bounds:
                        duration = bounds[0]
                        step = c.combat_balance.guard("lan", intensity)
                    else:
                        with self.assertRaisesRegex(ValueError, "local duration"):
                            c.combat_balance.guard("lan", intensity)
                        duration = 30_001
                        step = c.combat_balance.guard("lan", intensity, benchmark=duration)
                    report = c.combat_balance.budget(*step.paces)
                    self.assertEqual(report.duration, F(duration, 2))
                    self.assertEqual(report.stores[0].draw_per_minute, F(100, duration))
            self.assertEqual(c.dumps(), before)

    def test_three_tied_limits_on_two_clocks_share_one_expenditure(self):
        c = Chronicle()
        post(c, "lan", 3, rate=2)
        post(c, "wu", 3, amount=25)
        c.progression.influence("bridge", "lan", "aid", ("mist",), source="Escort", duration=5)
        pair = replace(LINE, function="mist"), replace(LINE, body="wu")
        budget = c.combat_balance.budget(*pair)
        self.assertEqual(budget.duration, 5)
        self.assertEqual([s.local_minutes for s in budget.stores], [10, 5])
        self.assertCountEqual(budget.limits, (("lan", "stamina", "reserve"),
                                               ("wu", "stamina", "reserve"),
                                               ("lan", "stamina", "support")))
        watch(c)
        paid = c.combat_balance.exert("gate", *pair, reason="Hold both ends of the bridge.")
        self.assertEqual(c.now, budget.duration)
        self.assertEqual(paid.depleted, (("lan", "stamina"), ("wu", "stamina")))
        self.assertEqual(Chronicle.loads(c.dumps()).endurance.get("gate"), paid)

    def test_a_borrowed_method_expires_before_its_power_runs_out(self):
        c = Chronicle()
        post(c, "lan", 3, rate=2)
        c.progression.influence("aid", "lan", "aid", ("ward",), source="The bell", duration=2)
        pace = replace(LINE, function="ward", restore=2)
        report = c.combat_balance.budget(pace)
        self.assertEqual(report.duration, 2)
        self.assertEqual(report.limits, (("lan", "stamina", "support"),))
        self.assertEqual(report.stores[0].restore_per_minute, 2)
        watch(c)
        paid = c.combat_balance.exert("guard", pace, reason="Use the bell")
        self.assertEqual(paid.flows[0].after, 38)
        with self.assertRaises(ValueError):
            c.combat_balance.budget(pace)

    def test_a_turning_stops_the_fight_before_exhaustion_and_replay_keeps_the_balance(self):
        c = Chronicle()
        post(c, "lan", 3)
        c.intervals.schedule("call", Turning("lan", 13, "Bell", "Is it the relief?"))
        watch(c)
        self.assertEqual(c.combat_balance.budget(LINE).duration, 10)
        preview = c.combat_balance.preview(LINE)
        self.assertEqual(preview.boundary.due, ("call",))
        self.assertEqual(c.combat_balance.exert("first", LINE, reason="Keep guard"), preview)
        c = Chronicle.loads(c.dumps())
        c.intervals.resolve("call", "A false alarm.")
        self.assertEqual(c.combat_balance.budget(LINE).duration, 7)
        second = c.combat_balance.exert("second", LINE, reason="Finish the watch")
        self.assertEqual(second.flows[0].after, 0)
        self.assertEqual(c.now, 10)
        with self.assertRaises(ValueError):
            c.combat_balance.exert("third", LINE, reason="Cannot continue")

    def test_a_previous_estimate_never_outranks_a_new_injury(self):
        c = Chronicle()
        post(c, "lan", 3)
        watch(c)
        self.assertEqual(c.combat_balance.preview(LINE).boundary.duration, 10)
        c.endurance.injure("lan", "twist", SORE, evidence="A loose board")
        old = c.dumps()
        with self.assertRaises(ValueError):
            c.combat_balance.budget(LINE)
        with self.assertRaises(ValueError):
            c.combat_balance.guard("lan")
        with self.assertRaises(ValueError):
            c.combat_balance.exert("guard", LINE, reason="Try again")
        self.assertEqual(c.dumps(), old)

    def test_exact_replenishment_never_waives_output_limits_or_allows_double_use(self):
        c = Chronicle()
        post(c, "lan", 3, amount=0)
        even = replace(LINE, restore=5)
        budget = c.combat_balance.budget(even)
        self.assertIsNone(budget.duration)
        self.assertEqual(budget.limits, ())
        for args in ((), (even, even), (replace(even, cycle=3, restore=15),),
                     (Pace("lan", "stamina", 1, draw=1, support_world="absent"),)):
            with self.assertRaises((ValueError, KeyError)):
                c.combat_balance.budget(*args)
        watch(c)
        self.assertEqual(c.combat_balance.exert("ward", even, reason="Hold", until=12)
                         .flows[0].after, 0)

    def test_pre_realm_drill_uses_evidence_and_never_farms_progress(self):
        c = spring("untrained")
        before = c.training.get("foundation")
        start = c.now
        for i in range(3):
            step = c.combat_balance.guard("player")
            key = str(i)
            c.turns.plan(key, "player", step.clause.text, (step,), limits="One minute only.")
            c.turns.play(key)
            row, = c.turns.history(key)
            self.assertIsNone(row.face)
            if i:
                self.assertEqual(c.rulings.retry_basis(row.event)[0], previous)
            previous = row.event
        self.assertEqual(c.training.get("foundation"), before)
        self.assertEqual(c.progression.get("player").rank, 0)
        self.assertEqual(c.now - start, 3)
        self.assertEqual(c.reserves.get("player", "stamina").amount, 0)
        copy = Chronicle.loads(c.dumps())
        with self.assertRaisesRegex(ValueError, "rest"):
            copy.combat_balance.guard("player")
        self.assertEqual(copy.dumps(), c.dumps())

    def test_a_long_guard_and_fast_changes_draw_different_amounts(self):
        c = spring("adept")
        for pace, cost in (("intense", F(9, 10)), ("prolonged", F(3, 20))):
            step = c.combat_balance.guard("player", pace)
            c.turns.plan(pace, "player", step.clause.text, (step,), limits="Only guard")
            before = c.reserves.get("player", "stamina").amount
            c.turns.play(pace)
            self.assertEqual(c.reserves.get("player", "stamina").amount, before - cost)
        self.assertEqual(c.reserves.get("player", "qi").amount, 2)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_a_reminder_mid_guard_keeps_the_exact_unspent_half_after_loading(self):
        c = spring("untrained")
        c.continuity.remember("look for the ferry", after=F(1, 2))
        scene = c.exploration.go("guard")
        self.assertIn("look for the ferry", scene.moment)
        self.assertEqual(c.intervals.current().elapsed, F(1, 2))
        self.assertEqual(c.reserves.get("player", "stamina").amount, 10)
        c = Chronicle.loads(c.dumps())
        c.requests.play_on()
        self.assertEqual(c.now, 1)
        self.assertIsNone(c.turns.current())
        self.assertEqual(c.reserves.get("player", "stamina").amount, 8)
        c.exploration.go("guard", option="prolonged")
        self.assertEqual(c.reserves.get("player", "stamina").amount, F(36, 5))

    def test_repeated_live_guard_needs_rest_and_cannot_spend_a_fraction_of_a_refused_turn(self):
        c = spring("practitioner")
        for _ in range(5):
            c.exploration.go("guard", option="intense")
        self.assertEqual(c.reserves.get("player", "stamina").amount, 0)
        old = c.dumps()
        for options in ({"option": "quick"}, {"option": "intense"}, {"limit": 1}):
            with self.assertRaises(ValueError):
                c.exploration.go("guard", **options)
            self.assertEqual(c.dumps(), old)
        c.exploration.go("rest")
        c.exploration.go("guard")
        self.assertEqual(c.reserves.get("player", "stamina").amount, F(14, 5))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
