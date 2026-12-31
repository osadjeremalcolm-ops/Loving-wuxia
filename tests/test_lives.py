"""Character draws belong to one life. A player panel shows the selected witness."""

import json
import unittest
from unittest.mock import patch

from living_wuxia.chronicle import Chronicle
from living_wuxia.identity import Body, Person
from living_wuxia.census import Census, Count
from living_wuxia.willow_courier import LOAD, willow_courier, cross
from living_wuxia.antler_record import antler_record
from living_wuxia.reed_lottery import candidates, reed_lottery, try_cup
from living_wuxia.both_shoes import both_shoes
from living_wuxia.last_lantern import last_lantern


class Rules(unittest.TestCase):
    def replay(self, c):
        save = c.dumps()
        with patch("living_wuxia.lives.randbelow", side_effect=AssertionError):
            restored = Chronicle.loads(save)
        self.assertEqual(restored.dumps(), save)
        return restored

    def rejected(self, c, callback, *args, **kwargs):
        save = c.dumps()
        with self.assertRaises((TypeError, ValueError, KeyError)):
            callback(*args, **kwargs)
        self.assertEqual(c.dumps(), save)


class StartingLives(Rules):
    def test_bins_include_both_ends(self):
        for ticket, value in ((1, "roe"), (44, "roe"), (45, "net"),
                              (71, "net"), (72, "salt"), (80, "salt")):
            c = candidates()
            result = c.lives.draw("student", "family", ticket=ticket)
            self.assertEqual(result.value, value)
            self.assertEqual((result.table.total, result.table.revision), (80, 1))
            self.assertEqual(self.replay(c).lives.history("student")[-1], result)

    def test_fresh_draw_first_then_exact_ticket_on_replay(self):
        c = candidates()
        with patch("living_wuxia.lives.randbelow", return_value=75) as method:
            first = c.lives.draw("student", "family")
        method.assert_called_once_with(80)
        self.assertEqual((first.ticket, first.value), (76, "salt"))
        self.replay(c)

    def test_bad_tickets_and_no_silent_reroll(self):
        c = candidates()
        for invalid in (0, -1, 1.0, 81, True):
            self.rejected(c, c.lives.draw, "student", "family", ticket=invalid)
        self.rejected(c, c.lives.draw, "student", "family", ticket=75, reroll="again")
        c.lives.draw("student", "family", ticket=75)
        self.rejected(c, c.lives.draw, "student", "family", ticket=12)
        self.rejected(c, c.lives.draw, "student", "name", reroll="again")

    def test_local_weighting_and_reference_population(self):
        c = candidates()
        l = c.lives
        l.begin("brother", "Senior pupils", concept="A different selection")
        l.weigh("brother", "family", [("net", 1)], basis="One eligible boat")
        self.assertEqual(l.draw("brother", "family", ticket=1).value, "net")
        self.assertEqual(l.table("student", "family").total, 80)
        self.assertEqual(self.replay(c).lives.concept("brother"), ("Senior pupils",
                                                                    "A different selection"))

    def test_partition_cannot_invent_extra_people(self):
        c = candidates()
        c.censuses.record("uncertain", "bay", Census(Count(79, 80)), boundary="Home port",
                          meaning="Estimated residents", source="Ink under water")
        for series, n in (("winter", 81), ("uncertain", 80), ("unknown", 80)):
            self.rejected(c, c.lives.weigh, "student", "region", [("bay", n)],
                          basis="The list", census=series)

    def test_tables_are_fixed_before_any_result(self):
        c = candidates()
        for invalid in ([], [("salt", 1), (" salt ", 2)], [("x", True)], [("x", 0)]):
            self.rejected(c, c.lives.weigh, "student", "craft", invalid, basis="Mooring")
        self.rejected(c, c.lives.weigh, "student", "craft", [("x", 1)],
                      depends=("family",), basis="Mooring")
        self.rejected(c, c.lives.weigh, "student", "family", [("net", 5)], basis="Change")

    def test_reroll_invalidates_only_changed_dependants(self):
        c = candidates()
        l = c.lives
        l.draw("student", "family", ticket=26)
        for field, parent in (("trade", "family"), ("mentor", "trade"), ("eye", "name")):
            weights = [["ordinary", 8], ["quick", 2]]
            l.weigh("student", field, weights, depends=(parent,), basis="An old tally")
            weights[0][1] = 1
            self.assertEqual(l.draw("student", field, ticket=8).value, "ordinary")
        l.weigh("student", "purse", [("low", 1)], depends=("mentor",), basis="Terms")
        same = l.draw("student", "family", ticket=35, reroll="Use another reed")
        self.assertFalse(same.invalidated)
        row = l.draw("student", "family", ticket=53, reroll="Player's last reed")
        self.assertEqual(row.invalidated, ("trade", "mentor", "purse"))
        self.rejected(c, l.draw, "student", "purse", ticket=1)
        c = self.replay(c)
        self.assertEqual(c.lives.current("student"),
                         {"family": "net", "name": "Bao", "eye": "ordinary"})
        self.assertEqual(len(c.lives.history("student")), 7)

    def test_live_profile_is_a_person_and_has_no_creation_reroll(self):
        c = reed_lottery()
        self.assertEqual(c.people.person("student").communities, ("net",))
        self.assertEqual(c.people.person("student").familiar_skills, ("Fit floats",))
        self.assertEqual(c.atlas.position("student"), "school")
        self.assertEqual(c.censuses.history("winter")[-1].totals.residents.low, 80)
        self.rejected(c, c.lives.draw, "student", "family", reroll="Change career")
        self.rejected(c, c.lives.choose, "student", "wealth", "Royal", reason="An amendment")

    def test_bad_entry_cannot_leave_a_second_person(self):
        c = candidates()
        def enter(name, place):
            c.lives.enter("student", Person(name), Body("Human"), place=place, reason="Visit")
        self.rejected(c, enter, "Bao", "school")
        c.lives.draw("student", "family", ticket=14)
        self.rejected(c, enter, "Lin", "school")
        self.rejected(c, enter, "Bao", "unknown")
        enter("Bao", "school")
        self.rejected(c, enter, "Bao", "bay")
        self.replay(c)

    def test_missing_ticket_never_resamples(self):
        raw = json.loads(reed_lottery().dumps())
        next(e for e in raw["events"] if e[:2] == ["life", "draw"])[4] = None
        with patch("living_wuxia.lives.randbelow", side_effect=AssertionError):
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(raw))

    def test_two_distinct_openings_leave_the_first_reply_open(self):
        child, elder = both_shoes(), last_lantern()
        self.assertEqual(self.replay(child).atlas.position("child"), "loft")
        self.assertEqual(child.atlas.position("caller"), "street")
        self.assertTrue(self.replay(elder).people.practice("master", "folding step").teaching)
        self.assertFalse(elder.known("master", "lock"))
        self.assertFalse(child.known("child", "shoes"))


