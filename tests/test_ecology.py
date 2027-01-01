"""Dated habitat events, real downstream delays and local limits on formation."""

from fractions import Fraction
import json
import unittest

from living_wuxia import Body, Chronicle, Ecology, Environment, Person, Place, Route, TreasureSource
from living_wuxia.background import Ambition, Traverse
from living_wuxia.ecology import Bloom, Disturbance, Recover, Weathering
from living_wuxia.veins import Vein


class EcologyTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky")
        c.add_world("cave", 2)
        for key, site in (("bed", "Bamboo bed"), ("home", "Water stairs"), ("gate", "Sluice")):
            c.atlas.add_place(key, Place("sky", site))
        c.atlas.add_place("below", Place("cave", "Worm caves"))
        c.atlas.add_route("steps", Route("bed", "home", duration=3))
        c.atlas.add_route("bridge", Route("gate", "home", duration=3))
        c.people.add_person("pc", Person("Wen"), Body("Human"), place="home")
        c.wilds.add("shoots", Ecology("bed", "Bamboo", "Shade the stream", "Leaf litter"))
        c.wilds.add("pool", Ecology("bed", "Carp", "Stir the bed", "Silt", ("shoots",)))
        c.wilds.add("roots", Ecology("below", "Root hairs", "Filter rain", "Water", ("shoots",)))
        c.wilds.add("ox", Ecology("gate", "Beasts", "Turn the wheel", "Dung", ("pool",)))
        source = TreasureSource("shoots", "strip", "Dawn", "At first light", "Cool", "Wet", "Village")
        c.wilds.register("reed", source, renewal=5)
        c.wilds.register("scar", source)
        c.wilds.register("fish", TreasureSource(
            "pool", "scale", "Old carp", "At dusk", "Light", "Dry", "Fishers"))

    def begin(self, until=18):
        self.c.intervals.begin("shift", "pc", until, activity="Sit at the water stairs.",
                               limits="Stay here.", interrupt_for="Someone arrives.")

    def date(self, key, first, effect, **options):
        self.c.ecology.schedule(key, effect, first=first, reason="The tide turns.", **options)

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def test_private_appointment_offscreen_without_a_caretaker(self):
        c = self.c
        self.date("fall", Fraction(3, 2), Disturbance("shoots", "Broken stems", duration=2))
        self.begin()
        self.assertFalse(c.background.agenda(owner="pc"))
        self.assertFalse(c.background.agenda(place="home"))
        item, = c.background.agenda(place="bed")
        self.assertIsNone(item.owner)
        self.assertEqual(item.projected, Fraction(3, 2))
        raw = c.dumps()
        self.assertTrue(c.background.preview("fall").action)
        self.assertEqual(c.dumps(), raw)
        stop = c.background.run(limit=1)
        self.assertEqual((stop.reason, c.now), ("limit", Fraction(3, 2)))
        self.assertEqual(c.wilds.active("shoots"), ("activity/fall/1",))
        self.assertFalse(c.known("pc", "habitat/shoots"))
        c = self.replay()
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertFalse(c.wilds.active("shoots"))
        self.assertEqual(c.wilds.pressure("activity/fall/1").local_end, Fraction(7, 2))
        self.replay()

    def test_successful_review_pauses_once_and_keeps_the_interval_open(self):
        c = self.c
        self.date("grow", 1, Bloom("scar", "White", 2), period=2, through=3, review=True)
        self.begin()
        self.assertEqual(c.background.run().due, ("review/grow/1",))
        c = self.replay()
        self.assertEqual(c.background.agenda()[0].review, "review/grow/1")
        self.assertEqual(c.background.run().reason, "question")
        c.intervals.resolve("review/grow/1", "No one at the landing can see it.")
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertEqual(c.background.history("grow")[-1].stalled, 1)
        self.assertEqual(len(c.wilds.history("scar")), 1)

    def test_delayed_manual_cause_reaches_the_other_clock_and_only_once(self):
        c = self.c
        c.wilds.disturb("dry", "shoots", "Drought", "Dust", delay=3)
        c.ecology.connect("root", "shoots", Disturbance("roots", "Browning tips", duration=4),
                          lag=5, reason="The root hairs lack water.")
        self.date("witness", 4, Bloom("fish", "White", 1))
        self.begin()
        c.background.run(limit=1)
        self.assertEqual(c.now, 4)
        key = "spread/4/root/dry"
        self.assertEqual(c.intervals.next_at(key), 11)
        c.change_rate("cave", 3, "The inner tide quickens.")
        c = self.replay()
        c.background.run()
        event, = c.background.history(key)
        self.assertEqual((event.when, event.local), (5, 11))
        p = c.wilds.pressure(event.event)
        self.assertEqual((p.via, p.local_end), ("dry", 15))
        self.assertFalse(c.ecology.refresh())
        self.replay()

    def test_early_relief_averts_a_pending_effect(self):
        c = self.c
        self.date("drought", 2, Disturbance("shoots", "Dust", duration=3))
        c.ecology.connect("silt", "shoots", Disturbance("pool", "Mud"), lag=4, reason="Bank slump")
        self.begin()
        c.background.run()
        event, = c.background.history("spread/4/silt/activity/drought/1")
        self.assertEqual((event.when, event.stalled), (6, 1))
        self.assertIn("upstream", event.outcome)
        self.assertFalse(c.wilds.active("pool"))
        self.replay()

    def test_two_pulses_propagate_down_a_chain_without_erasing_earlier_damage(self):
        c = self.c
        self.date("wind", 1, Disturbance("shoots", "Leaves", duration=2), period=7, through=8)
        c.ecology.connect("leaf", "shoots", Disturbance("pool", "Fouled pool", duration=3),
                          lag=1, reason="Leaves fall.")
        c.ecology.connect("rot", "pool", Disturbance("ox", "Sour feed"),
                          lag=0, reason="The wheel stirs foul water.")
        self.begin()
        c.background.run()
        rows = [c.wilds.pressure(k) for k in c.wilds.active("ox")]
        self.assertEqual([row.local_start for row in rows], [2, 9])
        self.assertEqual([c.wilds.pressure(row.via).local_end for row in rows], [5, 12])
        self.assertFalse(c.wilds.active("pool"))
        self.replay()

    def test_relief_removes_only_its_own_effect_even_if_the_road_stays_closed(self):
        c = self.c
        c.atlas.set_environment("fog", Environment("bed", "Mist", "Wet", "Cold",
                                ("steps",), delay=4), reason="A bank of fog.")
        self.date("slide", 1, Disturbance("shoots", "Stone", routes=("steps",), closed=True,
                                          duration=6))
        self.date("spate", 2, Disturbance("pool", "Flood", routes=("steps",), closed=True,
                                          duration=8))
        self.begin()
        c.background.run(limit=2)
        c.wilds.resolve("activity/slide/1", "Shore up the path.")
        c = self.replay()
        self.assertTrue(c.atlas.conditions("steps").closed)
        self.assertEqual(c.atlas.conditions("steps").delay, 4)
        c.background.run()
        self.assertFalse(c.atlas.conditions("steps").closed)
        self.assertEqual(set(c.atlas.environments("bed")), {"fog"})
        self.assertEqual(c.background.history("recovery/activity/slide/1")[0].stalled, 1)
        self.replay()

    def test_road_barrier_and_journey_need_an_ordering_ruling(self):
        c = self.c
        c.people.add_person("wu", Person("Wu"), Body("Human"), place="bed")
        c.atlas.set_budget("wu", "walk", 3, reason="One trip")
        c.background.plan("trip", Ambition("wu", "bed", "Return", (Traverse("steps", "home", 3),)),
                          first=4, reason="Homeward")
        self.date("ice", 4, Disturbance("shoots", "Icy", routes=("steps",), delay=1))
        self.begin()
        stop = c.background.run()
        self.assertEqual((stop.reason, stop.disputed), ("conflict", ("route/steps",)))
        c.background.act("ice", reason="The path froze before Wu arrived.")
        c.background.run()
        self.assertEqual(c.atlas.position("wu"), "bed")
        self.assertEqual(c.atlas.conditions("steps").delay, 1)
        self.replay()

    def test_partial_flow_excludes_old_deliveries_and_shares_a_drain_with_the_kiln(self):
        c = self.c
        c.atlas.add_vein("spring", "bed", Vein(0, 12, 3, 4))
        c.atlas.set_draw("spring", {"root": 3, "kiln": 3}, reason="Equal shares")
        c.advance(8)
        self.date("canes", 9, Bloom("reed", "Wet", 8, vein="spring", branch="root", per_unit=2),
                  period=2, through=11)
        self.assertEqual(c.ecology.get("canes").baseline, 12)
        self.begin()
        c.background.run()
        first, second = c.background.history("canes")
        self.assertEqual((first.stalled, second.successes), (1, 1))
        self.assertEqual(c.wilds.history("reed")[0].available("Wet"), 2)
        self.assertEqual(c.atlas.delivered("spring")["kiln"], 27)
        self.replay()

    def test_competing_habitats_draw_a_branch_once_and_only_on_success(self):
        c = self.c
        c.atlas.add_vein("spring", "bed", Vein(6, 6, 0, 3))
        c.atlas.set_draw("spring", {"root": 3}, reason="The last cistern.")
        for key, source in (("bank", "reed"), ("bed", "fish")):
            self.date(key, 3, Bloom(source, "White", 3, vein="spring", branch="root", per_unit=2))
        self.begin()
        self.assertEqual(c.background.run().disputed, ("draw/6/spring/root",))
        c.background.act("bed", reason="The lower outlet draws first.")
        c = self.replay()
        c.background.run()
        self.assertEqual(c.wilds.history("fish")[0].available("White"), 3)
        self.assertFalse(c.wilds.history("reed"))
        self.assertEqual(c.background.history("bank")[0].stalled, 1)
        self.replay()

    def test_failure_does_not_burn_deliveries(self):
        c = self.c
        c.atlas.add_vein("spring", "bed", Vein(6, 6, 0, 3))
        c.atlas.set_draw("spring", {"root": 3}, reason="Stored rain.")
        c.wilds.disturb("rot", "shoots", "Flooding", "Mud", blocks=True)
        self.date("bank", 3, Bloom("reed", "Wet", 3, vein="spring", branch="root", per_unit=2))
        self.date("pool", 5, Bloom("fish", "White", 3, vein="spring", branch="root", per_unit=2))
        self.begin()
        c.background.run()
        self.assertEqual(c.wilds.history("fish")[0].available("White"), 3)
        self.assertFalse(c.wilds.history("reed"))
        self.replay()

    def test_renewal_needs_the_full_interval_after_relief(self):
        c = self.c
        for key in ("reed", "scar"):
            c.wilds.season(key, "Wet", 2, evidence="Last spring")
            c.wilds.change(key, "Wet", 2, reason="Harvest lost")
        self.date("flood", 1, Disturbance("shoots", "Broken banks", duration=3))
        self.date("again", 8, Bloom("reed", "Wet", 2), period=1, through=9)
        self.date("singular", 10, Bloom("scar", "Wet", 2))
        self.begin()
        c.background.run()
        self.assertEqual([s.local for s in c.wilds.history("reed")], [0, 9])
        self.assertEqual(len(c.wilds.history("scar")), 1)
        self.assertEqual(c.wilds.history("scar")[0].lost, 2)
        self.replay()

    def test_lost_wild_units_stay_lost_and_each_grade_ages_independently(self):
        c = self.c
        c.wilds.season("reed", "Wet", 6, evidence="Low water")
        self.date("wind", 1, Disturbance("shoots", "Salt", duration=3, blocks=False))
        self.date("salt", 2, Weathering("reed", "Wet", pressure="activity/wind/1", amount=2),
                  period=3, through=5)
        self.date("sun", 6, Weathering("reed", "Wet", into="Dry", age=3, undisturbed=True),
                  period=1, through=7)
        self.date("lift", 8, Weathering("reed", "Dry", into="Light", age=2, amount=5),
                  period=1, through=9)
        self.begin()
        c.background.run()
        season, = c.wilds.history("reed")
        self.assertEqual((season.lost, season.available("Light")), (2, 4))
        self.assertEqual([c.background.history(k)[-1].successes for k in ("salt", "sun", "lift")],
                         [1, 1, 1])
        self.replay()

    def test_cancel_an_event_before_the_first_due_date(self):
        self.date("tide", 2, Disturbance("pool", "Silver foam"))
        self.c.background.cancel("tide", reason="The gate holds.")
        self.begin()
        c = self.replay()
        c.background.run()
        self.assertFalse(c.background.history("tide"))
        self.assertFalse(c.wilds.active("pool"))

    def test_no_silent_connections_or_remote_drains_and_no_invalid_dates(self):
        c = self.c
        c.atlas.add_vein("gate", "gate", Vein(1, 1, 1, 1))
        c.advance(1)
        raw = c.dumps()
        for operation in (
            lambda: c.ecology.connect("leap", "shoots", Disturbance("ox", "Dust"), lag=1,
                                      reason="Two links away"),
            lambda: self.date("far", 2, Disturbance("shoots", "Ice", routes=("bridge",), closed=True)),
            lambda: self.date("draw", 2, Bloom("reed", "Wet", 1, vein="gate", branch="a", per_unit=1)),
            lambda: self.date("early", 0, Bloom("reed", "Wet", 2)),
            lambda: self.date("bad", 4, Disturbance("pool", "Cold", duration=0)),
            lambda: self.date("mix", 3, Weathering("reed", "Wet", pressure="dry", undisturbed=True)),
            lambda: self.date("bogus", 5, object()),
        ):
            with self.assertRaises((ValueError, TypeError)):
                operation()
            self.assertEqual(c.dumps(), raw)

    def test_forged_schedule_and_wrong_version_fail_replay(self):
        self.date("end", 2, Recover("pool", "silt"))
        data = json.loads(self.c.dumps())
        self.assertEqual(data["format"], "lw-35")
        data["format"] = "lw-34"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        data["format"] = "lw-35"
        data["events"][-1][-1][0][-1]["at"] = "7"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_staggered_blooms_do_not_erase_older_unspent_flow(self):
        c = self.c
        c.atlas.add_vein("stream", "bed", Vein(0, 1, 1, 1))
        c.atlas.set_draw("stream", {"root": 1}, reason="A steady trickle.")
        self.date("early", 20, Bloom("reed", "Wet", 20, vein="stream", branch="root", per_unit=1))
        c.advance(10)
        self.date("late", 11, Bloom("fish", "Red", 20, vein="stream", branch="root", per_unit=1))
        self.begin(24)
        c.background.run(limit=1)
        c = self.replay()
        c.background.run()
        self.assertEqual(c.wilds.history("reed")[0].formed, 19)
        self.assertEqual(c.wilds.history("fish")[0].formed, 1)
        self.replay()

    def test_two_sources_can_use_one_quiet_site_but_rain_needs_a_ruling(self):
        c = self.c
        self.date("first", 3, Bloom("reed", "Wet", 1))
        self.date("second", 3, Bloom("scar", "Wet", 1))
        self.date("flood", 3, Disturbance("shoots", "Flood"))
        self.begin()
        self.assertEqual(c.background.run().disputed, ("habitat/shoots",))
        c.background.act("flood", reason="The embankment gave way before dawn.")
        self.assertEqual(c.background.run().reason, "endpoint")
        for key in ("reed", "scar"):
            self.assertFalse(c.wilds.history(key))
        self.replay()
