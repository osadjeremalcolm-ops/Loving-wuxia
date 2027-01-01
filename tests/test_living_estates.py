import unittest

from living_wuxia import (Body, Chronicle, Crop, Institution, Opening, Person, Place,
                          PublicFund, Service, Stage, Works)
from living_wuxia.estates import Installation, MONTH


class EstateTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky", rate=2)
        c.atlas.add_place("court", Place("sky", "Court of Falling Needles"))
        for name in ("Mei", "Wu", "Li"):
            c.people.add_person(name, Person(name), Body("human"), place="court")
        c.services.set("crew", Service("court", "Fit a kiln", 3, provider="Wu"), reason="Bid")
        c.markets.fund("Mei", 100, "Household savings")
        for holder in ("Mei", "Li"):
            c.harvest.reap(holder + "/wood", Crop("Cedar", "plank", "court", holder, 1, 16,
                                                   "grower", "vendor", holder, "none", "bought"))
        self.stage = Stage("Fit", "crew", "Set the draft", 30, (("Mei/wood", 4),))
        self.kiln = Installation("furnace", 4, 5, grade=2, upkeep=8)
        c.estates.establish("new", "Mei", "court")

    def reload(self):
        data = self.c.dumps()
        self.c = Chronicle.loads(data)
        self.assertEqual(self.c.dumps(), data)
        return self.c

    def test_contract_commits_copper_stock_and_worker_once(self):
        c = self.c
        for stage, actor in ((self.stage, "Li"), (Stage("Fit", "crew", "Set", 30,
                                                        (("Li/wood", 4),)), "Mei")):
            before = c.dumps()
            with self.assertRaises(ValueError):
                c.estates.begin("new", self.kiln, stage, by=actor, reason="Start")
            self.assertEqual(c.dumps(), before)
        c.estates.begin("new", self.kiln, self.stage, by="Mei", reason="Start")
        self.assertEqual(c.harvest.lot("Mei/wood").quantity, 12)
        self.assertEqual(c.markets.balance("Mei"), 97)
        self.assertEqual(c.markets.balance("Wu"), 3)
        self.assertEqual(c.estates.capacity("new", "furnace"), 0)
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.estates.begin("new", Installation("forge", 1, 2), self.stage, by="Mei", reason="Rush")
        with self.assertRaises(ValueError):
            c.estates.finish("new", "furnace", by="Mei", finding="Too soon")
        self.assertEqual(before, c.dumps())
        c.advance(15)
        c = self.reload()
        c.estates.finish("new", "furnace", by="Mei", finding="Held heat")
        self.assertEqual(c.estates.factor("new", "furnace", required_grade=2).amount, 2)
        with self.assertRaises(ValueError):
            c.estates.factor("new", "furnace", required_grade=3)
        self.reload()

    def test_local_assessments_damage_and_refitting(self):
        c = self.c
        c.estates.establish("oven", "Mei", "court", buildings=[self.kiln])
        c.advance(MONTH)
        self.assertEqual(c.estates.due("oven"), 16)
        self.assertEqual(c.estates.capacity("oven", "furnace"), 3)
        c.estates.wear("oven", "furnace", 70, reason="Fire cracked the hearth")
        self.assertEqual(c.estates.factor("oven", "furnace").amount, -2)
        self.assertEqual(c.estates.upkeep("oven", by="Mei", supplier="Li"), 16)
        self.assertEqual(c.markets.balance("Li"), 16)
        self.assertEqual(c.estates.quality("oven", "furnace"), 2)
        c.estates.repair("oven", "furnace", self.stage, by="Mei", reason="Repair")
        self.assertEqual(c.estates.capacity("oven", "furnace"), 0)
        c.estates.finish("oven", "furnace", by="Mei", finding="Landslip", interrupted=True)
        self.assertEqual(c.estates.capacity("oven", "furnace"), 1)
        upgraded = Installation("furnace", 8, 5, grade=3, upkeep=10)
        with self.assertRaisesRegex(ValueError, "material units"):
            c.estates.begin("oven", upgraded, self.stage, by="Mei", reason="Short bid")
        rebuild = Stage("Rebuild", "crew", "Firebrick", 30, (("Mei/wood", 8),))
        c.estates.begin("oven", upgraded, rebuild, by="Mei", reason="Rebuild")
        c.advance(15)
        c.estates.finish("oven", "furnace", by="Mei", finding="Draft clear")
        self.assertEqual(c.markets.balance("Mei"), 78)
        self.assertEqual(c.harvest.lot("Mei/wood").quantity, 4)
        c = self.reload()
        self.assertEqual(c.estates.capacity("oven", "furnace"), 8)
        self.assertEqual(c.estates.grade("oven", "furnace"), 3)
        c.advance(6 * MONTH)
        self.assertEqual(c.estates.quality("oven", "furnace"), 0)
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.estates.upkeep("oven", by="Mei", supplier="Li")
        self.assertEqual(c.dumps(), before)

    def test_carried_support_and_live_intake(self):
        c = self.c
        c.institutions.found("school", Institution("Hall", "sect", "court", "teach", "income",
                                                  "pupils", "honour"), founder="Mei",
                             powers=("appoint", "spend"), reason="New hall")
        c.organisations.census("school", (), source="First roll")
        c.admissions.open("intake", "school", Opening("outer disciple", 20, "Offer", "Terms",
                                                       (), "class"), by="Mei")
        c.estates.establish("campus", "school", "court", buildings=[
            Installation(name, 10, 2) for name in ("yard", "dormitory", "kitchen")])
        c.estates.link("campus", "intake", teachers=12)
        self.assertTrue(c.estates.can_spend("campus", "Mei"))
        self.assertFalse(c.estates.can_spend("campus", "Li"))
        self.assertEqual(c.organisations.intake("intake").supported, 9)
        c.organisations.support("intake", beds=2, meals=2, teaching=2, evidence="Family host")
        c.estates.wear("campus", "dormitory", 50, reason="Hail")
        self.assertEqual(c.admissions.vacancies("intake"), 4)
        c.estates.link("campus", "intake", teachers=12, independent="Two separate host families.")
        self.assertEqual(c.admissions.vacancies("intake"), 6)
        c.organisations.support("intake", beds=10, meals=10, teaching=10, evidence="Same campus roll")
        self.assertEqual(c.admissions.vacancies("intake"), 4)
        c.estates.wear("campus", "yard", 100, reason="Flood")
        self.assertEqual(self.reload().estates.refresh("campus")["intake"].supported, 0)

    def test_seeded_layouts_and_founder_recovery(self):
        c = self.c
        for key, kind, n in (("lone", "founder", 0), ("clan", "clan", 2), ("hall", "sect", 50000),
                             ("house", "home", 6), ("ward", "civic", 500)):
            c.estates.seed(key, key, "court", members=n, kind=kind, seed="spring")
        self.assertEqual(c.estates.report("lone").facilities, ())
        self.assertEqual(c.estates.capacity("clan", "furnace"), 0)
        self.assertGreater(c.estates.capacity("hall", "furnace"), 1000)
        self.assertEqual(c.estates.capacity("house", "dormitory"), 7)
        self.assertGreater(c.estates.capacity("ward", "clinic"), 0)
        c.districts.propose("roof", Works("court", "Repair", "Stop rain", "lone", "Check"))
        c.districts.begin("roof", self.stage)
        c.advance(15)
        c.districts.finish("roof", "Dry", uses=("shelter",))
        c.estates.adopt("lone", "roof", Installation("dormitory", 1, 1), by="lone", reason="Dry")
        with self.assertRaises(ValueError):
            c.estates.adopt("new", "roof", Installation("dormitory", 1, 1), by="Mei", reason="Dry")
        self.assertEqual(self.reload().estates.capacity("lone", "dormitory"), 1)


    def test_building_costs_and_public_money_use_one_reserved_bill(self):
        c = self.c
        c.economy.open("market", "court", reason="Autumn prices")
        estimate = c.estates.estimate("new", self.kiln, "market")
        c.economy.open("dear", "court", reason="Scarce labour", wage_level=150)
        dear = c.estates.estimate("new", self.kiln, "dear")
        self.assertGreater(dear.total, estimate.total)
        self.assertEqual(dear.materials, estimate.materials)
        c.districts.open("fund", PublicFund("court", "Mei", "estate/public/furnace"))
        c.districts.collect("fund", "Mei", 5, basis="Public subscription")
        c.estates.establish("public", "fund", "court", kind="public", custodian="Mei")
        c.districts.commit("grant", "fund", "Wu", "estate/public/furnace", 3, authority="Seal")
        with self.assertRaises(ValueError):
            c.estates.begin("public", self.kiln, self.stage, by="Mei", reason="Unapproved")
        stage = Stage("Fit", "crew", "Set the draft", 30, (("Mei/wood", 4),), ("grant",))
        c.estates.begin("public", self.kiln, stage, by="Mei", reason="Village kiln")
        self.assertEqual(c.districts.bill("grant").outstanding, 0)
        self.assertEqual(c.markets.balance("fund"), 2)
        self.assertEqual(c.markets.balance("Wu"), 3)
        self.reload()

    def test_terrace_fixture_follows_the_lease(self):
        from living_wuxia import new_campaign
        from living_wuxia.sect_estate import raze
        c = self.c = new_campaign(origin="crown", choices=dict(people="eel", coins=100,
                                   standing="merchant", training="adept"), seed=4)
        c.exploration.go("low", seed="kelp")
        for move in "city streets bazaar terrace compound rest convene found:sect".split():
            way, _, option = move.partition(":")
            c.exploration.go(way, option=option)
        town, = c.urban.history()
        school = town.prefix + "/banner"
        key = next((k for k in c.estates.keys() if c.estates.get(k).owner == school), None)
        if key is None:
            key = "terrace"
            c.estates.seed(key, school, c.institutions.get(school).seat,
                           members=1, kind="city", seed="local")
        self.assertEqual(c.estates.capacity(key, "garden"), 0)
        c.scenes.pause("player", "Review leases.", location="Teaching compound")
        c.exploration.go("annex", option="garden")
        c.exploration.go("raise", option="field")
        self.assertEqual(c.estates.capacity(key, "garden"), 2)
        c.estates.wear(key, "garden", 50, reason="Worn irrigation channels")
        self.assertEqual(self.reload().estates.capacity(key, "garden"), 1)
        raze(self.c, school, "garden", reason="Washout")
        self.assertEqual(self.reload().estates.capacity(key, "garden"), 0)
