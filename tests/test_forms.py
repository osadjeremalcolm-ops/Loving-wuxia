"""IX.6. Local time, changing capabilities, the continuity of a person and their vessels."""

from dataclasses import replace
from fractions import Fraction as F
import json
import unittest

from living_wuxia import Body, Chronicle, Gate, Habitat, Passage, Person, Place, Reserve
from living_wuxia.forms import Shape, Vessel


class FormsTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("land")
        c.add_world("lake", F(3, 2), parent="land")
        c.atlas.add_place("roof", Place("land", "Palace roof"))
        c.atlas.add_place("basin", Place("lake", "Broad basin"))
        c.atlas.add_place("vault", Place("lake", "Locked shrine"))
        self.human = Body("Human", senses=("sight", "hearing"), traits=("hands",),
                          conditions=("bruised cheek",))
        c.people.add_person("lady", Person("Yuan"), self.human, place="roof")
        c.people.add_person("guest", Person("Dong"), self.human, place="roof")
        c.reserves.set("lady", "mist", Reserve(6, 6, 2), reason="A full jar")
        c.people.direct("lady", "A hand on the parapet")
        c.interiors.habitat("roof", Habitat(("space",)), reason="A clear roof")
        c.interiors.habitat("basin", Habitat(("water",)), reason="A full basin")
        self.shape = Shape("Flying Carp", Body("Carp", senses=("current",),
                           conditions=("gills drying",)), "A bronze scale", "Belt left behind",
                           "Find water", needs=["space"], return_needs=["water"], return_after=3)
        self.vessel = Vessel(Body("Mirror", senses=("light",)), "Sand", "A silver cord",
                             "Repeat a name", "A single name", message="Yuan")
        self.payment = dict(duration=F(1, 2), costs={"mist": 2}, reason="Use the jar")

    def rejected(self, fn, *args, **kwargs):
        c = self.c
        before = (c.dumps(), c.now, c.reserves.history("lady", "mist"),
                  c.people.body_history("lady"), c.people.mind("lady"))
        with self.assertRaises((ValueError, TypeError, KeyError)):
            fn(*args, **kwargs)
        self.assertEqual(before, (c.dumps(), c.now, c.reserves.history("lady", "mist"),
                                 c.people.body_history("lady"), c.people.mind("lady")))

    def test_conditions_and_recovery_follow_the_changed_body_across_worlds(self):
        c = self.c
        f, p = c.forms, c.people
        c.longevity.register("lady", 62, reason="House record")
        item = f.assume("lady", self.shape, **self.payment)
        self.assertEqual(item.when, F(1, 2))
        self.assertEqual(item.before, self.human)
        self.assertEqual(p.body("lady").conditions, ("bruised cheek", "gills drying"))
        self.assertIsNone(p.mind("lady").attachment("lady").hold)
        c.link("in", Passage("land", "lake", transit_duration=1))
        c.gates.open("in", Gate("roof", "basin", ("body",)), reason="A reflective tile")
        c.gates.cross("in", "lady", anchor="Tile", exit_plan="Reach the pier", reason="Dive")
        self.assertEqual(f.elapsed("lady"), 1)
        c.advance(1)
        self.assertEqual(f.elapsed("lady"), F(5, 2))
        self.rejected(f.restore, "lady", **self.payment)
        c.change_rate("lake", 2, "Rising tide")
        c.advance(F(1, 4))
        self.assertEqual(f.elapsed("lady"), 3)
        p.change_form("lady", replace(p.body("lady"), conditions=("gills drying", "cut fin")),
                      reason="The bruise heals. A hook cuts the fin.")
        restored = f.restore("lady", hold="Holding the hook", **self.payment)
        self.assertEqual(restored.when, 3)
        self.assertEqual(restored.after, replace(self.human, conditions=("cut fin",)))
        self.assertEqual(p.mind("lady").attachment("lady").hold, "Holding the hook")
        self.assertEqual(c.reserves.get("lady", "mist").amount, 2)
        self.assertEqual(c.longevity.exposure("lady").elapsed, 4)
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(copy.forms.history("lady"), (item, restored))
        self.assertEqual(copy.people.body_history("lady"), p.body_history("lady"))
        self.assertEqual(copy.dumps(), c.dumps())
        self.rejected(f.restore, "lady", **self.payment)

    def test_nested_shape_pauses_the_outer_return_and_expires_only_its_own_traits(self):
        c = self.c
        c.forms.assume("lady", self.shape, **self.payment)
        c.advance(1)
        shell = Shape("Shell", Body("Shell", conditions=("gills drying", "heavy")),
                      "Pearl", "Empty", "Split open")
        c.forms.assume("lady", shell, **self.payment)
        c.advance(10)
        self.assertEqual(c.forms.elapsed("lady"), 10)
        c = Chronicle.loads(c.dumps())
        c.forms.restore("lady", **self.payment)
        self.assertEqual(c.forms.elapsed("lady"), F(3, 2))
        self.assertEqual(c.people.body("lady").conditions, ("bruised cheek", "gills drying"))
        self.assertEqual(c.reserves.get("lady", "mist").amount, 0)
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_failed_entry_return_and_cost_checks_are_atomic(self):
        c = self.c
        f = c.forms
        for bad in (dict(duration=-1), dict(costs={"mist": 3}), dict(hold=""),
                    dict(forced=1), dict(reason="  "), dict(costs={"mist": 2, "dew": 1})):
            self.rejected(f.assume, "lady", self.shape, **(self.payment | bad))
        self.rejected(f.assume, "lady", replace(self.shape, needs=["moon"]), **self.payment)
        c.people.attend("lady", ())
        self.rejected(f.assume, "lady", self.shape, **self.payment)
        c.people.set_state("lady", "dormant", reason="Sleeping under a bell")
        f.assume("lady", self.shape, forced=True, **self.payment)
        c.advance(3)
        self.rejected(f.restore, "lady", forced=True, **self.payment)
        c.interiors.habitat("roof", Habitat(("water",)), reason="A bowl of rain")
        self.rejected(f.restore, "lady", **self.payment)
        f.restore("lady", forced=True, **self.payment)
        self.assertEqual(c.people.experience("lady").state, "dormant")
        c.people.set_state("lady", "ended", reason="Death")
        self.rejected(f.assume, "lady", replace(self.shape, needs=()), forced=True, **self.payment)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_vessel_receives_no_free_focus_or_reserves(self):
        c = self.c
        f, p = c.forms, c.people
        for wrong in (dict(passive=1), dict(duration=-1), dict(costs={"mist": 3})):
            self.rejected(f.embody, "lady", "glass", self.vessel, **(self.payment | wrong))
        self.rejected(f.embody, "lady", "guest", self.vessel, **self.payment)
        c.atlas.locate("silver", "vault", reason="The second mirror was locked away.")
        self.rejected(f.embody, "lady", "silver", self.vessel, **self.payment)
        item = f.embody("lady", "glass", self.vessel, **self.payment)
        self.assertEqual(item.creator, "lady")
        self.assertEqual(p.body_history("glass")[0].when, F(1, 2))
        self.assertEqual(c.atlas.position("glass"), "roof")
        self.assertEqual(p.mind("lady").focus, ("lady",))
        self.assertFalse(p.mind("lady").can_sense("glass"))
        self.assertEqual(p.present("roof"), {"lady", "guest"})
        self.rejected(p.attend, "lady", ("lady", "glass"))
        self.rejected(f.embody, "lady", "glass", self.vessel, **self.payment)
        self.rejected(f.assume, "glass", self.shape, **self.payment)
        p.attend("lady", ("glass",))
        self.rejected(f.assume, "glass", self.shape, **self.payment)
        f.assume("glass", self.shape, duration=0, costs={}, reason="The mirror is a carp.")
        p.lose_body("glass", reason="Shattered")
        c.advance(100)
        self.rejected(f.restore, "glass", duration=0, costs={}, reason="Return", forced=True)
        self.rejected(f.embody, "lady", "glass", self.vessel, **self.payment)
        self.assertEqual(f.vessel("glass"), item)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_automatic_message_needs_one_present_able_receiver(self):
        c = self.c
        f = c.forms
        f.embody("lady", "glass", self.vessel, **self.payment)
        args = dict(sense="hearing", subject="name", source="A mirror")
        c.people.link("glass", False, reason="The thread breaks")
        self.rejected(f.deliver, "glass", "guest", **(args | {"sense": "smell"}))
        c.atlas.locate("guest", "vault", reason="A separate crossing")
        self.rejected(f.deliver, "glass", "guest", **args)
        c.atlas.locate("guest", "roof", reason="Returned")
        f.deliver("glass", "guest", **args)
        self.assertEqual(c.known("guest")[0].statement, "Yuan")
        self.assertFalse(c.known("lady"))
        self.rejected(f.deliver, "glass", "guest", **args)
        raw = json.loads(c.dumps())
        raw["events"].append(raw["events"][-1])
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(raw))
        self.assertEqual(Chronicle.loads(c.dumps()).forms.vessel("glass"), f.vessel("glass"))

    def test_innate_essence_and_replay(self):
        c = self.c
        c.reserves.set("lady", "years", Reserve(8, 8, 1, innate=True), reason="Last eight years")
        args = dict(duration=0, costs={"years": 1}, reason="Guard the pond")
        self.rejected(c.forms.assume, "lady", self.shape, **args)
        c.forms.assume("lady", self.shape, **args, consequence="The final scale turns white.")
        self.assertEqual(c.reserves.history("lady", "years")[-1].consequence,
                         "The final scale turns white.")
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
        raw = json.loads(c.dumps())
        raw["events"][-1][5]["years"] = "2"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(raw))
