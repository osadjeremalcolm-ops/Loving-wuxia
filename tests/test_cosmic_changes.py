"""Changes to a sky must reach the same travellers, workings and discoveries."""

from dataclasses import replace
import json
import unittest

from living_wuxia import (LOCAL_CLUSTER, Ability, Body, Chronicle, Discovery, Gate, Habitat,
                          Interior, Passage, Person, Place, WorldProfile)


def art(**requirements):
    return Ability("Dew", "Orchard", "Tap", "Fruit", "Catch one drop", "A breath",
                   "Sustained", "Dry wind", "A second drop", **requirements)


class ChangedSkyTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        for key, rate in (("sky", 1), ("fruit", 3), ("cell", 2)):
            c.add_world(key, rate)
            c.atlas.add_place(key, Place(key, key))
        c.people.add_person("li", Person("Li"), Body("human"), place="sky")
        c.cosmos.reed_sky("sky")
        c.interiors.found("fruit", Interior("fruit", "Skin", "Li's breath"),
                          founder="li", reason="First fruit")
        self.fruit = WorldProfile("Fruit", "Inner World", "Spring sap")
        c.cosmos.chart("fruit", self.fruit, parent="sky", reason="Grown at home")
        self.cell = WorldProfile("Cell", "Fold", "Shade")
        c.cosmos.chart("cell", self.cell, parent="fruit", reason="Under the leaf")

    def test_release_and_a_new_address_are_separate(self):
        c = self.c
        self.assertEqual(c.cosmos.report().subsidiary, ("cell", "fruit"))
        raw = c.dumps()
        with self.assertRaises(ValueError):
            c.cosmos.revise("fruit", self.fruit, cluster=LOCAL_CLUSTER, reason="Only a wish")
        self.assertEqual(raw, c.dumps())
        c.advance(4)
        c.interiors.release("fruit", support="Orchard", reason="Li leaves")
        self.assertEqual(c.cosmos.report().independent, ("sky",))
        c.cosmos.revise("fruit", self.fruit, cluster=LOCAL_CLUSTER, reason="First separate spring")
        c = Chronicle.loads(c.dumps())
        r = c.cosmos.report()
        self.assertEqual((r.independent, r.subsidiary), (("fruit", "sky"), ("cell",)))
        self.assertEqual((r.when, r.estimate), (4, 3000))
        self.assertEqual(c.cosmos.get("fruit").local, 12)
        self.assertEqual(c.interiors.get("fruit").founder, "li")
        self.assertEqual(c.cosmos.crossings("sky", "fruit", mode="body"), ())
        self.assertEqual(c.reading("cell"), 8)

    def test_cultivation_and_discovery_obey_local_law_after_crossing(self):
        c = self.c
        law = ("Return of a Pulse",)
        c.arts.define("tap", art(laws=law))
        c.arts.learn("li", "tap", evidence="Dew on the thumb")
        c.discoveries.record("dew", Discovery("Dew", "sky", "li", "Wet blossoms", "Tap", laws=law))
        self.assertTrue(c.arts.assess("tap", "li").possible)
        self.assertTrue(c.discoveries.assess("dew", "sky").possible)
        c.link("bridge", Passage("sky", "fruit"))
        c.gates.open("bridge", Gate("sky", "fruit", ("body",)), reason="Seed splits")
        c.gates.cross("bridge", "li", anchor="Branch", exit_plan="Call home", reason="Test dew")
        raw = c.dumps()
        self.assertEqual(c.arts.assess("tap", "li").missing, law)
        self.assertEqual(c.discoveries.assess("dew", "fruit").missing_laws, law)
        with self.assertRaises(ValueError):
            c.arts.invoke("fail", "tap", "li", target="bud", result="Dew")
        self.assertEqual(c.dumps(), raw)
        c.interiors.habitat("fruit", Habitat(laws=law), reason="A resonant bowl at the landing")
        self.assertTrue(c.arts.assess("tap", "li").possible)
        c.atlas.add_place("tip", Place("fruit", "Leaf tip"))
        self.assertFalse(c.discoveries.assess("dew", "tip").possible)
        c.cosmos.revise("fruit", replace(self.fruit, laws=law), parent="sky",
                        reason="All the trees now keep the pulse")
        self.assertTrue(Chronicle.loads(c.dumps()).discoveries.assess("dew", "tip").possible)
        self.assertFalse(c.discoveries.assess("dew", "cell").possible)

    def test_an_intervening_realm_matters_even_with_unrelated_clocks(self):
        c = self.c
        c.link("cut", Passage("sky", "cell"))
        with self.assertRaises(ValueError):
            c.gates.open("cut", Gate("sky", "cell", ("body",)), reason="No independent road")
        c.gates.open("cut", Gate("sky", "cell", ("body",), bypass="Hollow seed"),
                     reason="The rind has a hole")
        self.assertEqual(c.cosmos.crossings("sky", "cell", mode="body"), (("cut", (0, 0)),))
        self.assertFalse(c.cosmos.crossings("cell", "sky", mode="body"))

    def test_repair_does_not_recast_a_severed_working(self):
        c = self.c
        c.link("stem", Passage("cell", "sky"))
        c.gates.open("stem", Gate("cell", "sky", ("power",), bypass="Silver filament"),
                     reason="Tap the fold")
        c.arts.define("sap", art(conduit="stem"))
        c.arts.learn("li", "sap", evidence="One drop")
        c.arts.invoke("flow", "sap", "li", target="bud", result="A cool sheen")
        c.advance(2)
        c.interiors.destroy("fruit", survivors=(), losses=("Rind",), effects=("No shade",),
                            reason="Rot")
        self.assertFalse(c.arts.active("flow"))
        self.assertFalse(c.gates.preview("stem", "power"))
        self.assertFalse(c.cosmos.report().subsidiary)
        self.assertTrue(c.interiors.active("cell"))
        c.advance(10)
        c.cosmos.revise("cell", self.cell, parent="sky", reason="A new leaf")
        c = Chronicle.loads(c.dumps())
        self.assertTrue(c.gates.preview("stem", "power"))
        self.assertFalse(c.arts.active("flow"))
        self.assertEqual(c.arts.get("flow").ended, 2)
        self.assertEqual(c.cosmos.report().subsidiary, ("cell",))
        self.assertEqual(c.reading("cell"), 24)
        self.assertEqual(c.cosmos.get("fruit").profile.name, "Fruit")
        with self.assertRaises(ValueError):
            c.cosmos.revise("fruit", self.fruit, parent="sky", reason="Same key again")

    def test_replaying_a_cycle_or_missing_address_fails(self):
        data = json.loads(self.c.dumps())
        event = data["events"][-1]
        for parent in ("cell", None, "unknown"):
            event[-2] = parent
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
