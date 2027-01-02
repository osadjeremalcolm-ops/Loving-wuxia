"""Measured preparation supports a separately adjudicated, consensual crossing."""

import json
from fractions import Fraction as F
from unittest import TestCase

from living_wuxia import Chronicle, Demonstration, Person, Body, Reserve
from tests.test_method_support import page, equip, register, learn, bank
from tests.test_method_panels import school, pause


def prove(what):
    return Demonstration(what, "West bank", "independent", f"Retained {what}")


def prepare(rank=11, depth=3, *, complete=True, missing=False):
    c = bank(rank, full=True)
    c.reserves.set("yu", "stamina", Reserve(60, 60, 12), reason="Ready")
    pages = [page(rank)]
    if rank < 30 and not missing:
        pages.append(page(rank + 1, functions=("support a second tide",)))
    register(c, "tide", pages, reach=30, modifiers={"control": 20})
    equip(c, "tide", rank)
    if len(pages) == 2:
        learn(c, "tide", chapter=rank+1)
    c.development.begin("pier", "yu", goal="Displace the current", depth=depth)
    if complete:
        finish(c, depth)
    return c


def finish(c, depth, course="pier"):
    for _ in range(depth):
        q = c.development.exercise(course)
        c.advance(q.minutes)
        c.development.practise(course, q.minutes, evidence="A new test outside", proof=prove(q.step))


def accept(c, key="bank"):
    c.pathcraft.offer(key, "yu", "tide", course="pier")
    c.progression.answer(key, "yu", "accept")


