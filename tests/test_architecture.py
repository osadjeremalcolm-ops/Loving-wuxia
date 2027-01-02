from dataclasses import replace
from unittest import TestCase

from living_wuxia import Chronicle, Gate, Passage, Place, Stage
from living_wuxia.estates import MONTH
from living_wuxia.reed_workshop import abandoned_sect, build
from tests.test_spiritual_resources import port, school


class ArchitectureTests(TestCase):
    def setUp(self):
        self.c = c = abandoned_sect()
        self.a = c.architecture
        self.old = self.a.get("west").plan
        self.stage = Stage("Replace", "joiner", "Tongue and groove", 10,
                           (("wood", 2), ("metal", 1)))
        self.kw = dict(by="yan", roles={"beams": "wood", "pins": "metal"}, evidence="Tender")

    def replay(self):
        c = Chronicle.loads(self.c.dumps(compact=True))
        self.assertEqual(c.dumps(), self.c.dumps())
        self.assertEqual(c.architecture.brief("hill"), self.a.brief("hill"))
        return c

    def reject(self, function, *args, **terms):
        before = self.c.dumps()
        with self.assertRaises((KeyError, ValueError)):
            function(*args, **terms)
        self.assertEqual(before, self.c.dumps())

    def test_vacancies_forecast_and_two_physical_jobs(self):
        a, c = self.a, self.c
        before = c.dumps()
        self.assertEqual(a.forecast("spring").supported, 11)
        projects = {"west": self.old, "pots": replace(a.get("pots").plan, slots=18)}
        self.assertEqual(a.project("spring", projects).supported, 15)
        large = replace(self.old, area=400)
        self.reject(a.project, "spring", {"east": large, "south": large})
        self.assertEqual(a.forecast("spring", capacities={"dormitory": 24}).supported, 13)
        self.assertEqual(a.forecast("spring", capacities={"kitchen": 18}, commuters=4).supported, 15)
        self.assertEqual(a.forecast("spring", capacities={"dormitory": 0}).supported, 0)
        self.assertEqual(c.dumps(), before)
        quote = a.estimate("west", "hill", self.old, "village")
        self.assertEqual(quote.bundles, 3)
        self.assertGreater(quote.wages, 0)
        build(c, "west", self.old)
        self.assertEqual(c.admissions.vacancies("spring"), 13)
        build(c, "pots", replace(a.get("pots").plan, slots=18))
        self.assertEqual(c.admissions.vacancies("spring"), 15)
        self.assertEqual(a.forecast("spring").limits, ("teaching",))
        self.assertEqual(c.markets.balance("school"), 24)
        self.assertEqual(c.markets.balance("lan"), 16)
        self.assertEqual(c.harvest.available("wood"), 6)
        self.assertEqual(c.harvest.available("metal"), 9)
        self.replay()

    def test_material_role_count_authority_and_interrupted_works(self):
        a, c = self.a, self.c
        for opts in (dict(roles={"beams": "metal", "pins": "wood"}), dict(by="lan"),
                     dict(roles={"beams": "wood", "pins": "wood"})):
            self.reject(a.begin, "west", "hill", self.old, self.stage, **{**self.kw, **opts})
        a.begin("west", "hill", self.old, self.stage, **self.kw)
        self.reject(c.estates.finish, "hill", "@wing/west", by="yan", interrupted=True, finding="Rush")
        self.reject(a.finish, "west", by="yan", evidence="Too soon")
        self.assertEqual(c.admissions.vacancies("spring"), 0)
        self.assertEqual(self.replay().estates.capacity("hill", "yard"), 18)
        a.finish("west", by="yan", evidence="Storm", interrupted=True)
        self.assertEqual(c.admissions.vacancies("spring"), 11)
        self.assertEqual(c.markets.balance("school"), 32)
        self.assertEqual(c.harvest.available("wood"), 10)
        self.replay()

    def test_named_partial_collapse_support_and_route(self):
        a, c = self.a, self.c
        p = replace(self.old, needs=("court",), slots=10)
        a.survey("annex", "hill", p, condition=100, evidence="Beds above the wall")
        self.assertEqual(c.estates.capacity("hill", "dormitory"), 22)
        a.connect("annex", "road", "stairs", by="yan", evidence="Stair ends at the annex")
        self.assertIsNotNone(c.atlas.plan("slope", "market"))
        self.reject(a.begin, "court", "hill", replace(a.get("court").plan, needs=("annex",)),
                    self.stage, **self.kw)
        a.damage("court", 2, evidence="Roof deflected the hail")
        self.assertEqual(a.status("court").condition, 100)
        a.damage("court", 100, evidence="Loss of foundation", bypass=True)
        self.assertIn("court", a.status("annex").faults)
        self.assertEqual(c.estates.capacity("hill", "dormitory"), 12)
        self.assertIsNone(c.atlas.plan("slope", "market"))
        build(c, "court", a.get("court").plan)
        self.assertIsNotNone(c.atlas.plan("slope", "market"))
        self.replay()

    def test_gates_downtime_and_local_assessments(self):
        c, a = self.c, self.a
        c.add_world("isle", parent="reed")
        c.atlas.add_place("mill", Place("isle", "Mill"))
        c.link("gate", Passage("reed", "isle"))
        c.gates.open("gate", Gate("slope", "mill", ("body",)), reason="Stone sill")
        a.connect("west", "gate", "gate", by="yan", evidence="Room in the western dorm")
        self.assertIsNotNone(c.gates.preview("gate", "body"))
        a.operate("west", by="yan", closed="Quarantine", evidence="Physician's order")
        self.assertIsNone(c.gates.preview("gate", "body"))
        a.operate("west", by="yan", evidence="Cleared")
        self.assertIsNotNone(c.gates.preview("gate", "body"))
        c.advance(6 * MONTH)
        self.assertEqual(c.estates.due("hill"), 18)
        self.assertIsNone(c.gates.preview("gate", "body"))
        c.estates.upkeep("hill", by="yan", supplier="lan")
        self.assertIsNotNone(c.gates.preview("gate", "body"))
        self.replay()

    def test_multiple_wings_reserved_area_and_terrain(self):
        a = self.a
        free, load = a.space("hill")
        for changes in (dict(area=free+1), dict(load=load+1), dict(terrain=("abyss",))):
            self.reject(a.survey, "east", "hill", replace(self.old, **changes),
                        condition=97, evidence="Guessed")
        plan = replace(self.old, slots=3, area=free, load=load)
        a.survey("east", "hill", plan, condition=100, evidence="New survey")
        self.assertEqual(a.space("hill"), (0, 0))
        self.assertEqual(self.c.estates.capacity("hill", "dormitory"), 15)
        self.assertEqual(self.c.estates.capacity("hill", "@wing/east"), 0)
        a.begin("west", "hill", self.old, self.stage, **self.kw)
        self.assertEqual(self.c.estates.capacity("hill", "dormitory"), 3)
        self.replay()

    def test_qi_wing_consumes_its_actual_delivery(self):
        c = port()
        school(c)
        a = c.architecture
        a.district("hall", area=500, load=80, terrain=("stone",), rights="owner", evidence="Survey")
        a.survey("light", "hall", replace(self.old, power=1), condition=100, evidence="Lanterns")
        self.assertEqual(a.status("light").slots, 0)
        c.husbandry.allocate("hall", {"formation": 10}, reason="Light the west")
        c.advance(10)
        supply = c.husbandry.available("hall", "formation")
        a.operate("light", by="yu", duration=10, evidence="Open")
        self.assertEqual(c.husbandry.available("hall", "formation"), supply - 10)
        self.assertEqual(a.status("light").slots, 24)
        c.advance(10)
        self.assertEqual(a.status("light").slots, 0)
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())
