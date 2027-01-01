"""Package XVII. The spring, its feeders and the traveller draw from one site."""

from types import SimpleNamespace
import unittest

from living_wuxia import Body, Chronicle, Clause, Person, Place, Step, TurnAttempt
from living_wuxia.era_scale import DAY
from living_wuxia.wayfarer_wilds import can_gather, forage, gather, seed_wilds, wild_view


def spring(biome="river", *, seed="east", size="village"):
    c = Chronicle()
    c.add_world("sky", reading=380)
    land = SimpleNamespace(prefix="reach/a", wild="reach/a/wild", wild_name="Blue Hollow",
                           town_name="Four Bells", size=size, seed=seed, biome=biome)
    c.atlas.add_place(land.wild, Place("sky", land.wild_name))
    c.atlas.add_place("town", Place("sky", land.town_name))
    c.people.add_person("you", Person("Lin"), Body("Human", senses=("sight",)), place=land.wild)
    c.background.protect("you")
    seed_wilds(c, land)
    return c, land


class WayfarerWildsTests(unittest.TestCase):
    def reload(self, c):
        raw = c.dumps()
        saved = Chronicle.loads(raw)
        self.assertEqual(saved.dumps(), raw)
        return saved

    def wait(self, c, duration):
        key = f"work-{c.now}"
        c.turns.plan(key, "you", "Stay at the spring.", (
            Step(Clause("act", "Work by the spring."), TurnAttempt(
                key, "The water runs clear.", basis="Level ground."), duration=duration),
        ), limits="Stay at the spring.")
        self.assertEqual(c.turns.run(key).reason, "complete")

    def test_every_habitat_has_a_living_animal_and_a_replayable_finite_spring(self):
        kinds, goods = set(), set()
        for biome in ("orchard", "steppe", "tidal", "kiln", "heights", "forest", "river", "karst"):
            with self.subTest(biome=biome):
                c, land = spring(biome)
                raw = c.dumps()
                animal = "reach/a/beast"
                species = c.beasts.species(c.beasts.get(animal).species)
                kinds.add(species.name)
                goods.add(forage(c, land).grade)
                view = wild_view(c, land)
                self.assertIn(species.name.lower(), view)
                self.assertNotIn("reach/a", view)
                self.assertNotIn(c.beasts.get(animal).fear, view)
                self.assertNotIn(species.qi, view)
                self.assertNotIn(c.wilds.source("reach/a/source").property, view)
                self.assertFalse(c.known("you"))
                self.assertEqual(c.now, 0)
                self.assertEqual(c.dumps(), raw)
                self.assertEqual(spring(biome)[0].dumps(), raw)
                self.assertEqual(wild_view(self.reload(c), land), view)
                self.assertTrue(can_gather(c, land, "you"))
                self.assertEqual(c.atlas.delivered("reach/a/vein"), {})
                c.atlas.locate(animal, "town", reason="Follow a fallen seed.")
                self.assertNotIn(species.name.lower(), wild_view(c, land))
        self.assertEqual((len(kinds), len(goods)), (8, 8))

    def test_worked_edges_and_untended_edges_have_different_stocks(self):
        dense, land = spring(size="town")
        sparse, _ = spring(size="hamlet")
        self.assertEqual(sparse.wilds.history("reach/a/source")[0].formed,
                         dense.wilds.history("reach/a/source")[0].formed + 2)
        views = {wild_view(spring(seed=str(i))[0], land) for i in range(12)}
        self.assertGreater(len(views), 1)

    def test_gather_requires_presence_and_an_unspent_work_interval(self):
        c, land = spring()
        d = forage(c, land, quantity=2)
        self.assertEqual(d.minutes, 8)
        self.wait(c, d.minutes - 1)
        before = c.dumps()
        with self.assertRaises(ValueError):
            gather(c, land, "you", "basket", quantity=2)
        self.assertEqual(c.dumps(), before)
        self.wait(c, 1)
        lot = gather(c, land, "you", "basket", quantity=2)
        self.assertEqual((lot.quantity, lot.place, lot.holder), (2, land.wild, "you"))
        c = self.reload(c)
        before = c.dumps()
        with self.assertRaises(ValueError):
            gather(c, land, "you", "second")
        self.assertEqual(c.dumps(), before)
        self.wait(c, 4)
        with self.assertRaises(ValueError):
            gather(c, land, "you", "basket")
        c.atlas.locate("you", "town", reason="Go to market.")
        self.assertFalse(can_gather(c, land, "you"))
        with self.assertRaises(ValueError):
            gather(c, land, "you", "second")
        self.wait(c, DAY)
        self.assertTrue(self.reload(c).harvest.spoiled("basket"))

    def test_competing_feeder_can_eat_or_leave_the_last_portion_to_seed(self):
        for early in (False, True):
            with self.subTest(early=early):
                c, land = spring()
                source, animal = "reach/a/source", "reach/a/beast"
                stock = c.wilds.history(source)[0].formed
                if early:
                    self.wait(c, (stock - 1) * 4)
                    gather(c, land, "you", "basket", quantity=stock - 1)
                self.wait(c, 100 - c.now)
                c = self.reload(c)
                self.assertEqual(c.hunts.history(animal)[-1].seeking, early)
                self.assertEqual(c.background.history("reach/a/feed")[0].choice.index, int(early))
                grade = forage(c, land).grade
                if early:
                    self.assertEqual(c.wilds.history(source)[0].available(grade), 1)
                    self.assertFalse(can_gather(c, land, "you"))
                    self.assertTrue(can_gather(c, land, "you", keep=0))
                    self.assertIn("searches", wild_view(c, land))
                else:
                    self.assertEqual(c.wilds.history(source)[0].available(grade), stock - 1)
                    self.assertEqual(c.harvest.balance("activity/reach/a/feed/1").used, 1)
                self.assertFalse(c.wilds.active("reach/a/habitat"))

    def test_stripping_the_bed_exposes_the_shelter_and_prevents_renewal(self):
        c, land = spring("tidal")
        source = "reach/a/source"
        count = c.wilds.history(source)[0].formed
        self.wait(c, 4 * count)
        with self.assertRaises(ValueError):
            gather(c, land, "you", "all", quantity=count)
        gather(c, land, "you", "all", quantity=count, keep=0)
        self.assertEqual(c.wilds.active("reach/a/habitat"), ("all",))
        self.assertIn("no ripe crop", wild_view(c, land))
        self.wait(c, 8)
        self.assertFalse(c.wilds.active("reach/a/shelter"))
        self.wait(c, 1)
        self.assertTrue(self.reload(c).wilds.active("reach/a/shelter"))
        self.wait(c, 2 * DAY)
        c = self.reload(c)
        self.assertFalse(c.wilds.active("reach/a/shelter"))
        self.assertEqual(len(c.wilds.history(source)), 1)
        self.assertFalse(can_gather(c, land, "you", keep=0))

    def test_weathering_and_personal_qi_draw_leave_a_smaller_next_crop(self):
        c, land = spring("tidal")
        source, vein = "reach/a/source", "reach/a/vein"
        count = c.wilds.history(source)[0].formed
        bloom = c.ecology.get("reach/a/renewal").change
        with self.assertRaises(ValueError):
            c.reserves.from_vein("you", "sip", vein, "spring", 1)
        self.wait(c, 4 * bloom.per_unit)
        c.reserves.from_vein("you", "sip", vein, "spring", bloom.per_unit)
        with self.assertRaises(ValueError):
            c.reserves.from_vein("you", "double", vein, "spring", 1)
        self.wait(c, 2 * DAY - c.now - 1)
        self.assertFalse(can_gather(c, land, "you", keep=0))
        self.wait(c, 1)
        c = self.reload(c)
        first, second = c.wilds.history(source)
        self.assertEqual(first.lost, count - 1)
        self.assertEqual(second.formed, count - 1)
        self.assertIn(c.wilds.source(source).maturity, wild_view(c, land))
        self.wait(c, 2 * DAY)
        self.assertEqual(self.reload(c).wilds.history(source)[-1].formed, count)
