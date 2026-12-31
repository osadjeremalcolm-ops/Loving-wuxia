"""Scale I. A world can have two names, many realms and no open roads."""

from dataclasses import replace
import json
import unittest

from living_wuxia import Chronicle
from living_wuxia.cosmology import Cluster, LOCAL_CLUSTER, SCALE, WORLD_CLASSES, WorldProfile


class CosmologyTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky")
        c.add_world("drum", 3, parent="sky")
        c.add_world("gallery")
        c.add_world("box", 2, parent="gallery")
        self.map = c.cosmos
        self.sky = self.map.reed_sky("sky")
        self.drum = WorldProfile("Hollow Drum", "Released Inner World", "Spring rains",
                                 classification="Ordinary", aliases=("Apricot Heaven",))
        self.map.chart("drum", self.drum, cluster=LOCAL_CLUSTER, reason="Two paths meet")

    def test_reference_estimates_do_not_populate_the_map_or_open_a_gate(self):
        self.assertEqual((SCALE.worlds_per_universe, SCALE.worlds_per_multiverse),
                         (10**13, 10**18))
        self.assertEqual(SCALE.local_worlds, 3000)
        self.assertEqual(set(WORLD_CLASSES), {
            "Fragmented", "Lesser", "Ordinary", "Spirit", "Greater", "Grand",
            "Sacred", "Immortal", "Primordial", "Transcendent",
        })
        self.assertEqual(self.sky.cluster, LOCAL_CLUSTER)
        self.assertEqual((self.sky.profile.name, self.sky.profile.classification),
                         ("Reed Sky", "Grand"))
        self.assertEqual(self.map.members(LOCAL_CLUSTER), ("drum", "sky"))
        self.assertEqual(self.map.crossings("sky", "drum", mode="body"), ())
        self.assertEqual(self.c.now, 0)

    def test_nested_realms_follow_the_world_while_their_clocks_keep_running(self):
        m, c = self.map, self.c
        m.chart("gallery", WorldProfile("Gallery", "Fold", "Tree shade"),
                parent="drum", reason="Shadow falls")
        m.chart("box", WorldProfile("Royal Box", "Dream", "The sleeper"),
                parent="gallery", reason="A dream within the fold")
        self.assertEqual(m.members(LOCAL_CLUSTER), ("drum", "sky"))
        self.assertEqual(m.shared("box", "drum"), "World")
        self.assertEqual(m.shared("box", "sky"), "World cluster")
        c.advance(4)
        far = replace(LOCAL_CLUSTER, cluster="distant")
        m.revise("drum", self.drum, cluster=far, reason="The spring current shifts")
        c.advance(2)
        self.assertEqual(m.shared("box", "sky"), "Star Sea")
        self.assertEqual(m.members(LOCAL_CLUSTER), ("sky",))
        self.assertEqual(m.members(far), ("drum",))
        self.assertEqual([p.cluster for p in m.history("drum")], [LOCAL_CLUSTER, far])
        self.assertEqual([c.reading(k) for k in ("sky", "drum", "gallery", "box")],
                         [6, 18, 6, 12])
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(restored.cosmos.history("drum"), m.history("drum"))
        self.assertEqual(restored.cosmos.shared("box", "sky"), "Star Sea")
        self.assertEqual(restored.dumps(), c.dumps())

    def test_matching_local_names_under_distinct_skies_do_not_merge_worlds(self):
        for key, field, scope in (("a", "star_sea", "Universe"),
                                  ("b", "universe", "Multiverse"),
                                  ("c", "multiverse", "Many Shores")):
            self.c.add_world(key)
            self.map.chart(key, self.drum, cluster=replace(LOCAL_CLUSTER, **{field: key}),
                           reason="Different stars seen from the same named landing")
            self.assertEqual(self.map.shared("sky", key), scope)
        self.assertEqual(self.map.worlds_named("apricot HEAVEN"), ("a", "b", "c", "drum"))
        self.assertEqual(self.map.worlds_named("Hollow Drum"), ("a", "b", "c", "drum"))
        self.assertEqual(self.map.members(LOCAL_CLUSTER), ("drum", "sky"))

    def test_invalid_placements_leave_no_partial_changes_or_journal_entries(self):
        m = self.map
        m.chart("gallery", WorldProfile("Gallery", "Fold", "A branch"),
                parent="drum", reason="Shadow")
        before = self.c.dumps()
        for bad in (
            lambda: Cluster("a", "b", "c", " "),
            lambda: replace(self.drum, name=" "),
            lambda: replace(self.drum, classification="World Lord"),
            lambda: m.chart("unknown", self.drum, cluster=LOCAL_CLUSTER, reason="No clock"),
            lambda: m.chart("drum", self.drum, cluster=LOCAL_CLUSTER, reason="Duplicate"),
            lambda: m.chart("box", self.drum, reason="No address"),
            lambda: m.chart("box", self.drum, parent="sky", cluster=LOCAL_CLUSTER, reason="Two"),
            lambda: m.chart("box", self.drum, parent="unknown", reason="Missing"),
            lambda: m.revise("drum", self.drum, parent="drum", reason="Self"),
            lambda: m.revise("drum", self.drum, parent="gallery", reason="Cycle"),
            lambda: m.revise("drum", self.drum, parent="sky", reason=" "),
        ):
            with self.subTest(line=bad.__code__.co_firstlineno):
                with self.assertRaises((TypeError, ValueError, KeyError)):
                    bad()
                self.assertEqual(self.c.dumps(), before)
                self.assertEqual(m.get("drum").cluster, LOCAL_CLUSTER)
                self.assertEqual(m.get("gallery").parent, "drum")

    def test_old_journal_remains_old_until_charted_and_accounts_remain_private(self):
        c = Chronicle()
        c.add_world("sky")
        c.tell("child", "horizon", "Grandfather", "The world ends at the hill.")
        old = c.dumps()
        c = Chronicle.loads(old)
        self.assertEqual(c.dumps(), old)
        c.cosmos.reed_sky("sky")
        data = json.loads(c.dumps())
        self.assertEqual(data["format"], "lw-18")
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(restored.cosmos.get("sky"), self.sky)
        self.assertEqual([r.statement for r in restored.known("child")],
                         ["The world ends at the hill."])
        self.assertFalse(restored.known("passerby"))
        data["format"] = "lw-17"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
