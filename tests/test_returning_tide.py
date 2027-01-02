"""A named choice must agree with the same 15,000-person roll after replay."""

from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from fractions import Fraction
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from living_wuxia import (Allocation, Chronicle, Count, Facility, Injury, Opening, Practice, Routine,
                          military_roll, sect_estimate)
from living_wuxia.__main__ import main
from living_wuxia.organisation_scale import KINGDOM_AFFILIATIONS, KINGDOM_THRESHOLDS
from living_wuxia.organisation_views import VIEWS
from living_wuxia.returning_tide import COURSES, keep_dawn, returning_tide, take_watch


def cli(*args):
    with patch("sys.argv", ["living_wuxia", *args]), redirect_stdout(StringIO()) as out:
        main()
        return out.getvalue()


class ReturningTideTests(unittest.TestCase):
    def test_residents_and_posts_use_different_counts(self):
        c = returning_tide()
        before = c.dumps()
        members = c.organisations.report("tide")
        self.assertEqual((members.direct, members.conventional, members.cultivators),
                         (15_000, 3000, 12_000))
        self.assertEqual(members.ranks, (3000, 5700, 3800, 2125, 300, 60, 12, 3) + (0,) * 23)
        self.assertEqual(members.comparisons, ("Great Sect",))
        self.assertEqual(len(members.named), 4)
        self.assertEqual(c.organisations.primary("dai"), "tide")
        self.assertEqual(len(c.institutions.roles("tide", "dai")), 2)
        for course, span in zip(COURSES, (6, 10, 20), strict=True):
            self.assertEqual(c.organisations.occupied("tide", course.role), course.members)
            self.assertEqual(course.mean_years, Fraction(span))
        for role, n in (("instructor", 500), ("officer", 300), ("elder", 90), ("grand elder", 9),
                        ("sect master", 1), ("support", 3000)):
            self.assertEqual(c.organisations.occupied("tide", role), n)
        local = c.practitioners.current("estuary")
        self.assertEqual(c.population.path("estuary")[:2], ("estuary", "long-loom"))
        for rank, column in zip(KINGDOM_THRESHOLDS, zip(*KINGDOM_AFFILIATIONS.values())):
            self.assertEqual(local.at_least(rank), Count(sum(column)))
        self.assertEqual(sect_estimate(local, model="kingdom").sects, (2444, 2444))
        self.assertEqual(military_roll(c, "estuary", "example").standing, Count(150_000))
        self.assertEqual(before, c.dumps())

    def test_either_resolution_transfers_one_post_without_a_breakthrough(self):
        before = returning_tide().dumps()
        for settle, chosen, other in ((take_watch, "lin", "an"), (keep_dawn, "an", "lin")):
            c = Chronicle.loads(before)
            self.assertEqual(json.loads(before)["format"], "lw-25")
            report = c.organisations.report("tide")
            self.assertFalse(c.social.agreed(c.admissions.offer("lin").proposal))
            self.assertTrue(c.social.agreed(c.admissions.offer("an").proposal))
            self.assertEqual(c.admissions.vacancies("inner"), 1)
            settle(c)
            self.assertEqual(c.institutions.members("tide", "inner disciple"), {chosen})
            self.assertEqual(c.institutions.members("tide", "outer disciple"), {other})
            self.assertEqual(c.organisations.primary(chosen), "tide")
            self.assertEqual(c.organisations.occupied("tide", "outer disciple"), 8999)
            self.assertEqual(c.organisations.intake("inner").occupied, 1801)
            self.assertEqual(c.admissions.vacancies("inner"), 0)
            self.assertEqual(c.organisations.report("tide"), report)
            self.assertTrue(c.admissions.qualified("rope", other))
            saved = c.dumps()
            with self.assertRaises(ValueError):
                settle(c)
            self.assertEqual(c.dumps(), saved)
            self.assertEqual(Chronicle.loads(saved).scenes.inspect(), c.scenes.inspect())

    def test_actual_loss_of_tuition_has_consequences_before_and_after_acceptance(self):
        for loss in ("licence", "booking", "office", "time", "distance"):
            c = returning_tide()
            if loss == "licence":
                c.people.set_practice("dai", "night crossing", Practice(True), reason="Illness")
            elif loss == "booking":
                c.rosters.release("night", by="zhu", reason="Boat recalled")
            elif loss == "office":
                c.institutions.leave("tide", "dai", "night pilot", by="dai", reason="Resigned")
            elif loss == "distance":
                c.atlas.locate("dai", "kingdom", reason="Away from the landing")
            else:
                c.advance(120)
            status = c.organisations.intake("inner")
            self.assertEqual((status.unavailable, status.vacancies), (("night",), 0))
            state = c.dumps()
            with self.assertRaises(ValueError):
                c.admissions.decide("an", "appoint", by="zhu", reason="The seal was already cut.")
            self.assertEqual(c.dumps(), state)
            self.assertEqual(Chronicle.loads(state).organisations.intake("inner"), status)
        c = returning_tide()
        take_watch(c)
        c.rosters.release("night", by="zhu", reason="Mast lost")
        self.assertEqual(c.organisations.intake("inner").shortfall, 1)
        self.assertIn("lin", c.institutions.members("tide", "inner disciple"))

    def test_injury_blocks_the_named_task_on_new_and_existing_lessons(self):
        c = returning_tide()
        shift = c.rosters.get("night").allocation.shift
        second = replace(shift, name="later", start=shift.end)
        wound = Injury("Arm", "Blood", "Fall", "Lost grip", "Shock", "Bind", "Dawn",
                       blocked=("night crossing",))
        c.endurance.injure("dai", "arm", wound, evidence="Fell on the jetty")
        self.assertEqual(c.rosters.options("tide", second)[0], ())
        self.assertEqual(c.admissions.vacancies("inner"), 0)
        saved = c.dumps()
        with self.assertRaises(ValueError):
            c.admissions.decide("an", "appoint", by="zhu", reason="The bed is still free")
        self.assertEqual(c.dumps(), saved)
        restored = Chronicle.loads(saved)
        self.assertEqual(restored.organisations.intake("inner").unavailable, ("night",))
        restored.endurance.reassess("dai", "arm", replace(wound, blocked=("archery",)),
                                    evidence="Can row again")
        self.assertEqual(restored.rosters.options("tide", second)[0], ("dai",))
        self.assertEqual(restored.admissions.vacancies("inner"), 1)

    def test_change_of_clock_can_collide_with_service_or_recovery(self):
        c = returning_tide()
        c.forces.engage("dai", "guard the quay", authority="Captain", until=c.now + 15,
                        recovery=5, willing=True)
        self.assertEqual(c.admissions.vacancies("inner"), 1)
        c.change_rate("sky", 2, reason="The river rushes ahead")
        self.assertEqual(c.admissions.vacancies("inner"), 0)
        c.advance(15)
        self.assertIsNone(c.forces.attending("dai"))
        self.assertFalse(Chronicle.loads(c.dumps()).rosters.staffed("night"))
        c.advance(5)
        self.assertTrue(c.rosters.staffed("night"))
        self.assertEqual(c.admissions.vacancies("inner"), 1)
        c.advance(40)
        self.assertFalse(c.rosters.staffed("night"))

    def test_volunteer_withdrawal_or_cancelled_facility_removes_only_support(self):
        for loss in ("offer", "hours", "duty"):
            with self.subTest(loss=loss):
                c = returning_tide()
                take_watch(c)
                shift = c.rosters.get("night").allocation.shift
                c.rosters.release("night", by="zhu", reason="Need a fresh skiff")
                c.calendar.add("tide", Routine("sky", "High tide", shift.start, shift.duration))
                c.rosters.provide("boat", "tide", Facility("jetty", "New boat", shift.needs, "tide"),
                                  by="zhu", reason="Spare vessel at high tide")
                c.social.propose("offer", "dai", ("dai", "zhu"), "Take the new boat")
                for actor in ("dai", "zhu"):
                    c.social.answer("offer", actor, "accept")
                replacement = replace(shift, name="tutor", willing=(), offers=("offer",))
                c.rosters.book("tide", Allocation(replacement, ("dai",), "boat"), by="zhu",
                               reason="Confirmed")
                c.organisations.support("inner", beds=1801, meals=1810, teaching=1800,
                                        bookings={"tutor": 1}, evidence="Spare skiff")
                self.assertEqual(c.organisations.intake("inner").shortfall, 0)
                if loss == "offer":
                    c.social.answer("offer", "dai", "withdraw")
                elif loss == "hours":
                    c.calendar.cancel("tide", shift.start, reason="Storm")
                else:
                    c.calendar.add("escort", Routine("sky", "Escort", shift.start, 10,
                                                     participants=("dai",)))
                restored = Chronicle.loads(c.dumps())
                intake = restored.organisations.intake("inner")
                self.assertEqual((intake.shortfall, intake.unavailable), (1, ("tutor",)))
                self.assertIn("lin", restored.institutions.members("tide", "inner disciple"))

    def test_same_lesson_cannot_back_two_openings(self):
        c = returning_tide()
        c.admissions.open("core", "tide", Opening("core disciple", 301, "Pilotage",
                          "Night watch", ("Teach",), "Flood season"), by="zhu")
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.organisations.support("core", beds=301, meals=301, teaching=300,
                                    bookings={"night": 1}, evidence="Same skiff")
        self.assertEqual(c.dumps(), before)
        raw = json.loads(before)
        support = next(e for e in raw["events"] if e[:2] == ["organisation", "support"])
        support[7] = {"night": -2}
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(raw))

    def test_all_keeper_views_are_private_and_read_only(self):
        with patch.object(Chronicle, "__init__", side_effect=AssertionError):
            views = {name: cli("--organisations", name) for name in VIEWS}
            self.assertIn("73,324,127,572", views["reed-sky"])
            self.assertIn("2,444", views["kingdom"])
            self.assertIn("4,200 residents", views["willowwake"])
            self.assertIn("7.8%", views["affiliations"])
            self.assertIn("150,000 standing", views["army"])
            self.assertIn("Transcendent Sect", views["scale"])
            for result in views.values():
                self.assertGreater(len(result.splitlines()), 4)
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                cli("--organisations", "scale", "--save", "unused")

    def test_cli_stops_before_lins_answer(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "lin.json"
            scene = cli("--organisations", "--save", str(path)).split("Verified private journal ")[0]
            self.assertIn("An — I said yes", scene)
            self.assertNotIn("15,000", scene)
            self.assertEqual(cli("--organisations", "tide"), scene)
            self.assertEqual(cli("--resume", str(path)), scene)
            self.assertIn("third post", cli("--resume", str(path), "--recall", "boat"))
