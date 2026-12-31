"""Scale V. Boundaries, martial overlap and historical resident rolls."""

import unittest

from living_wuxia import Body, Census, Chronicle, Count, Interior, Person, Place, Practice


def island_rolls(village=30):
    c = Chronicle()
    c.add_world("sea")
    c.add_world("outside")
    c.atlas.add_place("pier", Place("outside", "Outer pier"))
    for key, parent, size in (("book", None, 100), ("reef", "book", 50),
                              ("village", "reef", village)):
        # The world register is kept in a separate place from the islands.
        c.atlas.add_place(key, Place("sea", key, parent="reef" if key == "village" else None))
        c.censuses.record(key, key, Census(size), boundary=key, meaning="Residents",
                          source="Harbour survey")
        c.population.link(key, parent, source="Harbour survey")
    return c


def diver(c, name, home, location):
    c.people.add_person(name, Person(name, homes=(home,)), Body("Human"), place=location)
    c.progression.establish(name, 1, basis="A tempered grip")
    c.people.set_practice(name, "diving", Practice(True, available=True), reason="Off watch")


def relinquish(c):
    c.progression.change("Yu", "relinquishment", surviving=0, functions=(),
                         basis="Grip returned to ordinary strength", reason="Released the art")


def split(neither, cultivating, both):
    return {"neither": neither, "martial only": 0, "cultivation only": cultivating, "both": both}


class NestedPractitionersTests(unittest.TestCase):
    def test_world_contacts_follow_world_even_when_the_register_is_elsewhere(self):
        c = island_rolls()
        c.practitioners.classify("book", (40,), source="All islands")
        diver(c, "Yu", "village", "pier")
        diver(c, "San", "pier", "reef")
        diver(c, "Bei", "pier", "pier")
        c.practitioners.track("book", "Yu", martial=False, source="Diving guild")
        with self.assertRaises(ValueError):
            c.practitioners.track("book", "San", martial=False, source="A visitor")
        result = c.practitioners.match("book", 1, "diving", among=("Yu", "San", "Bei"))
        self.assertEqual(result.residents, {"Yu"})
        self.assertEqual(result.present, {"San"})

    def test_descendant_must_fit_even_at_high_end_of_uncertain_resident_count(self):
        c = island_rolls(Count(20, 30))
        c.practitioners.classify("book", (80,), source="Only twenty outside the realms")
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.practitioners.classify("village", (0,), source="Possibly thirty outside")
        self.assertEqual(c.dumps(), before)
        self.assertFalse(c.standards.distributions("village"))
        roll = c.practitioners.classify("village", (10,), source="Ten divers")
        self.assertEqual(roll.others, Count(10, 20))

    def test_partition_replacement_must_respect_live_rank_totals(self):
        c = island_rolls()
        c.practitioners.classify("village", (20,), source="Diving guild")
        old = c.population.partition("village", "practice", split(10, 15, 5), source="Two arts")
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.population.partition("village", "practice", split(30, 0, 0), source="Empty list")
        self.assertEqual(c.dumps(), before)
        self.assertEqual(c.population.history("village", "practice"), (old,))

    def test_nested_splits_skip_unpartitioned_reef_and_count_each_name_once(self):
        c = island_rolls()
        for key, n in (("book", 40), ("reef", 30), ("village", 30)):
            c.practitioners.classify(key, (n,), source="Harbour survey")
        p = c.population
        p.partition("book", "practice", split(60, 39, 1), source="One dual practitioner")
        with self.assertRaises(ValueError):
            p.partition("village", "practice", split(0, 28, 2), source="Two claimed")
        p.partition("village", "practice", split(0, 29, 1), source="One verified")
        diver(c, "Yu", "village", "reef")
        c.practitioners.track("village", "Yu", martial=True, source="Yu is the one")
        relinquish(c)
        replay = Chronicle.loads(c.dumps())
        for key in ("book", "village"):
            groups = dict(replay.population.current(key, "practice").groups)
            self.assertEqual((groups["both"], groups["martial only"]), (0, 1))
        self.assertEqual(replay.practitioners.current("reef").at(1), Count(29))

    def test_moved_resident_must_be_released_before_rank_change(self):
        c = island_rolls()
        old = c.practitioners.classify("village", (1,), source="Diving guild")
        diver(c, "Yu", "village", "pier")
        c.practitioners.track("village", "Yu", martial=False, source="Village member")
        c.people.revise_person("Yu", Person("Yu", homes=("pier",)), reason="Moved permanently")
        before = c.dumps()
        with self.assertRaises(ValueError):
            relinquish(c)
        self.assertEqual(c.dumps(), before)
        self.assertEqual(c.progression.get("Yu").rank, 1)
        c.practitioners.release("Yu", source="Move confirmed")
        relinquish(c)
        self.assertEqual(c.standards.distributions("village"), (old,))

    def test_evacuated_survivor_cannot_edit_a_destroyed_worlds_history(self):
        c = island_rolls()
        diver(c, "Yu", "village", "pier")
        c.interiors.found("sea", Interior("reef", "The bay", "A pearl"), founder="Yu",
                          reason="Before the storm")
        for key in ("book", "village"):
            c.practitioners.classify(key, (1,), source="Diving guild")
        c.practitioners.track("village", "Yu", martial=False, source="Village member")
        c.interiors.destroy("sea", survivors=("Yu",), losses=("Reef",),
                            effects=("The bay dried up",), reason="Pearl broke")
        relinquish(c)
        replay = Chronicle.loads(c.dumps())
        self.assertEqual(replay.progression.get("Yu").rank, 0)
        for key in ("book", "village"):
            with self.assertRaises(ValueError):
                replay.practitioners.current(key)
            rows = replay.standards.distributions(key)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0].at(1), Count(1))
