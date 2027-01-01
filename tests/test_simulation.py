"""One fact can start work elsewhere. A keeper's view is never a character's memory."""

from fractions import Fraction
import json
import unittest

from living_wuxia import After, Body, Chronicle, Ecology, Person, Place, Route, TreasureSource
from living_wuxia.background import (Ambition, CheckPassage, Drill, Forage, Haul, Invite,
                                     Rehearse, Relay, Traverse)
from living_wuxia.ecology import Disturbance
from living_wuxia.lineages import Development
from living_wuxia.motives import Heard
from living_wuxia.personality import Goal, Temperament


def exercise(who="li", *, minutes=1, name="step"):
    return Rehearse(who, name, minutes)


def job(*options, who="li", place="bank"):
    return Ambition(who, place, "Prepare for the crossing", options or (exercise(who),))


class SimulationTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("river", reading=100)
        c.add_world("sky", 2, reading=20)
        for site in ("bank", "hill", "gate", "sky"):
            c.atlas.add_place(site, Place("sky" if site == "sky" else "river", site))
        for who in ("pc", "li", "mei", "su"):
            place = "sky" if who == "su" else "bank"
            c.people.add_person(who, Person(who), Body("Human", senses=("sight", "hearing")),
                                place=place)
            c.training.begin(who, who, "Learn the ferry step.")
        c.atlas.add_route("road", Route("bank", "hill", duration=3))
        c.wilds.add("trees", Ecology("bank", "Birches", "Hold the bank", "Shade"))
        c.wilds.register("bark", TreasureSource(
            "trees", "strip", "Grafted", "Rain", "Holds water", "Roll it", "Village"))
        c.intervals.begin("wait", "pc", 140, activity="Wait by the river.",
                          limits="Stay ashore.", interrupt_for="Someone asks for help.")

    def plan(self, key="a", at=102, ambition=None, **kwargs):
        self.c.background.plan(key, ambition or job(), first=at, reason="Taking turns", **kwargs)

    def follow(self, key="b", after=After("a"), ambition=None, delay=2, **kwargs):
        self.c.simulation.follow(key, after, ambition or job(), reason="Finish before lunch",
                                 delay=delay, **kwargs)

    def replay(self):
        data = self.c.dumps()
        self.c = Chronicle.loads(data)
        self.assertEqual(self.c.dumps(), data)
        return self.c

    def relay(self, **filters):
        self.c.tell("li", "road", "Guard", "The ford is open.")
        self.plan(ambition=job(Relay("mei", "road", "Li")))
        return After("a", heard=Heard("road", **filters))

    def test_dormant_until_a_real_decision_and_replay_across_boundary(self):
        self.plan()
        self.follow()
        c = self.c
        data = c.dumps()
        c.background.preview("a")
        self.assertEqual(c.simulation.waiting("b"), ("a",))
        self.assertEqual(c.dumps(), data)
        with self.assertRaises(KeyError):
            c.intervals.get("b")
        c.background.run(limit=1)
        self.assertEqual(c.simulation.cause("b"), ("activity/a/1",))
        self.assertEqual(c.intervals.next_at("b"), 104)
        saved = self.replay()
        self.assertEqual(c.background.run(), saved.background.run())
        self.assertEqual(c.dumps(), saved.dumps())

    def test_registrations_are_acyclic_and_names_reserved(self):
        self.plan()
        self.follow()
        data = self.c.dumps()
        for key in ("b", "a", "review/a/1", "recovery/activity/a/1",
                    "repeat/1/a/2", "spread/a", "notice/a"):
            with self.assertRaises(ValueError):
                self.follow(key)
        for test in (After("future"), After("self"), (After("a"), After("a", option=0))):
            with self.assertRaises(ValueError):
                self.follow("self", test)
        with self.assertRaises(ValueError):
            self.plan("b")
        with self.assertRaises(ValueError):
            self.follow("other", limit=0)
        self.assertEqual(self.c.dumps(), data)

    def test_no_retroactive_trigger_or_synthetic_failure(self):
        self.plan()
        self.c.background.run(limit=1)
        self.follow()
        self.plan("cancel", 105)
        self.follow("wish", After("cancel", result="performed"))
        self.c.background.cancel("cancel", reason="Changed plans.")
        self.c.background.run()
        for key in ("b", "wish"):
            self.assertFalse(self.c.simulation.history(key))
        self.replay()

    def test_responses_cannot_spend_time_from_before_the_cause(self):
        self.plan()
        self.follow(delay=1, ambition=job(exercise(minutes=2)))
        self.follow("c", After("b", result="setback"))
        self.follow("d", After("b", result="performed"))
        self.c.background.run()
        self.assertIn("must follow", self.c.background.history("b")[0].outcome)
        for key in ("c", "d"):
            self.assertFalse(self.c.simulation.history(key))

    def test_a_real_setback_can_trigger_retraining(self):
        c = self.c
        c.standards.test("oars", "li", "Stroke", target=2, rhythms=("full", "empty"),
                         consecutive=True, source="Spring watch")
        self.plan(ambition=job(Drill("li", "miss", 1, standard="oars", rhythm="full", held=False)))
        self.follow("try", After("a", result="setback"))
        self.follow("goal")
        self.follow("log", After("a", result="performed"), delay=4)
        self.assertEqual([d.key for d in c.background.run().decisions], ["a", "try", "log"])
        self.assertFalse(c.simulation.history("goal"))
        self.replay()

    def test_fallback_selected_by_actual_option(self):
        self.plan(ambition=job(Relay("mei", "road", "Li"), exercise()))
        self.follow("first", After("a", option=0))
        self.follow("second", After("a", option=1))
        self.assertEqual([d.key for d in self.c.background.run().decisions], ["a", "second"])
        self.assertFalse(self.c.simulation.history("first"))

    def test_second_actor_needs_a_report_or_a_local_inspection(self):
        self.plan()
        for watch in (After("a"), After("a", inspect=True)):
            with self.assertRaises(ValueError):
                self.follow(after=watch, ambition=job(who="mei"))
        with self.assertRaises(ValueError):
            self.follow(ambition=job(who="pc"))
        self.c.tell("mei", "road", "Li", "The ford is open.")
        self.follow(after=After("a", heard=Heard("road")), ambition=job(who="mei"))
        self.c.background.run()
        self.assertFalse(self.c.simulation.history("b"))

    def test_speaker_cannot_receive_their_own_relay(self):
        after = self.relay()
        self.follow("own", after)
        self.follow("actual", after, job(who="mei"))
        self.c.background.run()
        self.assertFalse(self.c.simulation.history("own"))
        self.assertEqual(self.c.simulation.cause("actual"), ("activity/a/1",))
        self.replay()

    def test_identical_new_receipt_cannot_extend_an_old_instruction(self):
        self.follow(after=self.relay(), ambition=job(who="mei"))
        c = self.c
        c.background.run(limit=1)
        c.tell("mei", "road", "Li, quoting Guard", "The ford is open.")
        c.background.run()
        self.assertIn("superseded", c.background.history("b")[0].outcome)
        self.replay()

    def test_heard_filter_and_inclusive_reference_lifetime(self):
        after = self.relay(within=2, source="Li, quoting Guard")
        self.follow("timely", after, job(who="mei"), delay=2)
        self.follow("late", after, job(who="mei"), delay=3)
        c = self.c
        c.background.run(limit=1)
        c.tell("mei", "road", "Stranger", "I have heard otherwise.")
        c.background.run()
        self.assertIsNotNone(c.background.history("timely")[0].choice.action)
        self.assertIn("expired", c.background.history("late")[0].outcome)
        self.replay()

    def test_report_corrected_while_waiting_for_another_requirement(self):
        after = self.relay()
        self.plan("m", 105, job(who="mei"))
        self.follow(after=(after, After("m")), ambition=job(who="mei"))
        c = self.c
        c.background.run(limit=1)
        self.assertEqual(c.simulation.waiting("b"), ("m",))
        c.tell("mei", "road", "Warden", "Water is rising.")
        self.assertEqual(c.simulation.waiting("b"), ("a", "m"))
        c = self.replay()
        c.background.run()
        self.assertEqual(c.simulation.waiting("b"), ("a",))
        self.assertFalse(c.simulation.history("b"))

    def test_window_consumes_each_piece_of_evidence_once_in_declared_order(self):
        self.plan(period=5, through=117)
        self.plan("other", 106, period=5, through=111)
        self.follow(after=(After("a"), After("other")), window=1, limit=4)
        c = self.c
        c.background.run(limit=2)
        self.assertEqual(c.simulation.waiting("b"), ("a",))
        c = self.replay()
        c.background.run()
        self.assertEqual([c.simulation.cause(r.key) for r in c.simulation.history("b")],
                         [("activity/a/2", "activity/other/1"),
                          ("activity/a/3", "activity/other/2")])
        self.assertEqual(c.simulation.waiting("b"), ("a", "other"))
        self.replay()

    def test_repeat_children_and_specific_repeat_cause_are_distinct(self):
        self.plan(period=8, through=126)
        self.follow("b/one", limit=2)
        self.follow("child", After("b/one"), limit=3)
        c = self.c
        c.background.run(limit=4)
        name = c.simulation.history("b/one")[1].key
        with self.assertRaises(ValueError):
            self.follow("duplicate", (After(name), After("b/one")))
        self.follow("special", After(name), delay=3)
        c = self.replay()
        c.background.run()
        self.assertEqual(len(c.simulation.history("child")), 2)
        self.assertEqual(c.simulation.trace("special"), ("activity/a/2", f"activity/{name}/1"))
        self.assertEqual(c.simulation.cause(c.simulation.history("child")[1].key),
                         (f"activity/{name}/1",))
        self.replay()

    def test_cancel_future_responses_preserves_existing_appointment(self):
        self.plan(period=5, through=112)
        self.follow(limit=3)
        c = self.c
        c.background.run(limit=1)
        c.simulation.cancel("b", reason="Finish this one, then stop.")
        with self.assertRaises(ValueError):
            c.simulation.cancel("b", reason="Again")
        c = self.replay()
        c.background.run()
        self.assertEqual(len(c.background.history("b")), 1)
        self.assertEqual(c.simulation.waiting("b"), ())

    def test_local_clock_rates_and_fractional_delays(self):
        self.plan(at=22, ambition=job(who="su", place="sky"))
        self.follow(ambition=job(who="su", place="sky"), delay=Fraction(3, 2))
        c = self.replay()
        c.background.run()
        self.assertEqual(c.simulation.history("b")[0].local, Fraction(47, 2))
        self.assertEqual(c.background.history("b")[0].when, Fraction(7, 4))
        self.replay()

    def test_review_halts_children_despite_actual_speech(self):
        self.plan(ambition=job(Invite("pc", "river", "Ready?", "Li")))
        self.follow(after=After("a", result="performed"))
        c = self.c
        self.assertEqual(c.background.run().due, ("review/a/1",))
        self.assertFalse(c.simulation.history("b"))
        self.replay()

    def test_protection_gained_while_waiting_keeps_the_source(self):
        c = self.c
        c.ecology.schedule("rain", Disturbance("trees", "Overnight rain"), first=102, reason="Rain")
        self.follow(after=After("rain", inspect=True),
                    ambition=job(CheckPassage("road", "ford", "Li")))
        c.background.protect("li")
        c.background.run()
        row, = self.replay().simulation.history("b")
        self.assertIsNone(row.key)
        self.assertIn("retains", row.obstacle)
        self.assertTrue(c.wilds.active("trees"))

    def test_zero_delay_chain_respects_the_limit_and_repeats_no_work(self):
        self.plan()
        for start, end in (("a", "b"), ("b", "c"), ("c", "d")):
            self.c.simulation.effect(end, After(start), Disturbance("trees", f"Broken limb {end}"),
                                     delay=0, reason="One branch strikes the next.")
        batch = self.c.background.run(limit=2)
        self.assertEqual((batch.reason, batch.due), ("limit", ("c",)))
        c = self.replay()
        self.assertEqual([d.key for d in c.background.run().decisions], ["c", "d"])
        self.assertEqual(c.simulation.trace("d"),
                         ("activity/a/1", "activity/b/1", "activity/c/1"))
        self.assertEqual(len(c.wilds.active("trees")), 3)

    def test_response_conflict_is_not_settled_by_subscription_order(self):
        self.plan()
        self.follow()
        self.follow("c")
        stop = self.c.background.run()
        self.assertEqual(stop.reason, "conflict")
        self.assertIn("person/li", stop.disputed)
        c = self.replay()
        c.background.act("c", reason="The oar is in hand.")
        c.background.run()
        self.assertIsNone(c.background.history("b")[0].choice.action)
        self.replay()

    def test_person_chooses_with_priorities_at_the_time_of_action(self):
        c = self.c
        self.plan()
        c.personality.set("li", Temperament(("work", "play")), reason="Early shift")
        c.simulation.pursue("b", After("a"), "li", "bank",
            (Goal("Train", "work", (exercise(),)),
             Goal("Dance", "play", (exercise(name="turn"),))),
            delay=4, reason="Free time after practice")
        c.background.run(limit=1)
        c.personality.set("li", Temperament(("play", "work")), reason="A holiday")
        c = self.replay()
        self.assertEqual(c.background.run().decisions[0].choice.index, 1)
        self.replay()

    def test_new_opportunity_does_not_override_corrected_news(self):
        after = self.relay()
        c = self.c
        c.personality.set("mei", Temperament(("work",)), reason="Morning")
        c.simulation.pursue("b", after, "mei", "bank",
                            (Goal("Train", "work", (exercise("mei"),)),),
                            delay=2, reason="The road is open")
        c.background.run(limit=1)
        c.tell("mei", "road", "Guard", "The bridge fell.")
        self.assertIsNone(c.background.run().decisions[0].choice.action)
        self.replay()

    def test_changed_route_cannot_leave_incomplete_source_transaction(self):
        self.plan()
        flood = Disturbance("trees", "High water", routes=("road",), closed=True)
        c = self.c
        c.simulation.effect("water", After("a"), flood, delay=1, reason="Splash")
        c.atlas.revise_route("road", Route("hill", "gate", duration=4), reason="Moved inland")
        c.background.run()
        row, = self.replay().simulation.history("water")
        self.assertIsNone(row.key)
        self.assertIn("touch", row.obstacle)
        self.assertFalse(c.wilds.active("trees"))
        self.assertEqual(len(c.background.history("a")), 1)

    def test_inspection_observes_the_recovery_and_cannot_be_revised_to_training(self):
        self.plan()
        c = self.c
        c.simulation.effect("flood", After("a"), Disturbance(
            "trees", "High water", routes=("road",), closed=True, duration=2),
            delay=1, reason="The retaining wall gave way.")
        self.follow("look", After("flood", inspect=True),
                    job(CheckPassage("road", "ford", "Mei"), who="mei"), delay=4)
        c.background.run(limit=2)
        self.assertTrue(c.atlas.conditions("road").closed)
        with self.assertRaises(ValueError):
            c.background.revise("look", job(who="mei"), reason="Change duties")
        self.assertFalse(c.known("mei"))
        c = self.replay()
        c.background.run()
        self.assertEqual(c.known("mei")[0].statement, CheckPassage.statement(False))
        self.assertFalse(c.known("pc"))
        self.replay()

    def test_conditionally_gathered_goods_must_move_to_reach_the_next_place(self):
        c = self.c
        c.atlas.set_budget("li", "walk", 3, reason="Once to the mill")
        c.wilds.add("kiln", Ecology("hill", "Kiln", "Fire", "Ash"))
        c.wilds.season("bark", "fresh", 3, evidence="Spring")
        self.plan()
        self.follow("peel", After("a"), job(
            Forage("bark", "fresh", 2, 1, "Peel", "One strip left", keep=1, weight=1)))
        stock = "activity/peel/1"
        self.follow("haul", After("peel"), job(Haul(
            "road", "hill", 3, stock=stock, crop=stock, quantity=2)), delay=3)
        with self.assertRaises(ValueError):
            c.simulation.effect("fire", After("peel"), Disturbance("kiln", "Smoke"),
                                delay=1, reason="Too far away")
        c.simulation.effect("fire", After("haul"), Disturbance("kiln", "Smoke"),
                            delay=1, reason="The bark catches.")
        c = self.replay()
        c.background.run()
        self.assertEqual(c.harvest.lot("activity/haul/1").place, "hill")
        self.assertTrue(c.wilds.active("kiln"))
        self.assertEqual(len(c.simulation.trace("fire")), 3)
        self.replay()

    def test_local_effect_uses_the_option_which_actually_occurred(self):
        c = self.c
        c.wilds.add("kiln", Ecology("hill", "Kiln", "Fire", "Ash"))
        self.plan(ambition=job(Traverse("road", "hill", 3), exercise()))
        c.simulation.effect("fire", After("a"), Disturbance("kiln", "Smoke"),
                            delay=1, reason="The torch at the mill.")
        c.background.run()
        self.assertEqual(c.background.history("a")[0].choice.index, 1)
        self.assertFalse(c.simulation.history("fire"))

    def test_forged_activation_and_downlevel_replay_rejected(self):
        self.plan()
        self.follow()
        c = self.c
        c.background.run()
        data = json.loads(c.dumps())
        self.assertEqual(data["format"], "lw-37")
        data["format"] = "lw-36"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        data["format"] = "lw-37"
        event, = (e for e in data["events"] if e[:3] == ["background", "act", "a"])
        event[4]["responses"][0]["evidence"][0]["event"] = "activity/other/1"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_coming_of_age_can_start_personal_work_after_the_actual_milestone(self):
        c = self.c
        c.people.revise_person("li", Person("Li", development="Youth"), reason="Family register")
        c.longevity.register("li", 17, year_minutes=10, reason="Ten local minutes to a year")
        for key, date in (("premature", 109), ("adult", 110)):
            c.lineages.schedule(key, Development("li", "Youth", "Adult", 18),
                                place="bank", first=date, reason="Examine the register")
            self.follow(f"lesson/{key}", After(key))
        with self.assertRaises(ValueError):
            self.follow("stranger", After("adult"), job(who="mei"))
        c = self.replay()
        c.background.run()
        self.assertFalse(c.simulation.history("lesson/premature"))
        self.assertEqual(c.background.history("lesson/adult")[0].local, 112)
        self.assertEqual(c.simulation.cause("lesson/adult"), ("activity/adult/1",))
        self.replay()
