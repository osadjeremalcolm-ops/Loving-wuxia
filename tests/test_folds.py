"""Conversational play and privacy across the four folds of IV.14."""

from fractions import Fraction as F
import json
import unittest

from living_wuxia import Body, Chronicle, Person, Place


class FoldTests(unittest.TestCase):
    def setUp(self):
        self.c = c = Chronicle()
        c.add_world("coast", 3, reading=120)
        c.atlas.add_place("inn", Place("coast", "Little Summer"))
        for key in ("Lu", "An", "Cui", "Bai", "Nan", "Diao"):
            c.people.add_person(key, Person(key), Body("Guest"), place="inn")
        self.f = c.folds

    def open_sheet(self):
        self.f.start("fish", "inn", "Winter market", ["Lu", "An", "Cui", "Bai"],
                     teller="Nan")
        for who, art in (("Lu", "Whiskers"), ("An", "Reins"), ("Cui", "Sleeves")):
            self.f.draw("fish", who, art, ("thin", "thick"))
        self.f.draw("fish", "Bai", "A snowy roof")

    def test_only_the_current_pair_of_ends_survives_in_public(self):
        order = ["Lu", "An", "Cui"]
        self.f.start("pond", "inn", "Garden", order, ink="Warm red", moving_minutes=15)
        order.reverse()
        self.assertEqual(self.f.view("pond").next_painter, "Lu")
        self.f.draw("pond", "Lu", "Hidden crab", ("short", "long"))
        self.f.move_ink("pond", "Secret claws stirring", ends=("forked", "hooked"))
        first = self.f.view("pond")
        self.assertEqual(first.ends, ("forked", "hooked"))
        self.assertFalse(first.drawings or first.changes)
        self.f.draw("pond", "An", "Peonies", ("bent", "pale"))
        resumed = Chronicle.loads(self.c.dumps())
        preview = resumed.folds.view("pond")
        self.assertEqual((preview.turns, preview.next_painter), (2, "Cui"))
        self.assertEqual(preview.ends, ("bent", "pale"))
        for secret in ("forked", "Hidden crab", "Secret claws", "Peonies"):
            self.assertNotIn(secret, repr(preview))
        resumed.folds.draw("pond", "Cui", "A bench", ("left", "right"))
        resumed.folds.draw("pond", "Lu", "A pot")
        opened = resumed.folds.view("pond")
        self.assertIsNone(opened.next_painter)
        self.assertEqual(opened.ends, ())
        self.assertEqual(opened.drawings, (("Lu", "Hidden crab"), ("An", "Peonies"),
                                           ("Cui", "A bench"), ("Lu", "A pot")))
        self.assertEqual(opened.changes, ("Secret claws stirring",))
        self.assertEqual(first.turns, 1)
        self.assertEqual(self.c.now, 0)

    def test_invalid_turns_and_tallies_do_not_change_the_private_journal(self):
        self.f.start("game", "inn", "Tea house", ("An", "Bai"))
        self.f.draw("game", "An", "Bench", ["high", "low"])
        before = self.c.dumps()
        for attempt in (
            lambda: self.f.start("game", "inn", "New", ("Lu",)),
            lambda: self.f.start("twice", "inn", "New", ("Lu", " Lu ")),
            lambda: self.f.start("empty", "inn", "New", ()),
            lambda: self.f.start("ghost", "inn", "New", ("unknown",)),
            lambda: self.f.draw("game", "An", "Redo", ("left", "right")),
            lambda: self.f.draw("game", "Bai", "Pot", "ab"),
            lambda: self.f.draw("game", "Bai", "Pot", ("left",)),
            lambda: self.f.tell("game", "Lu", "Too early"),
            lambda: self.f.move_ink("game", "Ordinary ink cannot walk"),
            lambda: self.f.vote("game", {}),
        ):
            with self.assertRaises((ValueError, TypeError, KeyError)):
                attempt()
            self.assertEqual(self.c.dumps(), before)

    def test_four_painters_and_a_teller_can_finish_without_ink_or_time(self):
        self.open_sheet()
        self.f.tell("fish", "Nan", "The fish delivered the wrong building.")
        self.f.tell("fish", "An", "Somebody tried to bridle the harbour.")
        before = self.c.dumps()
        for counts in ({"An": 3}, {"Nan": 1, "Lu": 3}, {"Nan": 0, "An": 0},
                       {"Nan": 1, "An": True}, {"Nan": -1, "An": 4}):
            with self.assertRaises(ValueError):
                self.f.vote("fish", counts)
        self.assertEqual(self.c.dumps(), before)
        self.assertEqual(self.f.vote("fish", {"An": 3, "Nan": 7}), "Nan")
        with self.assertRaises(ValueError):
            self.f.draw("fish", "Lu", "Replacement")
        with self.assertRaises(ValueError):
            self.f.vote("fish", {"An": 9, "Nan": 1})
        with self.assertRaises(ValueError):
            self.f.tell("fish", "Diao", "Another ending")
        self.assertEqual(Chronicle.loads(self.c.dumps()).folds.view("fish").winner, "Nan")

    def test_tie_opens_a_local_week_for_other_guests(self):
        self.open_sheet()
        self.f.tell("fish", "An", "Snow fell upwards.")
        self.f.tell("fish", "Bai", "It was a travelling inn.")
        self.assertIsNone(self.f.vote("fish", {"An": 2, "Bai": 2}))
        self.assertEqual(self.f.view("fish").house_until, 120 + 7 * 1440)
        self.c.advance(1440)  # three days at the inn
        self.c.change_rate("coast", 1, "The tide stilled")
        self.f.tell("fish", "Diao", "We had all ordered a houseboat.")
        self.c.advance(4 * 1440 - F(1, 2))
        votes = {"An": 2, "Bai": 2, "Diao": 5}
        with self.assertRaises(ValueError):
            self.f.vote("fish", votes)
        resumed = Chronicle.loads(self.c.dumps())
        resumed.advance(F(1, 2))
        self.assertIsNone(resumed.folds.view("fish").house_until)
        self.assertEqual(resumed.folds.vote("fish", votes), "Diao")
        self.assertEqual(Chronicle.loads(resumed.dumps()).dumps(), resumed.dumps())

    def test_ink_expires_at_the_local_limit_and_bad_replay_is_rejected(self):
        self.f.start("reed", "inn", "Pond", ["Lu"], moving_minutes=F(3, 2))
        self.f.draw("reed", "Lu", "A leaf", ("curve", "curl"))
        self.c.advance(F(1, 3))
        self.f.move_ink("reed", "Uncurled")
        self.c.advance(F(1, 6))
        with self.assertRaises(ValueError):
            self.f.move_ink("reed", "Too late")
        data = json.loads(self.c.dumps())
        self.assertEqual(data["format"], "lw-4")
        data["events"].append(["fold", "move", "reed", "Too late", None])
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