class DevelopmentTests(TestCase):
    def replay(self, c):
        raw = c.dumps()
        r = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(r.dumps(), raw)
        self.assertEqual(json.loads(raw)["format"], "lw-59")
        self.assertEqual(r.development._tests, c.development._tests)
        self.assertEqual(r.development._courses, c.development._courses)
        return r

    def test_thirty_realms_all_crossings_cost_once_and_keep_next_chapter_distinct(self):
        for rank in range(1, 31):
            with self.subTest(rank=rank):
                c = prepare(rank)
                d = c.development
                self.assertEqual(c.progression.get("yu").rank, rank)
                if rank == 30:
                    with self.assertRaisesRegex(ValueError, "further realm"):
                        d.offer("bank", "pier")
                    self.replay(c)
                    continue
                accept(c)
                q = d.pressure("pier")
                self.assertEqual(q.pool, "stamina" if rank == 1 else "qi")
                before = c.reserves.get("yu", q.pool).amount
                d.test("bank", conditions="On dry ground", face=20)
                after = c.reserves.get("yu", q.pool).amount
                self.assertEqual(before - after, q.cost)
                self.assertEqual(c.progression.get("yu").rank, rank)
                trial = c.progression.resolve("bank", "success", prove("the changed return"),
                                              changes="Survived outside the harbour")
                self.assertEqual(dict(trial.costs), {q.pool: q.cost})
                self.assertEqual(after, c.reserves.get("yu", q.pool).amount)
                self.assertIn("support a second tide", trial.after.functions)
                self.assertEqual(trial.after.rank, rank + 1)
                self.assertTrue(d.carried("yu"))
                self.assertEqual(d.support("yu").lag, 1)
                d.begin("second", "yu", goal="Build the new basis")
                self.assertTrue(d.exercise("second").inherited)
                self.replay(c)

    def test_work_is_scoped_to_body_course_and_active_time(self):
        c = prepare(complete=False)
        d = c.development
        q = d.exercise("pier")
        c.change_rate("sky", 2, reason="Double time")
        c.advance(F(q.minutes, 4))
        before = c.dumps()
        with self.assertRaises(ValueError):
            d.practise("pier", q.minutes, evidence="Double count")
        with self.assertRaises(ValueError):
            d.practise("pier", F(q.minutes, 2), evidence="Early", proof=prove("too soon"))
        self.assertEqual(c.dumps(), before)
        d.practise("pier", F(q.minutes, 2), evidence="Started")
        self.assertGreater(d.get("pier").progress, 0)
        q = d.exercise("pier")
        c.advance(F(q.minutes, 2))
        d.practise("pier", q.minutes, evidence="No lasting evidence")
        self.assertEqual(d.get("pier").progress, F(9, 10))
        self.assertFalse(d.get("pier").proofs)
        finish(c, 1)
        self.assertEqual(d.exercise("pier").step, "recovery under strain")
        with self.assertRaises(ValueError):
            accept(c)
        c.progression.influence("hush", "yu", "seal", ("tide",), source="A knot")
        with self.assertRaises(ValueError):
            d.exercise("pier")
        c.progression.end("hush", reason="Lifted")
        finish(c, 2)
        self.replay(c)

    def test_evidence_and_agreement_are_independent_of_a_good_roll(self):
        c = prepare(depth=1)
        d, p = c.development, c.progression
        c.people.add_person("bo", Person("Bo"), Body("Human"), place="pier")
        d.offer("gate", "pier", companions=("bo",))
        p.answer("gate", "yu", "accept")
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "agreement"):
            d.test("gate", conditions="Oath", face=20)
        self.assertEqual(c.dumps(), before)
        p.answer("gate", "bo", "accept")
        with self.assertRaisesRegex(ValueError, "test the agreed"):
            p.resolve("gate", "success", prove("Changed"), changes="Too soon")
        d.test("gate", conditions="Alone", face=20)
        before = c.dumps()
        for proof, opts in [(Demonstration("Moved", "Bo", "borrowed"), {}),
                            (prove("Lifted"), {"costs": {}})]:
            with self.assertRaises(ValueError):
                p.resolve("gate", "success", proof, changes="Changing", **opts)
        with self.assertRaises(ValueError):
            d.test("gate", conditions="Again", face=20)
        self.assertEqual(before, c.dumps())
        p.influence("bar", "yu", "seal", ("tide",), source="Frost")
        with self.assertRaises(ValueError):
            p.resolve("gate", "success", prove("Lifted"), changes="Changing")
        p.end("bar", reason="Cleared")
        p.resolve("gate", "success", prove("Lifted"), changes="Changed")
        self.assertFalse(d.carried("yu"))
        self.replay(c)

    def test_failure_and_partial_are_paid_and_retries_need_a_change(self):
        c = prepare()
        d, p = c.development, c.progression
        accept(c)
        base = c.energy.profile("yu").amount
        a = d.test("bank", conditions="Full tide", face=1)
        self.assertEqual(a.result, "failure")
        with self.assertRaises(ValueError):
            p.resolve("bank", "success", prove("Claim"), changes="False")
        p.resolve("bank", "failure", Demonstration("Lost", "Yu", "uncertain"), changes="No change")
        accept(c, "again")
        with self.assertRaises(ValueError):
            d.test("again", conditions="Same", face=20)
        b = d.test("again", conditions="At ebb", changed="Removed the tether",
                   face=d.pressure("pier").threshold - 1)
        self.assertEqual(b.result, "partial")
        with self.assertRaises(ValueError):
            p.resolve("again", "success", prove("Claim"), changes="False")
        p.resolve("again", "partial", prove("Kept a seed"), changes="The seed remains")
        self.assertEqual(c.progression.get("yu").rank, 11)
        self.assertEqual(c.energy.profile("yu").amount, base - a.plan.cost - b.plan.cost)
        self.replay(c)
        for index in (5, 10):
            raw = json.loads(c.dumps())
            record = next(e for e in raw["events"] if e[:2] == ["development", "test"])
            record[index] = None if index == 5 else "0"
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(raw))

    def test_depth_changes_pressure_and_a_missing_page_blocks_this_route(self):
        first, full = prepare(depth=1), prepare()
        a, b = first.development.pressure("pier"), full.development.pressure("pier")
        self.assertLess(b.cost, a.cost)
        self.assertGreater(b.chance, a.chance)
        no = prepare(missing=True)
        self.assertFalse(no.development.support("yu").next_chapter)
        with self.assertRaises(ValueError):
            no.development.offer("gate", "pier")
        accept(first)
        first.development.test("bank", conditions="The proof holds", settled=True,
                               basis="Already reproduced unaided at sea")
        self.assertIsNone(first.development.result("bank").face)
        self.replay(first)

    def test_paid_refinement_replays_and_preserves_the_stock_owner(self):
        c = prepare(depth=1)
        d = c.development
        c.reserves.intake("yu", "cup", 100_000_000, source="Snow")
        c.pathcraft.course("pool", "yu", "tide", chapter=11)
        q = d.quote("yu", "cup", 100_000_000)
        c.advance(q.minutes)
        result = d.refine("yu", "cup", q.amount, course="pool", evidence="At the cave")
        self.assertEqual(result.delta, q.yielded)
        self.assertEqual(c.reserves.remaining("yu", "cup"), 0)
        self.replay(c)

    def test_player_panel_shows_practice_and_never_private_evidence(self):
        c = school()
        c.pathcraft.method("other", "player", "Rain", grade=24, tags=("water",), route="other",
                           evidence="At the well", chapters=(page(11),))
        equip(c, "other", 11, who="player")
        c.development.begin("reed", "player", goal="Private goal", depth=1)
        q = c.development.exercise("reed")
        c.advance(q.minutes)
        for key in c.intervals.due():
            c.intervals.resolve(key, "Delivery postponed")
        c.development.practise("reed", q.minutes, evidence="Private observation", proof=prove("Private test"))
        pause(c)
        text = c.panels.render("cultivation")
        self.assertIn("Method practice", text)
        self.assertIn("1 of 1", text)
        self.assertNotIn("Private", text)
        self.assertEqual(self.replay(c).panels.render("cultivation"), text)

    def test_matching_domain_formation_practitioners_at_the_same_pressure(self):
        def pupil(grade, quality, accuracy, guided):
            c = bank(12, full=True)
            p, d = c.pathcraft, c.development
            c.people.add_person("mo", Person("Mo"), Body("Human"), place="pier")
            c.progression.establish("mo", 11, basis="Domain over the tide")
            c.energy.adopt("mo", evidence="An uninjured practitioner")
            register(c, "tide", (page(11), page(12)), grade=grade, quality=quality,
                     weights={"control": 1, "absorption": 1})
            for n in (11, 12):
                learn(c, "tide", chapter=n)
                if guided:
                    p.teach("yu", "mo", "tide", chapter=n, evidence="Personal demonstration")
                else:
                    p.copy(str(n), "yu", "tide", chapter=n, accuracy=accuracy,
                           omission="The half turn" if accuracy < 5 else "", evidence="A silk leaf")
                    p.study("mo", str(n), evidence="Read on the bank")
                learn(c, "tide", "mo", n, "Skilled")
            p.switch("mo", "tide", evidence="Turned the tide")
            c.reserves.spend("mo", {"qi": 10**10}, reason="Light the lamp")
            c.reserves.intake("mo", "jar", 6 * 10**9, source="Sea cave")
            p.course("pool", "mo", "tide", chapter=11)
            plan = d.quote("mo", "jar", 6 * 10**9)
            c.advance(plan.minutes)
            d.refine("mo", "jar", plan.amount, course="pool", evidence="Drew from the cave")
            d.begin("school", "mo", goal="Hold a wave beyond the shore")
            finish(c, 3, "school")
            d.offer("turn", "school")
            c.progression.answer("turn", "mo", "accept")
            r = d.test("turn", conditions="The spring recedes", face=10)
            proof = (prove("The wave holds after the spring recedes") if r.result == "success"
                     else Demonstration("The crest falls", "Yu", "uncertain", "A stable ripple"))
            c.progression.resolve("turn", r.result, proof, changes="Examined at low tide")
            self.replay(c)
            return (plan.minutes, round(plan.yielded / 10**6), c.training.get("school").spent,
                    r.plan.chance, c.progression.get("mo").rank)
        self.assertEqual(pupil(20, 3, 3, False), (19, 4442, 2274, F(9, 20), 11))
        self.assertEqual(pupil(24, 4, 3, False), (16, 4661, 1864, F(1, 2), 11))
        self.assertEqual(pupil(24, 4, 5, False), (16, 4790, 1638, F(13, 20), 12))
        self.assertEqual(pupil(24, 4, 5, True), (16, 4833, 1566, F(13, 20), 12))
