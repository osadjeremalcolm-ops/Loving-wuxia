"""The maker, the clay hands and a separate apprentice in the tile yard."""

import unittest

from living_wuxia.kiln import kiln_yard


class KilnYardTests(unittest.TestCase):
    def setUp(self):
        self.c = kiln_yard()
        self.p = self.c.people

    def test_scene_stops_before_any_accident(self):
        self.assertEqual(self.c.now, 0)
        places = (("maker", "yard"), ("hands", "furnace"), ("apprentice", "threshold"))
        for body, place in places:
            self.assertEqual(self.c.atlas.position(body), place)
        self.assertEqual(self.p.mind("maker").focus, ("maker",))
        self.assertEqual(self.p.mind("maker").attachment("hands").hold,
                         "steadying a roof tile")
        self.assertEqual(self.c.known("apprentice"), ())
        self.assertEqual(self.c.known("maker"), ())
        with self.assertRaises(ValueError):
            self.p.direct("hands", "catch tile")
        self.p.attend("maker", ("hands",))
        self.p.direct("hands", "catch tile")
        self.assertEqual(self.p.mind("maker").attachment("hands").hold, "catch tile")

    def test_the_two_clay_bodies_belong_to_two_different_people(self):
        self.assertEqual(self.p.owner("hands"), "maker")
        self.assertEqual(self.p.owner("apprentice"), "apprentice")
        for person in ("maker", "apprentice"):
            self.assertIn("tile-makers", self.p.person(person).communities)
        self.assertIn("vibration", self.p.body("apprentice").senses)
        self.assertEqual(self.p.body("hands").senses, ("touch",))
        with self.assertRaises(KeyError):
            self.p.attend("maker", ("apprentice",))
        self.assertEqual(self.p.mind("maker").focus, ("maker",))

    def test_three_bodies_two_workers_one_teacher(self):
        self.assertEqual(self.p.present("yard"), {"maker", "apprentice"})
        self.assertEqual(self.p.present("threshold"), {"apprentice"})
        self.assertEqual(self.p.present("furnace"), {"maker"})
        self.assertEqual(self.p.specialists("tile-making", teaching=True), {"maker"})
        self.assertEqual(self.p.specialists("tile-making", qualified=False), {"apprentice"})
        self.assertFalse(self.p.specialists("tile-making", available=True))

    def test_maker_can_hear_in_the_yard_while_directing_the_hands(self):
        self.p.attend("maker", ("hands",))
        self.p.perceive("maker", "hearing", "rack", "yard", "Something struck the wall.")
        self.p.perceive("hands", "touch", "rack", "clay fingers", "The shelf is shaking.")
        self.assertEqual([a.statement for a in self.c.known("maker", "rack")],
                         ["Something struck the wall.", "The shelf is shaking."])
        self.assertEqual(self.c.known("hands"), ())
        self.assertEqual(self.c.known("apprentice"), ())

    def test_an_apprentice_sees_something_the_maker_cannot_yet_feel(self):
        self.p.perceive("apprentice", "sight", "tile", "threshold", "An edge has lifted.")
        with self.assertRaises(ValueError):
            self.p.perceive("hands", "touch", "tile", "rack", "One edge presses the thumb.")
        self.p.attend("maker", ("hands",))
        with self.assertRaises(ValueError):
            self.p.perceive("hands", "sight", "tile", "rack", "An edge has lifted.")
        self.assertEqual(self.c.known("maker"), ())
        self.assertEqual(self.c.known("apprentice")[0].statement, "An edge has lifted.")

    def test_only_the_copper_link_is_lost(self):
        self.p.attend("maker", ("hands",))
        self.p.link("hands", False, reason="Copper line parted")
        with self.assertRaises(ValueError):
            self.p.direct("hands", None)
        self.assertEqual(self.p.mind("maker").attachment("hands").hold, "steadying a roof tile")
        self.assertTrue(self.p.mind("apprentice").can_direct("apprentice"))
        self.p.link("hands", True, reason="Apprentice restored the line")
        self.assertFalse(self.p.mind("maker").can_direct("hands"))
        self.p.attend("maker", ("hands",))
        self.p.direct("hands", None)
        self.assertIsNone(self.p.mind("maker").attachment("hands").hold)
        fresh = kiln_yard()
        self.assertEqual(fresh.people.mind("maker").attachment("hands").hold,
                         "steadying a roof tile")
