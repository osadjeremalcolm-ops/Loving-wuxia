"""An occupied ford gets a school only after a vote, materials, labour and inspection."""

from dataclasses import replace
import json
import unittest

from living_wuxia import (Body, Chronicle, Crop, Institution, Person, Place, Polity, PublicFund,
                          Routine, Service, Works)
from living_wuxia.background import Ambition
from living_wuxia.background_court import Ballot, CountVotes, TableMotion
from living_wuxia.background_works import AwardWorks, BeginWorks, InspectWorks, PayCrew, TendWorks
from living_wuxia.personality import Goal, Temperament


class WorksTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("reach", 2, reading=100)
        for site in ("ford", "loft"):
            c.atlas.add_place(site, Place("reach", site.title()))
        for who in ("lin", "li", "wu", "su", "pc"):
            c.people.add_person(who, Person(who.title()), Body("Human"), place="ford")
        c.institutions.found("council", Institution(
            "Ford", "Village", "ford", "Manage the crossing", "Market fees",
            "Local families", "One vote per bank"), founder="lin", reason="Assembly",
            powers=("appoint", "dismiss", "build", "pay", "inspect", "procedure", "west", "table"))
        c.institutions.grant("council", "su", "schoolkeeper", by="lin", reason="Trained",
                             powers=("teach",))
        c.courts.charter("council", Polity("Villagers", "Both banks", "Floods", "Elections"))
        c.courts.procedure("council", "works", ("west",), by="lin", reason="One bank present")
        c.markets.fund("tax", 35, "Market fund")
        c.districts.open("tax", PublicFund("ford", "council", "shed"))
        c.districts.propose("shed", Works("ford", "Wool shed", "Common", "Teachers", "Inspect"))
        c.services.set("build", Service("ford", "Fit roof", 12, provider="li"), reason="Roofers")
        crop = Crop("Timber", "beam", "ford", "li", 1, 6, "Li", "Li", "Li", "Tax paid", "Cedar")
        c.harvest.reap("wood", crop)
        c.harvest.reap("other", replace(crop, holder="pc"))
        self.award = AwardWorks("shed", "tax", "build", 12, "build")
        self.key = "activity/award/1"
        self.start = BeginWorks("shed", self.key, "Roof", "Fit cedar", 6, stock=(("wood", 3),))
        self.inspect = InspectWorks("shed", self.key, "Shelter and a loft", "inspect",
                                    uses=("lessons", "storage"), review_in=7)
        self.pay = PayCrew(self.key, "pay")
        self.tend = TendWorks("shed", self.key, "lessons", "teach")

    def plan(self, key, at, action, who="lin", **options):
        self.c.background.plan(key, Ambition(who, "ford", key, (action,)),
                               first=100 + at, reason="Repair the roof", **options)

    def work(self):
        self.plan("award", 1, self.award)
        self.plan("start", 2, self.start, "li")
        self.plan("inspect", 8, self.inspect)
        self.plan("pay", 9, self.pay)
        self.plan("keep", 10, self.tend, "su")

    def begin(self, end=30):
        self.c.intervals.begin("watch", "pc", 100 + end, activity="Attend market",
                               limits="Stay on the bank", interrupt_for="Asked directly")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def assent(self, terms, choice="yes"):
        c = self.c
        c.courts.move("order", "council", "works", terms, by="lin", fallback="Keep the ferry")
        c.courts.vote("order", "west", choice, by="lin", reason="Consider the children")
        c.courts.close("order", by="lin", reason="Closed")

    def test_budget_shift_lot_payment_and_local_appointment_are_distinct(self):
        self.work()
        self.begin()
        c = self.c
        c.background.run(limit=1)
        self.assertEqual(c.districts.free("tax"), 23)
        self.assertEqual(c.markets.balance("tax"), 35)
        self.assertEqual(c.harvest.available("wood"), 6)
        self.assertFalse(c.districts.history("shed"))
        c = self.replay()
        c.background.run(limit=1)
        self.assertEqual(c.harvest.available("wood"), 3)
        self.assertTrue(c.districts.busy("li", "reach", 103, 104))
        self.assertFalse(c.districts.history("shed")[0].uses)
        c = self.replay()
        c.background.run(limit=1)
        self.assertEqual(c.districts.history("shed")[0].review, 115)
        self.assertEqual(c.districts.bill(self.key).outstanding, 12)
        self.assertIsNone(c.districts.on_duty("shed", "lessons"))
        self.assertTrue(c.calendar.busy("li", "reach", 102, 108))
        c.background.run()
        self.assertEqual(c.markets.balance("li"), 12)
        self.assertEqual(c.markets.balance("tax"), 23)
        self.assertEqual(c.districts.free("tax"), 23)
        self.assertTrue(c.districts.due("shed"))
        self.assertEqual(self.replay().districts.on_duty("shed", "lessons"), "su")

    def test_a_future_motion_must_pass_with_the_exact_agreed_terms(self):
        c = self.c
        action = replace(self.award, motion="order", scope="works")
        self.plan("award", 1, action, period=2, through=105)
        self.begin()
        c.background.run(limit=1)
        self.assertFalse(c.districts.owing("tax"))
        self.assent(action.terms)
        c.background.run()
        self.assertEqual(c.districts.owing("tax"), ("activity/award/2",))
        self.assertIn("Motion order", self.replay().districts.bill("activity/award/2").authority)

    def test_independent_court_actions_can_fund_a_later_shift(self):
        c = self.c
        c.institutions.grant("council", "wu", "delegate", by="lin", reason="West bank",
                             powers=("west",))
        action = replace(self.award, motion="measure", scope="works")
        self.plan("submit", 1, TableMotion("council", "measure", "works", action.terms, "Wait"))
        self.plan("vote", 2, Ballot("council", "measure", "west", "yes", action.terms), "wu")
        self.plan("close", 3, CountVotes("council", "measure", action.terms, wait_for_all=True))
        self.plan("award", 4, action)
        self.plan("start", 5, self.start, "li")
        self.plan("inspect", 11, self.inspect)
        self.plan("pay", 12, self.pay)
        self.begin()
        c.background.run()
        self.assertTrue(c.courts.motion("measure").passed)
        self.assertEqual(self.replay().districts.bill(self.key).paid, 12)
        self.assertFalse(c.known("pc"))

    def test_a_vote_for_another_project_or_a_failed_vote_never_charges_the_fund(self):
        action = replace(self.award, motion="order", scope="works")
        for text, vote in ((action.terms, "no"), ("A shrine", "yes")):
            self.setUp()
            self.assent(text, vote)
            self.plan("award", 1, action)
            self.begin()
            self.c.background.run()
            self.assertEqual(self.replay().districts.free("tax"), 35)

    def test_commitment_requires_money_authority_independent_quote_and_local_purpose(self):
        c = self.c
        c.districts.open("ferry", PublicFund("ford", "council", "firewood"))
        c.markets.fund("ferry", 100, "Gift")
        c.services.set("own", Service("ford", "Fit roof", 12, provider="lin"), reason="Other crew")
        for at, args in enumerate((dict(power="unknown"), dict(fund="ferry"), dict(keep=24),
                                   dict(amount=13), dict(crew="own")), 1):
            self.plan(str(at), at, replace(self.award, **args))
        self.begin()
        c.background.run()
        self.assertEqual(c.districts.free("tax"), 35)
        self.assertFalse(self.replay().districts.owing("ferry"))

    def test_cannot_consume_someone_elses_stock_a_future_lot_or_a_conflicting_shift(self):
        c = self.c
        self.plan("award", 1, self.award)
        self.plan("theft", 2, replace(self.start, stock=(("other", 2),)), "li")
        self.plan("short", 3, replace(self.start, stock=(("wood", 5), ("missing", 1))), "li")
        self.plan("work", 4, self.start, "li")
        c.calendar.add("guard", Routine("reach", "Guard", 108, 2, participants=("li",)))
        self.begin()
        c.background.run()
        self.assertFalse(c.districts.history("shed"))
        self.assertEqual(c.harvest.available("wood"), 6)
        self.assertEqual(c.harvest.available("other"), 6)
        self.assertEqual(self.replay().districts.bill(self.key).paid, 0)

    def test_changed_provider_cannot_use_previous_contract(self):
        c = self.c
        self.work()
        self.begin()
        c.background.run(limit=1)
        c.services.set("build", Service("ford", "Fit roof", 12, provider="wu"), reason="New crew")
        c.background.run()
        self.assertFalse(self.replay().districts.history("shed"))
        self.assertEqual(c.districts.bill(self.key).outstanding, 12)

    def test_an_interruption_releases_the_worker_but_keeps_the_debt_and_only_proven_uses(self):
        c = self.c
        self.plan("award", 1, self.award)
        self.plan("start", 2, self.start, "li")
        self.plan("early", 3, self.inspect)
        self.plan("no", 4, self.pay)
        self.plan("stop", 5, replace(self.inspect, interrupted=True, uses=("storage",)))
        self.plan("check", 6, self.inspect)
        self.plan("pay", 7, self.pay, period=2, through=111)
        self.plan("keep", 8, self.tend, "su")
        self.begin()
        c.background.run(limit=4)
        self.assertEqual(c.districts.bill(self.key).paid, 0)
        self.assertFalse(c.districts.history("shed")[0].finished)
        c.background.run()
        work, = c.districts.history("shed")
        self.assertTrue(work.interrupted)
        self.assertEqual((work.finished, work.uses), (105, ("storage",)))
        self.assertFalse(c.calendar.busy("li", "reach", 105, 108))
        self.assertTrue(c.calendar.busy("li", "reach", 102, 105))
        self.assertFalse(c.districts.succession("ford", "lessons"))
        self.assertEqual(self.replay().markets.balance("li"), 12)

    def test_completed_stage_cannot_be_assumed_after_the_builder_walks_away(self):
        c = self.c
        self.work()
        self.begin()
        c.background.run(limit=2)
        c.atlas.locate("li", "loft", reason="Fled")
        c.advance(1)
        c.atlas.locate("li", "ford", reason="Returned")
        c.background.run()
        self.assertIsNone(c.districts.history("shed")[0].finished)
        self.assertEqual(self.replay().markets.balance("li"), 0)

    def test_a_cancelled_shift_cannot_be_certified_as_complete(self):
        c = self.c
        self.work()
        self.begin()
        c.background.run(limit=2)
        c.calendar.finish(f"background/works/{self.key}", reason="The master halts work")
        c.background.run()
        self.assertIsNone(self.replay().districts.history("shed")[-1].finished)
        self.assertIsNone(c.districts.on_duty("shed", "lessons"))

    def test_maintenance_waits_for_local_review_and_can_change_the_use(self):
        c = self.c
        self.work()
        repair = replace(self.award, upkeep=True, previous=self.key)
        second = "activity/repair/2"
        self.plan("repair", 14, repair, period=1, through=115)
        self.plan("fix", 16, replace(self.start, award=second), "li")
        self.plan("inspect-again", 22, replace(self.inspect, award=second, uses=("storage",)))
        self.plan("pay-again", 23, replace(self.pay, award=second))
        self.begin()
        c.background.run(limit=6)
        self.assertFalse(c.districts.owing("tax"))
        self.assertEqual(c.districts.on_duty("shed", "lessons"), "su")
        c.background.run()
        self.assertEqual(c.harvest.balance("wood").used, 6)
        self.assertEqual(c.markets.balance("li"), 24)
        self.assertEqual(len(c.districts.history("shed")), 2)
        self.assertIsNone(self.replay().districts.on_duty("shed", "lessons"))

    def test_local_caretaker_duties_require_presence_and_current_power(self):
        c = self.c
        self.work()
        self.begin()
        c.background.run()
        self.assertEqual(c.districts.on_duty("shed", "lessons"), "su")
        c.atlas.locate("su", "loft", reason="Travel")
        self.assertIsNone(c.districts.on_duty("shed", "lessons"))
        c.atlas.locate("su", "ford", reason="Back")
        c.institutions.leave("council", "su", "schoolkeeper", by="lin", reason="Dismissed")
        self.assertIsNone(self.replay().districts.on_duty("shed", "lessons"))

    def test_loss_of_office_stops_pending_authority(self):
        c = self.c
        self.work()
        self.begin()
        c.background.run(limit=2)
        c.institutions.leave("council", "lin", "founder", by="lin", reason="Election")
        c.background.run()
        self.assertEqual(c.districts.bill(self.key).paid, 0)
        self.assertIsNone(self.replay().districts.history("shed")[-1].finished)

    def test_a_protected_crew_cannot_be_bound_or_counted_as_a_rejection(self):
        c = self.c
        c.personality.set("lin", Temperament(("care",)), reason="Teach children")
        c.personality.pursue("award", "lin", "ford", (
            Goal("Build", "care", (self.award,)),), first=101, reason="Decision")
        c.background.protect("li")
        self.begin()
        c.background.run()
        self.assertFalse(c.districts.owing("tax"))
        self.assertFalse(self.replay().personality.memory("lin", "Build", "setback"))

    def test_shared_budget_and_site_stop_at_a_real_conflict(self):
        c = self.c
        c.institutions.grant("council", "wu", "agent", by="lin", reason="Deputy", powers=("build",))
        self.plan("award", 1, self.award)
        self.plan("other", 1, self.award, "wu")
        self.begin()
        pause = c.background.run()
        self.assertEqual(pause.reason, "conflict")
        self.assertIn("account/tax", pause.disputed)
        self.assertIn("site/shed", pause.disputed)
        c.background.act("other", reason="Wu holds the seal")
        c.background.run()
        self.assertEqual(self.replay().districts.owing("tax"), ("activity/other/1",))

    def test_validation_and_malformed_stock(self):
        for kwargs in (dict(scope="works"), dict(motion="vote"), dict(amount=True), dict(upkeep=True)):
            with self.assertRaises(ValueError):
                replace(self.award, **kwargs)
        for stock in ((("wood", 1), ("wood", 2)), (("wood", -2),)):
            with self.assertRaises(ValueError):
                replace(self.start, stock=stock)
        with self.assertRaises(ValueError):
            replace(self.inspect, review_in=0)
        with self.assertRaises(ValueError):
            self.c.background.plan("remote", Ambition("lin", "loft", "Build", (self.award,)),
                                   first=101, reason="Absent")

    def test_replay_rejects_different_stock_and_payments(self):
        c = self.c
        self.work()
        self.begin()
        c.background.run()
        for action, family, field in (("start", "begin", 3), ("pay", "pay", 3)):
            data = json.loads(c.dumps())
            event = next(e for e in data["events"] if e[1:3] == ["act", action])
            nested = next(e for e in event[-1] if e[:2] == ["district", family])
            if action == "start":
                nested[field]["stock"][0][1] = 1
            else:
                nested[field] = 8
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
