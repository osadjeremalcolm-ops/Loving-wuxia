"""Ecology, wild formation, migration and losses across local seasons."""

from fractions import Fraction
import json
import unittest

from living_wuxia import Chronicle, Habitat, Place
from living_wuxia.wilds import Ecology, TreasureSource
from living_wuxia.comb_deer import DULL, FINE, YEAR, comb_deer, cut, lift
from living_wuxia.dawn_plum import dawn_plum, open_plum
from living_wuxia.orchard_bridge import open_yard, orchard_bridge
from living_wuxia.soft_thunder import DAY, new_growth, screen, soft_thunder


class WildPlaces(unittest.TestCase):
    def replay(self, c):
        raw = c.dumps()
        restored = Chronicle.loads(raw)
        self.assertEqual(restored.dumps(), raw)
        return restored

    def reject(self, c, operation, *args, **kwargs):
        raw = c.dumps()
        with self.assertRaises((TypeError, KeyError, ValueError)):
            operation(*args, **kwargs)
        self.assertEqual(c.dumps(), raw)

    def test_changes_reach_different_links_on_different_days(self):
        c = soft_thunder()
        self.assertEqual(c.wilds.dependants("beetles"), ("cats",))
        self.reject(c, new_growth, c)
        c.advance(DAY)
        new_growth(c)
        self.assertEqual(c.atlas.delivered("echo")["inner fans"], DAY)
        screen(c)
        self.assertFalse(c.wilds.active("fans"))
        self.assertEqual(c.wilds.active("cats"), ("prints",))
        c.advance(90 * DAY - 1)
        self.assertFalse(c.wilds.active("goats"))
        c = self.replay(c)
        c.advance(1)
        self.assertEqual(c.wilds.active("goats"), ("graze",))
        self.assertEqual(c.atlas.delivered("echo")["outer fans"], 90 * DAY)
        self.assertFalse(c.known("child", "stone"))

    def test_averting_an_effect_does_not_change_earlier_evidence(self):
        c = soft_thunder()
        c.wilds.resolve("prints", "A new drum draws the cats to the village.")
        c.advance(DAY)
        w = self.replay(c).wilds
        self.assertFalse(w.active("cats"))
        self.assertEqual(w.pressure("prints").via, "quiet")
        self.assertIn("new drum", w.pressure("prints").resolution)
        self.reject(c, c.wilds.resolve, "prints", "Twice")
        self.reject(c, c.wilds.disturb, "skip", "goats", "No more calls", "Grass", via="quiet")

    def test_response_clock_follows_the_destination(self):
        c = soft_thunder()
        c.add_world("sanctum", 3, parent="ridge")
        c.atlas.add_place("hall", Place("sanctum", "Hall of the long echo"))
        w = c.wilds
        w.add("temple", Ecology("hall", "Temple", "Listen to drums", "Take pilgrims", ("fans",)))
        w.disturb("want", "temple", "No more skins", "Rattle", delay=9, via="dry")
        c.advance(2)
        c.change_rate("sanctum", Fraction(1, 2), "The bell cracks.")
        c.advance(5)
        self.assertFalse(w.active("temple"))
        c.advance(1)
        self.assertEqual(self.replay(c).wilds.active("temple"), ("want",))

    def test_a_competitor_drew_from_the_same_season(self):
        c = comb_deer()
        earlier, current = c.wilds.history("fans")
        self.assertEqual((earlier.formed, earlier.lost), (18, 18))
        self.assertEqual(current.formed, 9)
        self.assertEqual((current.available(FINE), current.available(DULL)), (4, 3))
        lift(c)
        self.reject(c, lift, c)
        c.markets.buy("hao", "maker", "rival", 2, share="extra")
        self.assertEqual(c.harvest.available("yan") + c.harvest.available("extra"), 6)
        self.assertEqual(c.markets.balance("maker"), 0)
        self.assertEqual(c.harvest.crop("hao").planted_by, "fans")
        updated = self.replay(c).wilds.history("fans")[-1]
        gathered = sum(c.harvest.balance(k).total for k in updated.gathered)
        self.assertEqual(updated.formed, sum(n for _, n in updated.remaining) + gathered)

    def test_bad_gathering_does_not_consume_wild_stock(self):
        c = comb_deer()
        w = c.wilds
        options = dict(collector="maker", method="Lift", owner="maker", remains="Trees")
        self.reject(c, w.gather, "fans", FINE, "hao", 2, **options)
        self.reject(c, w.gather, "fans", FINE, "mine", True, **options)
        self.reject(c, w.gather, "fans", FINE, "mine", 5, **options)
        self.reject(c, w.gather, "fans", FINE, "mine", 2, shelf_life=0, **options)
        c.atlas.add_place("hill", Place("lake", "Pass"))
        c.atlas.locate("maker", "hill", reason="Follow the herd.")
        self.reject(c, w.gather, "fans", FINE, "mine", 2, **options)
        self.assertEqual(w.history("fans")[-1].available(FINE), 4)

    def test_deterioration_keeps_dull_fans_available_until_removed(self):
        c = comb_deer()
        lift(c)
        w = c.wilds
        c.advance(YEAR)
        self.reject(c, w.season, "fans", FINE, 1, evidence="Still goods on the ground")
        self.reject(c, w.change, "fans", DULL, 4, reason="Too many")
        self.reject(c, w.change, "fans", DULL, 1, into=DULL, reason="No change")
        w.change("fans", DULL, 3, reason="Broke over winter.")
        w.season("fans", FINE, 0, evidence="No fans this season.")
        self.assertEqual(self.replay(c).wilds.history("fans")[-1].formed, 0)

    def test_recovery_needs_both_a_site_and_a_full_new_season(self):
        c = comb_deer()
        w = c.wilds
        lift(c)
        w.change("fans", DULL, 3, reason="Windfall for winter.")
        cut(c)
        c.advance(YEAR * 2)
        self.reject(c, w.season, "fans", FINE, 12, evidence="No site")
        c.interiors.habitat("ring", Habitat(("marked trunks", "deer return")),
                            reason="The herd follows planted resin trees.")
        self.reject(c, w.season, "fans", FINE, 12, evidence="Herd still away")
        w.resolve("gone", "A scout leads them back.")
        c.advance(YEAR - 1)
        self.reject(c, w.season, "fans", FINE, 1, evidence="Too early")
        c.advance(1)
        w.season("fans", FINE, 1, evidence="Only one adult sheds.")
        self.assertEqual(self.replay(c).wilds.history("fans")[-1].formed, 1)

    def test_a_singular_source_stays_exhausted(self):
        c = dawn_plum()
        open_plum(c, ("daughter",))
        self.assertFalse(c.known("musician", "morning"))
        self.assertEqual(c.known("daughter", "morning")[0].statement, c.fact("dawn"))
        self.reject(c, open_plum, c, ("daughter",))
        c.advance(YEAR * 3)
        self.reject(c, c.wilds.season, "last", "Moon plum", 1, evidence="A second dawn")
        self.assertEqual(self.replay(c).harvest.balance("plum").used, 1)

    def test_the_recording_has_one_release_and_no_second_fruit(self):
        c = dawn_plum()
        open_plum(c, ("musician", "daughter"), record=True)
        self.assertIn("Laughter lost", c.creation.get("wax").finish.evidence)
        self.assertEqual(c.harvest.available("plum"), 0)
        action = ("trill", "musician", ("wax",))
        c.creation.activate(*action, target="Pin", result="One whistle.")
        self.reject(c, c.creation.activate, *action, target="Pin", result="Two whistles.")
        self.assertEqual(self.replay(c).creation.link("trill").charges, 0)

    def test_wrong_listener_or_spoiled_fruit_teaches_nobody(self):
        c = dawn_plum()
        self.reject(c, open_plum, c, ("daughter", "missing"))
        self.assertFalse(c.known("daughter", "morning"))
        c.advance(90)
        self.reject(c, open_plum, c, ("musician",), record=True)
        self.assertEqual(self.replay(c).harvest.balance("plum").spoiled, 1)

    def test_the_crossing_costs_stock_and_leaves_a_path(self):
        c = orchard_bridge()
        self.assertIsNone(c.atlas.plan("ford", "mill", actor="lead", load=35))
        self.assertIsNotNone(c.atlas.plan("ford", "mill", actor="lead", load=12))
        open_yard(c)
        self.assertEqual(c.harvest.balance("winter").discarded, 12)
        self.assertFalse(c.atlas.conditions("bridge").closed)
        self.assertEqual(c.atlas.position("lead"), "yard")
        self.assertEqual(c.atlas.route("gate").duration, 6)
        self.assertEqual(self.replay(c).wilds.active("traders"), ("short",))

    def test_a_false_yield_on_replay_is_rejected(self):
        c = comb_deer()
        lift(c)
        raw = json.loads(c.dumps())
        raw["events"][-1][5] = 5
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(raw))

    def test_invalid_support_has_no_effect(self):
        c = soft_thunder()
        self.reject(c, c.wilds.add, "mouse", Ecology("cave", "Mouse", "Eats", "Runs", ("grain",)))
        self.reject(c, c.wilds.register, "stone", TreasureSource(
            "missing", "pebble", "Stone fall", "Smooth", "Pull", "Keep bank", "Pass"))
