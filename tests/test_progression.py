"""Demonstrated changes, consent and the functions a person can actually use."""

from dataclasses import FrozenInstanceError, replace
from fractions import Fraction as F
import json
import unittest

from living_wuxia import Body, Chronicle, Person, Place
from living_wuxia.progression import Demonstration
from living_wuxia.realms import REALMS
from living_wuxia.reserves import Reserve


PROOF = Demonstration(
    "The stored current lights a fresh lamp after the yoke is put away.",
    "Lei's own dawn refinement", "independent", "A reserve remains while walking.",
)
UNCLEAR = Demonstration("Nine lamps stayed lit.", "A festival procession", "uncertain")


class ProgressionTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("delta", 2)
        c.atlas.add_place("shed", Place("delta", "Lamp shed"))
        for who in ("Lei", "Min", "Yu"):
            c.people.add_person(who, Person(who), Body("Human"), place="shed")
        c.reserves.set("Lei", "qi", Reserve(3, 4, 2), reason="Morning")
        c.reserves.set("Lei", "essence", Reserve(1, 1, 1, innate=True), reason="Birth")
        self.p = c.progression
        self.start = self.p.establish("Lei", "Meridian Opening", basis="A safe return",
                                      functions=("guide", "release"))

    def rejects(self, fn, *args, **kwargs):
        saved = self.c.dumps()
        past = self.p.history("Lei")
        balances = [self.c.reserves.history("Lei", k) for k in ("qi", "essence")]
        with self.assertRaises((TypeError, ValueError, KeyError)):
            fn(*args, **kwargs)
        self.assertEqual(self.c.dumps(), saved)
        self.assertEqual(self.p.history("Lei"), past)
        self.assertEqual([self.c.reserves.history("Lei", k) for k in ("qi", "essence")],
                         balances)

    def reload(self):
        saved = self.c.dumps()
        self.assertEqual(json.loads(saved)["format"], "lw-7")
        resumed = Chronicle.loads(saved)
        self.assertEqual(resumed.dumps(), saved)
        self.assertEqual(resumed.progression.history("Lei"), self.p.history("Lei"))
        return resumed

    def test_twenty_crossings_in_order_without_a_twenty_first_or_automatic_clock(self):
        p = self.p
        self.rejects(p.establish, "Yu", False, basis="No lasting refinement")
        self.rejects(p.establish, "Yu", 21, basis="An impressive title")
        self.rejects(p.establish, "Lei", 20, basis="Already established")
        first = p.establish("Yu", 0, basis="An apprentice")
        self.assertIsNone(first.current)
        for item in REALMS:
            with self.subTest(rank=item.rank):
                self.assertIs(p.get("Yu").next_realm, item)
                attempt = p.offer(item.name, "Yu", item.question, kind="natural")
                self.assertEqual(attempt.target, item.rank)
                self.assertIsNone(attempt.proposal)
                proof = Demonstration(item.capability, "Demonstrated in play", "independent",
                                      item.achievement)
                event = p.resolve(item.name, "success", proof, changes=item.achievement)
                self.assertIs(event.after.current, item)
                self.assertEqual(event.after.highest, item.rank)
                self.assertEqual(event.after.change, "ascent")
                self.assertEqual(event.after.functions, ())
        self.assertIsNone(p.get("Yu").next_realm)
        self.assertEqual(self.c.now, 0)
        self.rejects(p.offer, "beyond", "Yu", "One more")
        saved = self.reload().progression
        self.assertEqual([s.rank for s in saved.history("Yu")], list(range(21)))
        self.assertEqual(saved.get("Lei"), self.start)

    def test_directed_terms_and_risks_require_every_current_answer(self):
        c, p = self.c, self.p
        trial = p.offer("walk", "Lei", "Leave the yoke and climb", risk="The wick may break.",
                        companions=("Min",))
        ask = c.social.proposal(trial.proposal)
        self.assertEqual(ask.participants, ("Lei", "Min"))
        self.assertEqual(json.loads(ask.terms), ["Qi Gathering", trial.method, None])
        self.assertEqual(ask.consequences, trial.risk)
        self.assertEqual(c.social.answers(trial.proposal), ())
        self.rejects(p.answer, "walk", "Yu", "accept")
        p.answer("walk", "Lei", "accept")
        for decision in ("undecided", "decline", "accept", "withdraw"):
            p.answer("walk", "Min", decision)
            if decision != "accept":
                self.rejects(p.resolve, "walk", "success", PROOF, changes="Climb")
        p.answer("walk", "Min", "accept")
        c.people.set_state("Min", "dormant", reason="Exhaustion")
        self.rejects(p.resolve, "walk", "success", PROOF, changes="Climb")
        c.people.set_state("Min", "active", reason="Recovered")
        self.rejects(p.resolve, "walk", "success", PROOF, changes="Climb", witnesses=("Missing",))
        c.advance(F(5, 2))
        end = p.resolve("walk", "success", PROOF, changes="Lights a spare lamp",
                        functions=("guide", "store"), witnesses=("Yu", "Yu", "Min"))
        self.assertEqual(end.attempt, trial)
        self.assertEqual(end.witnesses, ("Yu", "Min"))
        self.assertEqual(end.when, F(5, 2))
        self.assertEqual(end.after.functions, ("guide", "release", "store"))
        self.assertFalse(c.known("Yu"))
        self.assertFalse(c.known("Min"))
        with self.assertRaises(FrozenInstanceError):
            end.after.rank = 20
        self.assertEqual(self.reload().progression.result("walk"), end)

    def test_a_borrowed_current_and_a_beautiful_sight_do_not_prove_ascent(self):
        p = self.p
        p.offer("lights", "Lei", "Observe the lamps", kind="consequence")
        self.rejects(p.answer, "lights", "Lei", "accept")
        self.rejects(p.offer, "other", "Lei", "Ask Min", kind="natural", companions=("Min",))
        self.rejects(p.offer, "other", "Lei", "Ask Min", kind="directed", companions=("Lei",))
        self.rejects(p.offer, "other", "Lei", "Ask Min", kind="rumour")
        borrowed = replace(UNCLEAR, source="The bronze yoke", basis="borrowed",
                           retained="The memory of a warm hand")
        for weak in (UNCLEAR, borrowed, replace(PROOF, retained=""), "Rumour"):
            self.rejects(p.resolve, "lights", "success", weak, changes="The procession ends")
        self.rejects(Demonstration, "A lamp", "The yoke", "integrated", retained="A pattern")
        self.rejects(Demonstration, "A lamp", "The yoke", "famous")
        self.rejects(p.resolve, "lights", "partial", UNCLEAR, changes="Unknown gain")
        self.rejects(p.resolve, "lights", "failure", borrowed, changes="Went dark",
                     functions=("store",))
        failure = p.resolve("lights", "failure", borrowed, changes="All dark at the gate")
        self.assertEqual(failure.after, self.start)
        self.assertEqual(p.result("lights").evidence.retained, borrowed.retained)
        self.assertEqual(len(p.history("Lei")), 1)
        self.assertEqual(self.reload().progression.result("lights"), failure)

    def test_a_lifelong_partnership_can_support_a_real_crossing(self):
        p = self.p
        p.establish("Min", "Law Formation", basis="The law of warmth")
        p.offer("posts", "Min", "Keep the harvest sanctuary", kind="natural")
        evidence = Demonstration(
            "The keeper renews the failing boundary after the builders leave.",
            "Forty harvests", "integrated", "Sustained influence over the sanctuary",
            dependency="A living bond with the bronze posts",
        )
        end = p.resolve("posts", "success", evidence, changes="The field renews each season.",
                        functions=("shelter",))
        self.assertEqual(end.after.current.name, "Domain Formation")
        self.assertEqual(end.after.basis, evidence.retained)
        self.assertEqual(self.reload().progression.result("posts").evidence, evidence)

    def test_a_dream_can_mature_without_turning_sleep_into_a_choice_or_testimony(self):
        c, p = self.c, self.p
        p.establish("Min", "Inner Seed", basis="The relation of pressure to a fracture")
        c.people.set_state("Min", "dormant", reason="Dreaming")
        c.people.set_state("Yu", "ended", reason="Died before the garden formed")
        self.rejects(p.offer, "order", "Min", "Build a garden")
        p.offer("dream", "Min", "A garden forms during sleep", kind="natural")
        proof = Demonstration(
            "The cracked stone remains in its place after the scroll leaves.",
            "The boundary is supported by Min's own seed.", "independent",
            "A bounded interior persists through lapses in attention.",
        )
        for absent in ("Min", "Yu"):
            self.rejects(p.resolve, "dream", "success", proof, changes="Garden persists",
                         witnesses=(absent,))
        result = p.resolve("dream", "success", proof, changes="Garden persists")
        self.assertEqual(result.after.current.name, "Inner World Formation")
        self.assertIsNone(result.attempt.proposal)
        self.assertEqual(result.witnesses, ())
        copy = self.reload()
        self.assertEqual(copy.people.experience("Min").state, "dormant")
        self.assertEqual(copy.progression.result("dream"), result)

    def test_a_reserved_voluntary_proposal_cannot_be_relabelled_a_natural_event(self):
        self.c.social.propose("crossing/shrine", "Lei", ("Lei",), "Approach the lamp shrine")
        self.c.social.answer("crossing/shrine", "Lei", "decline")
        for kind in ("natural", "consequence"):
            self.rejects(self.p.offer, "shrine", "Lei", "Approach the lamp shrine", kind=kind)

    def test_work_survives_partial_failure_and_interruption_despite_a_late_obstacle(self):
        c, p, t = self.c, self.p, self.c.training
        t.begin("lamps", "Lei", "Keep two lamps", target=3, steps=("east", "west"))
        t.begin("wrong", "Lei", "Test the foundation", target=4)
        t.begin("other", "Min", "Clean the bronze yoke")
        for course in ("wrong", "other", "missing"):
            self.rejects(p.offer, "test", "Lei", "Use another source", course=course)
        c.advance(10)
        t.record("lamps", "Both wicks lit", conditions="Still air", spent=12,
                 completed=("east", "west"), retained=("Steady grip",))
        self.assertEqual(t.get("lamps").fraction, 1)
        self.assertEqual(p.get("Lei"), self.start)
        trial = p.offer("test", "Lei", "Climb the stair", course="lamps")
        self.assertEqual(json.loads(c.social.proposal(trial.proposal).terms)[2], "lamps")
        p.answer("test", "Lei", "accept")
        t.block("lamps", "leak", cause="Reserve drains on the second step")
        self.rejects(p.resolve, "test", "success", PROOF, changes="Still leaking", costs={"qi": 1})
        partial = p.resolve("test", "partial", replace(UNCLEAR, retained="Holds one step"),
                            changes="Reserve lasts one step farther")
        self.assertEqual(partial.after, self.start)
        for outcome in ("interrupted", "failure"):
            p.offer(outcome, "Lei", "Repeat", course="lamps", kind="natural")
            p.resolve(outcome, outcome, UNCLEAR, changes="The leak remains")
        self.assertEqual(t.get("lamps").retained, ("Steady grip",))
        self.assertEqual(t.get("lamps").completed, ("east", "west"))
        self.assertEqual(p.history("Lei"), (self.start,))
        t.resolve("lamps", "leak", reason="A bypass keeps the current in the field")
        p.offer("retry", "Lei", "Use the bypass", course="lamps", kind="consequence")
        p.resolve("retry", "success", PROOF, changes="Holds on the stairs")
        copy = self.reload()
        self.assertEqual(copy.progression.result("test"), partial)
        self.assertEqual(copy.training.get("lamps"), t.get("lamps"))
        self.assertEqual(copy.progression.get("Lei").rank, 3)

    def test_resolved_and_stale_attempts_cannot_answer_or_charge_again(self):
        p = self.p
        p.offer("first", "Lei", "Dawn")
        self.rejects(p.offer, "first", "Lei", "Another dawn")
        p.answer("first", "Lei", "accept")
        p.offer("second", "Lei", "Dusk")
        p.resolve("first", "success", PROOF, changes="Retains the dawn current", costs={"qi": 1})
        for key in ("first", "second"):
            self.rejects(p.offer, key, "Lei", "Dusk")
            self.rejects(p.answer, key, "Lei", "accept")
            self.rejects(p.resolve, key, "success", PROOF, changes="Again", costs={"qi": 1})
        p.offer("third", "Lei", "Next day", kind="natural")
        p.change("Lei", "adaptation", basis="A new outlet", reason="Different weather")
        self.rejects(p.resolve, "third", "success", PROOF, changes="Outdated basis")
        self.assertEqual(self.c.reserves.get("Lei", "qi").amount, 2)
        with self.assertRaises(ValueError):
            self.reload().progression.answer("second", "Lei", "accept")

    def test_directed_crossing_requires_control_of_the_named_surviving_body(self):
        c, p = self.c, self.p
        c.people.attach("Lei", "clay", Body("Lantern spirit"), place="shed",
                        reason="A second vessel")
        c.reserves.set("clay", "qi", Reserve(1, 1, 1), reason="First breath")
        p.offer("light", "Lei", "Move the flame")
        p.answer("light", "Lei", "accept")
        for body in ("clay", "Min"):
            self.rejects(p.resolve, "light", "success", PROOF, changes="Retained",
                         body=body, costs={"qi": 1})
        c.people.attend("Lei", ("clay",))
        self.rejects(p.resolve, "light", "success", PROOF, changes="Wrong focus")
        result = p.resolve("light", "success", PROOF, changes="Retained", body="clay",
                           costs={"qi": 1})
        self.assertEqual(result.body, "clay")
        self.assertEqual(c.reserves.get("Lei", "qi").amount, 3)
        self.assertEqual(c.reserves.get("clay", "qi").amount, 0)
        p.offer("last", "Lei", "A final change", kind="natural")
        c.people.set_state("Lei", "ended", reason="Last wick destroyed")
        self.rejects(p.resolve, "last", "success", PROOF, changes="After death")
        self.assertEqual(self.reload().progression.result("light"), result)

    def test_costs_are_atomic_and_recorded_once_even_for_a_failed_attempt(self):
        c, p = self.c, self.p
        p.offer("toll", "Lei", "Burn the last wick", kind="consequence")
        for bad in ({"qi": 1, "essence": 1}, {"qi": 1, "absent": 2}, {"qi": 3},
                    {"qi": 1, " qi ": 1}, {"qi": 0.5}, {"qi": True}, {"qi": -1}, [1]):
            self.rejects(p.resolve, "toll", "failure", UNCLEAR, changes="No light", costs=bad)
        self.rejects(p.resolve, "toll", "failure", UNCLEAR, changes="No light",
                     costs={"qi": 0}, consequence="Loss")
        self.rejects(p.resolve, "toll", "invalid", PROOF, changes="Typo", costs={"qi": 1})
        self.rejects(p.resolve, "toll", "success", PROOF, changes=" ", costs={"qi": 1})
        cost = {"qi": F(1, 2), "essence": F(1, 4)}
        loss = "The left hand can no longer renew its warmth."
        count = len(json.loads(c.dumps())["events"])
        result = p.resolve("toll", "failure", UNCLEAR, changes="The field leaked",
                           costs=cost, consequence=loss)
        cost.clear()
        self.assertEqual(len(json.loads(c.dumps())["events"]), count + 1)
        self.assertEqual(result.costs, (("qi", F(1, 2)), ("essence", F(1, 4))))
        self.assertEqual(result.consequence, loss)
        self.assertEqual(result.after, self.start)
        copy = self.reload()
        self.assertEqual(copy.progression.result("toll"), result)
        self.assertEqual(copy.reserves.get("Lei", "qi").amount, F(5, 2))
        self.assertEqual(copy.reserves.get("Lei", "essence").amount, F(3, 4))
        self.assertEqual(copy.reserves.history("Lei", "essence")[-1].consequence, loss)

    def test_suppression_and_temporary_aid_leave_the_actual_attainment_untouched(self):
        c, p = self.c, self.p
        p.establish("Min", 0, basis="New apprentice")
        p.influence("hand", "Lei", "aid", ("guide", "store"), source="A teacher",
                    duration=F(3, 2))
        p.influence("ice", "Lei", "seal", ("guide",), source="First seal")
        p.influence("mist", "Lei", "seal", ("guide",), source="Second seal", duration=1)
        self.assertEqual(p.available("Lei"), {"release", "store"})
        self.assertFalse(p.available("Min"))
        self.rejects(p.influence, "ice", "Lei", "aid", ("store",), source="Duplicate")
        self.rejects(p.influence, "bad", "Lei", "seal", (), source="No functions")
        self.rejects(p.influence, "bad", "Lei", "aid", ("store",), source="Past", duration=0)
        c.advance(F(1, 2))
        p.end("ice", reason="Thaw")
        self.assertEqual(p.effect("ice").ended, F(1, 2))
        self.assertNotIn("guide", p.available("Lei"))
        self.rejects(p.end, "ice", reason="Again")
        c.advance(F(1, 2))
        self.assertEqual(p.available("Lei"), {"guide", "release", "store"})
        self.rejects(p.end, "mist", reason="At expiry")
        copy = self.reload()
        copy.advance(F(1, 2))
        self.assertEqual(copy.progression.available("Lei"), {"guide", "release"})
        self.assertEqual(copy.progression.get("Lei"), self.start)
        self.assertEqual(copy.progression.effect("hand").until, F(3, 2))

    def test_damage_regression_and_second_ascent_keep_the_highest_achievement(self):
        p = self.p
        p.establish("Min", "World Core Formation", basis="Three regulating islands",
                    functions=("coordinate", "exchange"))
        damaged = p.change("Min", "damage", basis="Two islands suffice", reason="Eruption")
        self.assertEqual((damaged.rank, damaged.highest), (8, 8))
        p.change("Min", "repair", basis="A replacement outlet", reason="After the fire")
        for kind, args in (("damage", {"surviving": 7}), ("regression", {"surviving": 7}),
                           ("repair", {"surviving": 9}),
                           ("relinquishment", {"surviving": 8, "functions": ()})):
            self.rejects(p.change, "Min", kind, basis="Test", reason="Invalid", **args)
        lost = p.change("Min", "regression", surviving="Inner World Expansion",
                        basis="Local exchange", functions=("exchange",), reason="The core failed")
        self.assertEqual((lost.rank, lost.highest), (7, 8))
        p.influence("bridge", "Min", "aid", ("coordinate",), source="Visitor", duration=2)
        self.assertIn("coordinate", p.available("Min"))
        self.assertEqual(p.get("Min").rank, 7)
        self.c.advance(2)
        self.assertEqual(p.available("Min"), {"exchange"})
        p.offer("return", "Min", "Rebuild beside the new town", kind="natural")
        result = p.resolve("return", "success", Demonstration(
            "The islands adjust together under load.", "A rebuilt axis", "independent",
            "The whole world is coordinated again.",
        ), changes="The town remains", functions=("coordinate",))
        self.assertEqual((result.after.change, result.after.highest), ("return", 8))
        final = p.change("Min", "relinquishment", surviving=0, functions=(),
                         basis="Released the bond", reason="Deliberate withdrawal")
        self.assertIsNone(final.current)
        self.assertEqual(final.highest, 8)
        self.assertEqual(self.reload().progression.history("Min"), p.history("Min"))

    def test_tampered_journal_rejects_inconsistent_proposal_evidence_and_payment(self):
        p = self.p
        p.offer("trial", "Lei", "Climb", risk="A fall")
        p.answer("trial", "Lei", "accept")
        p.resolve("trial", "success", PROOF, changes="Lit the lamp", costs={"qi": 1})
        saved = self.c.dumps()
        for edit in ("version", "method", "risk", "assent", "kind", "basis", "cost", "duplicate"):
            with self.subTest(edit=edit):
                data = json.loads(saved)
                events = data["events"]
                offer = next(e for e in events if e[:2] == ["progression", "offer"])
                end = events[-1]
                if edit == "version":
                    data["format"] = "lw-6"
                elif edit == "method":
                    offer[4] = "A different plan"
                elif edit == "risk":
                    offer[7] = "An undisclosed risk"
                elif edit == "assent":
                    events.pop(-2)
                elif edit == "kind":
                    offer[5] = "natural"
                    events.pop(-2)
                elif edit == "basis":
                    end[4]["basis"] = "borrowed"
                elif edit == "cost":
                    end[-2]["qi"] = 1.0
                else:
                    events.append(end)
                with self.assertRaises(ValueError):
                    Chronicle.loads(json.dumps(data))
        self.assertEqual(self.c.dumps(), saved)
