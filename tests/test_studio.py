from dataclasses import replace
from fractions import Fraction
import json
from unittest import TestCase

from living_wuxia import (Blueprint, Body, Chronicle, Crop, Dao, Design, Finish,
                          Formula, Function, Ingredient, Installation, Material,
                          Mechanism, Plan, Portion, Relic, Requirement, Reserve,
                          ShellDesign, Ware, creation_guide, grade, finish_factors)
from living_wuxia.grades import BANDS
from living_wuxia.reed_workshop import abandoned_sect, chime
from tests.test_spiritual_resources import port
from tests.test_pathcraft import method, learn


class StudioTests(TestCase):
    def setUp(self):
        c = self.c = abandoned_sect()
        self.design = Design("Dry tongue", "Lan", ("signal",), "Resonance", "Heat")
        self.spec = Blueprint(4, 1, (Requirement("head", 1, ("sound",), "Iron"),),
                              potential=8, labour=5, costs=(("stamina", 1),))
        self.metal = Material("Rings", "Light", "Snap", "head", "Tin", ("sound",))

    def reject(self, fn, *args, **kw):
        old = self.c.dumps()
        with self.assertRaises((KeyError, ValueError, TypeError)):
            fn(*args, **kw)
        self.assertEqual(self.c.dumps(), old)

    def replay(self):
        c = self.c
        copy = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(copy.dumps(), c.dumps())
        for name in ("_drafts", "_receipts", "_operations", "_history"):
            self.assertEqual(getattr(copy.studio, name), getattr(c.studio, name))
        return copy

    def test_complete_grid_and_local_prices(self):
        c = self.c
        for n in range(1, 31):
            for index in range(1, 45):
                g = creation_guide(index, n)
                self.assertEqual(g.power.index, index)
                self.assertEqual(g.power.realms, BANDS[(index-1)//4])
                self.assertEqual(g.power.division, 1+(index-1)%4)
                self.assertEqual(g.realm, n)
                self.assertGreaterEqual(g.qi, g.outlet if n != 1 else 0)
        prices = [c.economy.ask("village", "tool", grade=grade(i).major, division=grade(i).division)
                  for i in range(1, 45)]
        self.assertEqual(prices, sorted(set(prices)))
        self.assertEqual(finish_factors(5), (Fraction(13,10), Fraction(33,20), Fraction(4,5)))
        for n in (-1, 0, 45, 1.0, True):
            self.reject(grade, n)
        self.reject(creation_guide, 4, 31)
        self.reject(replace, self.spec, rarity="infinite")

    def test_preview_warning_clocks_expiry_spending_failure_and_repairs(self):
        c = self.c
        chime(c)
        s = c.studio
        self.assertEqual(c.reserves.get("yan", "stamina").amount, 19)
        snapshot = c.dumps()
        p = s.preview("listen", "yan", percent=50)
        self.assertEqual((p.output, p.cost), (15, 1))
        self.assertEqual(c.dumps(), snapshot)
        self.reject(c.creation.activate, "listen", "yan", ("chime",), target="Lan", result="free")
        self.reject(s.use, "listen", "lan", target="class", result="Took it")
        self.reject(s.use, "listen", "yan", target="class", result="Took it", percent=101)
        r = s.use("listen", "yan", target="west", result="No wind", success=False)
        self.assertEqual(r.output, 0)
        self.assertFalse(c.progression.available("yan"))
        self.assertEqual(c.creation.link("listen").charges, 2)
        self.assertEqual(c.reserves.get("yan", "stamina").amount, 17)
        s.use("listen", "yan", target="west", result="Heard a footstep", percent=50)
        self.assertIn("hear the west stair", c.progression.available("yan"))
        c.advance(60)
        self.assertFalse(c.progression.available("yan"))
        s.use("listen", "yan", target="west", result="Creak")
        self.assertEqual(s.inspect("invention", "chime").state, "broken")
        self.reject(s.restore, "chime", "yan", "wood", 1, role="tongue", evidence="wrong")
        self.assertEqual(s.restore("chime", "yan", "metal", 1, role="tongue", evidence="Refit"), 3)
        self.assertEqual(s.remaining("chime"), 3)
        self.reject(s.use, "listen", "yan", target="west", result="A fourth use")
        self.assertEqual(len(s.receipts("listen")), 3)
        self.replay()

    def test_interrupted_work_and_no_grade_or_material_bypass(self):
        c, s = self.c, self.c.studio
        s.draft("bell", "yan", self.design, self.spec, evidence="Sketch")
        self.reject(s.draft, "bell2", "yan", self.design, self.spec, evidence="Second full-time job")
        self.reject(c.creation.finish, "bell", Finish("Skip the checks", "Quick", 3))
        c.creation.apply("bell", "metal", 1, replace(self.metal, qualities=()))
        c.creation.apply("bell", "wood", 1, self.metal)
        self.assertEqual(s.shortage("bell"), {"head": 1})
        c.creation.apply("bell", "metal", 1, self.metal)
        self.assertEqual(s.assess("bell"), ("labour",))
        before = c.reserves.get("yan", "stamina").amount
        self.reject(s.finish, "bell", quality=5, result="No time", evidence="None")
        self.assertEqual(before, c.reserves.get("yan", "stamina").amount)
        c.advance(5)
        s.finish("bell", quality=5, result="Rings", evidence="Water test")
        branch = replace(self.spec, lineage=("bell",), grade=9, potential=10)
        self.reject(s.draft, "crown", "yan", self.design, branch, evidence="Skip the ceiling")
        s.draft("crown", "yan", self.design, replace(branch, grade=8), evidence="Reworked")
        self.assertEqual(s.shortage("crown"), {"head": 1})
        self.assertFalse(c.creation.proven("crown"))
        self.replay()

    def test_restricted_dao_function_scoped_savings_prototype_and_seal(self):
        c = self.c = port()
        c.paths.define("line", Dao("Line", "Follow tension", "Observe", "Bridge", "A taut rope"))
        s = c.studio
        spec = Blueprint(22, 11, (), path="line", stage=3)
        s.draft("gong", "yu", self.design, spec, evidence="A gong made of intention")
        self.assertIn("line", s.assess("gong"))
        c.dao.establish("yu", "line", 5, evidence="Watched the boat")
        s.finish("gong", quality=5, result="A chime", evidence="Heard")
        op = Mechanism(Function("Gong", "Tap", "Ring", "Staff", "Wharf", "One note",
                                "End", "None", "Crack"), 21, 11, 100, "steps",
                       cost=1000, path="line", stage=3)
        s.bind("ring", op, ("gong",), evidence="One circuit")
        p = s.preview("ring", "yu")
        self.assertEqual((p.cost, p.output), (680, 130))
        self.reject(s.use, "ring", "yu", target="rain", result="Unsafe")
        self.reject(s.use, "ring", "mei", target="rain", result="Cannot", access="Loan", risked=True)
        c.progression.influence("hush", "yu", "seal", ("ring",), source="A rival", duration=1)
        self.reject(s.use, "ring", "yu", target="rain", result="Sealed", risked=True)
        c.advance(1)
        old = c.energy.profile("yu").amount
        s.use("ring", "yu", target="rain", result="The sound carried", risked=True)
        self.assertEqual(old - c.energy.profile("yu").amount, 680)
        self.assertEqual(s.quote("invention", "gong", "quay", "tool").unit,
                         c.economy.ask("quay", "tool", quality=5, grade=6, division=2))
        self.replay()

    def test_all_services_share_one_campaign_and_disclosures(self):
        c = self.c = port()
        c.reserves.set("yu", "stamina", Reserve(120, 120, 12), reason="Fresh")
        c.estates.establish("hall", "yu", "pier", buildings=(Installation("forge", 1, 5, 4),))
        c.architecture.district("hall", area=200, load=200, terrain=("stone",), rights="Hall",
                                evidence="Walked it")
        kiln = Plan("Pearl kiln", "furnace", 1, 16, 5, 30, (("floor", "Clay", 1),))
        c.architecture.survey("kiln", "hall", kiln, condition=100, evidence="Found in ruins")
        c.harvest.reap("ore", Crop("Iron", "pieces", "pier", "yu", 1, 12,
                                    "yu", "yu", "yu", "none", "bought"))
        c.harvest.reap("seed", Crop("Dew", "grain", "pier", "yu", 1, 8,
                                     "yu", "yu", "yu", "none", "bought"))
        c.alchemy.appraise("seed", Ingredient(16, ("light",), quality=5), evidence="Known plant")
        f = Formula("Sight", "pill", 13, 11, (Portion("heart", "light"),), "aid", "listen",
                    amount=3, action="listen", minutes=10)
        c.alchemy.define("pill", f, evidence="Found recipe")
        s = c.studio
        s.draft("bell", "yu", self.design, replace(self.spec, station="furnace"), estate="hall",
                evidence="One available kiln")
        c.creation.apply("bell", "ore", 1, self.metal)
        self.reject(c.alchemy.brew, "aid", "pill", "hall", "yu", lots={"heart": "seed"}, skill=5,
                    evidence="Kiln full")
        c.advance(5)
        s.finish("bell", quality=4, result="Finished", evidence="Sound")
        c.creation.test("bell", "Water", met=("signal",), evidence="Echo")
        job = c.alchemy.brew("aid", "pill", "hall", "yu", lots={"heart": "seed"}, skill=5,
                             portions=2, evidence="Kiln empty")
        c.advance(job.duration)
        c.fabrication.finish("aid")
        method(c, "passage")
        learn(c, "passage", chapter=11)
        c.markets.register("lamp", Ware("Green lamp", "Whole", "pier", "yu", "yu"), "Found")
        c.treasures.appraise("lamp", Relic("utility", 10, "Salvage"), evidence="Tested")
        c.formations.install("watch", "yu", "Outer watch", kind="array", grade=11, rank=4,
                             roles=("alarm",), evidence="Lines remain")
        c.incarnations.assemble("clay", "yu", ShellDesign("puppet", Body("Clay"), 3, 3,
            "Watch", "Iron", "Silk", "Bell"), estate="hall", lot="ore", reason="Fired")
        c.worldcraft.found("rain", "yu", "bell", name="Dropped Rain", boundary="Bronze",
                           support="Clapper", area_km2=1, plots={"spring": Fraction(1, 1000)},
                           costs={"qi": 1000}, evidence="Reversible spring")
        c.estates.establish("pocket", "yu", "spring")
        self.reject(c.architecture.district, "pocket", area=1001, load=9, terrain=("stone",),
                    rights="Held", evidence="Too large")
        c.architecture.district("pocket", area=1000, load=9, terrain=("stone",),
                                rights="Held", evidence="Fits")
        self.reject(c.inner_worlds.survey, "rain", 1, plots={"spring": Fraction(1, 2000)},
                    evidence="Insufficient")
        subjects = (("path", "passage"), ("treasure", "lamp"), ("batch", "aid"),
                    ("formation", "watch"), ("body", "clay"), ("wing", "kiln"),
                    ("invention", "bell"), ("world", "rain"))
        self.assertEqual([v.grade for v in s.brief(subjects)], [25, 10, 13, 11, 3, 16, 4, 4])
        self.assertEqual(s.brief(subjects, observer="mei"), ())
        s.disclose("invention", "bell", "mei", source="Echo", statement="You hear rain.")
        self.assertEqual([a.statement for a in s.brief(subjects, observer="mei")], ["You hear rain."])
        self.assertEqual(s.brief(subjects), self.replay().studio.brief(subjects))
        data = json.loads(c.dumps())
        self.assertEqual(data["format"], "lw-57")
        data["format"] = "lw-56"
        self.reject(Chronicle.loads, json.dumps(data))