class LivingRecords(Rules):
    def test_untested_apprentice_can_learn_a_sound_without_receiving_a_grade(self):
        c = reed_lottery()
        self.assertEqual(c.roots.root("student").grade, "Earth")
        self.assertNotIn("Earth", c.lives.panel("student", classic=True))
        self.assertNotIn("Wood", c.lives.panel("student"))
        try_cup(c)
        panel = self.replay(c).lives.panel("student")
        self.assertIn("One low note.", " ".join(panel.split()))
        self.assertNotIn("No leaf visible", panel)
        self.assertNotIn("Earth", panel)
        self.assertNotIn("salt water", panel)
        self.rejected(c, try_cup, c)

    def test_child_does_not_know_what_a_beast_wants(self):
        c = antler_record()
        focused = c.lives.panel("keeper", heading="Rain elk", fields=("Sound", "Secret"))
        self.assertIn("Rumour", focused)
        self.assertIn("fish seller", focused)
        for hidden in ("bridge", "Secret", "jaw", "last crossing", "Harness"):
            self.assertNotIn(hidden, focused)
        self.assertNotIn("fish seller", c.lives.panel("elk"))
        self.rejected(c, c.lives.pin, "elk", "Sound", "visitor", index=0, evidence="known")
        self.rejected(c, c.lives.pin, "keeper", "Secret", "visitor", index=-1, evidence="known")
        self.rejected(c, c.lives.pin, "keeper", "Purse", "visitor", index=0, evidence="known")

    def test_showing_the_complete_panel_never_adds_an_account_or_takes_time(self):
        c = willow_courier()
        raw = c.dumps()
        classic = c.lives.panel("yan", classic=True, purse=True, clock=True)
        self.assertTrue(all(len(line) == 38 for line in classic.splitlines()))
        self.assertIn("CULTIVATOR STATUS", classic)
        self.assertIn("Artifact Refining", classic)
        self.assertIn("26 coppers", classic)
        self.assertNotIn("second tide", classic)
        partial = c.lives.panel("yan", fields=("Age", "Ferry"), heading="Today", clock=True)
        self.assertIn("09:20", partial)
        self.assertNotIn("Water", partial)
        self.assertNotIn("26 coppers", partial)
        self.assertEqual(c.dumps(), raw)

    def test_unpin_preserves_history(self):
        c = antler_record()
        c.lives.unpin("keeper", "Offer")
        self.assertNotIn("stone", self.replay(c).lives.panel("keeper"))
        self.assertEqual(len(c.known("keeper", "visitor")), 3)

    def test_courier_makes_the_boat_with_both_articles(self):
        c = willow_courier()
        receipt = cross(c)
        self.assertIn("09:45", receipt)
        self.assertIn("26 → 21", receipt)
        self.assertNotIn("bowl", receipt)
        self.assertNotIn("departure", c.lives.panel("yan"))
        self.assertEqual(c.reading("willow"), 585)
        self.assertEqual(c.atlas.position("yan"), "ox")
        self.assertEqual({c.escorts.cargo("morning", k).place for k in LOAD}, {"ox"})
        self.assertEqual(c.markets.balance("crew"), 2)
        self.assertEqual(c.markets.balance("stall"), 3)
        restored = self.replay(c)
        self.assertIn("White Ox landing", restored.lives.panel("yan"))
        self.rejected(restored, cross, restored)

    def test_missed_ferry_or_missing_cash_keeps_the_decision_open(self):
        for case in ("later", "cash", "cancelled"):
            c = willow_courier()
            if case == "later":
                c.advance(5)
            elif case == "cash":
                c.markets.pay("yan", "wen", 22, "A favour")
            else:
                c.atlas.set_route_conditions("ferry", closed=True, reason="Storm")
            self.rejected(c, cross, c)

    def test_receipt_uses_only_public_names_and_the_current_personal_ledger(self):
        c = willow_courier()
        c.markets.fund("yan", 3, "The patron is Uncle Er")
        c.markets.pay("yan", "hidden", 5, "Books")
        self.rejected(c, c.lives.receipt, "yan", "Money", since=1, captions=("Pay",))
        receipt = c.lives.receipt("yan", "Money", since=1, captions=("Work", "Supper"))
        self.assertIn("+3", receipt)
        self.assertIn("26 → 24", receipt)
        self.assertNotIn("Uncle Er", receipt)
        self.assertNotIn("hidden", receipt)
