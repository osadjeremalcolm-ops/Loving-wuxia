"""XII.8–14, 19. Repetition, depletion, evidence and powers that outlive a frame."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia import Chronicle, Design, Finish, Function, Listing, Material, Place
from living_wuxia.clay_fish import clay_fish, draw
from living_wuxia.frost_broth import cook, frost_broth
from living_wuxia.hush_reed import fit, hush_reed
from living_wuxia.wooden_voices import cut_copy, wooden_voices


class Making(unittest.TestCase):
    def replay(self, c):
        raw = c.dumps()
        other = Chronicle.loads(raw)
        self.assertEqual(other.dumps(), raw)
        return other

    def refused(self, c, operation, *args, **kwargs):
        before = c.dumps()
        with self.assertRaises((KeyError, ValueError, TypeError)):
            operation(*args, **kwargs)
        self.assertEqual(c.dumps(), before)

    def test_model_or_warning_cannot_use_the_reed(self):
        c = hush_reed()
        f = c.creation
        part = Material("Damp", "Rings", "Crush", "Palm", "Pith")
        self.refused(c, f.apply, "yoke", "reed", 2, part)
        self.refused(c, f.apply, "yoke", "reed", 3, part, risked=True)
        self.assertEqual(c.harvest.available("reed"), 2)
        f.test("yoke", "Straw", met=f.get("yoke").design.essentials, evidence="At one landing.")
        f.finish("yoke", Finish("Wood only", "No load test yet."))
        self.assertFalse(self.replay(c).creation.proven("yoke"))

    def test_scarce_input_cannot_be_reused_or_a_failed_work_finished(self):
        c = hush_reed()
        f = c.creation
        part = Material("Damp", "Rings", "Crush", "Palm", "Pith")
        f.apply("yoke", "reed", 2, part, risked=True)
        self.refused(c, f.apply, "yoke", "reed", 1, part, risked=True)
        f.abandon("yoke", "Pulp for a hat")
        self.refused(c, f.finish, "yoke", Finish("Intact", "No visible damage"))
        self.assertEqual(self.replay(c).harvest.balance("reed").used, 2)

    def test_a_new_test_can_supersede_one_result(self):
        c = hush_reed()
        work = fit(c)
        f = c.creation
        self.assertTrue(f.proven("yoke"))
        self.assertEqual(work.finish.power, "Uncommon")
        wants = ("quiet the swing",)
        self.refused(c, f.test, "yoke", "Rain", met=wants, failed=wants, evidence="Slips")
        self.refused(c, f.test, "yoke", "Rain", met=("waterproof",), evidence="Stays dry")
        f.test("yoke", "Rain", failed=wants, evidence="The left binding shifts.")
        self.assertFalse(self.replay(c).creation.proven("yoke"))
        f.test("yoke", "Dry again", met=wants, evidence="Rebound in place.")
        self.assertTrue(f.proven("yoke"))
        f.refit("yoke", "maker", replace(work.finish, quality=4), reason="Woven cover")
        self.assertFalse(self.replay(c).creation.proven("yoke"))
        self.assertEqual(len(f.get("yoke").tests), 4)

    def test_grade_does_not_confer_a_function(self):
        c = wooden_voices()
        for n in (True, 0, 6, 2.5):
            with self.assertRaises(ValueError):
                Finish("Flawless", "A bright edge", n)
        cut_copy(c, "stage pair")
        self.assertEqual(c.creation.get("stage pair").finish.quality, 5)
        self.assertEqual(c.creation.supports("stage pair"), ())
        self.refused(c, c.creation.activate, "oath", "carver", ("stage pair",),
                     target="listener", result="A new course")

    def test_entry_in_the_market_uses_the_same_finished_work(self):
        c = hush_reed()
        fit(c)
        f = c.creation
        f.offer("yoke", "Stair yoke", "New", reason="Wu asks for a bill.")
        self.refused(c, f.offer, "yoke", "Copy", "New", reason="Duplicate")
        c.markets.sell("yoke", "maker", "porter", 30, "Wu pays.")
        self.refused(c, f.give, "yoke", "maker", "Reclaim")
        self.assertEqual(self.replay(c).creation.get("yoke").holder, "porter")
        c.markets.consign("yoke", Listing("maker", 30, 2, "Hang for one day."))
        self.refused(c, f.refit, "yoke", "maker", f.get("yoke").finish, reason="Altered")
        c.markets.unsold("yoke", "porter", "Wu changes her mind.")
        self.assertEqual(self.replay(c).creation.get("yoke").holder, "porter")

    def test_a_ware_left_behind_does_not_follow_the_next_move(self):
        c = hush_reed()
        fit(c)
        c.creation.offer("yoke", "Yoke", "New", reason="For sale")
        for place in ("east", "west"):
            c.atlas.add_place(place, Place("shore", place))
            c.atlas.locate("maker", place, reason="Walk")
        self.refused(c, c.markets.carry, "yoke", "maker", "I brought it.")
        self.assertEqual(self.replay(c).markets.ware("yoke").place, "turn")

    def test_effective_yield_and_the_active_interval(self):
        c = frost_broth()
        cook(c)
        f = c.creation
        self.assertEqual(c.harvest.available("dessert"), 2)
        self.assertEqual(c.harvest.available("pears"), 0)
        self.refused(c, f.serve, "broth", "chef", outcome="No fire.")
        f.serve("broth", "wen", outcome="The turn stings.")
        self.refused(c, f.serve, "broth", "wen", outcome="Too soon.")
        self.assertFalse(f.servings("wen", active=True))
        c.advance(1)
        self.assertEqual(len(f.servings("wen", active=True)), 1)
        c.advance(8)
        self.assertFalse(f.servings("wen", active=True))
        for _ in range(3):
            f.serve("broth", "xia", outcome="Listens through it.", risked=True)
        self.refused(c, f.serve, "broth", "wen", outcome="A fifth helping.")
        self.assertEqual(self.replay(c).creation.batch("broth").remaining, 0)

    def test_sale_does_not_refresh_the_batch(self):
        c = frost_broth()
        batch = cook(c, chilled=True)
        f = c.creation
        self.refused(c, f.offer, "broth", "Pot", "Full", reason="A second sale.")
        self.refused(c, f.sell_batch, "broth", "wen", 4, "On credit")
        c.markets.fund("wen", 4, "The allowance")
        c.advance(Fraction(239, 2))
        f.sell_batch("broth", "wen", 2, "A share of the pot")
        self.assertEqual(f.batch("broth").expires, batch.expires)
        c.advance(Fraction(1, 2))
        self.refused(c, f.serve, "broth", "wen", outcome="Too late")
        self.refused(c, f.sell_batch, "broth", "chef", 1, "An old promise")
        self.assertEqual(self.replay(c).markets.balance("chef"), 2)

    def test_a_forged_yield_or_delayed_entry_cannot_create_extra_food(self):
        c = frost_broth()
        cook(c)
        data = json.loads(c.dumps())
        event = data["events"][-1]
        self.assertEqual(event[1], "prepare")
        event[5] = 5
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        event[5] = 4
        data["events"].insert(-1, ["advance", "120"])
        older = Chronicle.loads(json.dumps(data))
        self.refused(older, older.creation.serve, "broth", "wen", outcome="Still fresh")

    def test_a_joint_call_is_local_and_the_listener_may_withdraw(self):
        c = wooden_voices()
        f = c.creation
        args = ("oath", "carver", ("right", "left"))
        f.activate(*args, target="listener", result="She asks about the old ford.")
        c.social.answer("hear", "listener", "withdraw")
        self.refused(c, f.activate, *args, target="listener", result="No reply.")
        c.social.answer("hear", "listener", "accept")
        c.atlas.locate("carver", "stage", reason="The theatre has hired Jin.")
        self.refused(c, f.activate, *args, target="listener", result="Another call.")
        self.assertEqual(len(self.replay(c).creation.uses("oath")), 1)

    def test_replacement_and_severance_leave_a_history(self):
        c = wooden_voices()
        f = c.creation
        result = Finish("Bound with silk", "Splint clear of the writing", 4)
        self.refused(c, f.refit, "left", "carver", result, reason="Cut blindly")
        f.refit("left", "carver", result, preserve=("oath",), reason="Follow the grain.")
        f.plan("new", "carver", Design("New handle", "Ridge", ("tone",), "Match grain", "Plum"))
        f.finish("new", result)
        f.move("oath", "left", "new", reason="The root takes on the graft.")
        self.assertFalse(f.supports("left"))
        self.refused(c, f.activate, "oath", "carver", ("left", "right"),
                     target="listener", result="Use scrap.")
        f.activate("oath", "carver", ("new", "right"), target="listener", result="A question.")
        f.refit("right", "carver", result, sever=("oath",), reason="An incision through the word.")
        self.assertFalse(self.replay(c).creation.supports("new"))
        self.refused(c, f.move, "oath", "new", "left", reason="Bring it back.")

    def test_spending_a_release_survives_the_transfer_of_a_function(self):
        c = wooden_voices()
        f = c.creation
        f.bind("paper", Function("Stored breath", "Tear corner", "Glow", "Eyes",
                                 "One room", "One beat", "Fold", "Keep dry", "Ash"),
               ("left",), charges=2)
        f.give("left", "buyer", "Inspect in person")
        self.refused(c, f.activate, "paper", "carver", ("left",), target="room", result="Light")
        f.activate("paper", "carver", ("left",), target="room", result="Light",
                   access="Mei holds it out.")
        f.move("paper", "left", "right", reason="Slip tucked into a different grip.")
        f.activate("paper", "carver", ("right",), target="room", result="Glow")
        self.refused(c, f.activate, "paper", "carver", ("right",), target="room", result="Glow")
        self.assertEqual(self.replay(c).creation.link("paper").charges, 0)

    def test_the_cutter_cannot_correct_a_leaf_she_has_not_read(self):
        c = clay_fish()
        draw(c)
        self.assertFalse(c.known("cutter", "game"))
        self.assertFalse(c.creation.proven("game"))
        c.letters.deliver("two feet", ("cutter",))
        self.assertEqual(self.replay(c).letters.lineage("two feet"), ("leaf", "two feet"))
        self.assertEqual(len(c.known("cutter", "game")), 1)
