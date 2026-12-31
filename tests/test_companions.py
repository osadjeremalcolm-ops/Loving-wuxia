"""XIII.8–11, 15. A gesture, an obligation and affection have different lifetimes."""

import json
from fractions import Fraction
import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.companions import CarePlan
from living_wuxia.geography import Place
from living_wuxia.identity import Body
from living_wuxia.reed_bell import reed_bell
from living_wuxia.shell_kite import find_family, shell_kite, two_summers
from living_wuxia.storm_perch import request, rest, storm_perch
from living_wuxia.summer_attendance import read_again, summer_attendance
from living_wuxia.winter_hound import winter_hound


class CompanionLives(unittest.TestCase):
    def replay(self, c):
        other = Chronicle.loads(c.dumps())
        self.assertEqual(c.dumps(), other.dumps())
        return other

    def refused(self, c, method, *args, **kwargs):
        before = c.dumps()
        with self.assertRaises((KeyError, ValueError, TypeError)):
            method(*args, **kwargs)
        self.assertEqual(before, c.dumps())

    def test_permission_to_play_never_implies_permission_to_carry(self):
        c = shell_kite()
        p = c.companions
        self.assertNotIn("low refrain", str(c.known("flute")))
        for action, sense in (("carry the chick", "hearing"), ("play a tune", "sight")):
            self.refused(c, p.together, "play", action, sense=sense, result="Overreach")
        p.together("play", "play a tune", sense="hearing", result="Pip sings in thirds.")
        self.refused(c, p.together, "play", "play a tune", sense="hearing", result="A second song")
        self.assertEqual(self.replay(c).companions.response("play").result, "Pip sings in thirds.")

    def test_a_later_gesture_supersedes_the_familiar_one(self):
        c = shell_kite()
        p = c.companions
        p.contact("stop", "kite", "flute", "play a tune", allows=False,
                  signal="A shiver", motive="Pip has heard Loop.", way_out="The air", sense="sight")
        for key in ("play", "stop"):
            self.refused(c, p.together, key, "play a tune", sense="hearing", result="A song")
        c = shell_kite()
        c.advance(Fraction(1, 5))
        self.refused(c, c.companions.together, "play", "play a tune", sense="hearing",
                     result="A song")

    def test_missed_signals_do_not_disclose_an_answer(self):
        c = winter_hound()
        before = c.known("guide")
        c.companions.contact("turn", "hound", "guide", "turn back", allows=True,
                             signal="A nod", motive="Sleep", way_out="Downhill")
        self.assertEqual(before, self.replay(c).known("guide"))
        self.refused(c, c.companions.together, "turn", "turn back", sense="hearing",
                     result="Heading back")

    def test_force_and_release_do_not_sign_a_bargain(self):
        c = winter_hound()
        c.karma.release("boundary", reason="The keeper lifts the nail.")
        self.assertFalse(c.companions.response("load").allows)
        self.assertFalse(c.social.agreed("ridge"))
        c.social.answer("ridge", "guide", "accept")
        self.assertTrue(self.replay(c).social.agreed("ridge"))
        self.assertFalse(c.companions.response("load").allows)
        c = winter_hound()
        self.refused(c, c.companions.attune, "boundary", "hound", "guide",
                     sense="hearing", sensation="Follow my orders.")

    def test_two_summers_and_a_fresh_decision(self):
        c = shell_kite()
        find_family(c)
        self.refused(c, two_summers, c)
        c.social.answer("nest", "flute", "accept")
        then = c.people.experience("flute").elapsed
        stay = two_summers(c)
        self.assertEqual(c.people.experience("flute").elapsed - then, 60 * 1440)
        self.assertEqual(stay.lived, 720 * 1440)
        self.assertEqual(stay.lessons, (("flight", 0),))
        self.assertEqual(c.training.get("flight").spent, 720 * 15)
        self.assertEqual(c.beasts.get("kite").maturity, "Independent flyer")
        self.assertFalse(self.replay(c).companions.response("reunion").allows)
        self.assertIn("affection", c.social.standing("kite", "flute"))
        self.refused(c, c.companions.conclude, "roofs", outcome="Earn the time twice.")

    def test_passage_of_time_alone_cannot_buy_a_lesson(self):
        c = storm_perch()
        c.social.answer("perch", "host", "accept")
        rest(c)
        c.training.begin("entry", "swift", "Follow the downcurrent.")
        c.training.begin("wind", "host", "Feel a change of pressure.")
        c.people.set_state("swift", "dormant", reason="Sleeping")
        c.advance(15)
        c.training.record("wind", "Watch clouds.", spent=10, conditions="A short lull.")
        for course in ("entry", "wind"):
            self.refused(c, c.companions.conclude, "air", outcome="A new art", courses=(course,))
        row = c.companions.conclude("air", outcome="Sleep alone.")
        self.assertEqual((row.lived, row.active, row.lessons), (15, 0, ()))
        self.replay(c)

    def test_a_second_bird_needs_room_and_its_own_agreement(self):
        c = storm_perch()
        self.refused(c, rest, c)
        c.social.answer("perch", "host", "accept")
        first = rest(c)
        self.assertTrue(c.companions.supported("air"))
        self.assertEqual(c.rosters.preview("post", (request(c, "guest"),)).missing,
                         ("rest guest",))
        self.refused(c, c.companions.arrange, "shared", "guest", ("host",), first.plan,
                     agreement="perch", booking="rest swift")
        self.refused(c, c.companions.arrange, "borrowed", "guest", ("host",), first.plan,
                     agreement="perch")
        self.refused(c, c.companions.arrange, "same", "swift", ("host",), first.plan,
                     agreement="perch")
        c.advance(30)
        self.assertFalse(self.replay(c).companions.supported("air"))
        self.assertEqual(len(c.rosters.preview("post", (request(c, "guest"),)).allocations), 1)

    def test_arrangement_needs_actual_carers_and_can_end_early(self):
        c = storm_perch()
        c.social.answer("perch", "host", "accept")
        self.refused(c, c.companions.arrange, "elsewhere", "swift", ("guest",),
                     CarePlan("Young", "Air", "A cave", "Walk", "Friends", "The back door"),
                     agreement="perch")
        rest(c)
        c.social.answer("perch", "swift", "withdraw")
        self.assertFalse(c.companions.supported("air"))
        c.companions.conclude("air", outcome="Pin goes to her nest.")
        self.assertFalse(self.replay(c).companions.supported("air"))

    def test_one_note_alone_crosses(self):
        c = reed_bell()
        self.assertTrue(c.companions.ring("reed", "otter"))
        self.assertEqual(c.known("courier", "bell")[0].statement, "A low note thrums in your teeth.")
        self.assertNotIn("rudder", str(c.known("courier")))
        c.companions.interfere("reed", True, reason="A stilling array under the barge.")
        self.assertFalse(c.companions.ring("reed", "otter"))
        self.assertEqual(len(c.known("courier", "bell")), 1)
        c.companions.interfere("reed", False, reason="The boat passes.")
        self.assertTrue(c.companions.ring("reed", "courier"))
        self.assertEqual(len(self.replay(c).known("otter", "bell")), 1)

    def test_sleep_distance_and_a_change_of_body_can_mean_silence(self):
        c = reed_bell()
        c.people.set_state("otter", "dormant", reason="Asleep")
        self.assertFalse(c.companions.ring("reed", "courier"))
        c.people.set_state("otter", "active", reason="Awake")
        c.add_world("cave")
        c.atlas.add_place("shore", Place("cave", "Another river"))
        c.atlas.locate("otter", "shore", reason="A shift of worlds")
        self.assertFalse(c.companions.ring("reed", "otter"))
        c.atlas.locate("otter", "east", reason="Back again")
        c.people.change_form("otter", Body("Air otter"), reason="No pulse sense")
        self.assertFalse(c.companions.ring("reed", "courier"))
        self.assertFalse(self.replay(c).known("otter", "bell"))

    def test_withdrawal_and_release(self):
        c = reed_bell()
        c.social.answer("note", "otter", "withdraw")
        self.assertFalse(c.companions.ring("reed", "courier"))
        c.social.answer("note", "otter", "accept")
        self.assertTrue(c.companions.ring("reed", "courier"))
        c.karma.release("reed", reason="The reed snaps.")
        self.assertFalse(c.companions.ring("reed", "otter"))
        data = json.loads(c.dumps())
        data["events"].append(["companion", "ring", "reed", "otter"])
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        self.replay(c)

    def test_the_short_roll_preserves_a_gap_in_recognition(self):
        c = summer_attendance()
        p = c.companions
        self.assertFalse(p.ready("dome", "aunt"))
        c.advance(3)
        self.assertTrue(p.ready("dome", "aunt"))
        self.assertFalse(p.ready("dome", "child"))
        read_again(c)
        self.assertFalse(p.ready("dome", "child"))
        c.advance(3)
        self.assertTrue(self.replay(c).companions.ready("dome", "child"))
        self.assertNotIn("child", p.rolls("dome")[0].names)
        c.atlas.locate("child", "field", reason="Gathers plums.")
        self.assertFalse(p.ready("dome", "child"))
        c.karma.release("dome", reason="Retirement")
        self.assertFalse(p.ready("dome", "aunt"))

    def test_the_guardian_has_to_hear_the_names(self):
        c = summer_attendance()
        c.people.change_form("reader", Body("Drum spirit", senses=("vibration",)),
                             reason="Feng learns to hear through the stone.")
        self.refused(c, c.companions.read_roll, "dome", "reader", "guardian", ("aunt",),
                     duty="Wrong signatory", delay=0, sense="vibration")
        c.people.set_state("guardian", "dormant", reason="Asleep under the pool")
        self.refused(c, read_again, c)
        c.people.set_state("guardian", "active", reason="Stirs at the splash")
        c.atlas.locate("reader", "field", reason="A hasty announcement")
        self.refused(c, read_again, c)
        self.assertEqual(len(self.replay(c).companions.rolls("dome")), 1)
