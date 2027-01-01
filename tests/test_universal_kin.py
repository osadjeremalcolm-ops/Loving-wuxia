"""A family's view, a biological history and a player's knowledge can disagree."""

import unittest

from living_wuxia import Chronicle
from living_wuxia.universal_kin import resolve


def enter(family, **other):
    from living_wuxia.universal import start_world
    return start_world(seed="white-hill", blueprint={
        "name": "Mu Yun", "age": 15, "people": "human", "family": family, **other})


class UniversalKin(unittest.TestCase):
    def test_seventh_son_in_a_declining_house(self):
        c = enter(dict(kind="birth", parents=2, grandparent=True, ordinal="son",
                       order=7, siblings=6, treasury=4,
                       status="declining", belief="His channels will never open.",
                       members=[dict(role="parent", name="Mu He", rank=3),
                                dict(role="kin-elder", name="Mu Xue", relation="aunt",
                                     state="away", age=48, profession="architect")]))
        c = Chronicle.loads(c.dumps())
        self.assertEqual(c.lives.current("player")["gender"], "Male")
        self.assertEqual(c.lineages.ancestors("player"),
                         {"parent": 1, "second-parent": 1, "grandparent": 2})
        self.assertEqual(c.people.person("parent").name, "Mu He")
        self.assertEqual(c.progression.get("parent").rank, 3)
        self.assertEqual(c.atlas.position("kin-elder"), "market")
        self.assertNotIn("kin-elder", c.lineages.ancestors("player"))
        brothers = [k.person for k in c.households.kin("hearth", "player")
                    if k.relation == "older brother"]
        self.assertEqual(len(brothers), 6)
        for brother in brothers:
            self.assertGreater(c.longevity.exposure(brother).age, 15)
            self.assertIn("parent", c.lineages.ancestors(brother))
        self.assertEqual(c.social.standing("parent", "player")["family opinion"],
                         "His channels will never open.")
        self.assertNotIn("His channels will never open.", str(c.known("player")))
        self.assertEqual(c.markets.balance("hearth"), 4)
        self.assertFalse(c.households.can_act("hearth", "treasury", "player"))

    def test_adoption_records_affinity_and_a_separate_project(self):
        c = enter(dict(kind="adopted", siblings=0, members=[
            dict(role="parent", people="crane", ambition="Repair a broken saddle.",
                 exercise="threading a harness needle", state="home")]))
        self.assertEqual(c.lineages.ancestors("player"), {})
        self.assertTrue(c.households.kin_history("hearth", "parent", "player", "adoptive parent"))
        c.intervals.begin("observe", "player", c.reading("sky") + 11, activity="Rest at home.",
                          limits="Eleven minutes.", interrupt_for="Immediate danger.")
        c.background.run()
        c = Chronicle.loads(c.dumps())
        trial, = c.training.history("hearth/parent")
        self.assertEqual(trial.work, "threading a harness needle")
        self.assertEqual(c.training.get("hearth/parent").person, "parent")

    def test_orphan_and_no_family_have_distinct_histories(self):
        c = enter({"kind": "orphan", "siblings": 0})
        self.assertEqual(c.people.experience("second-parent").state, "ended")
        self.assertIn("player", c.lineages.descendants("second-parent", living=True))
        c = enter({"kind": "none"})
        self.assertEqual(c.lineages.ancestors("player"), {})
        self.assertNotIn("hearth", c.people.person("player").households)

    def test_newcomer_sees_a_stranger_while_house_remembers_them(self):
        c = enter(dict(kind="birth", parents=1, grandparent=False, siblings=0,
                       name="Three Crow Court", members=[
                           dict(role="parent", name="Mu Huai", state="home")]),
                  arrival="transmigrated")
        self.assertEqual(c.lineages.ancestors("player"), {"parent": 1})
        self.assertTrue(c.social.history("parent", "player"))
        view = c.scenes.resume().render() + c.panels.folio() + c.continuity.player().render()
        self.assertNotIn("Three Crow Court", view)
        self.assertNotIn("Mu Huai", view)

    def test_correlated_inputs_and_malformed_rows(self):
        p = dict(district="Blue Reef", surname="Mu", name="Mu Yun", gender="Male",
                 people="human", age="15", clan="")
        for seed in range(12):
            family = resolve(str(seed), {"siblings": 0, "members": [
                {"role": "parent", "state": "home"}]}, p)
            self.assertEqual(family["order"], 1)
            self.assertEqual(family["members"][0]["state"], "home")
        for bad in ({"ordinal": "daughter"}, {"order": 7, "siblings": 2},
                    {"kind": "none", "history": "A family"}, {"treasury": True},
                    {"members": [{"role": "parent", "age": 12, "state": "home"}]},
                    {"members": [{"role": "kin-guardian"}]},
                    {"members": [{"role": "parent"}] * 2},
                    {"members": [{"role": "parent", "unknown": "value"}]},
                    {"kind": "orphan", "members": [{"role": "parent", "state": "away"}]}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                resolve("three", bad, p)
