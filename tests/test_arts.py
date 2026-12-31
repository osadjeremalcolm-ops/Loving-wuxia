"""Learned use, physical supports and effects that end independently."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia import (Ability, Art, Body, Chronicle, Discovery, Gate, Gift, Passage,
                          Person, Place, Reserve)
from living_wuxia.expressions import returning_flock, travelling_coat


class AbilityTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky")
        c.add_world("hall", 6, parent="sky")
        c.atlas.add_place("table", Place("hall", "The long table"))
        c.atlas.add_place("end", Place("hall", "Far seat", parent="table"))
        c.atlas.add_place("outside", Place("sky", "Dry kitchen"))
        c.people.add_person("cook", Person("Fang"), Body("Human", senses=("hearing",),
                                                         traits=("hands",)), place="table")
        c.people.attach("cook", "shadow", Body("Second shadow", senses=("hearing",)),
                        place="end", reason="A second mouth")
        c.reserves.set("cook", "heat", Reserve(6, 6, 2), reason="Hot stove")
        self.art = Ability(
            "Long Table", "Dinner for strangers", "Open both palms.", "Seated company",
            "Keep each dish warm.", "One measure of heat.", "Hold the posture.",
            "An empty table ends the welcome.", "Hear the quietest through the steam.",
            requires=("shared meal",), traits=("hands",), focus=True, occupies=("left hand",),
            establishes=("lingering warmth",), area=True)
        c.arts.define("warm", self.art, costs={"heat": 1})
        c.arts.learn("cook", "warm", evidence="A soup still steaming after an hour.")
        self.a = c.arts
        self.use = dict(target="Bowls", result="The steam rises.", conditions=("shared meal",))

    def reject(self, fn, *args, **kwargs):
        original = self.c.dumps()
        with self.assertRaises((KeyError, TypeError, ValueError)):
            fn(*args, **kwargs)
        self.assertEqual(original, self.c.dumps())

    def replay(self):
        raw = self.c.dumps()
        restored = Chronicle.loads(raw)
        self.assertEqual(restored.dumps(), raw)
        return restored

    def test_requirements_and_minimum_cost_come_from_the_definition(self):
        a = self.a
        self.assertEqual(a.assess("warm", "cook").missing, ("shared meal",))
        for costs in ({"heat": 0}, {"heat": 3}, {"heat": -1}, {"heat": True},
                      {"heat": 2, "mist": 1}):
            self.reject(a.invoke, "bowl", "warm", "cook", **self.use, costs=costs)
        self.assertEqual(self.c.reserves.get("cook", "heat").amount, 6)
        a.invoke("bowl", "warm", "cook", **self.use)
        self.assertEqual(self.c.reserves.get("cook", "heat").amount, 5)
        self.assertEqual(a.assess("warm", "cook").occupied, ("left hand",))
        self.reject(a.invoke, "more", "warm", "cook", **self.use)
        a.end("bowl", reason="Dinner over", remains="Three hot dumplings")
        a.invoke("more", "warm", "cook", duration=0, **self.use)
        self.assertFalse(a.active("more"))
        self.assertEqual(self.replay().arts.get("bowl").remains, "Three hot dumplings")

    def test_attention_cannot_be_recovered_retroactively(self):
        for action in ("shift", "link", "sleep", "split", "lose"):
            with self.subTest(action=action):
                c = Chronicle.loads(self.c.dumps())
                a, p = c.arts, c.people
                a.define("listen", replace(self.art, traits=(), occupies=()))
                a.learn("cook", "listen", evidence="Shadow heard the last guest.")
                p.attend("cook", ("shadow",))
                a.invoke("ear", "listen", "shadow", **self.use)
                if action == "shift":
                    p.attend("cook", ("cook",))
                    p.attend("cook", ("shadow",))
                if action == "link":
                    p.link("shadow", False, reason="Cloud")
                    p.link("shadow", True, reason="Sun")
                    p.attend("cook", ("shadow",))
                if action == "sleep":
                    p.set_state("cook", "dormant", reason="Asleep")
                    p.set_state("cook", "active", reason="Awake")
                if action == "split":
                    p.separate("shadow", Person("New ear"), share_memories=True, reason="Awake")
                    self.assertFalse(a.repertoire("shadow"))
                if action == "lose":
                    p.lose_body("shadow", reason="No light")
                self.assertFalse(a.active("ear"))
                self.assertIsNotNone(Chronicle.loads(c.dumps()).arts.get("ear").ended)

    def test_local_clock_expires_a_domain_even_after_rate_changes(self):
        c = self.c
        c.discoveries.record("soup", Discovery("Late supper", "table", "cook",
                                              "Delayed steaming", "Cover the bowl.",
                                              laws=("lingering warmth",)))
        self.a.invoke("meal", "warm", "cook", **self.use, duration=20)
        self.assertFalse(self.a.in_force("outside"))
        self.assertTrue(c.discoveries.assess("soup", "end").possible)
        c.advance(3)
        c.change_rate("hall", 2, "Slow the steam")
        c.advance(Fraction(1, 2))
        c.discoveries.trial("soup", "end", success=True, outcome="Hot soup", evidence="Steam")
        c.advance(Fraction(1, 2))
        self.assertFalse(c.discoveries.assess("soup", "end").possible)
        self.assertFalse(self.a.active("meal"))
        self.assertTrue(self.replay().discoveries.trials("soup")[0].success)

    def test_a_self_supported_work_can_outlast_the_maker_and_a_retired_branch(self):
        c, a = self.c, self.a
        a.define("seal", replace(self.art, focus=False, occupies=(), area=False), parent="warm")
        self.assertEqual(a.lineage("seal"), ("warm", "seal"))
        self.reject(a.invoke, "seal1", "seal", "cook", **self.use)
        a.learn("cook", "seal", evidence="A village hearth pays the price.")
        a.invoke("seal1", "seal", "cook", **self.use)
        a.retire("cook", "seal", reason="No longer able to cut this seal")
        self.assertEqual(a.repertoire("cook"), ("warm",))
        c.people.set_state("cook", "ended", reason="A peaceful end")
        self.assertFalse(a.laws("end"))
        self.assertEqual(self.replay().arts.in_force("table"), ("seal1",))
        self.assertFalse(c.known("cook"))

    def test_a_seal_a_gift_and_martial_mastery_are_independent(self):
        c, a = self.c, self.a
        c.martial.teach("turn", Art("Turn", "Ladle", "Wrist", "Roll", "Water", "Serve", "Heat",
                                   supports=("bowl", "pot")), origin="Practice")
        c.progression.establish("cook", 3, basis="Gathered qi", functions=("steady flame",))
        c.gifts.grant("eyes", "cook", Gift("Eyes", "Inherited", "Mother", "Face", "Gleam",
                                           "Sense heat", "Steam", "Light", expressions=("fire",)),
                      reason="Inborn")
        a.define("serve", replace(self.art, expressions=("fire",), functions=("steady flame",),
                                  technique="turn"), parent="warm")
        a.learn("cook", "serve", evidence="Practice under a mentor")
        proof = ("pot", "shared meal", "steady flame", "fire")
        self.assertEqual(a.assess("serve", "cook", conditions=proof).missing, ("turn",))
        c.martial.demonstrate("cook", "turn", "A sure wrist.", level="Expert")
        c.progression.influence("cold", "cook", "seal", ("steady flame",), source="Winter")
        self.assertEqual(a.assess("serve", "cook", conditions=proof).missing, ("steady flame",))
        c.progression.end("cold", reason="Thaw")
        self.assertTrue(a.assess("serve", "cook", conditions=proof).possible)
        c.gifts.change("eyes", replace(c.gifts.get("eyes"), dormant="Asleep"), reason="Closed")
        self.assertEqual(self.replay().arts.assess("serve", "cook", conditions=proof).missing,
                         ("fire",))

    def test_invalid_history_rejects_an_edited_charge_or_missing_evidence(self):
        self.a.invoke("first", "warm", "cook", **self.use)
        data = json.loads(self.c.dumps())
        data["events"][-1][8]["heat"] = "0"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        data = json.loads(self.c.dumps())
        del data["events"][-2]
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))


class Boundaries(unittest.TestCase):
    def test_a_real_span_uses_one_connection_and_respects_both_ends(self):
        for close in ("cut", "elapsed", "loss"):
            with self.subTest(close=close):
                c = travelling_coat()
                a = c.arts
                a.invoke("tilt", "grade", "courier", target="Yard", result="Sloping stones")
                self.assertEqual(a.laws("lip"), {"uphill"})
                a.end("tilt", reason="Level ground")
                a.invoke("blue", "span", "courier", target="Rift", result="Road across the gap")
                self.assertEqual(c.reserves.get("courier", "thread").amount, 0)
                self.assertEqual(a.laws("lip"), {"weight borne by indigo"})
                self.assertEqual(c.gates.history("seam")[0].detail, "blue")
                if close == "cut":
                    c.gates.close("seam", reason="Severed")
                    c.gates.reopen("seam", reason="Repaired")
                if close == "elapsed":
                    c.advance(60)
                    self.assertEqual(c.gates.preview("seam", "power").entry, c.now)
                if close == "loss":
                    c.interiors.destroy("lining", reason="Hem burns", losses=("Road",),
                                        survivors=(), effects=("Ash falls",))
                self.assertFalse(a.active("blue"))
                self.assertFalse(Chronicle.loads(c.dumps()).arts.laws("lip"))

    def test_a_failed_activation_uses_neither_gate_nor_thread(self):
        c = travelling_coat()
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.arts.invoke("bad", "span", "courier", target="Gap", result="Attempt",
                          costs={"thread": 5})
        self.assertEqual(c.dumps(), before)
        self.assertFalse(c.gates.history("seam"))
        self.assertEqual(c.reserves.get("courier", "thread").amount, 5)
        c.link("slow", Passage("lining", "pass", transit_duration=1))
        c.gates.open("slow", Gate("stitch", "yard", ("power",)), reason="A slower bobbin")
        with self.assertRaises(ValueError):
            c.arts.define("race", replace(c.arts.ability("span"), conduit="slow"))

    def test_consent_alone_cannot_make_an_unconscious_crane_signal(self):
        c = returning_flock()
        c.social.answer("flight", "crane", "accept")
        c.arts.invoke("path", "flight", "herder", target="Fog", result="A corridor opens.",
                      conditions=("signal heard",))
        c.people.set_state("crane", "dormant", reason="The crane falls asleep.")
        self.assertTrue(c.social.agreed("flight"))
        self.assertFalse(c.arts.active("path"))
        self.assertFalse(c.arts.assess("flight", "herder", conditions=("signal heard",)).possible)
        c.people.set_state("crane", "active", reason="Dawn")
        self.assertFalse(Chronicle.loads(c.dumps()).arts.active("path"))

    def test_crane_can_withdraw_and_renewed_agreement_needs_fresh_action(self):
        c = returning_flock()
        args = dict(target="Travellers", result="The fog parts.", conditions=("signal heard",))
        self.assertFalse(c.arts.assess("flight", "herder", conditions=args["conditions"]).possible)
        c.social.answer("flight", "crane", "accept")
        c.arts.invoke("one", "flight", "herder", **args)
        c.advance(1)
        c.social.answer("flight", "crane", "withdraw")
        c.social.answer("flight", "crane", "accept")
        self.assertFalse(c.arts.active("one"))
        self.assertEqual(c.arts.get("one").ended, 1)
        c.arts.invoke("two", "flight", "herder", **args)
        self.assertEqual(Chronicle.loads(c.dumps()).arts.in_force("ford"), ("two",))
