"""A demonstrated exercise may support an examination. Only evidence settles it."""

from dataclasses import replace
from fractions import Fraction as F
import json
from unittest import TestCase
from unittest.mock import patch

from living_wuxia import (Body, Chronicle, Demonstration, Person, Place, REALMS, Reserve,
                          new_campaign)


def life(training="adept", **more):
    opts = dict(people="eel", training=training, standing="merchant", coins=20, age=53,
                quality="Common", talent="Typical or below", comprehension="Typical or below")
    return new_campaign(origin="crown", choices={**opts, **more}, seed=4)


def drill(c, face=20, mode="measured"):
    step = c.balance.step("player", mode=mode, face=face)
    key = "drill/" + str(len(c.training.history("foundation")))
    c.turns.submit(key=key, words="Practise the next turn.", steps=[step.record()], limits="Once.")
    return c.turns.history(key)[0]


def examination(c):
    return c.balance.offer("bowl", "foundation", "Change the beat without the bowl.",
                           risk="The current disperses.", requires=("gather and retain qi",))


PROOF = Demonstration("The return recovered through a night away.", "After a change of pace.",
                      "independent", "Self-correcting return.")


class PracticeTests(TestCase):
    def replay(self, c):
        data = c.dumps()
        with patch("living_wuxia.turn_checks.randbelow", side_effect=AssertionError):
            copy = Chronicle.loads(data)
        self.assertEqual(data, copy.dumps())
        return copy

    def reject(self, c, action, *args, **kw):
        before = c.dumps()
        with self.assertRaises(ValueError):
            action(*args, **kw)
        self.assertEqual(c.dumps(), before)

    def complete(self):
        c = life()
        for task in ("settle", "shift", "recover"):
            self.assertEqual(drill(c).result, "success")
            self.assertIn(task, c.training.get("foundation").completed)
        return c

    def test_methods_charge_exact_time_and_effort_for_one_exercise(self):
        for mode, spent, cost, qi, faces in (("measured", 30, 2, 0, 11),
                                            ("brisk", 15, 3, 0, 9),
                                            ("pulse", 20, 1, 1, 12)):
            c = life()
            data = c.dumps()
            self.assertEqual(c.balance.preview("player", mode=mode).full, F(faces, 20))
            self.assertEqual(data, c.dumps())
            initial = c.now
            mark = c.panels.mark()
            with patch("living_wuxia.turn_checks.randbelow", return_value=19) as roll:
                c.exploration.go("practice", option=mode)
                roll.assert_called_once_with(20)
            self.assertEqual(c.now - initial, spent)
            self.assertEqual(c.reserves.get("player", "stamina").amount, 18 - cost)
            self.assertEqual(c.reserves.get("player", "qi").amount, 2 - qi)
            self.assertIn("1 of 3", c.panels.present(mark))
            self.assertIn("Last exercise", c.panels.render("cultivation"))
            self.assertEqual(self.replay(c).training.get("foundation").completed, ("settle",))

    def test_all_faces_match_live_forecasts(self):
        for options in ({}, dict(talent="Genius", quality="Primordial")):
            seed = life(**options).dumps()
            for mode in ("brisk", "measured", "pulse"):
                spread = Chronicle.loads(seed).balance.preview("player", mode=mode)
                outcomes = [drill(Chronicle.loads(seed), face, mode).result for face in range(1, 21)]
                self.assertEqual(outcomes.count("success"), spread.full * 20)
                self.assertEqual(outcomes.count("partial"), spread.counts[2])
                self.assertTrue(0 < spread.full < 1)

    def test_correlated_talent_is_not_counted_twice_and_never_published(self):
        ordinary = life()
        genius = life(talent="Genius", quality="Primordial", potential="Regional prodigy")
        summary = life(potential="Regional prodigy", combat="Genius")
        self.assertEqual(ordinary.balance.preview("player"), summary.balance.preview("player"))
        self.assertEqual(genius.balance.preview("player").full, F(16, 20))
        for c in (ordinary, genius):
            drill(c)
        # Shift tests comprehension. Combat, overall talent and the root grade do not apply.
        self.assertEqual(genius.balance.preview("player"), ordinary.balance.preview("player"))
        private = genius.lifetime_balance.review("player", "foundation").render()
        self.assertIn("Genius", private)
        public = (genius.panels.folio() + genius.continuity.player().render()
                  + genius.exploration.guide() + genius.scenes.resume().render())
        for hidden in ("Regional prodigy", "Genius", "Primordial", "out of 20 faces"):
            self.assertNotIn(hidden, public)

    def test_fatigue_and_learning_are_bounded_and_specific_to_the_exercise(self):
        c = life()
        first = drill(c, 1)
        self.assertEqual(first.result, "failure")
        self.assertEqual(c.balance.preview("player").full, F(12, 20))
        second = drill(c, 7)
        self.assertEqual(second.result, "partial")
        self.assertEqual(c.rulings.retry_basis(second.event)[0], first.event)
        self.assertEqual(c.balance.preview("player").full, F(13, 20))
        self.assertEqual(drill(c, 7).result, "partial")
        self.assertEqual(c.balance.preview("player").full, F(13, 20))
        self.assertEqual(c.training.get("foundation").completed, ())
        drill(c)
        self.assertEqual(c.balance.preview("player").full, F(10, 20))
        for _ in range(2):
            c.reserves.spend("player", {"stamina": 2}, reason="Long shift.")
        c.scenes.pause("player", "Work ends.", location="The courtyard")
        self.assertEqual(c.balance.preview("player").full, F(8, 20))
        drill(c)
        self.assertEqual(self.replay(c).training.get("foundation").spent, 150)

    def test_interruption_charges_only_elapsed_effort_and_reloads_without_a_draw(self):
        c = life()
        c.continuity.remember("The chime", after=7)
        with patch("living_wuxia.turn_checks.randbelow", side_effect=AssertionError):
            c.exploration.go("practice", option="pulse")
        self.assertEqual(c.training.get("foundation").history, ())
        self.assertEqual(c.reserves.get("player", "qi").amount, 2 - F(7, 20))
        delayed = self.replay(c)
        delayed.progression.influence("knot", "player", "seal", ("gather and retain qi",),
                                      source="Seal at the wrist.")
        self.assertEqual(delayed.turns.run(delayed.turns.current()).reason, "blocked")
        self.assertFalse(delayed.training.history("foundation"))
        c = self.replay(c)
        with patch("living_wuxia.turn_checks.randbelow", return_value=19):
            c.requests.play_on()
        self.assertEqual(c.reserves.get("player", "qi").amount, 1)
        self.assertEqual(c.reserves.get("player", "stamina").amount, 17)
        self.assertEqual(self.replay(c).training.get("foundation").spent, 20)

    def test_refuse_unpaid_repeated_or_unavailable_drills_before_mutation(self):
        c = life()
        step = c.balance.step("player")
        self.reject(c, c.turns.plan, "short", "player", "Avoid paying.", (replace(step, paces=()),),
                    limits="Once.")
        a = step.action
        binding = a.bind(c, "player")
        start = c.reading("sky")
        c.advance(30)
        self.reject(c, a.finish, c, "player", "fake", binding, start=start, face=20)
        self.reject(c, c.exploration.go, "practice", option="unknown")
        c.training.block("foundation", "loss of hearing", cause="Thunder")
        self.reject(c, c.exploration.go, "practice")
        c = self.complete()
        self.reject(c, c.exploration.go, "practice")
        self.assertEqual(c.progression.get("player").rank, 3)
        self.assertFalse(c.progression.pending("player"))

    def test_untrained_can_learn_without_an_implied_cultivation_method(self):
        c = life("untrained")
        self.reject(c, c.exploration.go, "practice", option="pulse")
        for _ in range(3):
            drill(c)
        self.assertEqual(c.progression.get("player").rank, 0)
        self.reject(c, c.balance.examine, "foundation")
        self.assertIsNone(c.training.get("foundation").target)

    def test_corrupt_or_downgraded_event_cannot_reroll_or_grant_credit(self):
        c = life()
        drill(c)
        data = json.loads(c.dumps())
        self.assertEqual(data["format"], "lw-47")
        self.assertRaises(ValueError, Chronicle.loads, json.dumps(dict(data, format="lw-46")))
        event = next(row for row in data["events"] if row[0:2] == ["turn", "finish"])
        for face in (None, 0, 4, 21, True):
            event[4]["face"] = face
            with patch("living_wuxia.turn_checks.randbelow", side_effect=AssertionError):
                self.assertRaises(ValueError, Chronicle.loads, json.dumps(data))

    def test_offer_requires_real_work_consent_and_lasting_evidence(self):
        c = life()
        self.reject(c, examination, c)
        c = self.complete()
        self.assertTrue(c.balance.examine("foundation").ready)
        examination(c)
        self.assertEqual(c.progression.pending("player"), ("bowl",))
        self.reject(c, c.progression.resolve, "bowl", "success", PROOF, changes="Holds.")
        c.progression.answer("bowl", "player", "accept")
        c = self.replay(c)
        self.reject(c, c.progression.resolve, "bowl", "success",
                    replace(PROOF, basis="borrowed"), changes="Loan.")
        self.assertEqual(c.progression.get("player").rank, 3)
        result = c.progression.resolve("bowl", "success", PROOF, changes="Pattern holds.",
                                       costs={"qi": 1})
        self.assertEqual(result.after.rank, 4)
        self.assertEqual(self.replay(c).reserves.get("player", "qi").amount, 1)
        self.reject(c, c.progression.resolve, "bowl", "success", PROOF, changes="Repeat.")

    def test_a_new_obstacle_or_seal_can_close_an_agreed_examination(self):
        c = self.complete()
        c.training.block("foundation", "knot", cause="Injury")
        self.reject(c, examination, c)
        c.training.resolve("foundation", "knot", reason="Recovered")
        examination(c)
        c.progression.answer("bowl", "player", "accept")
        c.progression.influence("cold", "player", "seal", ("gather and retain qi",),
                                source="Frost")
        c = self.replay(c)
        self.reject(c, c.progression.resolve, "bowl", "success", PROOF,
                    changes="Held.", costs={"qi": 1})
        c.progression.end("cold", reason="Thaw")
        c.standards.test("tide", "foundation", "Return", source="The quay", target=2)
        self.assertEqual(c.balance.examine("foundation").unmet, ("tide",))
        self.assertIn("tide", c.balance.briefing("player"))
        self.reject(c, c.progression.resolve, "bowl", "success", PROOF, changes="Held.")
        c.progression.resolve("bowl", "interrupted", replace(PROOF, basis="uncertain"),
                              changes="Moved to a new quay.")
        self.assertEqual(self.replay(c).progression.get("player").rank, 3)

    def test_declining_frees_time_and_a_later_answer_rechecks_lost_work(self):
        c = self.complete()
        examination(c)
        c.progression.answer("bowl", "player", "decline")
        c.training.setback("foundation", cause="Fall", steps=("recover",))
        c = self.replay(c)
        self.assertEqual(c.progression.pending("player"), ())
        c.progression.answer("bowl", "player", "accept")
        self.reject(c, c.progression.resolve, "bowl", "success", PROOF, changes="Held.")
        c.progression.answer("bowl", "player", "withdraw")
        c.scenes.pause("player", "The offer can wait.", location="The courtyard")
        self.assertEqual(drill(c).result, "success")
        self.assertEqual(self.replay(c).progression.get("player").rank, 3)

    def test_loaned_function_is_not_the_basis_of_a_directed_exam(self):
        c = self.complete()
        c.progression.influence("lamp", "player", "aid", ("light",), source="Lantern")
        preparation = c.balance.examine("foundation", requires=("light",))
        self.assertEqual(preparation.unsupported, ("light",))
        self.assertFalse(preparation.ready)
        self.reject(c, c.balance.offer, "moon", "foundation", "Keep the flame.", risk="Loss",
                    requires=("light",))

    def test_thirty_keeper_authored_standards_and_no_thirty_first(self):
        # Synthetic, independent proof at every rank. Elapsed exercise time
        # measures only the tests, never the years spent mastering the method.
        c = Chronicle()
        c.add_world("sky", F(3, 2))
        c.atlas.add_place("yard", Place("sky", "Courtyard"))
        c.people.add_person("yu", Person("Yu"), Body("Human"), place="yard")
        c.progression.establish("yu", 0, basis="No previous attainment.")
        c.reserves.set("yu", "stamina", Reserve(80, 80, 2), reason="Rested")
        for stage in REALMS:
            key = f"trial/{stage.rank}"
            c.training.begin(key, "yu", stage.achievement, steps=("return",), target=stage.rank)
            c.standards.named(key, key, source="Performer and witness")
            self.assertEqual(c.balance.examine(key).unmet, (key,))
            step = c.balance.step("yu", key, focus="dao", difficulty=15, face=20)
            c.turns.plan(key, "yu", "Try the return.", (step,), limits="One trial.")
            self.assertEqual(c.turns.run(key).reason, "complete")
            self.assertEqual(c.progression.get("yu").rank, stage.rank - 1)
            self.assertTrue(c.balance.examine(key).ready)
            c.balance.offer(key, key, stage.question, risk=stage.limits)
            c.progression.answer(key, "yu", "accept")
            proof = Demonstration(stage.achievement, "Separate field observation",
                                  "independent", stage.achievement)
            c.progression.resolve(key, "success", proof, changes=stage.achievement)
            if stage.rank in (4, 16, 20, 30):
                c = self.replay(c)
        self.assertEqual(c.reading("sky"), 900)
        self.assertEqual(c.now, 600)
        self.assertEqual(c.reserves.get("yu", "stamina").amount, 20)
        self.assertIsNone(c.progression.get("yu").next_realm)
        self.reject(c, c.balance.examine, key)
