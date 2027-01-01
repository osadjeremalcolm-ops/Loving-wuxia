"""Twenty different achievements, deliberate attempts and private keeper rulings."""

from dataclasses import replace
import json
import unittest

from living_wuxia import (Body, Chronicle, Count, Demonstration, Injury, Person, Place,
                          Practice, Reserve)
from living_wuxia.background import Ambition, Announce, Cross, Drill, Rehearse
from living_wuxia.cultivation import Finding
from living_wuxia.examples import reed_sky
from living_wuxia.motives import Pursuing
from living_wuxia.personality import Goal, Temperament
from living_wuxia.realms import REALMS


PROOF = Demonstration("The current returned after the guide left.",
                      "Dawn test", "independent", "The return survives a second turn.")
PASS = Finding("heel", "success", PROOF, "The passage opened.", functions=("return",))


class CultivationTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky")
        for place in ("gate", "inn"):
            c.atlas.add_place(place, Place("sky", place))
        for who in ("yu", "mei", "pc"):
            c.people.add_person(who, Person(who.title()), Body("Human", senses=("hearing",)),
                                place="gate", capacity=2)
        c.progression.establish("yu", 1, basis="Sure step", functions=("grip",))
        c.training.begin("foot", "yu", "Control a turn", target=2, steps=("turn",))
        c.reserves.set("yu", "qi", Reserve(6, 6, 3), reason="Rested")
        self.step = Rehearse("foot", "heel", 4, step="turn")
        self.cross = Cross("foot-test")

    def authorise(self, findings=(PASS,), **kwargs):
        self.c.cultivation.prepare("foot-test", "yu", "gate", "foot", "loop", "strain",
                                   findings=findings, pool="qi", cost=2, **kwargs)

    def plan(self, key, at, *actions, who="yu", **kwargs):
        self.c.background.plan(key, Ambition(who, "gate", key, actions), first=at,
                               reason="Test the step.", **kwargs)

    def start(self):
        self.c.intervals.begin("watch", "pc", 100, activity="Wait", limits="Sit here",
                               interrupt_for="News")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def test_thirty_distinct_thresholds_in_a_single_long_life(self):
        c = self.c
        c.progression.establish("mei", 0, basis="An unrefined life")
        c.personality.set("mei", Temperament(("advance", "work")), reason="Search for the summit.")
        # Synthetic long-horizon fixture. Each step uses its own realm's achievement.
        # The dates are opportunities, never required ages.
        goals = []
        for target in REALMS:
            name = str(target.rank)
            c.training.begin(name, "mei", target.achievement, target=target.rank, steps=("test",))
            result = Demonstration(target.question, "A witnessed transfer", "independent",
                                   target.achievement)
            ruling = Finding(target.question, "success", result, target.achievement,
                             functions=(name,))
            c.cultivation.prepare(name, "mei", "gate", name, target.achievement, target.limits,
                                  findings=(ruling,), needs=(str(target.rank - 1),) if target.rank > 1 else ())
            goals.extend((
                Goal("cross-" + name, "advance", (Cross(name),), target=1,
                     requires=(Pursuing(name),)),
                Goal("practice-" + name, "work", (Rehearse(name, target.question, 30, "test"),),
                     target=1, requires=(Pursuing(name, step="test"),)),
            ))
        year = 365 * 24 * 60
        c.personality.pursue("path", "mei", "gate", tuple(goals), first=year, period=year,
                              reason="Return each year to the unanswered question.")
        c.intervals.begin("watch", "pc", year * 61, activity="Retreat", limits="At the gate",
                          interrupt_for="An unforeseen change")
        for rank in range(1, 31):
            c.background.run(limit=2)
            self.assertEqual(c.progression.get("mei").rank, rank)
            outlook = c.cultivation.outlook(str(rank))
            self.assertEqual(outlook.target, REALMS[rank - 1])
            self.assertEqual(outlook.scale.rank, rank)
            self.assertEqual(outlook.spent, 30)
            self.assertEqual(outlook.attempts[0].evidence.retained, outlook.target.achievement)
            if rank in (4, 12, 20, 21, 29):
                c = self.replay()
        self.assertIsNone(c.progression.get("mei").next_realm)
        self.assertIsNone(c.intervals.next_at("path"))
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertEqual(len(c.progression.get("mei").functions), 30)
        self.assertFalse(self.replay().known("pc"))
        with self.assertRaises(ValueError):
            c.training.begin("extra", "mei", "Further refinement", target=31)

    def test_population_transfer_occurs_once_on_success(self):
        c = self.c = reed_sky(cosmology=True)
        for who in ("yu", "pc"):
            c.people.add_person(who, Person(who, homes=("willowwake",)), Body("Human"),
                                place="willowwake")
        c.progression.establish("yu", 2, basis="Circulation")
        c.practitioners.track("willowwake", "yu", martial=False, source="Gardens")
        c.training.begin("pool", "yu", "Retain qi", target=3, steps=("draw",))
        proof = Demonstration("The flame survives the march", "Lantern", "independent",
                              "The charge remains after the yoke is gone")
        c.cultivation.prepare("fire", "yu", "willowwake", "pool", "Carry fire", "Loss of flame",
                              findings=(Finding("carry", "success", proof, "An inner supply."),))
        prior = {k: c.practitioners.current(k) for k in ("willowwake", "reed-sky")}
        c.background.plan("charge", Ambition("yu", "willowwake", "Gather",
                          (Cross("fire"), Rehearse("pool", "carry", 3, "draw")), target=1),
                          first=c.reading(c.atlas.place("willowwake").world) + 5, period=5,
                          reason="Lantern walk.")
        c.intervals.begin("wait", "pc", c.reading(c.atlas.place("willowwake").world) + 15,
                          activity="Sit", limits="Stay", interrupt_for="A visitor")
        c.background.run()
        for area, old in prior.items():
            new = self.replay().practitioners.current(area)
            self.assertEqual(new.at(2), old.at(2) - Count(1))
            self.assertEqual(new.at(3), old.at(3) + Count(1))

    def test_retained_checkpoints_require_real_work_after_a_failed_attempt(self):
        c = self.c
        c.training.begin("ankle", "yu", "Balance", target=2, steps=("heel", "toe"))
        miss = Finding("toe", "failure", Demonstration("It broke", "test", "uncertain"),
                       "Toe slipped", reopen=("toe",))
        c.cultivation.prepare("retry", "yu", "gate", "ankle", "pivot", "strain",
                              findings=(miss, replace(PASS, work="adjust")))
        c.personality.set("yu", Temperament(("retry",)), reason="Try again.")
        c.personality.pursue("pivot", "yu", "gate", (
            Goal("Open", "retry", (Cross("retry"),), target=1),),
            first=11, period=5, reason="Try after each lesson.")
        self.plan("heel", 4, Rehearse("ankle", "heel", 3, "heel"))
        self.plan("toe", 8, Rehearse("ankle", "toe", 3, "toe"))
        self.plan("new", 19, Rehearse("ankle", "adjust", 2, "toe"))
        self.start()
        c.background.run(limit=4)
        self.assertEqual(c.training.get("ankle").completed, ("heel",))
        self.assertEqual(c.personality.progress("pivot"), {"Open": 0})
        self.assertEqual(c.personality.memory("yu", "Open", "setback"), ("activity/pivot/1",))
        self.assertEqual(len(c.progression.results("yu")), 1)
        c = self.replay()
        c.background.run()
        self.assertEqual(c.personality.progress("pivot"), {"Open": 1})
        self.assertEqual(c.personality.memory("yu", "Open", "success"), ("activity/pivot/3",))
        self.assertEqual([r.outcome for r in c.progression.results("yu")], ["failure", "success"])
        self.assertEqual(c.progression.get("yu").functions, ("grip", "return"))

    def test_partial_and_interrupted_remain_same_rank_and_are_not_free_retries(self):
        for outcome in ("partial", "interrupted"):
            self.setUp()
            proof = Demonstration("Rope held", "Teacher's hand", "borrowed", "Knows the turn")
            self.authorise((Finding("heel", outcome, proof, "The guide had to help"),))
            self.plan("step", 5, self.step)
            self.plan("try", 6, self.cross, period=4, through=14)
            self.start()
            c = self.c
            c.background.run()
            self.assertEqual(c.progression.get("yu").rank, 1)
            self.assertEqual(c.reserves.get("yu", "qi").amount, 4)
            self.assertEqual(c.background.history("try")[-1].successes, 0)
            attempt, = self.replay().cultivation.outlook("foot").attempts
            self.assertEqual(attempt.outcome, outcome)
            self.assertEqual(attempt.evidence.retained, "Knows the turn")

    def test_borrowed_sealed_and_permanent_functions_have_different_effects(self):
        c = self.c
        self.authorise(needs=("bridge",))
        self.plan("step", 5, self.step)
        self.plan("try", 6, self.cross, period=1)
        self.start()
        c.background.run(limit=2)
        self.assertFalse(c.progression.results("yu"))
        c.progression.influence("supply", "yu", "aid", ("bridge",), source="Temporary array")
        c.progression.influence("gate", "yu", "seal", ("bridge",), source="Watchman")
        c.background.run(limit=1)
        self.assertFalse(c.progression.pending("yu"))
        c.progression.end("gate", reason="Watchman leaves.")
        b = c.background.run()
        self.assertEqual(b.due, ("review/try/3",))
        self.assertEqual(c.progression.pending("yu"), ("activity/try/3",))
        self.assertEqual(self.replay().reserves.get("yu", "qi").amount, 6)

    def test_missing_or_ambiguous_proof_pauses_for_an_actual_ruling(self):
        for proofs in ((), (PASS, replace(PASS, changes="Alternate reading.")),
                       (replace(PASS, gains=("not established",)),)):
            self.setUp()
            c = self.c
            self.authorise(proofs)
            self.plan("step", 5, self.step)
            self.plan("try", 7, self.cross)
            self.start()
            self.assertEqual(c.background.run().reason, "question")
            c = self.replay()
            self.assertEqual(c.background.run().due, ("review/try/1",))
            self.assertEqual(c.progression.get("yu").rank, 1)
            c.progression.resolve("activity/try/1", "success", PROOF, changes="Witness test",
                                  costs={"qi": 2})
            c.intervals.resolve("review/try/1", "The witness confirms the crossing.")
            c.background.run()
            self.assertEqual(self.replay().progression.get("yu").rank, 2)

    def test_guided_practice_cannot_claim_independence(self):
        c = self.c
        c.people.set_practice("mei", "footwork", Practice(True, teaching=True, available=True),
                              reason="Demonstration")
        self.authorise()
        self.plan("step", 5, replace(self.step, tutor="mei", skill="footwork"))
        self.plan("try", 6, self.cross)
        self.start()
        self.assertEqual(c.background.run().reason, "question")
        self.assertEqual(self.replay().progression.get("yu").rank, 1)

    def test_old_body_or_repaired_basis_needs_reassessment(self):
        for form in (True, False):
            self.setUp()
            c = self.c
            self.authorise()
            self.plan("step", 5, self.step)
            self.plan("try", 7, self.cross)
            self.start()
            c.background.run(limit=1)
            if form:
                c.people.change_form("yu", Body("Crane"), reason="A new shape")
            else:
                c.progression.change("yu", "repair", basis="Rebound", reason="Set a broken limb")
            self.assertEqual(c.background.run().reason, "question")
            self.assertFalse(self.replay().progression.results("yu"))

    def test_new_form_before_work_needs_a_fresh_ruling_too(self):
        c = self.c
        self.authorise()
        c.people.change_form("yu", Body("Crane"), reason="A new shape")
        self.plan("step", 5, self.step)
        self.plan("try", 7, self.cross)
        self.start()
        self.assertEqual(c.background.run().due, ("review/try/1",))
        self.assertFalse(self.replay().progression.results("yu"))

    def test_no_backdating_practice_before_arrival_or_failed_attempt(self):
        c = self.c
        c.atlas.locate("yu", "inn", reason="Visit a friend")
        failure = Finding("toe", "failure", Demonstration("It broke", "test", "uncertain"),
                          "Stumbled", reopen=("turn",))
        self.authorise((failure, PASS))
        self.plan("first", 5, self.step)
        self.plan("real", 9, replace(self.step, work="toe"))
        self.plan("try", 15, self.cross)
        self.plan("early", 16, self.step)
        self.plan("fresh", 22, self.step)
        self.plan("last", 24, self.cross)
        c.advance(4)
        c.atlas.locate("yu", "gate", reason="Back at the gate")
        self.start()
        c.background.run(limit=4)
        self.assertEqual(c.training.get("foot").spent, 4)
        self.assertEqual(c.training.get("foot").remaining, ("turn",))
        self.assertEqual(c.background.history("first")[0].stalled, 1)
        self.assertEqual(c.background.history("early")[0].stalled, 1)
        c = self.replay()
        c.background.run()
        self.assertEqual(c.training.get("foot").spent, 8)
        self.assertEqual(self.replay().progression.get("yu").rank, 2)

    def test_conditional_goals_and_responses_alone_require_new_format(self):
        from living_wuxia.relationships import Response

        c = self.c
        c.personality.set("yu", Temperament(("work",)), reason="Train.")
        c.personality.pursue("turn", "yu", "gate", (
            Goal("Walk", "work", (self.step,), requires=(Pursuing("foot"),)),),
            first=5, reason="Make the turn")
        self.assertEqual(json.loads(c.dumps())["format"], "lw-31")
        c.relationships.watch("yu", Response("speech", "advice", "useful", "A new idea",
                                              toward="mei", when=(Pursuing("foot"),)))
        record = json.loads(self.replay().dumps())
        self.assertEqual(record["events"][-1][0], "recognition")
        record["events"][-1][0] = "relationships"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(record))

    def test_repetition_test_needs_distinct_rhythms_and_sufficient_successes(self):
        c = self.c
        c.standards.test("tide", "foot", "Load", target=2, rhythms=("full", "empty"),
                         consecutive=True, source="Trial terms")
        self.authorise(standards=("tide",))
        action = Drill("foot", "heel", 2, standard="tide", rhythm="full", held=True)
        for i, work in enumerate((replace(action, step="turn"), action, replace(action, held=False),
                                  replace(action, rhythm="empty"), action)):
            self.plan(f"drill-{i}", 3 + 3*i, work)
        self.plan("try", 16, self.cross)
        self.start()
        c.background.run(limit=2)
        self.assertEqual(c.standards.report("tide").fraction, 1)
        self.assertFalse(c.standards.report("tide").met)
        self.assertIsNone(c.background.preview("try").action)
        c.background.run(limit=2)
        self.assertFalse(c.standards.report("tide").met)
        self.assertEqual(c.background.history("drill-2")[0].successes, 0)
        c = self.replay()
        c.background.run()
        self.assertEqual(c.progression.get("yu").rank, 2)
        self.assertEqual(c.standards.report("tide").attempts, 5)

    def test_changed_standard_needs_a_new_ruling(self):
        c = self.c
        c.standards.named("old", "foot", source="Teacher")
        self.authorise(standards=("old",))
        self.plan("step", 5, self.step)
        self.plan("check", 10, self.cross)
        self.start()
        c.background.run(limit=1)
        c.standards.revise("old", ("turn", "return"), reason="Harder test")
        self.assertIsNone(c.background.preview("check").action)
        self.plan("finish", 8, replace(self.step, step="return", minutes=2))
        self.assertEqual(c.background.run().reason, "question")
        self.assertEqual(self.replay().progression.get("yu").rank, 1)

    def test_neither_shortage_nor_protection_opens_an_attempt(self):
        c = self.c
        self.authorise()
        self.plan("step", 5, self.step)
        self.plan("try", 10, self.cross, period=5)
        self.start()
        c.background.run(limit=1)
        c.reserves.spend("yu", {"qi": 3}, reason="Rain")
        c.reserves.spend("yu", {"qi": 2}, reason="Cold")
        c.background.run(limit=1)
        self.assertFalse(c.progression.pending("yu"))
        c.reserves.recover("yu", "qi", 2, reason="Lunch")
        c.background.protect("yu")
        c.background.run(limit=1)
        self.assertFalse(self.replay().progression.results("yu"))
        with self.assertRaises(ValueError):
            c.cultivation.prepare("bad", "yu", "gate", "foot", "try", "risk")

    def test_reject_invalid_or_unearned_crossings_before_preparation(self):
        c = self.c
        before = c.dumps()
        for bad in ({"reopen": ("turn",)}, {"outcome": "failure"}, {"obstacle": "gap"},
                    {"evidence": Demonstration("Rain", "Storm", "borrowed", "Rain")},
                    {"evidence": Demonstration("Light", "Spark", "uncertain")}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                replace(PASS, **bad)
        with self.assertRaises(ValueError):
            self.authorise((Finding("heel", "failure", PROOF, "Lost", reopen=("fiction",)),))
        self.assertEqual(c.dumps(), before)

    def test_attempt_injury_key_collision_does_not_modify_journal(self):
        c = self.c
        wound = Injury("hand", "red", "fall", "weak", "repeat", "rest", "lift")
        self.authorise((replace(PASS, injury=wound),))
        self.plan("step", 5, self.step)
        self.plan("try", 6, self.cross)
        c.endurance.injure("yu", "activity/try/1", wound, evidence="Old wound")
        self.start()
        c.background.run(limit=1)
        c.intervals.step()
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.background.run()
        self.assertEqual(c.dumps(), before)

    def test_no_public_update_until_the_rival_is_told(self):
        c = self.c
        self.authorise()
        self.plan("step", 5, self.step)
        self.plan("try", 6, self.cross)
        self.plan("talk", 9, Announce("mei", "foot", "I did it!", "Yu"), period=3, through=15)
        self.start()
        c.background.run(limit=2)
        self.assertFalse(c.known("mei") or c.known("pc"))
        c = self.replay()
        c.background.run()
        self.assertEqual([r.statement for r in c.known("mei")], ["I did it!"])
        self.assertFalse(self.replay().known("pc"))
        self.assertEqual(c.relationships.history("mei", "yu")[0].event, "speech")
