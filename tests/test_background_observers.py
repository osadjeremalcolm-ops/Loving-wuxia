"""Local findings can motivate further action without distributing the keeper's records."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia import (Body, Chronicle, Ecology, Institution, Person, Place, Polity, PublicFund,
                          Route, Routine, Service, TreasureSource, Works)
from living_wuxia.background import Ambition, Invite
from living_wuxia.background_court import CountVotes
from living_wuxia.background_gathering import Forage
from living_wuxia.background_news import Relay
from living_wuxia.background_observers import CheckPassage, CountYield, ReadRuling, VisitService
from living_wuxia.background_works import AwardWorks, BeginWorks, InspectWorks, TendWorks
from living_wuxia.ecology import Disturbance
from living_wuxia.motives import Heard
from living_wuxia.personality import Goal, Temperament


class ObserverTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky", 2, reading=100)
        for site in ("quay", "town"):
            c.atlas.add_place(site, Place("sky", site.title()))
        c.atlas.add_route("river", Route("quay", "town", duration=3,
                                         description="Private downstream shoals."))
        for key in ("wu", "su", "bo", "mei", "pc"):
            c.people.add_person(key, Person(key.title()), Body("Human", senses=("sight", "hearing")),
                                place="quay")
        c.wilds.add("banks", Ecology("quay", "Reed bed", "Cleans the river", "Pollen"))
        c.wilds.register("reed", TreasureSource(
            "banks", "bunch", "Flood", "Dawn", "Calms", "Dry", "Unknown owner"), renewal=1)
        self.count = CountYield("reed", "Gold", "crop", "Quay tally")
        self.path = CheckPassage("river", "road", "Quay signal")

    def plan(self, key, at, action, actor="wu", **options):
        self.c.background.plan(key, Ambition(actor, "quay", key, (action,)), first=100 + at,
                               reason="Morning watch", **options)

    def start(self, pc="pc", end=25):
        self.c.intervals.begin("shift", pc, 100 + end, activity="Check the ropes.",
                               limits="Remain on the quay.", interrupt_for="A call for help.")

    def replay(self):
        data = self.c.dumps()
        self.c = Chronicle.loads(data)
        self.assertEqual(self.c.dumps(), data)
        return self.c

    def court(self):
        c = self.c
        c.institutions.found("hall", Institution(
            "Ford", "Village", "quay", "Manage the crossing", "Market fees", "Local families",
            "One vote per bank"), founder="bo", reason="Assembly",
            powers=("appoint", "dismiss", "build", "pay", "inspect", "procedure", "west", "table"))
        c.institutions.grant("hall", "su", "clerk", by="bo", reason="Trained",
                             powers=("procedure", "teach"))
        c.courts.charter("hall", Polity("Villagers", "Both banks", "Floods", "Elections"))
        c.courts.procedure("hall", "works", ("west",), by="bo", reason="West bank")
        c.courts.move("order", "hall", "works", "Open a school.", by="bo", fallback="Stay home.")
        self.ruling = ReadRuling("hall", "order", "decision", "Council roll")

    def school(self):
        self.court()
        c = self.c
        c.markets.fund("tax", 35, "Toll")
        c.districts.open("tax", PublicFund("quay", "hall", "school"))
        c.districts.propose("school", Works("quay", "Schoolhouse", "Common", "Teachers", "Inspect"))
        c.services.set("build", Service("quay", "Fit roof", 12, provider="mei"), reason="Roofers")
        award = "activity/build/1"
        self.plan("build", 1, AwardWorks("school", "tax", "build", 12, "build"), "bo")
        self.plan("begin", 2, BeginWorks("school", award, "Roof", "Fit cedar", 3), "mei")
        self.plan("inspect", 5, InspectWorks("school", award, "Shelter", "inspect", uses=("lessons",)),
                  "bo")
        self.plan("open", 8, TendWorks("school", award, "lessons", "teach"), "su")
        self.visit = VisitService("school", "lessons", "school", "The open door")

    def test_only_an_established_grade_can_have_a_zero_count(self):
        c = self.c
        self.plan("look", 2, self.count, period=2, through=112)
        self.start()
        c.background.run(limit=1)
        self.assertFalse(c.known("wu"))
        c.wilds.season("reed", "Gold", 4, evidence="Private finding")
        c.background.run(limit=2)
        self.assertEqual(len(c.known("wu", "crop")), 1)
        c.wilds.change("reed", "Gold", 4, reason="Hidden cause")
        c = self.replay()
        c.background.run(limit=2)
        self.assertEqual([r.statement for r in c.known("wu", "crop")],
                         [self.count.statement(4), self.count.statement(0)])
        self.assertEqual(c.background.history("look")[-1].successes, 2)
        c.wilds.season("reed", "Gold", 4, evidence="New shoots")
        c.background.run()
        self.assertEqual([r.statement for r in c.known("wu", "crop")],
                         [self.count.statement(4), self.count.statement(0), self.count.statement(4)])
        self.assertFalse(c.known("pc"))
        self.assertNotIn("Hidden", str(c.known("wu")))
        self.assertNotIn("owner", str(c.known("wu")))
        self.replay()

    def test_yield_claim_contends_with_a_change_but_not_another_reader(self):
        c = self.c
        c.wilds.season("reed", "Gold", 4, evidence="Sixth spring")
        self.plan("wu", 4, self.count, period=2, through=106)
        self.plan("su", 4, self.count, "su", period=2, through=106)
        self.plan("pick", 4, Forage("reed", "Gold", 3, 2, "Cut", "Roots"), "bo")
        self.start()
        self.assertEqual(c.background.run().disputed, ("wild/reed",))
        c.background.act("pick", reason="The cutter finished before the count.")
        self.assertEqual(c.background.run().reason, "endpoint")
        for who in ("wu", "su"):
            report, = c.known(who, "crop")
            self.assertEqual((report.received, report.statement), (3, self.count.statement(1)))
        self.replay()

    def test_route_status_carries_neither_cause_nor_the_private_map(self):
        c = self.c
        c.ecology.schedule("fall", Disturbance(
            "banks", "Private slide", routes=("river",), closed=True, duration=4),
            first=102, reason="A hidden upstream event.")
        self.plan("watch", 2, self.path, period=2, through=108)
        self.start()
        self.assertEqual(c.background.run().disputed, ("route/river",))
        c.background.act("fall", reason="The crossing closes first.")
        self.assertEqual(c.background.run().disputed, ("route/river",))
        c.background.act("recovery/activity/fall/1", reason="The debris clears first.")
        c.background.run()
        self.assertEqual([r.statement for r in c.known("wu", "road")],
                         [self.path.statement(True), self.path.statement(False)])
        self.assertNotIn("Private", str(c.known("wu")))
        self.assertFalse(c.atlas.reports("wu", "river"))
        self.replay()

    def test_actual_delay_after_a_complete_window_across_a_rate_change(self):
        c = self.c
        c.atlas.set_route_conditions("river", delay=Fraction(3, 2), reason="Mud")
        self.plan("visit", 1, replace(self.path, minutes=3), period=2, through=107)
        self.start()
        c.background.run(limit=1)
        self.assertFalse(c.known("wu"))
        c.change_rate("sky", 4, "New season")
        c.background.run(limit=1)
        report, = c.known("wu", "road")
        self.assertEqual((report.received, report.statement),
                         (1, "The passage is open with a delay of 3/2 minutes."))
        c.atlas.set_route_conditions("river", delay=1, reason="Clearing")
        c.background.run()
        self.assertEqual(c.known("wu", "road")[-1].statement, self.path.statement(False, 1))
        self.replay()

    def test_only_a_real_message_carries_a_reading_to_a_second_person(self):
        c = self.c
        c.atlas.set_route_conditions("river", closed=True, reason="Secret")
        self.plan("watch", 2, self.path)
        self.plan("tell", 3, Relay("su", "road", "Wu", statement=self.path.statement(True)))
        c.personality.set("su", Temperament(("help",)), reason="Responsible for passengers")
        c.personality.pursue("ask", "su", "quay", (
            Goal("Borrow a boat", "help", (Invite("pc", "boat", "May we borrow the skiff?", "Su"),),
                 requires=(Heard("road", statement=self.path.statement(True)),)),),
            first=104, reason="Help the tally keeper.")
        self.start()
        c.background.run(limit=1)
        self.assertFalse(c.known("su"))
        c = self.replay()
        self.assertEqual(c.background.run().due, ("review/ask/1",))
        self.assertEqual(c.known("su", "road")[0].source, "Wu, quoting Quay signal")
        self.assertFalse(c.known("pc", "road"))
        self.assertEqual(len(c.social.answers("activity/ask/1")), 1)
        self.replay()

    def test_correction_allows_a_new_local_check_without_exchanging_old_words(self):
        c = self.c
        self.plan("watch", 1, self.path, period=2, through=107)
        self.start()
        c.background.run(limit=2)
        self.assertEqual(len(c.known("wu", "road")), 1)
        c.tell("wu", "road", "Stranger", "The way has been lost.")
        c.background.run()
        self.assertEqual(len(c.known("wu", "road")), 3)
        self.assertEqual(c.known("wu", "road")[-1].statement, self.path.statement(False))
        self.replay()

    def test_read_the_disposition_after_closure_never_the_votes_or_private_motive(self):
        self.court()
        c = self.c
        c.courts.vote("order", "west", "yes", by="bo", reason="Personal favour")
        self.plan("close", 3, CountVotes("hall", "order", "Open a school."), "bo")
        self.plan("read", 1, self.ruling, "su", period=2, through=107)
        self.plan("public", 6, self.ruling)
        self.start()
        self.assertEqual(c.background.run().disputed, ("motion/order",))
        c.background.act("close", reason="The last ballot has arrived.")
        c.background.run()
        report, = c.known("su", "decision")
        self.assertEqual((report.received, report.statement), (Fraction(5, 2), "Open a school."))
        self.assertFalse(c.known("wu"))
        self.assertNotIn("favour", str(report))
        self.replay()

    def test_fallback_and_withdrawn_authority(self):
        self.court()
        c = self.c
        c.courts.close("order", by="bo", reason="No quorum")
        self.plan("read", 1, self.ruling, "su")
        self.plan("again", 4, replace(self.ruling, subject="fresh"), "su")
        self.start()
        c.background.run(limit=1)
        c.institutions.leave("hall", "su", "clerk", by="bo", reason="Retired")
        c.background.run()
        self.assertEqual(c.known("su", "decision")[0].statement, "Stay home.")
        self.assertFalse(c.known("su", "fresh"))
        self.replay()

    def test_a_service_can_lose_its_keeper_without_a_second_construction_project(self):
        self.school()
        c = self.c
        self.plan("watch", 3, self.visit, period=3, through=115)
        self.start()
        c.background.run(limit=7)
        self.assertEqual([r.statement for r in c.known("wu", "school")],
                         [self.visit.statement(False), self.visit.statement(True)])
        c.atlas.locate("su", "town", reason="Take the sick home")
        c = self.replay()
        c.background.run()
        self.assertEqual([r.statement for r in c.known("wu", "school")],
                         [self.visit.statement(False), self.visit.statement(True),
                          self.visit.statement(False)])
        self.assertNotIn("Su", str(c.known("wu")))
        self.replay()

    def test_simultaneous_attendance_and_appointment_need_ordering(self):
        self.school()
        self.plan("check", 8, self.visit)
        self.start()
        batch = self.c.background.run()
        self.assertIn("duty/quay/lessons", batch.disputed)
        self.c.background.act("check", reason="The visitor left before opening.")
        self.c.background.run()
        self.assertEqual(self.c.known("wu", "school")[0].statement, self.visit.statement(False))
        self.replay()

    def test_protection_location_senses_and_calendar_are_live_checks(self):
        c = self.c
        self.plan("watch", 2, self.path)
        self.plan("ears", 3, replace(self.path, sense="echo"), "su")
        self.plan("left", 4, self.path, "bo")
        self.plan("duty", 5, replace(self.path, minutes=3), "mei")
        c.atlas.locate("bo", "town", reason="Depart")
        c.calendar.add("lesson", Routine("sky", "Lesson", 102, 2, place="quay", participants=("mei",)))
        self.start(pc="wu")
        c.background.run()
        for who in ("wu", "su", "bo", "mei"):
            self.assertFalse(c.known(who, "road"))
        self.replay()

    def test_invalid_inputs_and_remote_checks_never_commit(self):
        self.court()
        raw = self.c.dumps()
        for action in (self.path, self.count, self.ruling):
            with self.assertRaises(ValueError):
                action.validate(self.c, "su", "town")
            with self.assertRaises(ValueError):
                replace(action, minutes=False)
            with self.assertRaises(ValueError):
                replace(action, source=" ")
        self.assertEqual(raw, self.c.dumps())

    def test_altered_observation_fails_replay(self):
        self.plan("watch", 1, self.path)
        self.start()
        self.c.background.run()
        data = json.loads(self.c.dumps())
        act = next(e for e in data["events"] if e[1:3] == ["act", "watch"])
        act[-1][-1][-1] = "The passage is closed."
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
