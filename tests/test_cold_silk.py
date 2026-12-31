"""Play the orchard bargain, an accident or a summer without the visitor."""

import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.cold_silk import cold_silk, lift_both, one_finger, summer
from living_wuxia.second_frost import DAY, walk


class ColdSilkTests(unittest.TestCase):
    def replay(self, c):
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def unchanged(self, c, play):
        before = c.dumps()
        with self.assertRaises(ValueError):
            play(c)
        self.assertEqual(c.dumps(), before)

    def test_two_searches_and_an_unanswered_letter(self):
        c = cold_silk()
        self.assertEqual(c.reading("fold"), DAY + 12 + 9 + 3 + 18 + 4)
        first, second = c.traces.visits("walker", "release")
        self.assertEqual((first.site, first.found), ("shed", ("shelves", "note")))
        self.assertEqual((second.site, second.found), ("stones", ("line",)))
        self.assertEqual(c.atlas.position("walker"), c.atlas.position("elder"))
        seen = " ".join(row.statement for row in c.known("walker"))
        self.assertIn("Open one finger at a time", seen)
        self.assertIn("stain reaches above the nursery", seen)
        self.assertNotIn("last surge flooded", seen)
        self.assertNotIn(c.fact("nest"), seen)
        self.assertEqual(c.social.proposal("finger").participants, ("elder", "walker"))
        self.assertEqual([a.person for a in c.social.answers("finger")], ["elder"])
        self.assertFalse(c.social.agreed("finger"))
        self.replay(c)

    def test_assent_is_specific_current_and_requires_both_present(self):
        c = cold_silk()
        self.unchanged(c, one_finger)
        c.social.answer("finger", "walker", "decline")
        self.unchanged(c, one_finger)
        c.social.answer("finger", "walker", "accept")
        c.social.answer("finger", "elder", "withdraw")
        self.unchanged(c, one_finger)
        c.social.answer("finger", "elder", "accept")
        walk(c, "switch-back", actor="elder")
        self.unchanged(c, one_finger)

    def test_transfer_costs_local_time_and_only_clears_the_east(self):
        c = cold_silk()
        c.social.answer("finger", "walker", "accept")
        c.change_rate("fold", 3, "The pool runs three times as fast.")
        before = c.now
        one_finger(c)
        self.assertEqual(c.now - before, 15)
        self.assertEqual(c.wilds.active("vent"), ("upper",))
        self.assertEqual(c.wilds.pressure("damp").local_end, c.reading("fold"))
        self.assertTrue(c.discoveries.assess("bare", "shed", body="cao").possible)
        self.assertIn("white cradles", c.surveys.history("orchard")[-1].state.traces)
        c.advance(90 * DAY)
        self.assertFalse(c.wilds.active("racks"))
        self.assertEqual(c.harvest.available("pale"), 28)
        for run in (one_finger, lift_both, summer):
            self.unchanged(c, run)
        self.replay(c)

    def test_opening_both_changes_actual_conditions(self):
        c = cold_silk()
        start = c.now
        self.assertTrue(c.discoveries.assess("bare", "shed", body="cao").possible)
        lift_both(c)
        self.assertEqual(c.now - start, 5)
        self.assertFalse(c.discoveries.assess("bare", "shed", body="cao").possible)
        self.assertEqual(len(c.interiors.habitat_history("shed")), 2)
        self.assertEqual(c.wilds.active("moths"), ("wet",))
        self.assertEqual(c.wilds.pressure("wet").via, "rush")
        self.assertEqual(c.harvest.available("pale"), 28)
        self.assertFalse(c.social.agreed("finger"))
        self.unchanged(c, lift_both)
        self.unchanged(c, summer)
        self.replay(c)

    def test_summer_after_departure_has_costs_without_remote_news(self):
        c = cold_silk()
        walk(c, "switch-back")
        self.unchanged(c, lift_both)
        walk(c, "rack")
        walk(c, "water")
        c.gates.cross("outflow", "walker", anchor="The wheel", exit_plan="Rest at the mill",
                      reason="Follow the water to the ruined mill.")
        seen = c.known("walker")
        summer(c)
        self.assertEqual(c.atlas.position("walker"), "mill")
        self.assertEqual(c.known("walker"), seen)
        self.assertEqual(c.reading("fold"), 180 * DAY)
        self.assertEqual(c.harvest.history("pale")[-1].when, 90 * DAY)
        self.assertEqual(c.harvest.balance("pale").discarded, 4)
        self.assertEqual(c.harvest.available("pale"), 24)
        self.assertEqual(c.harvest.available("bruised"), 6)
        self.assertEqual(c.services.quote("wrap").service.capacity, 4)
        self.assertEqual(c.wilds.active("vent"), ("silk",))
        self.assertFalse(c.wilds.active("racks"))
        self.assertTrue(c.traces.intact("peg holes"))
        self.unchanged(c, summer)
        self.replay(c)

    def test_name_collision_precedes_any_work(self):
        c = cold_silk()
        c.wilds.disturb("wet", "moths", "Rain on the cradles.", "Pearls of water.")
        self.unchanged(c, lift_both)
        c.traces.leave("peg holes", "shed", c.traces.get("shelves").sign)
        self.unchanged(c, summer)

    def test_late_repair_and_missing_fruit_do_not_rewrite_history(self):
        c = cold_silk()
        c.social.answer("finger", "walker", "accept")
        c.advance(90 * DAY - c.now - 4)
        self.unchanged(c, one_finger)
        self.unchanged(c, lift_both)
        c.harvest.use("pale", 25, reason="The first dispatch.")
        self.unchanged(c, summer)


if __name__ == "__main__":
    unittest.main()
