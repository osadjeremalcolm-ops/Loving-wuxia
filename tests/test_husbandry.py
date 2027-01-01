import json
import unittest

from living_wuxia import Beast, Body, Chronicle, Crop, Person, Place, Reserve, Species, start_world
from living_wuxia.era_scale import DAY
from living_wuxia.estates import Installation
from living_wuxia.husbandry import Cultivar


class HusbandryTests(unittest.TestCase):
    def setUp(self):
        self.c = c = Chronicle()
        c.add_world("sky")
        c.atlas.add_place("x", Place("sky", "mill"))
        c.people.add_person("keeper", Person("Shi"), Body("Human"), place="x")
        c.estates.establish("mill", "keeper", "x", buildings=[
            Installation("garden", 10, 3), Installation("pasture", 3, 3),
            Installation("chamber", 1, 4), Installation("furnace", 1, 3)])
        self.h = c.husbandry

    def goods(self, key, n=10):
        self.c.harvest.reap(key, Crop("Grain", "measure", "x", "keeper", 1, n,
                                      "farmer", "keeper", "keeper", "None", "Held for use"))

    def replay(self):
        save = self.c.dumps()
        loaded = Chronicle.loads(save)
        self.assertEqual(loaded.dumps(), save)
        self.assertEqual(loaded.husbandry.yields("mill"), self.h.yields("mill"))
        return loaded

    def test_finite_delivery_and_freshness(self):
        c, h = self.c, self.h
        h.link("mill", grade=2, affinity="Wood", reason="Survey")
        h.allocate("mill", {"garden": 2, "furnace": 2}, reason="Split")
        self.goods("seed", 11)
        herb = Cultivar("Spire grain", "stem", 10, 1, qi=2, affinity="Wood", shelf_life=3)
        h.plant("bed", "mill", "keeper", herb, seed="seed", plots=10, reason="Sow")
        with self.assertRaises(ValueError):
            h.plant("spill", "mill", "keeper", herb, seed="seed", reason="Crowded")
        self.assertEqual(c.harvest.available("seed"), 1)
        with self.assertRaises(ValueError):
            h.pick("bed", "yield")
        c.advance(10)
        self.assertEqual(h.pick("bed", "yield").quantity, 5)
        self.assertEqual(h.stock("mill"), ("yield",))
        self.assertEqual(h.available("mill", "garden"), 0)
        h.spend("mill", "furnace", 10, reason="Fire pottery")
        with self.assertRaises(ValueError):
            h.spend("mill", "furnace", 1, reason="Fire more")
        h.revise("mill", condition=0, reason="Earthquake")
        c.advance(3)
        self.assertFalse(h.stock("mill"))
        self.assertEqual(h.available("mill", "garden"), 0)
        h.revise("mill", grade=3, condition=100, reason="Reopened the buried channel")
        c.advance(2)
        self.assertEqual(h.available("mill", "garden"), 3)
        self.replay()

    def test_seasons_and_no_backfill(self):
        self.goods("seed")
        self.h.plant("bed", "mill", "keeper", Cultivar("Bean", "pod", 3, 4, seasons=(2,)),
                     seed="seed", reason="A risky planting")
        self.c.advance(4)
        self.assertFalse(self.h.pick("bed", "failed").quantity)
        self.assertFalse(self.h.stock("mill"))
        self.replay()

    def test_scheduled_seed(self):
        self.h.seed("mill", "keeper", members=1, seed=7, kind="home", vein=False)
        self.assertIsNone(self.h.spring("mill"))
        self.c.advance(21 * DAY)
        self.h.work("mill", "keeper")
        self.assertEqual(self.h.stock("mill"), ("mill/produce/0",))
        self.assertTrue(self.h.plots("mill"))
        self.replay()

    def test_chamber_spends_delivered_qi_and_offers_no_double_booking(self):
        c, h = self.c, self.h
        c.progression.establish("keeper", 3, basis="Already gathers qi")
        c.reserves.set("keeper", "qi", Reserve(0, 20, 1), reason="Empty pool")
        h.link("mill", reason="A faint spring")
        h.allocate("mill", {"chamber": 1}, reason="Workshop closed")
        c.advance(45)
        self.assertEqual(h.chamber("mill", "keeper", reason="Breathe"), 6)
        self.assertEqual(c.reserves.get("keeper", "qi").amount, 6)
        self.assertEqual(h.available("mill", "chamber"), 39)
        with self.assertRaises(ValueError):
            h.chamber("mill", "keeper", reason="Again?")
        self.replay()

    def family(self):
        c, h = self.c, self.h
        self.goods("food", 4)
        parents = ("dawn", "dew")
        c.beasts.describe("mink", Species("Wind mink", "grain", "hearing", "paws",
                                           "den", "spring", "cues", "Wind"))
        for who in parents:
            c.people.add_person(who, Person(who), Body("mink"), place="x")
            c.beasts.identify(who, Beast("mink", "adult", "speech", "aloof", "from river",
                                         "eat", "eagles", bloodline=who + " branch"))
        h.house("family", "mill", "keeper", parents, feed="food", product="Wind fur",
                unit="lock", reason="Combed on feeding", gestation=2 * DAY, maturity=2 * DAY)
        c.social.propose("pair", "dawn", parents, "Raise a kit at the mill")
        c.social.answer("pair", "dawn", "accept")
        def pair():
            h.breed("family", parents, "kit", name="Sleet", inherited_from="dew",
                    evidence="The line shows silver tips.", agreement="pair")
        with self.assertRaises(ValueError):
            pair()
        c.social.answer("pair", "dew", "accept")
        pair()
        return parents

    def test_birth_feeding_and_maturation(self):
        c, h = self.c, self.h
        parents = self.family()
        self.assertEqual(h.pasture_free("mill"), 0)
        c.advance(DAY)
        self.assertEqual(h.tend("family", "fur").quantity, 2)
        self.assertTrue(h.pending("family"))
        c.advance(DAY)
        h.tend("family", "fur2")
        self.assertEqual(c.lineages.descent("kit").parents, parents)
        self.assertEqual(c.beasts.get("kit").bloodline, "dew branch")
        self.assertEqual(c.beasts.get("kit").maturity, "young")
        c.advance(DAY)
        self.assertIsNone(h.tend("family", "miss"))
        self.goods("fresh")
        h.resupply("family", "fresh", reason="Bought grain")
        c.advance(DAY)
        self.assertEqual(h.tend("family", "fur3").quantity, 1)
        self.assertEqual(c.beasts.get("kit").maturity, "young")
        c.advance(DAY)
        h.tend("family", "fur4")
        self.assertEqual(c.harvest.available("fresh"), 4)
        self.assertEqual(self.replay().beasts.get("kit").maturity, "adult")
        h.release("family", "kit", reason="Goes to the river")
        self.assertEqual(h.pasture_free("mill"), 1)
        self.assertEqual(self.replay().beasts.get("kit").bloodline, "dew branch")

    def test_shared_tenants_and_mismatched_affinity(self):
        c, h = self.c, self.h
        c.estates.establish("tenant", "keeper", "x")
        spring = h.link("mill", affinity="Fire", reason="Survey")
        h.link("tenant", affinity="Fire", vein=spring.vein, reason="Lease")
        h.allocate("mill", {"garden": 1}, reason="Irrigate")
        h.allocate("tenant", {"formation": 1}, reason="Ward")
        self.goods("seed")
        herb = Cultivar("Spire grain", "stem", 8, 1, qi=1, affinity="Wood")
        h.plant("bed", "mill", "keeper", herb, seed="seed", plots=10, reason="Sow")
        c.advance(8)
        self.assertEqual(h.available("tenant", "formation"), 4)
        self.assertEqual(h.pick("bed", "yield").quantity, 2)
        h.revise("tenant", condition=50, reason="Collapsed shaft")
        self.assertEqual(h.spring("mill").condition, 50)
        self.replay()
        save = json.loads(c.dumps())
        pick = next(e for e in save["events"] if e[:2] == ["husbandry", "pick"])
        pick[4]["quantity"] = 40
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(save))

    def test_opening_seed_is_finite_and_real(self):
        c, h = self.c, self.h
        h.seed("mill", "keeper", members=11, seed=7, kind="sect", vein=True)
        for i in range(3):
            c.advance(7 * DAY)
            h.work("mill", "keeper")
            self.assertEqual(len(h.yields("mill")), i + 1)
        self.assertFalse(h.plots("mill"))
        self.assertEqual(c.harvest.available("mill/seed"), 0)
        self.assertEqual(h.yields("mill")[-1].name, "Spirit reed")
        with self.assertRaises(ValueError):
            h.seed("mill", "keeper", members=11, seed=7, kind="sect", vein=False)
        self.replay()

    def test_occupied_birth_identity_and_missing_beasts_do_not_break_work(self):
        c, h = self.c, self.h
        self.family()
        c.people.add_person("kit", Person("Someone else"), Body("Human"), place="x")
        c.advance(2 * DAY)
        self.assertIn("birth review", h.work("mill", "keeper"))
        self.assertEqual(c.harvest.available("food"), 4)
        self.assertTrue(h.pending("family"))
        h.resolve_brood("kit", reason="The young mink will be born elsewhere")
        h.release("family", "dew", reason="Moved to the other farm")
        c.people.set_state("dawn", "ended", reason="Natural causes")
        c.advance(DAY)
        self.assertIn("needs feed", h.work("mill", "keeper"))
        self.assertEqual(c.harvest.available("food"), 4)
        self.assertEqual(self.replay().husbandry.herd("family").animals, ("dawn",))

    def test_steward_works_around_changed_stock_and_occupied_lot_names(self):
        c, h = self.c, self.h
        h.seed("mill", "keeper", members=1, seed=7, kind="home", vein=False)
        c.people.add_person("buyer", Person("New owner"), Body("Human"), place="x")
        c.harvest.allocate("mill/seed", "mill/produce/0", 18, holder="buyer",
                           reason="Merchant collects the seed")
        c.advance(21 * DAY)
        self.assertIn("Only 2 of 10", h.work("mill", "keeper"))
        self.assertEqual(h.stock("mill"), ("mill/produce/1",))
        self.assertEqual(c.harvest.available("mill/seed"), 0)
        self.assertEqual(c.harvest.available("mill/produce/0"), 18)
        self.replay()

    def test_clan_steward_harvests_surviving_beds_during_live_campaign(self):
        for damage, quantity, seed in ((0, 30, 10), (50, 14, 15), (100, 0, 20)):
            with self.subTest(damage=damage):
                clan = "birth-clan"
                c = start_world(seed=42, blueprint={
                    "birth": "cultivation-clan", "estates": {clan: {
                        "vein": True, "refine": False,
                        "buildings": [dict(kind="garden", slots=10, quality=3)]}}})
                if damage:
                    c.estates.wear(clan, "garden", damage, reason="Storm")
                world = c.atlas.place(c.atlas.position("player")).world
                c.intervals.begin("watch", "player", c.reading(world) + 8 * DAY,
                                  activity="Wait for crop", limits="Stay here",
                                  interrupt_for="A visitor")
                self.assertEqual(c.background.run().reason, "endpoint")
                self.assertEqual(c.husbandry.yields(clan)[0].quantity, quantity)
                self.assertEqual(c.harvest.available("birth-clan/seed"), seed)
                self.assertEqual(bool(c.husbandry.plots(clan)), bool(quantity))
                self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
