"""XXXVI. Confirm real authority, station effects and the limits of inheritance."""
from fractions import Fraction
import json
from unittest import TestCase

from living_wuxia import (Ability, Body, Chronicle, CraftLesson, Crop, Dao, Installation,
                          Interior, Legacy, Person, Place, Practice, Recipe)
from living_wuxia.cosmology import LOCAL_CLUSTER
from living_wuxia.heavens import WORKINGS
from tests.test_combat_expression import court, field
from tests.test_heavens import SEED, missing, skies


def establish(c, person, stage=9, authority=7, intent=6):
    c.paths.define("seam", Dao("Seam", "Preserve the edge of each joined part",
                                "Stitch two colours", "A spool", "Each edge must hold"))
    c.dao.establish(person, "seam", stage, authority=authority, intent=intent,
                    evidence="The winter a wound closed around the bone splinter")


def inner(rank=16):
    c = court(rank, rank)
    establish(c, "sen")
    c.add_world("loom")
    for place in ("shuttle", "weft"):
        c.atlas.add_place(place, Place("loom", place))
    c.interiors.found("loom", Interior("shuttle", "Hanging ribbons", "Returning river"),
                      founder="sen", reason="First working loom")
    return c


def workshop():
    c = Chronicle()
    c.add_world("sky")
    c.atlas.add_place("home", Place("sky", "Orchard"))
    for person in ("master", "pupil"):
        c.people.add_person(person, Person(person), Body("Human", senses=("sight",)),
                            place="home")
        c.progression.establish(person, 8, basis="Touched the far shore")
    establish(c, "master", 5, 3)
    c.estates.establish("school", "master", "home", buildings=(
        Installation("library", 1, 3), Installation("forge", 1, 3), Installation("furnace", 1, 3),
        Installation("workshop", 1, 3)))
    c.harvest.reap("reed", Crop("Iron reed", "stems", "home", "pupil", 1, 20,
                                "grower", "worker", "pupil", "No claim", "Own crop"))
    return c


def imprint(c, *, uses=None, **kw):
    c.legacies.preserve("stele", Legacy("First seam", "master", "Master weaver",
                        "Preserve a stitch", "Pupils", "Touch the line", "Clay", ("line",)),
                        place="home", uses=uses)
    c.dao_world.inscribe("thread", "master", "seam", legacy="stele", part="line",
                         evidence="Clay still bears the dividing line", **kw)


