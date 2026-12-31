"""Travel, gates and local work must leave earlier questions to the keeper."""

import unittest

from living_wuxia import Body, Chronicle, Gate, Passage, Turning
from living_wuxia.forms import Shape
from living_wuxia.fox_stage import depart, descend, enter, fox_stage, inspect_fox
from living_wuxia.orchard_sail import orchard_sail, wait_for_company
from living_wuxia.salt_light import salt_light, stay
from living_wuxia.wickfire import hire_guest, wickfire
from living_wuxia.willow_day import one_pass, second_flag
from living_wuxia.willow_fair import borrow_blue, willow_fair
from living_wuxia.reed_quarry import evacuate, reed_quarry
from living_wuxia.six_harvests import garden


def crossing():
    c = garden()
    c.link("leaf", Passage("sky", "garden", transit_duration=5))
    c.gates.open("leaf", Gate("willowwake", "beds", ("body", "power", "voice", "cargo"),
                              capacity=2, unit="basket"), reason="A leaf held over the brook")
    return c


def visit(c):
    return c.gates.cross("leaf", "min", anchor="Willow", exit_plan="Wait for the ferry",
                         reason="Inspect the racks")


def bell(c, when):
    c.intervals.schedule("bell", Turning("garden", when, "The bank has slipped.",
                                         "Where will the workers go?"))


class Boundaries(unittest.TestCase):
    def test_each_gate_channel_and_local_work_stop_before_spending(self):
        shape = Shape("Flying Carp", Body("Carp"), "A scale", "The belt", "Find water")
        operations = (
            visit,
            lambda c: c.gates.conduct("leaf", "power", 1, effect="Raise a light",
                                      reason="Warn Lan", draw=("xu", "qi")),
            lambda c: c.gates.send("leaf", "min", "lan", "The brook is rising.",
                                   subject="brook", sense="hearing", mode="voice", source="Min"),
            lambda c: c.gates.transfer("leaf", 1, cargo="Tea", unit="basket", reason="A gift"),
            lambda c: c.forms.assume("xu", shape, duration=5, costs={"qi": 1}, reason="Swim"),
            lambda c: c.traces.search("min", "ink", method="Read the slip", senses=("sight",),
                                      examined=(), spent=5),
        )
        for i, operation in enumerate(operations):
            with self.subTest(operation=i):
                c = crossing()
                bell(c, 6)
                before = c.dumps()
                with self.assertRaisesRegex(ValueError, "intervening event"):
                    operation(c)
                self.assertEqual(c.dumps(), before)
                self.assertEqual(c.now, 0)
                self.assertEqual(c.gates.history("leaf"), ())
                self.assertEqual(c.reserves.get("xu", "qi").amount, 5)
                self.assertEqual(c.atlas.position("min"), "willowwake")
                c.advance(1)
                c.intervals.resolve("bell", "Lan leads the crew uphill.")
                operation(c)
                self.assertEqual(c.now, 6)
                self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_exact_arrival_leaves_the_decision_due_and_allows_an_immediate_answer(self):
        c = crossing()
        bell(c, 30)
        visit(c)
        self.assertEqual(c.atlas.position("min"), "beds")
        self.assertEqual(c.intervals.due(), ("bell",))
        c.traces.search("min", "bank", method="Glance downhill", senses=("sight",),
                        examined=(), spent=0)
        self.assertEqual(c.intervals.due(), ("bell",))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_only_the_delegated_activity_can_spend_its_interval(self):
        c = crossing()
        c.intervals.begin("wait", "min", 10, activity="Watch the brook", limits="Stay ashore",
                          interrupt_for="A voice from the garden")
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "current interval"):
            visit(c)
        self.assertEqual(c.dumps(), before)
        c.intervals.end("The leaf dips within reach.")
        visit(c)
        self.assertEqual(c.reading("garden"), 30)

    def test_split_party_is_checked_before_even_the_faster_group_moves(self):
        c = reed_quarry()
        start = c.reading("pit")
        c.intervals.schedule("gauge", Turning("pit", start + 15, "High water", "Who rows?"))
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "intervening event"):
            evacuate(c, climb=True)
        self.assertEqual(c.dumps(), before)
        for body in ("pilot", "aunt", "niece", "cutter"):
            self.assertEqual(c.atlas.position(body), "low")
        c.intervals.withdraw("gauge", reason="The keeper confirms the tide turned early.")
        evacuate(c, climb=True)
        self.assertEqual(c.reading("pit"), start + 20)
        self.assertEqual(c.atlas.position("niece"), "shelf")
        self.assertEqual(c.atlas.position("cutter"), "home")
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_scene_choices_cannot_overrun_an_unfinished_order(self):
        for setup, action in ((fox_stage, inspect_fox), (fox_stage, depart), (salt_light, stay),
                              (orchard_sail, wait_for_company), (willow_fair, borrow_blue),
                              (wickfire, hire_guest), (second_flag, one_pass)):
            with self.subTest(choice=action.__name__):
                c = setup()
                if action is depart:
                    enter(c)
                    descend(c)
                who = c.scenes.player()
                c.intervals.begin("watching", who, c.scenes.resume().local + 5, activity="Watch",
                                  limits="Stay here", interrupt_for="The first raindrop")
                c.scenes.pause(who, "Watching.", location="At the post")
                before = c.dumps()
                with self.assertRaisesRegex(ValueError, "current interval"):
                    action(c)
                self.assertEqual(c.dumps(), before)
