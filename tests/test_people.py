"""Embodiment, migration, individual knowledge, clocks and named populations."""

import json
import unittest
from dataclasses import replace
from fractions import Fraction as F

from living_wuxia import (
    Body, Census, Change, Chronicle, Community, Count, Person, Place, Practice, Route,
)
from living_wuxia.kiln import kiln_yard


class PeopleTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("isles", reading=120)
        c.add_world("winter", 3, parent="isles", reading=900)
        a = self.a = c.atlas
        a.add_place("port", Place("isles", "Red Roof"))
        a.add_place("stage", Place("isles", "White Tile", parent="port"))
        a.add_place("quay", Place("isles", "Quay", parent="port"))
        a.add_place("gallery", Place("winter", "Dry Gallery"))
        a.add_route("stair", Route("stage", "quay", duration=5, excludes=("long-body",)))
        a.add_route("walk", Route("quay", "stage", duration=7))
        p = self.p = c.people
        p.add_community("debate", Community(
            "Southern debating school", places=("port",), customs=("Colour debate",),
        ), reason="First performance here")
        p.add_community("northern", Community(
            "North Gallery", places=("gallery",), languages=("Soot signs",),
        ), reason="Workers from several countries built the gallery")
        p.add_person("rou", Person(
            "Rou", homes=("port", "quay", "gallery"), communities=("northern", "debate"),
            upbringing=("Learned soot signs at the gallery",), ancestry=("Kiln flames",),
            languages=("Soot signs",), loyalties=("Northern troupe",),
            inherited=("Heat sensitivity",), development="First winter",
        ), Body("Young flame", senses=("heat",), needs=("Portable stove",)), place="stage")
        p.set_practice("rou", "perform", Practice(True, travelling=True, available=True),
                       reason="Has performed in public")

    def test_person_form_and_culture_are_independent(self):
        p = self.p
        original = p.person("rou")
        self.assertEqual(original.citizenship, ())
        self.assertEqual(original.languages, ("Soot signs",))
        self.assertEqual(p.residents("port"), {"rou"})
        self.assertEqual(p.residents("gallery"), {"rou"})
        self.assertFalse(p.present("gallery"))
        self.assertEqual(p.present("port"), {"rou"})
        self.c.advance(20)
        school = p.community("northern")
        p.revise_community("northern", replace(school, customs=("Drums with the colours",)),
                           reason="A human drummer joined the debate")
        p.revise_person("rou", replace(original, homes=("gallery",)), reason="Gave up the quay lease")
        p.change_form("rou", Body("Lantern", senses=("heat", "light")), reason="A new vessel")
        self.assertFalse(p.residents("port"))
        self.assertEqual(p.person("rou").loyalties, original.loyalties)
        self.assertEqual(p.community_history("northern")[0].record.customs, ())
        self.assertEqual(p.community_history("northern")[1].when, 20)
        self.assertEqual(p.person_history("rou")[0].record, original)
        self.assertTrue(p.practice("rou", "perform").qualified)
        self.assertEqual(p.body_history("rou")[0].record.form, "Young flame")
        self.assertEqual(self.c.dumps(), Chronicle.loads(self.c.dumps()).dumps())

    def test_form_changes_block_stale_travel_but_do_not_reset_reserves(self):
        self.a.set_budget("rou", "walk", 6, reason="A tired guest")
        trip = self.a.plan("stage", "quay", actor="rou")
        self.p.change_form("rou", Body("Dragon", travel_tags=("long-body",)), reason="Unfurled")
        before = self.c.dumps()
        self.assertIsNone(self.a.plan("stage", "quay", actor="rou"))
        self.assertFalse(self.p.responders("perform", "quay"))
        with self.assertRaises(ValueError):
            self.a.travel("rou", trip.legs[0])
        self.assertEqual(self.c.dumps(), before)
        self.p.change_form("rou", Body("Small lizard"), reason="Folded")
        self.a.travel("rou", trip.legs[0])
        self.assertEqual(self.a.budgets("rou"), {"walk": 1})
        self.assertEqual(self.p.present("quay"), {"rou"})
        self.assertEqual(self.p.experience("rou").active, 5)

    def test_only_one_clock_governs_lived_time_even_with_two_bodies(self):
        c, p = self.c, self.p
        c.advance(10)
        p.attach("rou", "lamp", Body("Lamp"), place="gallery", reason="Light the northern stage")
        p.set_clock_body("rou", "lamp", reason="Consciousness rooted in the winter lamp")
        c.advance(20)
        self.assertEqual(p.experience("rou").elapsed, 70)
        c.change_rate("winter", 1, "Gate closes")
        c.advance(10)
        self.assertEqual(p.experience("rou").active, 80)
        p.set_state("rou", "dormant", reason="Ember banked")
        c.advance(F(3, 2))
        self.assertEqual(p.experience("rou").elapsed, F(163, 2))
        self.assertEqual(p.experience("rou").active, 80)
        self.assertFalse(p.specialists("perform", available=True))
        self.assertEqual(p.specialists("perform", available=False), {"rou"})
        self.assertEqual(p.person("rou").development, "First winter")
        self.assertEqual(p.present("port"), {"rou"})
        self.assertEqual(p.present("gallery"), {"rou"})
        with self.assertRaises(ValueError):
            p.perceive("rou", "heat", "news", "fires", "A neighbour approaches")
        p.set_state("rou", "ended", reason="Last ember extinguished")
        c.advance(20)
        self.assertFalse(p.residents("port"))
        self.assertFalse(p.present("gallery"))
        self.assertFalse(p.specialists("perform"))
        self.assertEqual(p.experience("rou").elapsed, F(163, 2))
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(restored.people.experience("rou"), p.experience("rou"))
        self.assertEqual(restored.dumps(), c.dumps())

    def test_separate_singers_keep_the_past_but_own_the_future(self):
        c, p, a = self.c, self.p, self.a
        p.attach("rou", "lamp", Body("Lamp", senses=("sound",)),
                 place="quay", reason="Second singer")
        a.report("rou", "walk", "A neighbour")
        c.tell("rou", "lesson", "Grandmother", "A drum stands for the missing shade")
        c.establish("wage", "The steward can double the offer")
        c.advance(8)
        p.set_clock_body("rou", "lamp", reason="Holding the melody")
        self.assertEqual(p.present("port"), {"rou"})
        p.separate("lamp", Person("Rou", homes=("quay",)), share_memories=True,
                   reason="Two voices persist after the last beat")
        self.assertEqual(p.experience("rou").clock_body, "rou")
        self.assertEqual(p.experience("lamp").elapsed, 0)
        self.assertEqual(p.present("port"), {"rou", "lamp"})
        self.assertEqual(p.residents("port"), {"rou", "lamp"})
        self.assertEqual(p.specialists("perform"), {"rou"})
        self.assertEqual(a.reports("lamp", "walk"), a.reports("rou", "walk"))
        a.report("rou", "stair", "An usher")
        c.advance(2)
        p.perceive("lamp", "sound", "work", "Steward", "Will you join our troupe?")
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(restored.known("lamp", "lesson")[0].received, 0)
        self.assertEqual(restored.known("lamp", "work")[0].received, 10)
        self.assertFalse(restored.known("rou", "work"))
        self.assertFalse(restored.known("lamp", "wage"))
        self.assertFalse(restored.atlas.reports("lamp", "stair"))
        self.assertEqual(restored.people.owner("lamp"), "lamp")
        self.assertEqual(restored.dumps(), c.dumps())

    def test_a_new_awareness_can_begin_without_memories(self):
        c = kiln_yard()
        p = c.people
        c.tell("maker", "note", "Visitor", "The order has been paid")
        p.link("hands", False, reason="Copper broke")
        p.settle("hands", None, reason="Clay grip slipped")
        p.separate("hands", Person("Little Bell"), share_memories=False, reason="Independent song")
        self.assertEqual(p.present("yard"), {"maker", "apprentice", "hands"})
        p.direct("hands", "tap twice")
        self.assertEqual(c.known("hands"), ())
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_multi_body_response_requires_control_and_counts_each_person_once(self):
        p, a = self.p, self.a
        p.attach("rou", "lamp", Body("Lantern"), place="quay", reason="Light the pier")
        leg = a.plan("quay", "stage", actor="lamp").legs[0]
        before = self.c.dumps()
        with self.assertRaises(ValueError):
            a.travel("lamp", leg)
        self.assertEqual(self.c.dumps(), before)
        self.assertEqual(p.responders("perform", "quay")["rou"].arrival, 125)
        p.attend("rou", ("lamp",))
        self.assertEqual(p.responders("perform", "quay")["rou"].arrival, 120)
        p.link("lamp", False, reason="No fuel")
        self.assertFalse(p.responders("perform", "quay"))
        p.link("lamp", True, reason="Refuelled")
        p.attend("rou", ("lamp",))
        a.travel("lamp", leg)
        self.assertEqual(p.present("stage"), {"rou"})

    def test_registered_actors_and_census_are_distinct_scopes(self):
        c, a, p = self.c, self.a, self.p
        a.locate("host", "stage", reason="Present before the festival")
        p.add_person("host", Person("The host", homes=("port",)), Body("Human"))
        c.censuses.record("port", "port", Census(12, day_visitors=Count(1, 4)),
                          boundary="Inside the sea wall", meaning="Usual residents",
                          source="Registry")
        p.attach("rou", "vessel", Body("Lamp"), place="stage", reason="Second light")
        self.assertEqual(len(p.present("port")), 2)
        self.assertEqual(c.censuses.history("port")[-1].totals.residents, Count(12))
        p.separate("vessel", Person("New", homes=("port",)), share_memories=False,
                   reason="First words")
        c.censuses.project("port", Change(awakenings=1), source="Witnessed")
        self.assertEqual(c.censuses.history("port")[-1].totals.residents, Count(13))
        self.assertEqual(len(p.present("port")), 3)
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_invalid_registration_and_replay_are_atomic(self):
        p = self.p
        saved = self.c.dumps()
        for attempt in (
            lambda: p.add_person("rou", Person("New"), Body("Other"), place="quay"),
            lambda: p.add_person("x", Person("X", communities=("unknown",)), Body("Y"), place="port"),
            lambda: p.add_person("x", Person("X"), Body("Y"), place="missing"),
            lambda: p.add_person("x", Person("X"), Body("Y"), place="port", capacity=0),
            lambda: p.attach("rou", "rou", Body("Y"), place="stage", reason="Duplicate"),
            lambda: p.separate("rou", Person("X"), share_memories=True, reason="Mistake"),
            lambda: p.revise_person("rou", Person("X", homes=("unknown",)), reason="Bad"),
            lambda: p.set_state("rou", "adult", reason="Age alone"),
            lambda: p.specialists("perform", qualified=1),
            lambda: p.set_practice("rou", "dance", Practice(True, available=1), reason="Invalid"),
            lambda: p.change_form("rou", Body("Dragon", travel_tags="scale"), reason="Invalid"),
        ):
            with self.assertRaises((ValueError, TypeError, KeyError)):
                attempt()
            self.assertEqual(self.c.dumps(), saved)
        data = json.loads(saved)
        self.assertEqual(data["format"], "lw-3")
        data["format"] = "lw-2"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        data["format"] = "lw-3"
        data["events"].append(["people", "focus", "rou", ["nobody"]])
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        self.assertEqual(self.c.dumps(), saved)

    def test_original_map_journal_survives_registration(self):
        c = Chronicle()
        c.add_world("sky")
        c.atlas.add_place("home", Place("sky", "Home"))
        c.atlas.locate("singer", "home", reason="At home")
        c.advance(120)
        saved = c.dumps()
        self.assertEqual(json.loads(saved)["format"], "lw-2")
        restored = Chronicle.loads(saved)
        self.assertEqual(restored.dumps(), saved)
        restored.people.add_person("singer", Person("Wen"), Body("Kiln figure"))
        self.assertEqual(restored.people.experience("singer").elapsed, 0)
        self.assertEqual(restored.atlas.position("singer"), "home")
        self.assertEqual(Chronicle.loads(restored.dumps()).dumps(), restored.dumps())

    def test_lost_vessel_ends_its_presence_without_creating_a_person(self):
        c, p, a = self.c, self.p, self.a
        p.attach("rou", "lamp", Body("Lantern"), place="quay", reason="Light the pier")
        p.set_clock_body("rou", "lamp", reason="The lamp carries the beat")
        p.attend("rou", ("lamp",))
        plan = a.plan("quay", "stage", actor="lamp")
        p.lose_body("lamp", reason="Storm destroyed the lantern")
        self.assertFalse(p.present("quay"))
        self.assertEqual(p.present("port"), {"rou"})
        self.assertEqual(p.experience("rou").clock_body, "rou")
        self.assertEqual(p.mind("rou").focus, ())
        self.assertEqual(p.body_history("lamp")[0].record.form, "Lantern")
        before = c.dumps()
        with self.assertRaises(ValueError):
            a.travel("lamp", plan.legs[0])
        with self.assertRaises(ValueError):
            p.add_person("lamp", Person("Other"), Body("Human"), place="quay")
        self.assertEqual(c.dumps(), before)
        self.assertEqual(Chronicle.loads(before).dumps(), before)

    def test_expert_needs_a_body_that_can_do_the_work(self):
        p = self.p
        p.set_practice("rou", "perform", Practice(True, travelling=True, available=True,
                       required_traits=("change colour",)), reason="Duet requires two colours")
        self.assertEqual(len(p.practice_history("rou", "perform")), 2)
        self.assertEqual(p.specialists("perform"), {"rou"})
        self.assertFalse(p.responders("perform", "quay"))
        p.change_form("rou", Body("White flame", traits=("change colour",)), reason="New fuel")
        self.assertEqual(p.responders("perform", "quay")["rou"].arrival, 125)
        self.assertEqual(Chronicle.loads(self.c.dumps()).dumps(), self.c.dumps())

    def test_existing_accounts_cannot_become_a_new_person_by_key_collision(self):
        self.p.attach("rou", "lamp", Body("Lantern"), place="quay", reason="Carry light")
        for route in (False, True):
            c = Chronicle.loads(self.c.dumps())
            if route:
                c.atlas.report("lamp", "walk", "Private survey")
            else:
                c.tell("lamp", "a", "outsider", "Private words")
            before = c.dumps()
            for shared in (False, True):
                with self.assertRaises(ValueError):
                    c.people.separate("lamp", Person("Song"), share_memories=shared, reason="Test")
                self.assertEqual(c.people.owner("lamp"), "rou")
                self.assertEqual(c.dumps(), before)
            self.assertEqual(Chronicle.loads(before).dumps(), before)

    def test_retired_key_cannot_return_to_the_map(self):
        p, a = self.p, self.a
        p.attach("rou", "lamp", Body("Lantern"), place="quay", reason="New vessel")
        a.set_budget("lamp", "walk", 12, reason="Wick length")
        p.lose_body("lamp", reason="Glass shattered")
        c = Chronicle.loads(self.c.dumps())
        self.assertEqual(c.atlas.budgets("lamp"), {})
        with self.assertRaises(KeyError):
            c.atlas.position("lamp")
        with self.assertRaises(ValueError):
            c.atlas.locate("lamp", "stage", reason="Arrived")
        with self.assertRaises(ValueError):
            c.atlas.set_budget("lamp", "walk", 6, reason="New wick")
        self.assertEqual(c.dumps(), self.c.dumps())

    def test_fastest_body_can_execute_the_reported_journey(self):
        p = self.p
        p.attach("rou", "lamp", Body("Lantern"), place="quay", reason="Carry light")
        p.attend("rou", ("lamp",))
        c = Chronicle.loads(self.c.dumps())
        trip = c.people.responders("perform", "stage")["rou"]
        self.assertEqual(trip.actor, "lamp")
        self.assertEqual(trip.arrival, 127)
        c.atlas.travel(trip.actor, trip.legs[0])
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(restored.atlas.position("lamp"), "stage")
        self.assertEqual(restored.people.present("stage"), {"rou"})
        self.assertEqual(restored.people.experience("rou").elapsed, 7)
