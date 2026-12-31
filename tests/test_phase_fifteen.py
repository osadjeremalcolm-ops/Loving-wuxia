"""Private continuations should survive both a format upgrade and a subsequent save."""

from contextlib import redirect_stdout
from io import StringIO
import json
import unittest

from living_wuxia import Chronicle
from living_wuxia.__main__ import _EXPLORATION, explore_demo
from living_wuxia.empty_shelf import empty_shelf, open_sleeve
from living_wuxia.last_court import after_wrestling, first_move
from living_wuxia.reed_quarry import evacuate, handover, reed_quarry
from living_wuxia.second_frost import DAY, at_shed, descend, freeze, second_frost, walk


class ExplorationOpenings(unittest.TestCase):
    def test_point_of_view_and_replay(self):
        samples = (
            ("steam", "Six blue towels", "Inside a knotted towel"),
            ("plums", "basket of plums", "over a warm pipe"),
            ("horses", "bronze horses", "The cistern roof"),
            ("cups", "twelve copper", "blind father"),
            ("quarry", "sitting up", "fourth landing"),
            ("cakes", "twenty-four cakes", "the ridge is bare"),
            ("gong", "sleeping mats", "The novice is deaf"),
            ("wedding", "yellow invitation", "the tree is alive"),
            ("lip", "thirty floats", "rested a short blade"),
            ("reed", "twenty minutes", "a new latch"),
            ("memory", "seventh joint", "the memory of a crane"),
            ("print", "blue vinegar", "the next tenant"),
            ("tortoise", "three wheel rims", "the cracked hoof"),
            ("frost", "White flowers", "hatched during a shutdown"),
            ("silk", "Open one finger at a time", "last surge flooded"),
            ("pear-skin", "three windfalls", "warehouse cord"),
            ("sleeves", "three beats", "seam of lead"),
            ("endings", "last page", "real prince"),
            ("boats", "starch water", "wish for rain"),
            ("screen", "double knock", "cracked shuttle"),
            ("yards", "dusty hands", "will retire"),
            ("shadows", "red shadow", "breath between verses"),
            ("board", "Only one of them is cooked", "guardian's dream"),
        )
        self.assertEqual({s[0] for s in samples}, set(_EXPLORATION))
        for scene, visible, hidden in samples:
            with self.subTest(scene=scene):
                out = StringIO()
                with redirect_stdout(out):
                    raw = explore_demo(scene).dumps()
                self.assertIn(visible, out.getvalue())
                self.assertNotIn(hidden, out.getvalue())
                self.assertIn(hidden, raw)
                self.assertEqual(Chronicle.loads(raw).dumps(), raw)
                data = json.loads(raw)
                self.assertEqual(data["format"], "lw-15")
                data["format"] = "lw-14"
                with self.assertRaises(ValueError):
                    Chronicle.loads(json.dumps(data))

    def test_library_visit_survives_the_change_of_chapter(self):
        c = empty_shelf()
        with self.assertRaises(ValueError):
            after_wrestling(c)
        open_sleeve(c)
        old = c.dumps()
        self.assertEqual(json.loads(old)["format"], "lw-14")
        game = after_wrestling(Chronicle.loads(old))
        self.assertEqual(game.forces.history("return"), c.forces.history("return"))
        self.assertEqual(game.markets.ware("parcel"), c.markets.ware("parcel"))
        self.assertEqual(len(game.known("child", "game")), 1)
        first_move(game, move="Put the soft bean on the empty counter.")
        self.assertIn("blue door", game.known("child", "game")[-1].statement)
        snapshot = game.dumps()
        for action in (lambda: after_wrestling(game), lambda: first_move(game, move="Try again")):
            with self.assertRaises(ValueError):
                action()
            self.assertEqual(snapshot, game.dumps())
        self.assertEqual(Chronicle.loads(snapshot).dumps(), snapshot)
        self.assertEqual(c.dumps(), old)

    def test_no_solo_bypass_or_automatic_distress_message(self):
        c = reed_quarry()
        trip = c.atlas.plan("low", "home", modes=("row",), actor="pilot")
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.atlas.travel("pilot", trip.legs[0])
        self.assertEqual(before, c.dumps())
        accounts = c.known("pilot")
        evacuate(c, climb=True)
        handover(c)
        self.assertEqual(c.reading("pit"), 750)
        self.assertEqual(c.atlas.position("aunt"), "shelf")
        self.assertEqual(accounts, c.known("pilot"))
        c.tell("pilot", "guides", "The steam winch", "Two sharp knocks over the water.")
        self.assertEqual(len(c.known("pilot")), len(accounts) + 1)

    def test_opening_is_a_dated_event_and_a_separate_exit(self):
        c = second_frost()
        with self.assertRaises(ValueError):
            freeze(c)
        c.advance(DAY)
        freeze(c)
        with self.assertRaises(ValueError):
            freeze(c, "again")
        c.advance(240)
        self.assertIsNone(c.gates.preview("descent", "body"))
        self.assertIsNotNone(c.gates.preview("outflow", "body"))
        with self.assertRaises(ValueError):
            descend(c)
        c.advance(365 * DAY - 240)
        freeze(c, "next")
        descend(c, "next")
        self.assertEqual(c.atlas.position("walker"), "foot")
        self.assertEqual(len(c.surveys.history("spring")), 3)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_exit_reaches_the_mill_without_informing_the_carpenter(self):
        c = at_shed()
        self.assertEqual(c.now, DAY + 21)
        walk(c, "rack")
        walk(c, "water")
        c.gates.cross("outflow", "walker", anchor="Roof", exit_plan="Rest by the wheel",
                      reason="Follow the current")
        self.assertEqual(c.reading("fold"), c.reading("high"))
        self.assertEqual(c.atlas.position("walker"), "mill")
        c.traces.search("walker", "stick", method="Look for red cuts",
                        senses=("sight",), examined=("rod",))
        self.assertEqual(len(c.known("walker", "stick")), 2)
        self.assertFalse(c.known("carpenter", "stick"))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_one_orchard_visit_from_the_spring_to_the_following_morning(self):
        from living_wuxia.cold_silk import read_shed, meet_elder, one_finger
        from living_wuxia.pear_skin import offer_lesson, feel, seal, cut

        c = second_frost()
        c.advance(DAY)
        freeze(c)
        descend(c)
        walk(c, "sunken")
        read_shed(c)
        self.assertEqual(c.atlas.position("walker"), "shed")
        walk(c, "switch")
        meet_elder(c)
        c.social.answer("finger", "walker", "accept")
        one_finger(c)
        walk(c, "switch-back")
        offer_lesson(c)
        before = c.dumps()
        with self.assertRaises(ValueError):
            offer_lesson(c)
        self.assertEqual(c.dumps(), before)
        feel(c)
        seal(c, "yellow", success=True)
        resumed = Chronicle.loads(c.dumps())
        resumed.advance(2 * DAY + 360 - resumed.reading("fold"))
        self.assertIn("Clear juice", cut(resumed, "yellow"))
        self.assertEqual(resumed.harvest.available("pale"), 28)
        self.assertEqual(resumed.wilds.active("vent"), ("upper",))
        self.assertEqual(resumed.harvest.available("practice"), 2)
        self.assertEqual(Chronicle.loads(resumed.dumps()).dumps(), resumed.dumps())

    def test_flood_changes_teaching_without_rewriting_available_fruit(self):
        from living_wuxia.cold_silk import cold_silk, lift_both
        from living_wuxia.pear_skin import offer_lesson

        c = cold_silk()
        lift_both(c)
        walk(c, "switch-back")
        before = c.dumps()
        with self.assertRaises(ValueError):
            offer_lesson(c)
        self.assertEqual(c.dumps(), before)
        self.assertEqual(c.harvest.available("bruised"), 6)

    def test_the_direct_visitor_never_read_the_note(self):
        from living_wuxia.cold_silk import meet_elder

        c = at_shed()
        walk(c, "switch")
        meet_elder(c)
        self.assertEqual([s.found for s in c.traces.visits("walker")], [("line",)])
        before = c.dumps()
        with self.assertRaises(ValueError):
            meet_elder(c)
        self.assertEqual(before, c.dumps())