class DaoWorldTests(TestCase):
    def replay(self, c):
        data = c.dumps()
        restored = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(restored.dumps(), data)
        return restored

    def test_realm_host_and_scope_limit_laws(self):
        for rank in range(1, 21):
            with self.subTest(rank=rank):
                c = inner(rank)
                for name, threshold in (("inner", 10), ("world", 16)):
                    args = ("deed/" + name, "sen", "seam", name)
                    kw = dict(scope=name, evidence="A red edge", place="shuttle")
                    if rank < threshold:
                        with self.assertRaises(ValueError):
                            c.dao_world.enact(*args, **kw)
                        continue
                    c.dao_world.enact(*args, **kw)
                    self.assertFalse(missing(c, "shuttle", name))
                    self.assertEqual(missing(c, "weft", name), () if name == "world" else (name,))
                c.interiors.release("loom", support="The second loom", reason="Withdraw")
                self.assertEqual(missing(self.replay(c), "shuttle", "inner", "world"),
                                 ("inner", "world"))

    def test_paid_domain_personal_authority_and_loss_of_anchors(self):
        c = inner()
        field(c, "sen", "guard", "gate", ("spool",))
        c.dao_world.enact("tie", "sen", "seam", "bind", scope="domain", working="live/gate",
                          evidence="The gate binds two banks")
        c.arts.define("grip", Ability("Hold", "School", "guard", "Wrist", "Bind", "Qi", "Beat",
                                      "Turn", "Tighten", laws=("bind",)))
        c.arts.learn("su", "grip", evidence="Practice")
        self.assertTrue(c.arts.assess("grip", "su").possible)
        self.assertFalse(c.dao_world.supports("su", "seam", "bind"))
        self.assertTrue(c.dao_world.supports("sen", "seam", "bind"))
        c.progression.influence("tear", "sen", "seal", ("authority",), source="Knot")
        self.assertFalse(c.arts.assess("grip", "su").possible)
        c.progression.end("tear", reason="Pulled free")
        c = self.replay(c)
        self.assertTrue(c.dao_world.active("tie"))
        c.expressions.sever("live/gate", "spool", evidence="Cracked")
        self.assertFalse(self.replay(c).arts.assess("grip", "su").possible)

    def test_cross_system_law_needs_both_sites(self):
        for scope, rank, law in (("essence", 17, "bind"), ("sovereign", 18, "suture")):
            c = inner(rank)
            field(c, "sen", "guard", "gate", ("spool",))
            c.dao_world.enact("root", "sen", "seam", "bind", scope="inner", place="shuttle",
                              evidence="Threads hold both sides")
            kw = dict(scope=scope, working="live/gate", source="root", evidence="Bridge")
            with self.assertRaises(ValueError):
                c.dao_world.enact("swap", "sen", "seam", "bind" if rank == 18 else "suture", **kw)
            c.dao_world.enact("cross", "sen", "seam", law, **kw)
            self.assertFalse(missing(c, "bank", law))
            c.dao_world.end("root", reason="The cloth is sold")
            self.assertEqual(missing(self.replay(c), "bank", law), (law,))

    def test_authority_bound_art_loses_support_under_suppression_then_recovers(self):
        c = inner()
        field(c, "sen", "guard", "gate", ("spool",))
        c.dao_world.enact("tie", "sen", "seam", "bind", scope="domain", working="live/gate",
                          evidence="Hold the banks apart")
        c.dao.establish("su", "seam", 7, authority=5, evidence="A rival stitch")
        c.arts.define("stitch", Ability("Stitch", "Loom", "guard", "Skin", "Join", "Qi", "Beat",
                                        "Cut", "Stretch", path="seam"))
        for who in ("sen", "su"):
            c.arts.learn(who, "stitch", evidence="Thread")
        c.dao.bind("stitch", "seam", evidence="The original seam", law="bind")
        self.assertTrue(c.arts.assess("stitch", "sen").possible)
        self.assertFalse(c.arts.assess("stitch", "su").possible)
        c.arts.define("cut", Ability("Cut", "Loom", "strike", "Skin", "Part", "Qi", "Beat",
                                     "Knot", "Sever", path="seam"))
        c.arts.learn("su", "cut", evidence="Knotted thread")
        c.arts.invoke("tear", "cut", "su", target="sen", result="Opened the knot", duration=1)
        c.dao.suppress("tear", "sen", "seam", 4, evidence="Loosened stitch")
        c = self.replay(c)
        self.assertFalse(c.arts.assess("stitch", "sen").possible)
        self.assertEqual(missing(c, "bank", "bind"), ("bind",))
        c.advance(1)
        self.assertTrue(self.replay(c).arts.assess("stitch", "sen").possible)

    def test_thirty_realms_keep_the_existing_prices_clocks_and_addresses(self):
        cases = {"thread": ("port", {}), "weave": ("port", {"anchors": ("isle",)}),
                 "axis": ("sun", {"anchors": ("isle",)}), "exception": ("sun", {}),
                 "translate": ("ash", {"result": "dew"}), "cycle": ("ash", {}),
                 "relay": ("far", {})}
        for op, (rank, _) in WORKINGS.items():
            with self.subTest(op=op):
                c = skies(rank, tracked=True)
                establish(c, "lin", 12, 9)
                args = (op, "lin", "seam")
                before = c.reserves.get("lin", "qi").amount
                if op in cases:
                    destination, options = cases[op]
                    law = "wind" if op == "exception" else "rain"
                    price = c.heavens.price("lin", op, duration=10, anchors=options.get("anchors", ()))
                    row = c.dao_world.project(*args, op, destination, law, duration=10,
                                              evidence="An echo", **options)
                    self.assertTrue(c.dao_world.active(op))
                    self.assertEqual(missing(c, destination, row.result), (law,) if op == "exception" else ())
                    c.dao.revise("lin", "seam", authority=0, evidence="No remaining command")
                    self.assertEqual(self.replay(c).heavens.active(op), op == "cycle")
                elif op == "current":
                    price = Fraction(1, 3)
                    c.dao_world.current(*args, "yu", qi=price, evidence="Measured wave")
                    self.assertEqual(c.reserves.get("yu", "qi").amount, 2 + price)
                else:
                    price = c.heavens.price("lin", op)
                    c.dao_world.originate(*args, "ember", SEED, law="fire", evidence="First spark",
                                          cluster=LOCAL_CLUSTER if op == "birth" else None)
                    self.assertEqual(c.cosmos.ancestors("ember"), () if op == "birth" else ("home",))
                self.assertEqual(self.replay(c).reserves.get("lin", "qi").amount, before - price)

    def test_tampered_projection_short_payment_and_inadequate_depth(self):
        c = skies(21, tracked=True)
        establish(c, "lin", 10, 8)
        c.dao_world.project("arc", "lin", "seam", "thread", "port", "rain",
                            duration=1, evidence="Bound skies")
        data = json.loads(c.dumps())
        data["events"][-1][-1][6] = "1"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        c = skies(30, tracked=True)
        establish(c, "lin", 11, 9)
        prior = c.dumps()
        with self.assertRaises(ValueError):
            c.dao_world.originate("arc", "lin", "seam", "ember", SEED, law="fire",
                                  cluster=LOCAL_CLUSTER, evidence="Incomplete cycle")
        self.assertEqual(c.dumps(), prior)

    def test_legacy_checks_permission_location_finite_uses_and_no_free_mastery(self):
        c = workshop()
        imprint(c, uses=1)
        def study():
            return c.dao_world.study("thread", "pupil", observation="A double stitch",
                                     meaning="Leave the red edge untied")
        with self.assertRaises(ValueError):
            study()
        c.legacies.access("stele", "pupil", "line", granted=True, reason="Admitted")
        self.assertEqual(study().finding, "clue")
        with self.assertRaises(ValueError):
            study()
        self.assertEqual(c.dao.stage("pupil", "seam"), 0)
        self.assertEqual(len(self.replay(c).paths.history("pupil", "seam")), 1)
        c.professions.record("turn", "pupil", CraftLesson("Dyeing", "independent", "Blue edge",
                              "Stiff brush", "Purple thread", "Water temperature"))
        c.dao_world.reflect("turn", "seam", meaning="Two dyes met in the thread")
        with self.assertRaises(ValueError):
            c.dao_world.reflect("turn", "seam", meaning="Same result")
        self.assertEqual(self.replay(c).paths.history("pupil", "seam")[-1].observation, "Purple thread")

    def test_school_trace_changes_real_yield_and_needs_live_access(self):
        c = workshop()
        c.dao.establish("pupil", "seam", 3, evidence="Half a lifetime of weaving")
        imprint(c, estate="school", bench="furnace")
        def begin(key):
            return c.fabrication.begin(key, "school", "pupil",
                    Recipe("pill", "Pearl", "Stitch bone", dao="seam", potency=3),
                    inputs={"reed": 5}, skill=1, evidence="Keep heat from the marrow")
        first = begin("plain")
        c.advance(first.duration)
        self.assertEqual(c.fabrication.finish("plain").quality, 2)
        c.legacies.access("stele", "pupil", "line", granted=True, reason="Admitted")
        batch = begin("good")
        self.assertEqual((first.yield_count, batch.yield_count), (4, 5))
        c.advance(batch.duration)
        c.legacies.access("stele", "pupil", "line", granted=False, reason="In arrears")
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.fabrication.finish("good")
        self.assertEqual(before, c.dumps())
        c.legacies.access("stele", "pupil", "line", granted=True, reason="Dues paid")
        self.assertEqual(c.fabrication.finish("good").potency, 3)
        c.legacies.lose("stele", "line", reason="Quarrying")
        self.assertEqual(begin("lost").dao_bonus, 1)
        self.assertEqual(self.replay(c).creation.batch("good").remaining, 5)

    def test_dao_manual_links_learning_to_the_finished_copy(self):
        c = workshop()
        c.dao.establish("pupil", "seam", 3, evidence="Saw a cloud separate")
        job = c.fabrication.begin("page", "school", "pupil",
                  Recipe("manual", "Two colours", "Stitch", dao="seam"),
                  inputs={"reed": 1}, skill=4, evidence="The crossing of the weft")
        c.advance(job.duration)
        c.fabrication.finish("page")
        self.assertEqual(c.arts.ability("page").path, "seam")
        lesson = c.fabrication.study("read", "page", "pupil", observation="Red before black",
                                     meaning="The upper edge binds")
        c = self.replay(c)
        self.assertEqual(c.paths.history("pupil", "seam")[-1].finding, "clue")
        self.assertEqual(c.dao.stage("pupil", "seam"), 3)
        c.advance(lesson.duration)
        c.fabrication.demonstrate("read", evidence="A new knot", succeeded=True)
        self.assertIn("page", self.replay(c).arts.repertoire("pupil"))

    def test_impaired_dao_organ_affects_qualified_work_tools_medicine_and_perception(self):
        c = workshop()
        c.dao.establish("pupil", "seam", 4, evidence="Sensed buried stitches")
        c.dao.develop("pupil", "seam", "Needle fingers", kind="embodiment", degree=3,
                      effect="Tracks a hidden thread", evidence="Clean seam",
                      trait="fine touch", sense="tension")
        c.people.set_practice("pupil", "Needling", Practice(True, required_traits=("fine touch",)),
                              reason="Medical school")
        imprint(c)
        c.legacies.access("stele", "pupil", "line", granted=True, reason="Admitted")
        c.dao_world.study("thread", "pupil", observation="Tremor", meaning="Crossing", sense="tension")
        for key in ("pill", "tool"):
            recipe = Recipe(key, "Needle", "Closing skin", dao="seam",
                            traits=("fine touch",), skill="Needling")
            c.advance(c.fabrication.begin(key, "school", "pupil", recipe, inputs={"reed": 1},
                                          skill=4, evidence="Old suture").duration)
            c.fabrication.finish(key)
        self.assertFalse(c.creation.concerns("pill", "pupil"))
        c.fabrication.use("tool", "pupil", "practise", target="Sleeve", result="Mended")
        c.dao.disable("pupil", "seam", "Needle fingers", evidence="Finger burned")
        c = self.replay(c)
        self.assertEqual(c.creation.concerns("pill", "pupil"), ("missing fine touch",))
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.fabrication.factor("tool", "pupil", "practise")
        with self.assertRaises(ValueError):
            c.dao_world.study("thread", "pupil", observation="Tremor", meaning="Crossing",
                              sense="tension")
        with self.assertRaises(ValueError):
            c.fabrication.begin("next", "school", "pupil", recipe, inputs={"reed": 1},
                                skill=4, evidence="Try again")
        self.assertEqual(before, c.dumps())
