"""Rumours can travel faster than their hearers. Only completed legs change location."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia import (Body, Chronicle, Crop, Environment, Injury, Person, Place, Route,
                          Routine, Trek, Traveller)
from living_wuxia.background import Ambition, Invite, Relay
from living_wuxia.background_journey import Traverse
from living_wuxia.personality import Goal, Temperament


class JourneyTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("ridge", 2, reading=100)
        for site in ("inn", "well", "gate"):
            c.atlas.add_place(site, Place("ridge", site.title()))
        for person in ("yu", "mei", "pc"):
            c.people.add_person(person, Person(person.title()),
                                Body("Human", senses=("hearing",), travel_tags=("rope",)),
                                place="well" if person == "pc" else "inn")
        c.atlas.add_route("stairs", Route("inn", "well", duration=6, requires=("rope",)))
        c.atlas.set_budget("yu", "walk", 9, reason="Ready to climb.")
        self.walk = Traverse("stairs", "well", 6)

    def plan(self, name, at, action, *, actor="yu", place="inn"):
        self.c.background.plan(name, Ambition(actor, place, "Look into the well", (action,)),
                               first=100 + at, reason="Take the safe approach.")

    def start(self):
        self.c.intervals.begin("watch", "pc", 140, activity="Guard the well.",
                               limits="Stay here.", interrupt_for="A visitor calls.")

    def reload(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(raw, self.c.dumps())
        return self.c

    def test_arrival_uses_exact_time_and_precedes_an_encounter(self):
        c = self.c
        self.plan("climb", 7, self.walk)
        self.plan("ask", 8, Invite("pc", "rope", "Can we borrow the rope?", "Yu"), place="well")
        self.start()
        c.background.run(limit=1)
        self.assertEqual(c.atlas.previous_position("yu"), "inn")
        self.assertEqual(c.atlas.position("yu"), "well")
        self.assertEqual(c.atlas.arrived("yu"), Fraction(7, 2))
        self.assertEqual(c.atlas.budgets("yu")["walk"], 3)
        self.assertTrue(c.calendar.busy("yu", "ridge", 101, 107))
        self.assertFalse(c.known("pc"))
        c = self.reload()
        self.assertEqual(c.background.run().due, ("review/ask/1",))
        self.assertEqual(c.now, 4)
        self.assertEqual(c.known("pc")[0].source, "Yu")

    def test_journey_cannot_swallow_an_unrelated_player_decision(self):
        c = self.c
        c.atlas.locate("mei", "well", reason="Earlier visitor")
        self.plan("climb", 7, self.walk)
        self.plan("ask", 4, Invite("pc", "news", "Any word of Yu?", "Mei"),
                  actor="mei", place="well")
        self.start()
        self.assertEqual(c.background.run().due, ("review/ask/1",))
        self.assertEqual(c.atlas.position("yu"), "inn")
        self.assertEqual(c.atlas.budgets("yu")["walk"], 9)
        c = self.reload()
        c.social.answer("activity/ask/1", "pc", "decline")
        c.intervals.resolve("review/ask/1", "No word.")
        c.background.run()
        self.assertEqual(c.atlas.position("yu"), "well")

    def test_personal_motive_waits_for_real_information_and_travel_time(self):
        c = self.c
        c.personality.set("yu", Temperament(("water",)), reason="Look for a fresh spring.")
        walk = replace(self.walk, subject="spring", source="Mei", statement="The well is open.")
        c.personality.pursue("climb", "yu", "inn", (Goal("Find water", "water", (walk,), target=1),),
                             first=106, period=4, reason="Find a spring.")
        self.start()
        c.background.run(limit=1)
        self.assertFalse(c.personality.history("climb")[0].setbacks)
        c.tell("yu", "spring", "Mei", "The well is open.")
        c.background.run(limit=1)
        self.assertEqual(c.atlas.position("yu"), "inn")
        c = self.reload()
        c.background.run(limit=1)
        self.assertEqual(c.atlas.position("yu"), "well")
        self.assertEqual(c.personality.progress("climb"), {"Find water": 1})

    def test_later_correction_beats_old_report_even_from_a_different_source(self):
        c = self.c
        c.tell("yu", "spring", "Mei", "It is open.")
        c.tell("yu", "spring", "Shu", "The spring is dry.")
        self.plan("climb", 6, replace(self.walk, subject="spring", source="Mei"))
        self.start()
        c.background.run()
        self.assertEqual(c.atlas.position("yu"), "inn")
        self.assertEqual(c.atlas.budgets("yu")["walk"], 9)

    def test_cannot_backdate_the_departure_through_a_conversation_at_the_inn(self):
        c = self.c
        c.tell("mei", "lamp", "Shu", "The lantern has gone out.")
        self.plan("news", 4, Relay("yu", "lamp", "Mei"), actor="mei")
        self.plan("early", 7, self.walk)
        self.plan("later", 10, self.walk)
        self.start()
        c.background.run(limit=2)
        self.assertTrue(c.known("yu", "lamp"))
        self.assertEqual(c.atlas.position("yu"), "inn")
        c = self.reload()
        c.background.run()
        self.assertEqual(c.atlas.position("yu"), "well")

    def test_real_elapsed_local_time_and_distance_after_a_clock_change(self):
        c = self.c
        c.atlas.add_route("trail", Route("inn", "well", distance=1))
        c.advance(1)
        c.change_rate("ridge", Fraction(1, 2), "Fog.")
        self.plan("walk", 2 + Fraction(15, 2), Traverse("trail", "well", Fraction(15, 2), speed=8))
        self.start()
        c.background.run(limit=1)
        self.assertEqual(c.now, 16)
        self.assertEqual(c.atlas.position("yu"), "well")
        self.assertEqual(self.reload().atlas.budgets("yu")["walk"], Fraction(3, 2))

    def test_stale_road_intervening_duty_and_changed_body_each_prevent_departure(self):
        for issue in ("closure", "storm", "survey", "budget", "duty", "arrival", "form",
                      "dormant", "permission", "injury", "control", "brief lapse", "late plan"):
            with self.subTest(issue=issue):
                self.setUp()
                c = self.c
                if issue != "late plan":
                    self.plan("climb", 7, self.walk)
                c.advance(2)
                if issue == "closure":
                    c.atlas.set_route_conditions("stairs", closed=True, reason="Flood")
                    c.atlas.set_route_conditions("stairs", reason="Water recedes")
                elif issue == "storm":
                    storm = Environment("inn", "Wind", "Leaves", "Storm", ("stairs",), True)
                    c.atlas.set_environment("gale", storm, reason="Wind rising")
                    c.atlas.set_environment("gale", None, reason="Wind calming")
                elif issue == "survey":
                    c.atlas.revise_route("stairs", Route("inn", "well", duration=6), reason="Cut")
                elif issue == "budget":
                    c.atlas.set_budget("yu", "walk", 12, reason="Rested")
                elif issue == "duty":
                    c.calendar.add("shift", Routine("ridge", "Duty", 103, 1, participants=("yu",)))
                elif issue == "arrival":
                    c.atlas.locate("yu", "gate", reason="Fetch water")
                    c.atlas.locate("yu", "inn", reason="Return")
                elif issue == "form":
                    c.people.change_form("yu", Body("Crane", travel_tags=("rope",)), reason="Flight")
                elif issue == "dormant":
                    c.people.set_state("yu", "dormant", reason="Sleep")
                    c.people.set_state("yu", "active", reason="Awake")
                elif issue == "permission":
                    c.background.protect("yu")
                elif issue == "injury":
                    wound = Injury("foot", "swelling", "fall", "limp", "pain", "rest",
                                   "walk", blocked=("walk",))
                    c.endurance.injure("yu", "sprain", wound, evidence="In the yard")
                elif issue in ("control", "brief lapse"):
                    c.people.attend("yu", ())
                    if issue == "brief lapse":
                        c.people.attend("yu", ("yu",))
                else:
                    self.plan("climb", 7, self.walk)
                self.start()
                c = self.reload()
                c.background.run()
                self.assertEqual(c.atlas.position("yu"), "inn")
                self.assertEqual(c.atlas.budgets("yu")["walk"], 12 if issue == "budget" else 9)

    def test_actual_route_requirements_and_dedicated_craft(self):
        c = self.c
        c.atlas.add_route("ropes", Route("inn", "well", duration=6, requires=("wings",)))
        c.atlas.add_route("ferry", Route("inn", "well", duration=6, mode="sail"))
        c.expeditions.dedicate("boat", "inn", ("ferry",), pilot="yu")
        self.plan("fly", 6, Traverse("ropes", "well", 6))
        self.plan("row", 13, Traverse("ferry", "well", 6, mode="sail"))
        self.start()
        c.background.run()
        self.assertEqual(c.atlas.position("yu"), "inn")
        self.assertIn("manifest", c.background.history("row")[0].outcome)

    def test_tied_scheduled_departure_consumes_only_its_available_capacity(self):
        c = self.c
        c.atlas.add_route("lift", Route("inn", "well", mode="lift", duration=5,
                                       departures=(104, 114), capacity=1))
        c.atlas.set_budget("yu", "lift", 5, reason="Enough for one trip")
        for actor in ("yu", "mei"):
            self.plan(actor, 9, Traverse("lift", "well", 9, mode="lift"), actor=actor)
        self.plan("later", 19, Traverse("lift", "well", 5, mode="lift"), actor="mei")
        self.start()
        self.assertEqual(c.background.run().disputed, ("departure/lift",))
        c.background.act("yu", reason="Reserved the seat.")
        c = self.reload()
        c.background.run(limit=1)
        self.assertEqual(c.atlas.position("mei"), "inn")
        self.assertEqual(c.atlas.budgets("yu")["lift"], 0)
        self.assertTrue(c.calendar.busy("yu", "ridge", 100, 104))
        self.assertEqual(c.atlas.position("yu"), "well")
        c.background.run()
        self.assertEqual(self.reload().atlas.position("mei"), "well")

    def test_per_person_expedition_rations_and_shortages(self):
        for owner, quantity, carried, expected in (("yu", 2, False, True), ("yu", 1, False, False),
                                                   ("mei", 3, False, False), ("yu", 2, True, False)):
            with self.subTest(owner=owner, quantity=quantity, carried=carried):
                self.setUp()
                c = self.c
                c.expeditions.organise("trek", Trek("Find water", "Camp", "Use whistles"))
                c.expeditions.join("trek", "yu", Traveller("Scout", "Shore", share=2, carried=carried))
                c.harvest.reap("food", Crop("Pear", "daily portion", "inn", owner, 1, quantity,
                                            "Yu", "Mei", "Yu", "Fees paid", "Trail rations"))
                self.plan("climb", 9, replace(self.walk, trek="trek", pack="food", days=1))
                self.start()
                c.background.run()
                c = self.reload()
                self.assertEqual(c.harvest.balance("food").used, 2 if expected else 0)
                self.assertEqual(c.atlas.position("yu"), "well" if expected else "inn")
                self.assertEqual(len(c.expeditions.results("trek", "yu")), int(expected))

    def test_trek_cannot_claim_the_time_consent_was_withdrawn(self):
        c = self.c
        c.social.propose("terms", "yu", ("yu", "mei"), "Take the old road together.")
        for who in ("yu", "mei"):
            c.social.answer("terms", who, "accept")
        c.expeditions.organise("trek", Trek("Find water", "Camp", "Use whistles"))
        c.expeditions.join("trek", "yu", Traveller("Scout", "Shore", agreement="terms"))
        walk = replace(self.walk, trek="trek")
        self.plan("early", 7, walk)
        self.plan("later", 12, walk)
        c.advance(2)
        c.social.answer("terms", "mei", "withdraw")
        c.advance(1)
        c.social.answer("terms", "mei", "accept")
        self.start()
        c.background.run(limit=1)
        self.assertEqual(c.atlas.position("yu"), "inn")
        c = self.reload()
        c.background.run()
        self.assertEqual(self.reload().atlas.position("yu"), "well")

    def test_changed_receipt_or_journal_cannot_move_the_actor(self):
        self.plan("climb", 7, self.walk)
        self.start()
        self.c.background.run()
        data = json.loads(self.c.dumps())
        event = next(e for e in data["events"] if e[1:3] == ["act", "climb"])
        event[4]["choice"]["action"]["destination"] = "gate"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
