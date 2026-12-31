"""Physical inheritance and resolved expressions, independent of family standing."""

from dataclasses import FrozenInstanceError, replace
from fractions import Fraction
import json
import unittest

from living_wuxia import Body, Chronicle, Community, Person, Place, Practice
from living_wuxia.gifts import Gift


DOE = Gift(
    "White Antler", "bloodline", "The doe who led the refugees over the snow pass",
    "Scent at the back of the throat", "Recognise a road a relative walked.",
    "Track a journey across old snow.", "A washed-out bridge can still smell like a road.",
    "Compare the scent with the mapkeepers' survey.", expressions=("kin-road",),
)
FURNACE = Gift(
    "Ninefold Furnace", "constitution", "Two chambers mature", "Around the central field",
    "Keep two fragrances apart.", "Bring the ingredients together in the final instant.",
    "One narrow inlet.", "Study a second route.", expressions=("first", "second"),
    traits=("central field",),
)
BONE = Gift(
    "Singing bone", "organ", "An old bell founder's family", "Collar bone",
    "Hums when the summer wind enters the street.", "Find the pitch of a bell.",
    "A noisy foundry masks the pitch.", "Listen in a silent courtyard.",
    expressions=("resonance", " remembered tune "), impressions=("remembered tune",),
    movable=True,
)
TUNE = Gift(
    "A founder's lullaby", "impression", "Heard through a borrowed bone", "Inner ear",
    "The last four notes return at dusk.", "Hum them to a child.",
    "Only the founder's point of view remains.", "Compare with the family songs.",
    expressions=("remembered tune",), permission="For a child at bedtime.",
    cost="A quiet evening.",
)
EXCHANGE = dict(permission="At the founder's request", cost="A month of recovery",
                reason="The singer accepted the founder's offer")


class GiftTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("hill")
        c.atlas.add_place("pass", Place("hill", "Snow Pass"))
        p = self.p = c.people
        p.add_community("house", Community("White Antler"), reason="Winter survey")
        for who in ("Ren", "Tan", "Yu"):
            p.add_person(who, Person(who, ancestry=("White Antler",) if who != "Yu" else ()),
                         Body("Human", traits=("central field",)), place="pass")
        self.g = c.gifts

    def test_siblings_and_adopted_mapkeeper_inherit_different_things(self):
        c, g = self.c, self.g
        c.culture.assign("house", "mapkeeper", "Yu", active=True, reason="Elected by the camp")
        g.grant("scent", "Ren", DOE, reason="Recognised a relative's trail")
        antler = replace(DOE, seat="Brow", passive="Frost branches at first cold.",
                         trained="Hold the frost.", limit="Thaws in sunlight.",
                         development="Shape the antlers.", expressions=("frost",))
        g.grant("antler", "Tan", antler, reason="First frost at the pass")
        self.assertEqual(g.expressions("Ren"), {"kin-road"})
        self.assertEqual(g.expressions("Tan"), {"frost"})
        self.assertFalse(g.expressions("Yu"))
        self.assertEqual(c.culture.circle("house", "mapkeeper"), {"Yu"})
        self.assertFalse(self.p.person("Ren").communities)
        self.assertFalse(c.known("Tan"))

    def test_dormancy_partial_development_and_same_effect_do_not_stack(self):
        g, c = self.g, self.c
        g.grant("kiln", "Ren", FURNACE, reason="Two distinct fragrances")
        sealed = replace(DOE, dormant="The pass has seen no snow for thirty winters.")
        g.grant("scent", "Ren", sealed, reason="The doe's mark is intact")
        self.assertEqual(g.expressions("Ren"), {"first", "second"})
        c.advance(Fraction(3, 2))
        g.change("kiln", replace(FURNACE, expressions=("first",)), reason="Second under repair")
        g.change("scent", DOE, reason="Snow on the road at last")
        g.grant("echo", "Ren", replace(DOE, kind="innate"), reason="Independent source")
        self.assertEqual(g.expressions("Ren"), {"first", "kin-road"})
        self.assertEqual(g.history("scent")[0].gift, sealed)
        self.assertEqual(g.history("scent")[1].when, Fraction(3, 2))
        self.assertEqual(g.get("kiln").name, "Ninefold Furnace")
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(copy.gifts.history("kiln"), g.history("kiln"))
        self.assertEqual(copy.gifts.expressions("Ren"), g.expressions("Ren"))

    def test_form_compatibility_and_body_independence(self):
        g, p = self.g, self.p
        p.attach("Ren", "mask", Body("Mask", traits=("central field",)),
                 place="pass", reason="Second vessel")
        g.grant("kiln", "Ren", FURNACE, reason="At birth")
        self.assertFalse(g.held("mask"))
        p.change_form("Ren", Body("Moth"), reason="A shorter life")
        self.assertEqual(g.held("Ren"), ("kiln",))
        self.assertFalse(g.expressions("Ren"))
        p.change_form("Ren", Body("Crane", traits=("central field",)), reason="Autumn form")
        self.assertEqual(g.expressions("Ren"), {"first", "second"})
        self.assertEqual(len(g.history("kiln")), 1)
        g.grant("bone", "mask", BONE, reason="Set into the lacquer")
        self.assertEqual(g.owner("bone"), "Ren")
        p.separate("mask", Person("Little Mask"), share_memories=False, reason="Awakened")
        self.assertEqual(g.owner("bone"), "mask")
        self.assertEqual(g.history("bone")[0].owner, "Ren")
        g.move("bone", "Tan", **EXCHANGE)
        self.assertEqual(g.history("bone")[-1].donor, "mask")
        self.assertFalse(g.held("mask"))
        self.assertEqual(Chronicle.loads(self.c.dumps()).gifts.owner("bone"), "Tan")

    def test_destroyed_vessel_retains_history_without_donating_its_contents(self):
        p, g = self.p, self.g
        p.attach("Ren", "wax", Body("Wax child"), place="pass", reason="Foundry work")
        g.grant("bone", "wax", BONE, reason="At the casting")
        p.lose_body("wax", reason="Melted")
        before = self.c.dumps()
        with self.assertRaises(KeyError):
            g.move("bone", "Tan", **EXCHANGE)
        with self.assertRaises(KeyError):
            g.copy("bone", "echo", "Tan", TUNE, **EXCHANGE)
        self.assertEqual(g.history("bone")[0].body, "wax")
        self.assertEqual(self.c.dumps(), before)
        self.assertFalse(g.held("Ren"))

    def test_bone_moves_once_without_the_composers_training_or_title(self):
        p, g, c = self.p, self.g, self.c
        p.set_practice("Ren", "composition", Practice(True), reason="Decades of work")
        c.culture.assign("house", "founder", "Ren", active=True, reason="Appointed")
        g.grant("bone", "Ren", BONE, reason="First hearing")
        c.advance(5)
        moved = g.move("bone", "Tan", **EXCHANGE)
        self.assertEqual((moved.donor, moved.owner, moved.source), ("Ren", "Tan", "bone"))
        self.assertEqual(moved.cost, EXCHANGE["cost"])
        self.assertEqual(moved.permission, EXCHANGE["permission"])
        self.assertFalse(g.expressions("Ren"))
        self.assertEqual(g.expressions("Tan"), {"resonance", "remembered tune"})
        self.assertEqual(p.specialists("composition"), {"Ren"})
        self.assertEqual(c.culture.circle("house", "founder"), {"Ren"})
        self.assertFalse(c.known("Tan"))
        with self.assertRaises(ValueError):
            g.move("bone", "Tan", **EXCHANGE)
        g.grant("replacement", "Ren", replace(BONE, expressions=("resonance",),
                impressions=()), reason="A graft from a young bell tree")
        self.assertEqual(g.expressions("Ren"), {"resonance"})
        self.assertEqual(g.held("Tan"), ("bone",))
        self.assertEqual(Chronicle.loads(c.dumps()).gifts.history("bone"), g.history("bone"))

    def test_copy_records_viewpoint_and_survives_later_move_of_original(self):
        g = self.g
        g.grant("bone", "Ren", BONE, reason="A founder's own memory")
        copy = g.copy("bone", "echo", "Tan", TUNE, **EXCHANGE)
        self.assertEqual((copy.source, copy.action, copy.donor), ("bone", "copy", "Ren"))
        self.assertEqual(g.expressions("Tan"), {"remembered tune"})
        self.assertEqual(g.get("echo").permission, TUNE.permission)
        self.assertEqual(g.get("echo").cost, TUNE.cost)
        self.assertEqual(g.holder("bone"), "Ren")
        g.move("bone", "Yu", **EXCHANGE)
        self.assertEqual(g.history("echo")[0], copy)
        self.assertEqual(g.expressions("Tan"), {"remembered tune"})
        self.assertEqual(g.expressions("Yu"), set(BONE.expressions))

    def test_copy_needs_an_accessible_source_and_grants_only_permitted_effects(self):
        g = self.g
        g.grant("bone", "Ren", BONE, reason="At birth")
        g.grant("doe", "Ren", DOE, reason="At birth")
        g.grant("sealed", "Ren", replace(BONE, dormant="In ice"), reason="Frozen")
        g.grant("masked", "Ren", replace(BONE, traits=("bell metal",)), reason="Shape changed")
        before = self.c.dumps()
        for attempt in (
            lambda: g.copy("bone", "echo", "Tan", BONE, **EXCHANGE),
            lambda: g.copy("bone", "echo", "Tan", replace(TUNE, expressions=("resonance",)),
                           **EXCHANGE),
            lambda: g.copy("bone", "echo", "Tan", replace(TUNE, expressions=()), **EXCHANGE),
            lambda: g.copy("sealed", "echo", "Tan", TUNE, **EXCHANGE),
            lambda: g.copy("masked", "echo", "Tan", TUNE, **EXCHANGE),
            lambda: g.copy("bone", "bone", "Tan", TUNE, **EXCHANGE),
            lambda: g.move("doe", "Tan", **EXCHANGE),
            lambda: g.move("bone", "Tan", **{**EXCHANGE, "cost": ""}),
            lambda: g.move("bone", "Tan", **{**EXCHANGE, "permission": " "}),
            lambda: g.change("bone", "new", reason="Invalid"),
            lambda: g.grant("bone", "Tan", BONE, reason="Duplicate key"),
            lambda: g.grant("bone2", "nobody", BONE, reason="Unknown body"),
            lambda: replace(DOE, impressions=("memory",)),
            lambda: replace(DOE, movable=1),
        ):
            with self.assertRaises((ValueError, KeyError, TypeError)):
                attempt()
            self.assertEqual(self.c.dumps(), before)
        self.assertFalse(g.held("Tan"))

    def test_replay_checks_transmission_and_freezes_original_collections(self):
        g = self.g
        active = ["remembered tune", "resonance"]
        entry = g.grant("bone", "Ren", replace(BONE, expressions=active), reason="At birth")
        active.clear()
        with self.assertRaises(FrozenInstanceError):
            entry.body = "Tan"
        self.assertEqual(set(entry.gift.expressions), set(BONE.expressions))
        g.copy("bone", "echo", "Yu", TUNE, **EXCHANGE)
        data = json.loads(self.c.dumps())
        self.assertEqual(data["format"], "lw-6")
        data["format"] = "lw-5"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        data["format"] = "lw-6"
        data["events"][-1][5]["expressions"] = ["resonance"]
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
