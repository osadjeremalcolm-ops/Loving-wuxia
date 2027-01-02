"""Real records across the full grid. The maker's realm and material grade vary separately."""
from fractions import Fraction
from unittest import TestCase

from living_wuxia import (Blueprint, Body, Chronicle, Crop, Design, Formula, Function,
                          Ingredient, Installation, Material, Mechanism, Plan, Portion,
                          Requirement, Reserve, ShellDesign, grade)
from tests.test_spiritual_resources import port


class GridTests(TestCase):
    def test_each_grade_in_each_makers_hands(self):
        for rank in range(1, 31):
            for index in range(1, 45):
                with self.subTest(rank=rank, grade=index):
                    self.exercise(rank, index)

    def exercise(self, rank, index):
        c = port(rank=rank)
        g = grade(index)
        c.reserves.set("yu", "stamina", Reserve(50, 50, 10), reason="Rested")
        c.estates.establish("hall", "yu", "pier",
                           buildings=[Installation("forge", 1, 5, g.major)])
        a = c.architecture
        a.district("hall", area=10, load=10, terrain=("cliff",), rights="Charter", evidence="Map")
        p = Plan("Blue kiln", "furnace", 1, index, 5, 10,
                 (("base", "Slate", 1),), realm=rank)
        a.survey("oven", "hall", p, condition=100, evidence="Tested at dawn")
        self.assertEqual(c.estates.grade("hall", "furnace"), g.major)
        for k, n in (("clay", g.major + 1), ("reed", 1)):
            c.harvest.reap(k, Crop(k, "units", "pier", "yu", 1, n, "yu", "yu",
                                   "yu", "Free", "From the shoal"))
        c.alchemy.appraise("reed", Ingredient(index, ("dew",), quality=5), evidence="Assay")
        remedy = Formula("Dew", "tea", index, rank, (Portion("root", "dew"),),
                         "aid", "focus", amount=1, action="listen", minutes=1)
        c.alchemy.define("tea", remedy, evidence="A local brew")
        job = c.alchemy.brew("cup", "tea", "hall", "yu", lots={"root": "reed"},
                             skill=5, evidence="Hot")
        c.advance(job.duration)
        c.fabrication.finish("cup")
        c.alchemy.use("cup", "yu", evidence="Drank the tea")
        self.assertEqual(c.creation.batch("cup").remaining, 0)

        shell = ShellDesign("puppet", Body("Clay"), index, g.realms[1], "Mark the tide",
                            "Clay", "Cord", "Signs")
        c.incarnations.assemble("crab", "yu", shell, estate="hall", lot="clay", reason="Watcher")
        self.assertEqual(c.energy.profile("crab").rank, min(rank, g.realms[1]))
        self.assertEqual(c.energy.profile("crab").amount, 0)

        s = c.studio
        d = Design("Tide bowl", "Yu", ("hold a shore",), "Return", "Clay")
        s.draft("bowl", "yu", d, Blueprint(index, rank, (Requirement("basin", 1),)),
                evidence="The old shape")
        c.creation.apply("bowl", "clay", 1, Material("Cool", "Salt", "Crack", "basin", "Dust"))
        s.finish("bowl", quality=3, result="Fired", evidence="Complete")
        c.creation.test("bowl", "Tide", met=d.essentials, evidence="Withdrawal and flood")
        self.assertEqual(c.harvest.available("clay"), 0)
        c.worldcraft.found("sea", "yu", "bowl", name="Basin", boundary="Rim", support="Salt",
                           area_km2=1, plots={"bank": Fraction(1, 2)}, costs={"stamina": 1},
                           evidence="A shore reflected in the bowl")
        entries = (("wing", "oven"), ("body", "crab"), ("batch", "cup"),
                   ("invention", "bowl"), ("world", "sea"))
        self.assertEqual([p.grade for p in s.brief(entries)], [index] * 5)
        self.assertEqual(c.progression.get("yu").rank, rank)
        if index in (1, 44):
            self.assertEqual(c.dumps(), Chronicle.loads(c.dumps(compact=True)).dumps())

    def test_rated_releases_charge_the_declared_realm(self):
        from living_wuxia import energy_scale
        for rank in range(2, 31):
            c = port(rank=rank)
            s = c.studio
            d = Design("Echo", "Yu", ("sound",), "Rain", "A note")
            s.draft("note", "yu", d, Blueprint(44, rank, ()), evidence="Recalled")
            s.finish("note", quality=3, result="Clear", evidence="First note")
            fn = Function("Echo", "Tap", "Warn", "Hall", "Court", "Minute", "Fade", "None", "Lost")
            op = Mechanism(fn, 44, rank, 1, "pulse", tier="ordinary")
            s.bind("call", op, ("note",), evidence="Trial")
            before = c.energy.profile("yu").amount
            s.use("call", "yu", target="Hall", risked=True, result="Clear")
            self.assertEqual(before - c.energy.profile("yu").amount, energy_scale(rank).ordinary)
