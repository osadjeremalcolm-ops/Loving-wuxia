"""Physical crossings, exact windows, limited testimony and journal integrity."""

from fractions import Fraction as F
import json
import unittest

from living_wuxia import Body, Chronicle, Gate, Interior, Passage, Person, Place


class GateTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sea", reading=5)
        c.add_world("isle", 2, parent="sea", reading=11)
        c.add_world("cave", 3, parent="isle")
        for key, world in (("sail", "sea"), ("bank", "isle"), ("x", "isle"), ("pit", "cave")):
            c.atlas.add_place(key, Place(world, key))
        for key, place in (("guest", "sail"), ("keeper", "bank"), ("neighbor", "x")):
            c.people.add_person(key, Person(key), Body("human", senses=("sight",)), place=place)
        c.interiors.found("isle", Interior("bank", "Green rim", "Mud"), founder="guest",
                          reason="A miniature coast")
        c.link("in", Passage("sea", "isle", first_opening=F(1, 2), period=5,
                             opening_duration=2, transit_duration=F(3, 4)))
        self.g = c.gates
        self.g.open("in", Gate("sail", "bank", ["signal", "cargo", "body"], 3, unit="jar"),
                    reason="A narrow ring")

    def reject(self, fn, *args, **kwargs):
        before = self.c.dumps(), self.c.now, self.g.history("in")
        with self.assertRaises((ValueError, TypeError, KeyError)):
            fn(*args, **kwargs)
        self.assertEqual(before, (self.c.dumps(), self.c.now, self.g.history("in")))

    def test_capacity_shared_across_modes_and_reopening_does_not_reset_it(self):
        g, c = self.g, self.c
        self.assertEqual(g.preview("in", "cargo", 2, unit="jar"), (F(1, 2), F(5, 4)))
        self.assertIsNone(g.preview("in", "cargo", 4, unit="jar"))
        self.assertIsNone(g.preview("in", "cargo", 2, unit="basket"))
        self.reject(g.transfer, "in", 2, cargo="oil", unit="jar", reason="Too early")
        c.advance(F(1, 2))
        g.transfer("in", 2, cargo="oil", unit="jar", reason="For the lamps")
        g.close("in", reason="Sudden fog")
        self.assertIsNone(g.preview("in", "signal"))
        g.reopen("in", reason="Fog passed")
        self.assertEqual(g.preview("in", "cargo", 2, unit="jar").entry, F(11, 2))
        g.send("in", "guest", "keeper", "Two red lights", subject="lamps", source="rim",
               sense="sight")
        self.assertEqual(c.now, 2)
        self.assertEqual(g.preview("in", "body").entry, F(11, 2))
        self.assertEqual(c.preview("in").entry, 2)
        self.reject(g.cross, "in", "guest", anchor="Sail", exit_plan="Await ferry", reason="Full")
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(copy.gates.history("in"), g.history("in"))
        self.assertEqual(copy.gates.changes("in"), g.changes("in"))
        self.assertEqual(copy.dumps(), c.dumps())
        self.assertEqual(copy.gates.preview("in", "body").entry, F(11, 2))
        self.assertEqual(copy.known("keeper")[0].received, 2)
        self.assertFalse(copy.known("neighbor"))

    def test_transfer_after_close_ages_the_right_body_and_happens_once(self):
        c, g = self.c, self.g
        c.longevity.register("guest", 18, reason="Ferry roll")
        c.advance(F(9, 4))
        for anchor, plan in (("", "Raft"), ("Pin", "")):
            self.reject(g.cross, "in", "guest", anchor=anchor, exit_plan=plan, reason="Enter")
        self.assertEqual(g.cross("in", "guest", anchor="Pin", exit_plan="Raft",
                                 reason="Look for a pilot"), (F(9, 4), 3))
        self.assertEqual(c.atlas.position("guest"), "bank")
        entry, = g.history("in")
        self.assertEqual((entry.departed_local, entry.arrived_local), (F(29, 4), 17))
        self.assertEqual((entry.anchor, entry.exit_plan), ("Pin", "Raft"))
        self.assertEqual(g.preview("in", "body").entry, F(11, 2))
        c.advance(4)
        self.assertEqual(c.people.experience("guest").elapsed, 11)
        self.assertEqual(c.longevity.exposure("guest").elapsed, 11)
        self.reject(g.cross, "in", "guest", anchor="Pin", exit_plan="Raft", reason="Wrong side")
        other = Chronicle.loads(c.dumps())
        self.assertEqual(other.now, 7)
        self.assertEqual(other.atlas.position("guest"), "bank")
        self.assertEqual(other.longevity.exposure("guest").elapsed, 11)

    def test_senses_never_confer_control_and_the_source_carries_no_private_fact(self):
        g, c = self.g, self.c
        c.advance(1)
        c.establish("sky", "The seventh seal broke.")
        c.people.attach("neighbor", "glass", Body("image", senses=("sight",)), place="bank",
                        reason="A faint reflection")
        args = dict(subject="sky", source="A flash", sense="sight")
        self.reject(g.send, "in", "guest", "neighbor", "Gold", **args)
        self.reject(g.send, "in", "guest", "glass", "Gold", **args)
        c.people.attend("neighbor", ("glass",))
        self.reject(g.send, "in", "guest", "glass", "Gold", **dict(args, sense="hearing"))
        self.reject(g.send, "in", "guest", "glass", "Gold", **args, mode="dream")
        c.people.attend("guest", ())
        self.reject(g.send, "in", "guest", "glass", "Gold", **args)
        c.people.attend("guest", ("guest",))
        g.send("in", "guest", "glass", "Gold", **args)
        self.assertEqual([a.statement for a in c.known("neighbor")], ["Gold"])
        c.people.link("glass", False, reason="Turned to sand")
        self.reject(g.send, "in", "guest", "glass", "Silver", **args)
        self.assertFalse(c.known("keeper"))
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_nested_clocks_require_an_explained_shortcut_in_either_direction(self):
        c, g = self.c, self.g
        self.assertEqual(c.ratio("sea", "cave"), 6)
        for key, a, b, x, y in (("scar", "cave", "sea", "pit", "sail"),
                               ("echo", "sea", "cave", "sail", "pit")):
            c.link(key, Passage(a, b, opening_duration=1))
            self.reject(g.open, key, Gate(x, y, ("injury",)), reason="Proximity")
            g.open(key, Gate(x, y, ("injury",), capacity=1, bypass="The same pierced nail"),
                   reason="The nail threads the two supports")
            self.reject(g.conduct, key, "power", 1, effect="Warmth", reason="Wrong link")
            g.conduct(key, "injury", 1, effect="A hairline crack", reason="Frost in the nail")
            self.assertIsNone(g.preview(key, "injury"))
        self.assertEqual(c.people.body("guest").conditions, ())
        self.assertFalse(c.known("guest"))
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_irreversible_loss_closes_the_endpoints(self):
        c, g = self.c, self.g
        c.link("out", Passage("isle", "sea"))
        g.open("out", Gate("bank", "sail", ("body",)), reason="Escape")
        for body in ("keeper", "neighbor"):
            c.people.set_state(body, "ended", reason="Lost with the isle")
        c.interiors.destroy("isle", survivors=(), losses=("Both residents",),
                            effects=("An empty pocket",), reason="Sea breach")
        self.assertIsNone(g.preview("in", "body"))
        self.assertIsNone(g.preview("out", "body"))
        self.reject(c.atlas.locate, "guest", "bank", reason="No ground")
        g.close("in", reason="Bolt the frame")
        self.reject(g.reopen, "in", reason="A wish")
        c.link("again", Passage("sea", "isle"))
        self.reject(g.open, "again", Gate("sail", "bank", ("body",)), reason="Return")

    def test_exclusive_close_no_capacity_tricks_and_invalid_replay(self):
        c, g = self.c, self.g
        c.advance(F(5, 2))
        self.assertEqual(g.preview("in", "body").entry, F(11, 2))
        self.reject(g.preview, "in", "body", at=1)
        for count in (False, 0, -1, F(1, 2)):
            self.reject(g.preview, "in", "body", count)
        self.reject(g.open, "in", g.get("in"), reason="Reset")
        c.link("bad", Passage("sea", "isle"))
        self.reject(g.open, "bad", Gate("bank", "sail", ("cargo",)), reason="Reversed")
        c.advance(3)
        g.transfer("in", 3, cargo="oil", unit="jar", reason="Full load")
        raw = json.loads(c.dumps())
        raw["events"][-1][3] = 4
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(raw))
