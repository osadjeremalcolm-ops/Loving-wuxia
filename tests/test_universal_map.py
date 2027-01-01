"""A world origin plays through the same roads, civilisations and local trade as other lives."""

import unittest
from fractions import Fraction
from unittest.mock import patch

from living_wuxia import Chronicle
from living_wuxia.continents import TIERS
from living_wuxia.demography import HABITATS, SETTLEMENT_TYPES, WORLD_TOTAL
from living_wuxia.universal_map import establish, resolve
from living_wuxia.wayfarer_lands import TERRAINS


class UniversalMap(unittest.TestCase):
    def test_draws_and_fixed_terrain_reach_the_entire_survey(self):
        draws = [resolve(i, {}) for i in range(800)]
        self.assertEqual({d["habitat"] for d in draws}, set(HABITATS))
        self.assertEqual({d["settlement"] for d in draws}, set(SETTLEMENT_TYPES))
        self.assertEqual({d["biome"] for d in draws}, set(TERRAINS))
        self.assertGreater(len({d["district"] for d in draws}), 200)
        for tier in TIERS:
            with self.subTest(tier=tier.key):
                loc = resolve(5, {"tier": tier.key})
                self.assertEqual(resolve(5, {"tier": tier.key}), loc)
                self.assertEqual(resolve(6, loc), loc)
                c = Chronicle()
                establish(c, loc)
                land = c.regions.containing("market")
                self.assertEqual((land.tier, land.area_km2), (tier.key, loc["area_km2"]))
                self.assertEqual(c.population.report("reed-sky").residents.low, WORLD_TOTAL)
                self.assertIn(loc["habitat"], c.population.path("district"))
                self.assertEqual(c.population.report("district").residents.low, loc["population"])

    def test_layer_and_local_mandate_survive_replay(self):
        d = resolve("below", dict(land="Rain Mirror", habitat="underground", biome="karst",
                                 latitude="-1/9", longitude=180, polity="Ten Gorges Empire",
                                 district="Vermilion Chamber", language="Gorge hand",
                                 years_ago=126, custom="One lamp burns for every missing boat.",
                                 festival="First Flame", settlement="city", population=500_000))
        c = Chronicle()
        establish(c, d)
        c = Chronicle.loads(c.dumps())
        self.assertEqual(c.regions.containing("home").tier, "lesser")
        self.assertEqual(c.surface.point("district").layer, "underground")
        self.assertEqual(c.surface.point("district").position.latitude, Fraction(-1, 9))
        self.assertEqual(c.population.path("district"), ("district", "region", "underground", "reed-sky"))
        self.assertEqual(c.atlas.claims("district")["jurisdiction"].holder, "polity")
        self.assertEqual(c.institutions.get("polity").name, d["polity"])
        self.assertTrue(c.institutions.has("polity", "steward", "judge"))
        self.assertEqual(c.people.community("locals").customs, (d["custom"],))
        self.assertEqual(c.calendar.routine("festival").title, d["festival"])
        self.assertEqual(c.history.years_since("local-history"), 126)

    def test_bad_or_inconsistent_instructions_do_not_fall_back_to_a_preset(self):
        for bad in (dict(tier="beyond"), dict(habitat="aquatic", tier="greater"),
                    dict(land="Long Loom", tier="greater"), dict(habitat="north"),
                    dict(latitude="91"), dict(longitude="1/0"), dict(settlement="village", population=2),
                    dict(biome=[]), dict(area_km2=True), dict(festival_day=500), dict(haul=0),
                    dict(walk=1), dict(district=" "), dict(unnamed="typo")):
            with self.subTest(config=bad), self.assertRaises(ValueError):
                resolve(0, bad)

    def test_live_market_neighbours_and_return(self):
        from living_wuxia.universal import start_world
        c = start_world(seed="ash", blueprint=dict(
            age=22, people="human", coins=75, stamina=36, site="home",
            body=dict(form="Fog walker", pace=5),
            location=dict(district="North Knot", home="Sixth Balcony", market="Rope Fair",
                          biome="heights", habitat="sky", walk=5, haul=6)))
        opening = c.harvest.available("stock")
        price = c.services.quote("stall").total
        c.exploration.go("market")
        self.assertIn("buy", c.exploration.guide())
        c.exploration.go("buy")
        self.assertEqual(c.markets.balance("player"), 75 - price)
        self.assertEqual(c.harvest.available("stock"), opening - 1)
        c.exploration.go("grounds")
        self.assertEqual(c.atlas.position("player"), "beyond")
        c.exploration.go("rest")
        self.assertEqual(c.atlas.position("carrier"), "beyond")
        self.assertLess(c.harvest.available("stock"), opening - 1)
        c.exploration.go("market")
        c.exploration.go("home")
        self.assertEqual(c.atlas.position("player"), "home")
        c.exploration.go("low", seed="rain")
        land, = c.exploration.history()
        self.assertIn(land.biome, TERRAINS["heights"].low)
        self.assertEqual(land.origin, "world")
        self.assertEqual(c.regions.containing(land.town), c.regions.containing("home"))
        with patch("living_wuxia.universal_map.resolve", side_effect=AssertionError("rerolled")):
            c = Chronicle.loads(c.dumps())
            c.exploration.go("back")
        self.assertEqual(c.atlas.position("player"), "home")
        self.assertIn("Sixth Balcony", c.exploration.guide())

    def test_long_meridian_does_not_claim_the_same_continent_twice(self):
        from living_wuxia.universal import start_world
        c = start_world(seed="snow", blueprint={"location": {"land": "Long Meridian"}})
        c.exploration.go("low")
        self.assertTrue(c.exploration.history()[0].seed.startswith("snow/"))
        c.exploration.go("city")
        self.assertEqual(sum(r.named_count for r in c.regions.report("sky")), 1)
        c.exploration.go("local")
        c.exploration.go("back")
        self.assertEqual(Chronicle.loads(c.dumps()).atlas.position("player"), "home")
