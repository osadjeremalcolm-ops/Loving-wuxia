"""Live inheritance comparisons must not change the practitioner's reserves or knowledge."""

from dataclasses import FrozenInstanceError
from fractions import Fraction as F
from unittest import TestCase

from living_wuxia import Body, Chapter, Chronicle, Person, Reserve
from living_wuxia.method_support import assess_method
from tests.test_pathcraft import art, learn
from tests.test_renewal_flow import bank


def page(n, **requirements):
    return Chapter(n, "Gather", "Return", "Spill", **requirements)


def register(c, key, chapters, **kwargs):
    return c.pathcraft.method(key, "yu", key.title(), tags=("tide",), route=key,
                              evidence="Winter tides", chapters=chapters,
                              grade=kwargs.pop("grade", 24), **kwargs)


def equip(c, key, chapter, who="yu", level="Skilled", **terms):
    learn(c, key, who, chapter, level)
    c.pathcraft.switch(who, key, evidence="Turned the current", **terms)
    return assess_method(c, who)


class MethodSupportTests(TestCase):
    def replay(self, c, body="yu"):
        before = c.dumps()
        view = assess_method(c, body)
        self.assertEqual(before, c.dumps())
        r = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(assess_method(r, body), view)
        self.assertEqual(c.pathcraft._updated_at, r.pathcraft._updated_at)
        self.assertEqual(before, r.dumps())

    def test_every_grade_and_realm_honours_active_chapter_and_bounds(self):
        for rank in range(1, 31):
            c = bank(rank, full=True)
            c.reserves.set("yu", "stamina", Reserve(120, 120, 12), reason="Rested")
            self.assertIsNone(assess_method(c, "yu"))
            outcomes = {}
            for index in range(1, 45):
                key = str(index)
                register(c, key, (page(rank),), grade=index, reach=30)
                q = equip(c, key, rank, bridge="Close the last return")
                self.assertEqual((q.grade, q.chapter, q.key), (index, rank, key))
                self.assertFalse(q.next_chapter or q.next_ready)
                self.assertEqual(q.next_accuracy, 0)
                self.assertIsInstance(q.efficiency, F)
                self.assertTrue(F(1, 2) <= q.efficiency <= F(5, 2))
                outcomes[index] = q.efficiency
            if rank == 11:
                self.assertGreater(outcomes[24], outcomes[1])
                self.assertGreater(outcomes[24], outcomes[44])
            if rank == 30:
                self.assertGreater(outcomes[44], outcomes[1])
                self.replay(c)

    def test_inheritance_access_accuracy_and_direct_lesson(self):
        c = bank(12, full=True)
        p = c.pathcraft
        c.people.add_person("mo", Person("Mo"), Body("Human"), place="pier")
        c.progression.establish("mo", 11, basis="Reached the tide")
        c.energy.adopt("mo", evidence="Ready")
        register(c, "book", (page(11), page(12)), reach=20)
        for n in (11, 12):
            learn(c, "book", chapter=n)
        p.copy("leaf", "yu", "book", chapter=11, evidence="Water damage",
               accuracy=3, omission="The half turn")
        p.study("mo", "leaf", evidence="Read before dawn")
        damaged = equip(c, "book", 11, "mo")
        self.assertEqual((damaged.accuracy, damaged.guided), (3, False))
        self.assertFalse(damaged.next_chapter)
        self.assertTrue(any("half turn" in n for n in damaged.notes))
        p.copy("whole", "yu", "book", chapter=11, evidence="Intact")
        c.advance(12)
        p.study("mo", "whole", evidence="Compare")
        self.assertEqual(p._updated_at["mo", "book", 11], 12)
        complete = assess_method(c, "mo")
        self.assertGreater(complete.efficiency, damaged.efficiency)
        self.assertFalse(complete.guided)
        c.advance(15)
        p.teach("yu", " mo ", "book", chapter=11, evidence="Correct the turn")
        self.assertEqual(p._updated_at["mo", "book", 11], 27)
        guided = assess_method(c, "mo")
        self.assertTrue(guided.guided)
        self.assertGreater(guided.efficiency, complete.efficiency)
        self.assertFalse(guided.next_chapter)
        p.teach("yu", "mo", "book", chapter=12, evidence="Saw high tide", accuracy=4,
                omission="End of verse")
        new = assess_method(c, "mo")
        self.assertTrue(new.next_chapter)
        self.assertEqual(new.next_accuracy, 4)
        self.assertFalse(new.next_ready)
        c.advance(40)
        learn(c, "book", "mo", 12)
        self.assertEqual(p._updated_at["mo", "book", 12], 67)
        self.assertEqual(p._updated_at["mo", "book", 11], 27)
        self.assertTrue(assess_method(c, "mo").next_ready)
        self.replay(c, "mo")

    def test_temporary_support_and_recalled_arts(self):
        c = bank(full=True)
        art(c)
        learn(c, "hook")
        register(c, "current", (page(11, techniques=("hook",)), page(12, requires=("oar",))))
        equip(c, "current", 11)
        c.progression.influence("loan", "yu", "aid", ("oar",), source="Ferryman")
        learn(c, "current", chapter=12)
        q = assess_method(c, "yu")
        self.assertEqual(q.borrowed, ("oar",))
        self.assertFalse(q.next_ready)
        c.progression.change("yu", "adaptation", basis="An arm through the wave",
                             reason="Crossing alone", functions=("oar",))
        self.assertTrue(assess_method(c, "yu").next_ready)
        c.progression.influence("ban", "yu", "seal", ("hook",), source="A tether")
        self.assertFalse(assess_method(c, "yu").next_ready)
        c.progression.end("ban", reason="Release")
        c.arts.retire("yu", "hook", reason="Forget the old hook")
        self.assertFalse(assess_method(c, "yu").next_ready)
        self.replay(c)

    def test_no_bonus_for_stacking_or_restoring_fit_above_attunement(self):
        c = bank(full=True)
        p = c.pathcraft
        register(c, "old", (page(9),), affinities=("reed",))
        q = equip(c, "old", 9, level="Novice")
        self.assertEqual((q.lag, q.fit), (2, F(7, 10)))
        with self.assertRaises(FrozenInstanceError):
            q.accuracy = 3
        c.people.change_form("yu", Body("Human", traits=("reed",)), reason="Reed skin")
        self.assertEqual(assess_method(c, "yu"), q)
        p.practice("yu", "old", chapter=9, level="Mastered", evidence="Held through ebb")
        practiced = assess_method(c, "yu")
        self.assertGreater(practiced.efficiency, q.efficiency)
        register(c, "new", (page(11),), quality=5, modifiers={"absorption": 200})
        learn(c, "new", chapter=11)
        p.switch("yu", "old", bridge="Turn with the tide", evidence="Retune")
        tuned = assess_method(c, "yu")
        self.assertGreater(tuned.efficiency, practiced.efficiency)
        base = c.energy.profile("yu")
        p.switch("yu", "old", auxiliary=("new",), bridge="Wear the reed", evidence="Two flows")
        self.assertEqual(assess_method(c, "yu"), tuned)
        self.assertGreater(c.energy.profile("yu").absorption_per_second, base.absorption_per_second)
        c.progression.influence("ice", "yu", "seal", ("old",), source="Frozen")
        self.assertIsNone(assess_method(c, "yu"))
        c.progression.end("ice", reason="Spring")
        self.assertEqual(assess_method(c, "yu"), tuned)
        p.switch("yu", evidence="No flow", bridge="Rest")
        self.assertIsNone(assess_method(c, "yu"))
        self.replay(c)
