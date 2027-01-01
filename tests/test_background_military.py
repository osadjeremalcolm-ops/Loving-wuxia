"""Count the people who reach the ford, the time and what they actually consumed."""

from dataclasses import replace
import json
import unittest

from living_wuxia import (DAY, Body, Chronicle, Command, Crop, Injury, Institution,
                          Objective, Person, Place, Route, Routine, Standing, Store)
from living_wuxia.background import Ambition, Provision
from living_wuxia.background_military import FieldAction, March, Muster, StandDown
from living_wuxia.personality import Goal, Temperament


class FieldTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("lake", 2, reading=100)
        for place in ("camp", "ford", "port"):
            c.atlas.add_place(place, Place("lake", place))
        for person in ("lin", "he", "pc", "su"):
            c.people.add_person(person, Person(person.title()), Body("Human"), place="camp")
            c.atlas.set_budget(person, "walk", 15, reason="Fresh legs")
        c.institutions.found("court", Institution(
            "Landing court", "Guild", "camp", "Move the refugees", "Tolls", "Pilots", "Seats"),
            founder="lin", powers=("command/post", "appoint"), reason="Election")
        c.forces.commission("post", Command("lin", "Hold the ford", "One watch", "At the gong",
                                           "Rising water", "Boatmen"), promised=4)
        c.forces.ask("rope", Objective("ford", "Can the raft pass?", ("post",), "Keep the line"))
        c.atlas.add_route("bank", Route("camp", "ford", duration=6, capacity=4))
        c.atlas.add_route("narrow", Route("camp", "ford", duration=6, capacity=2))
        c.atlas.add_route("down", Route("ford", "port", duration=3, capacity=4))
        self.rice = Crop("Rice", "daily portion", "camp", "lin", 1, 8, "Crew", "Li", "Li",
                         "Counted", "Last harvest")
        c.harvest.reap("rice", self.rice)
        self.marks = ("one", "two", "three")
        self.call = Muster("post", "court", self.marks)
        self.out = March("post", "court", self.marks, "bank", "ford", 6, "rice")
        self.turn = FieldAction("post", "court", self.marks, "rope", 5, "The raft passed.",
                                "A pilot was swept away.",
                                changes=(("one", "missing", "", ""),
                                         ("two", "present", "Bruise", "Cannot march")))
        self.release = StandDown("post", "court", ("two", "three"), "Two left on the last boat")

    def plan(self, key, after, action, *, actor="lin", site="camp", **kwargs):
        self.c.background.plan(key, Ambition(actor, site, key, (action,)), first=100 + after,
                               reason="The boats are waiting", **kwargs)

    def begin(self, end=30):
        self.c.intervals.begin("nets", "pc", 100 + end, activity="Dry nets", limits="Stay here",
                               interrupt_for="Somebody calls")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def agree(self, key="pledge"):
        c = self.c
        vol = replace(self.call, marks=("one", "he"), agreement=key)
        c.social.propose(key, "lin", ("lin", "he"), vol.terms(c))
        for name in ("lin", "he"):
            c.social.answer(key, name, "accept")
        return vol

    def test_roll_follows_the_road_and_preserves_a_costly_success_and_wounds(self):
        c = self.c
        self.plan("join", 1, self.call)
        self.plan("go", 8, self.out)
        self.plan("try", 14, self.turn, site="ford")
        self.plan("release", 16, self.release, site="ford")
        self.begin()
        c.background.run(limit=2)
        c = self.replay()
        self.assertEqual(c.now, 4)
        self.assertEqual(c.atlas.position("lin"), "ford")
        self.assertEqual(c.atlas.budgets("lin")["walk"], 9)
        self.assertEqual(c.harvest.lot("rice").quantity, 4)
        self.assertEqual(c.forces.present("post", "ford"), frozenset(self.marks))
        self.assertFalse(c.forces.present("post", "camp"))
        c.background.run(limit=1)
        c = self.replay()
        self.assertEqual(c.forces.present("post", "ford", ready=True), {"three"})
        self.assertEqual(c.forces.history("rope")[0].answer, self.turn.answer)
        self.assertEqual(c.forces._operations["rope", 1], ("court", "post", True))
        self.assertEqual(c.known("lin", "field/rope")[0].statement, self.turn.answer)
        self.assertFalse(c.known("pc") or c.known("su"))
        c.background.run()
        c = self.replay()
        tally = c.forces.tally("post")
        self.assertEqual((tally.promised, tally.joined, tally.discharged, tally.missing), (4, 3, 2, 1))
        self.assertEqual(c.forces.roll("post")["two"].injury, "Bruise")
        self.assertEqual(c.forces.trail("post", "two")[-1].evidence, self.release.evidence)
        self.assertEqual(c.harvest.balance("rice").used, 4)

    def test_pause_on_an_authored_field_setback_with_no_fabricated_success(self):
        c = self.c
        self.plan("join", 1, self.call)
        self.plan("go", 8, self.out)
        missed = replace(self.turn, success=False, answer="Broken line", review=True)
        self.plan("try", 13, missed, site="ford")
        self.begin()
        self.assertEqual(c.background.run().due, ("review/try/1",))
        self.assertEqual(c.background.history("try")[0].successes, 0)
        self.assertEqual(c.forces._operations["rope", 1], ("court", "post", False))
        self.assertEqual(self.replay().background.run().due, ("review/try/1",))

    def test_one_numbered_finding_and_no_backdating_the_next_exchange(self):
        c = self.c
        self.plan("join", 1, self.call)
        self.plan("go", 8, self.out)
        first = replace(self.turn, changes=(), consequence="The next raft arrives.")
        self.plan("try", 13, first, site="ford", period=5, through=123)
        self.plan("second", 17, replace(first, turn=2), site="ford")
        self.plan("later", 24, replace(first, turn=2, answer="Enough boats."), site="ford")
        self.begin()
        c.background.run()
        self.assertEqual([t.answer for t in self.replay().forces.history("rope")],
                         [first.answer, "Enough boats."])

    def test_one_issue_covers_the_same_people_on_subsequent_legs(self):
        c = self.c
        self.plan("join", 1, self.call)
        self.plan("ration", 2, Provision("post", "rice"))
        self.plan("go", 9, self.out)
        self.plan("down", 13, March("post", "court", ("two",), "down", "port", 3), site="ford")
        self.begin()
        c.background.run(limit=2)
        self.assertEqual(c.harvest.balance("rice").used, 3)
        c = self.replay()
        c.background.run()
        self.assertEqual(c.harvest.balance("rice").used, 4)
        self.assertEqual(c.forces.present("post", "ford"), {"one", "three"})
        self.assertEqual(self.replay().forces.present("post", "port"), {"two"})

    def test_new_post_cannot_issue_a_second_daily_ration_before_the_field_issue_ends(self):
        c = self.c
        c.atlas.locate("su", "ford", reason="Guard the food store")
        c.harvest.reap("food", replace(self.rice, place="ford", holder="su"))
        self.plan("join", 1, self.call)
        self.plan("go", 8, self.out)
        issue = Provision("post", "food")
        self.plan("early", 9, issue, site="ford", actor="su")
        self.plan("next", DAY + 2, issue, site="ford", actor="su")
        self.begin(DAY + 10)
        c.background.run(limit=2)
        c = self.replay()
        c.background.run(limit=1)
        self.assertEqual(c.harvest.balance("food").used, 0)
        c.background.run()
        self.assertEqual(self.replay().harvest.balance("food").used, 3)

    def test_assignment_cannot_assess_a_protected_opponent_or_change_their_roll(self):
        c = self.c
        c.forces.commission("guard", replace(c.forces.command("post"), leader="pc"), promised=1)
        c.forces.ask("duel", Objective("ford", "Can the rafts pass?", ("post", "guard"), "Dusk"))
        self.plan("join", 1, self.call)
        self.plan("go", 8, self.out)
        self.plan("duel", 13, replace(self.turn, objective="duel"), site="ford")
        self.begin()
        c.background.run()
        self.assertFalse(c.forces.history("duel"))
        self.assertEqual(self.replay().forces.present("post", "ford"), set(self.marks))

    def test_food_expires_on_the_field_clock(self):
        c = self.c
        self.plan("join", 1, self.call)
        self.plan("go", 8, self.out)
        self.plan("late", DAY + 3, self.turn, site="ford")
        self.begin(DAY + 10)
        c.background.run()
        self.assertFalse(c.forces.history("rope"))
        self.assertEqual(c.atlas.position("lin"), "ford")
        self.assertEqual(self.replay().harvest.balance("rice").used, 4)

    def test_named_march_charges_both_budgets_and_the_whole_sailing(self):
        c = self.c
        c.atlas.add_route("boat", Route("camp", "ford", duration=5, departures=(103,), capacity=3))
        join = self.agree()
        self.plan("join", 1, join)
        self.plan("go", 8, replace(self.out, route="boat", marks=join.marks))
        self.begin()
        c.background.run(limit=1)
        c = self.replay()
        c.background.run()
        c = self.replay()
        for person in ("lin", "he"):
            self.assertEqual(c.atlas.position(person), "ford")
            self.assertEqual(c.atlas.budgets(person)["walk"], 10)
            self.assertTrue(c.calendar.busy(person, "lake", 102, 108))
        self.assertEqual(c.atlas._sailings["boat", 103], 3)
        self.assertEqual(c.harvest.balance("rice").used, 3)

    def test_named_people_require_own_consent_presence_recovery_and_freedom(self):
        for cause in ("withdraw", "move", "watch", "hurt", "protected", "budget"):
            with self.subTest(cause=cause):
                self.setUp()
                c = self.c
                join = self.agree()
                self.plan("join", 1, join)
                self.plan("go", 8, replace(self.out, marks=join.marks))
                self.begin()
                c.background.run(limit=1)
                if cause == "withdraw":
                    c.social.answer("pledge", "he", "withdraw")
                elif cause == "move":
                    c.atlas.locate("he", "port", reason="Went home")
                elif cause == "watch":
                    c.forces.engage("he", "pickets", authority="post", willing=True,
                                    until=2, recovery=1)
                elif cause == "hurt":
                    c.endurance.injure("he", "ankle", Injury("Ankle", "Turn", "Stumble",
                                         "No walking", "Purple", "Rest", "Next day", ("walk",)),
                                       evidence="He fell")
                elif cause == "protected":
                    c.background.protect("he")
                elif cause == "budget":
                    c.atlas.set_budget("he", "walk", 3, reason="Tired")
                c.background.run()
                self.assertEqual(c.atlas.position("lin"), "camp")
                self.assertEqual(c.harvest.balance("rice").used, 0)
                self.assertEqual(self.replay().forces.present("post", "camp"), set(join.marks))

    def test_muster_rejects_absent_assent_duplicate_marks_and_an_invented_surplus(self):
        c = self.c
        bad = replace(self.call, marks=("he",))
        self.plan("first", 1, bad)
        self.plan("join", 2, self.call)
        self.plan("again", 3, replace(self.call, marks=("one",)))
        self.plan("extra", 4, replace(self.call, marks=("four", "five")))
        self.plan("pc", 5, replace(self.call, marks=("pc",)))
        self.begin()
        c.background.run()
        self.assertEqual(self.replay().forces.tally("post").joined, 3)
        self.assertFalse(c.background.history("again")[0].choice.action)

    def test_no_departure_without_a_complete_leg_and_local_fresh_provisions(self):
        c = self.c
        c.harvest.reap("few", replace(self.rice, per_bed=2))
        c.harvest.reap("old", replace(self.rice, shelf_life=4))
        c.harvest.reap("other", replace(self.rice, holder="su"))
        c.harvest.reap("locked", self.rice)
        c.harvest.set_store("bin", Store("camp", "Dry"), reason="Open")
        c.harvest.stow("locked", "bin", reason="For winter")
        c.harvest.set_store("bin", Store("camp", "Dry", locked=True), reason="Seal")
        self.plan("join", 1, self.call)
        self.plan("early", 6, self.out)
        self.plan("narrow", 7, replace(self.out, route="narrow"))
        self.plan("duty", 8, self.out)
        c.calendar.add("bell", Routine("lake", "Ring bell", 102, 1, participants=("lin",)))
        for i, stock in enumerate(("few", "old", "other", "locked", ""), 9):
            self.plan(f"try{i}", i, replace(self.out, stock=stock))
        self.begin()
        c.background.run()
        self.assertEqual(c.atlas.position("lin"), "camp")
        self.assertEqual(c.forces.present("post", "camp"), set(self.marks))
        self.assertEqual(self.replay().harvest.balance("rice").used, 0)

    def test_latest_order_controls_departure_and_cannot_be_backdated(self):
        c = self.c
        self.plan("join", 1, self.call)
        move = replace(self.out, subject="march", source="Qiu", statement="Go")
        self.plan("early", 7, move)
        self.plan("stale", 9, move)
        self.plan("now", 16, move)
        self.begin()
        c.background.run(limit=1)
        c.advance(1)
        c.tell("lin", "march", "Qiu", "Go")
        c.background.run(limit=1)
        c.tell("lin", "march", "Qiu", "Hold")
        c.background.run(limit=1)
        self.assertEqual(c.atlas.position("lin"), "camp")
        c.tell("lin", "march", "Qiu", "Go")
        c.background.run()
        self.assertEqual(self.replay().atlas.position("lin"), "ford")

    def test_orders_end_with_the_appointment_and_unseen_orders_do_not_become_setbacks(self):
        c = self.c
        c.personality.set("lin", Temperament(("duty",)), reason="Keep the bank")
        move = replace(self.out, subject="new orders")
        c.personality.pursue("try", "lin", "camp", (Goal("Arrive", "duty", (move,)),),
                             first=107, reason="On orders")
        self.plan("join", 1, self.call)
        self.plan("go", 9, self.out)
        self.begin()
        c.background.run(limit=2)
        c.institutions.leave("court", "lin", "founder", by="lin", reason="Retired")
        c.background.run()
        self.assertEqual(c.atlas.position("lin"), "camp")
        self.assertFalse(self.replay().personality.memory("lin", "Arrive", "setback"))

    def test_two_commands_cannot_claim_the_same_arrival_or_seize_an_extra_body(self):
        c = self.c
        c.people.attach("he", "echo", Body("Spirit"), place="camp", reason="Projection")
        with self.assertRaises(ValueError):
            self.plan("bad", 1, replace(self.call, marks=("echo",)))
        c.institutions.grant("court", "su", "officer", powers=("command/south",),
                             by="lin", reason="South bank")
        c.forces.commission("south", replace(c.forces.command("post"), leader="su"), promised=1)
        self.plan("first", 1, self.call)
        self.plan("second", 1, Muster("south", "court", ("one",)), actor="su")
        self.begin()
        self.assertIn("mark/one", c.background.run().disputed)
        c.background.act("first", reason="Called first")
        c.background.run()
        self.assertFalse(self.replay().forces.roll("south"))

    def test_errors_identified_before_any_change(self):
        c = self.c
        before = c.dumps()
        for bad in (lambda: replace(self.call, marks=("one", "one")),
                    lambda: replace(self.turn, changes=(("one", "healthy", "", ""),)),
                    lambda: replace(self.turn, changes=(("two", "missing", "", ""),) * 2),
                    lambda: replace(self.turn, turn=False),
                    lambda: replace(self.out, minutes=-1),
                    lambda: self.plan("wrong", 1, self.call, actor="su"),
                    lambda: self.plan("wrong", 1, self.turn, site="camp"),
                    lambda: self.plan("wrong", 1, self.out, site="ford"),
                    lambda: self.plan("wrong", 1, replace(self.turn, marks=("he",),
                                      changes=(("he", "dead", "", ""),)), site="ford")):
            with self.assertRaises(ValueError):
                bad()
        self.assertEqual(c.dumps(), before)

    def test_replay_checks_finding_and_stores(self):
        c = self.c
        self.plan("join", 1, self.call)
        self.plan("go", 8, self.out)
        self.plan("try", 14, self.turn, site="ford")
        self.begin()
        c.background.run()
        for change in ("loss", "food"):
            data = json.loads(c.dumps())
            if change == "loss":
                act = next(e for e in data["events"] if e[1:3] == ["act", "try"])
                act[4]["choice"]["action"]["answer"] = "No problem."
            else:
                act = next(e for e in data["events"] if e[1:3] == ["act", "go"])
                next(e for e in act[-1] if e[:2] == ["harvest", "use"])[3] = 1
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
