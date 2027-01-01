"""The chapter's examples share one journal with earlier services."""

from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
import json
import unittest

from living_wuxia import Chronicle, Current, Demonstration, REALMS, Renewal
from living_wuxia.__main__ import progression_demo, show_realm
from living_wuxia.oar_house import night_shift, oar_house
from living_wuxia.renewal import assess_core, last_shelter, long_night, three_islands
from living_wuxia.south_wall import hundred_lamps, south_wall


class CrossingExamples(unittest.TestCase):
    def test_each_opening_replays_without_printing_private_evidence(self):
        for scene, spoken, hidden in (
            ("paper", "on stone", "returning disturbance"),
            ("lamps", "spare one", "connected to every wick"),
            ("sleep", "eighteen", "Lower field"),
            ("islands", "southern vent", "engulf the kiln"),
            ("shelter", "ten minutes", "threshold leads in"),
        ):
            with self.subTest(scene=scene):
                text = StringIO()
                with redirect_stdout(text):
                    raw = progression_demo(scene).dumps()
                self.assertIn(spoken, text.getvalue())
                self.assertNotIn(hidden, text.getvalue())
                self.assertIn(hidden, raw)
                self.assertEqual(json.loads(raw)["format"], "lw-7")
                self.assertEqual(Chronicle.loads(raw).dumps(), raw)

    def test_thirty_references_stop_at_origin_ancestor(self):
        for entry in REALMS:
            text = StringIO()
            with redirect_stdout(text):
                show_realm(entry.rank)
            self.assertIn(entry.question, text.getvalue())
            self.assertIn(entry.name, text.getvalue())
            self.assertEqual("Towards " in text.getvalue(), entry.rank < 30)

    def test_find_old_gains_and_outstanding_attempts_after_a_long_absence(self):
        c = south_wall()
        p = c.progression
        p.offer("first", "porter", "Change the grip", kind="natural")
        p.offer("later", "porter", "Change the gait", kind="natural")
        p.offer("other", "clerk", "Count the steps", kind="natural")
        p.resolve("later", "partial", Demonstration(
            "Less splashing", "A shorter step", "uncertain", "A quieter gait"),
            changes="The porter saves a sheet")
        c.advance(12 * 365 * 1440)
        again = Chronicle.loads(c.dumps())
        self.assertEqual(again.training.courses("porter"), ("porter",))
        self.assertEqual(again.progression.pending("porter"), ("first",))
        self.assertEqual(again.progression.results("porter")[0].evidence.retained,
                         "A quieter gait")
        self.assertFalse(again.progression.results("clerk"))
        again.progression.change("porter", "adaptation", basis="A new limb", reason="Accident")
        self.assertFalse(again.progression.pending("porter"))
        self.assertEqual(again.progression.pending("clerk"), ("other",))

    def test_phase_six_shift_needs_no_complete_circuit_for_meridian_opening(self):
        c = oar_house()
        night_shift(c, commit=True)
        previous = c.dumps()
        self.assertEqual(json.loads(previous)["format"], "lw-6")
        c = Chronicle.loads(previous)
        self.assertEqual(c.dumps(), previous)
        p = c.progression
        p.establish("keeper", 1, basis="Tempered balance and grip")
        p.offer("shift", "keeper", "Work through a safe release", kind="natural")
        p.resolve("shift", "success", Demonstration(
            "Su directed the stroke and dispersed the shock", "The Eel and the cuff",
            "independent", "A directed passage with a safe exit"),
            changes="She can use the short method at work", functions=("quiet stroke",))
        self.assertEqual(p.get("keeper").current.name, "Meridian Opening")
        self.assertEqual(len(c.channels.openings("keeper").independent), 4)
        self.assertFalse(c.martial.recognised("house", "badge"))
        self.assertEqual(c.reserves.get("keeper", "reeds").amount, 0)
        raw = c.dumps()
        self.assertEqual(Chronicle.loads(raw).dumps(), raw)
        wrong = json.loads(raw)
        wrong["format"] = "lw-6"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(wrong))

    def test_a_change_of_grip_and_actual_tempering(self):
        c = south_wall()
        p = c.progression
        self.assertEqual(c.training.get("clerk").spent, 20)
        self.assertEqual(c.training.get("porter").spent, 45)
        p.offer("grip", "porter", "Carry paste on the landing", kind="natural", course="porter")
        p.resolve("grip", "partial", Demonstration(
            "The bowl stayed level", "A thumb under the rim", "uncertain", "A useful grip"),
            changes="The sheets arrive dry")
        self.assertIsNone(p.get("porter").current)
        self.assertFalse(c.social.agreed("dance"))
        c.advance(3 * 1440)
        walk = c.atlas.plan("shop", "steps", actor="porter")
        c.atlas.travel("porter", walk.legs[0])
        p.offer("stone", "porter", "Step on the stone after days away", kind="natural")
        p.resolve("stone", "success", Demonstration(
            "Caught an uneven landing empty-handed", "The body retained its new response",
            "independent", "Durable balance beyond the dust"), changes="Soft landing")
        self.assertEqual(p.get("porter").rank, 1)
        self.assertEqual(p.get("clerk").rank, 0)
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_a_hundred_lights_and_one_independent_wick(self):
        c = hundred_lamps()
        p, r = c.progression, c.reserves
        p.offer("bridge", "maker", "Light the procession", kind="natural", course="supply")
        p.resolve("bridge", "partial", Demonstration(
            "All lamps stayed lit", "The yoke", "borrowed", "Steady control of a long line"),
            changes="More reliable passage at a crowded crossing")
        self.assertEqual(p.get("maker").rank, 2)
        r.intake("maker", "dusk", 3, source="The maker gathered the residual sunlight")
        r.refine("maker", "dusk", "light", 3, method="Turn the independent field", yielded=2)
        c.advance(12)
        c.channels.use("maker", (Current(("thread",), 1),), conditions=("wick",),
                       costs={"light": 1}, reason="Relit the runner's lamp away from the yoke")
        c.training.resolve("supply", "source", reason="Yoke left behind before gathering")
        p.offer("runner", "maker", "Keep a supply while walking", kind="natural", course="supply")
        p.resolve("runner", "success", Demonstration(
            "The maker lights a wick on the move and retains a charge", "Refined sunlight",
            "independent", "Can gather and keep a reserve"), changes="One charge left",
            witnesses=("child",))
        self.assertEqual(p.get("maker").rank, 3)
        self.assertFalse(c.known("child"))
        reread = Chronicle.loads(c.dumps())
        self.assertEqual(reread.reserves.get("maker", "light").amount, 1)

    def test_prepared_effort_can_succeed_without_an_arbitrary_wait(self):
        c = long_night()
        p, t = c.progression, c.training
        self.assertEqual(t.get("bells").fraction, Fraction(3, 4))
        self.assertEqual(c.longevity.forecast("founder").remaining, 18)
        self.assertFalse(c.social.agreed(p.attempt("rest").proposal))
        p.answer("rest", "founder", "accept")
        proof = Demonstration("The returns rebalanced when the waking hand let go",
                              "The pattern itself", "independent", "Self-correcting foundation")
        saved = c.dumps()
        with self.assertRaises(ValueError):
            p.resolve("rest", "success", proof, changes="Quiet", costs={"qi": 1})
        self.assertEqual(saved, c.dumps())
        t.resolve("bells", "last pair", reason="An early bell revealed an independent return")
        p.resolve("rest", "success", proof, changes="A night's rest is possible",
                  costs={"qi": 2}, witnesses=("doctor",))
        c.longevity.revise("founder", Renewal(245, loss=20), reason="Old crack remains")
        resumed = Chronicle.loads(c.dumps())
        self.assertEqual(resumed.progression.get("founder").rank, 4)
        self.assertEqual(resumed.reserves.get("founder", "qi").amount, 4)
        self.assertEqual(resumed.longevity.forecast("founder").remaining, 73)
        self.assertEqual(resumed.training.get("bells").fraction, Fraction(3, 4))

    def test_same_eruption_two_outcomes_and_a_second_ascent(self):
        saved = three_islands().dumps()
        one, two = (Chronicle.loads(saved) for _ in range(2))
        self.assertEqual(assess_core(one, coordinated=True).rank, 8)
        after = assess_core(two, coordinated=False)
        self.assertEqual((after.rank, after.highest), (7, 8))
        self.assertEqual(two.longevity.forecast("elder").remaining, Fraction(1, 2))
        self.assertEqual(two.martial.mastery("elder", "drum"), "Mastered")
        self.assertEqual(two.people.experience("elder").state, "active")
        p = two.progression
        p.influence("support", "elder", "aid", ("regulate tides",),
                    source="An allied harbour", duration=30)
        two.advance(29)
        self.assertIn("regulate tides", p.available("elder"))
        self.assertEqual(p.get("elder").rank, 7)
        two.advance(1)
        self.assertNotIn("regulate tides", p.available("elder"))
        self.assertEqual(two.people.experience("potter").active, 90)
        self.assertEqual(two.training.blockers("repair"), ("settlement",))
        p.offer("new", "elder", "Use two tidal basins instead of opening the vent")
        p.answer("new", "elder", "accept")
        result = p.resolve("new", "success", Demonstration(
            "Both basins exchange load after the borrowed ward ends",
            "A second tideway in the western basin", "independent",
            "Stable coordination of major flows"), changes="The kiln is safe",
            functions=("regulate tides",))
        self.assertEqual((result.after.rank, result.after.highest, result.after.change),
                         (8, 8, "return"))
        self.assertEqual(two.atlas.position("potter"), "basalt")
        self.assertEqual(two.training.blockers("repair"), ("settlement",))
        self.assertEqual(Chronicle.loads(two.dumps()).dumps(), two.dumps())

    def test_the_hosts_crossing_leaves_the_guest_a_real_problem(self):
        c = last_shelter()
        p = c.progression
        self.assertIsNone(c.longevity.forecast("host").remaining)
        self.assertEqual(c.preview("inside").arrival, 11)
        p.offer("beyond", "host", "Keep the inn after the last reflection",
                course="stay", kind="consequence")
        p.resolve("beyond", "success", Demonstration(
            "The shelter endured the end of the last mirror", "A relation beyond reflection",
            "independent", "The shelter persists without a reflecting surface"),
            changes="The host remains available at the old table")
        self.assertEqual(p.get("host").next_realm.name, "Heaven Thread")
        self.assertEqual(c.training.blockers("escort"), ("exit",))
        self.assertEqual(c.atlas.position("guest"), "inn")
        self.assertFalse(c.known("guest"))
