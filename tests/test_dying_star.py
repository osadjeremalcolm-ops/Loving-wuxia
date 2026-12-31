"""Two days on the red sun. Renewal, the remaining bells and the one-minute fall."""

from fractions import Fraction
import unittest

from living_wuxia import Body, Chronicle
from living_wuxia.dying_star import (FALL, SEASON, dying_star, parley, pursuit, reconstruct,
                                     rupture, shatter, take_note)
from living_wuxia.seasons import DAY


class DyingStarTests(unittest.TestCase):
    def setUp(self):
        self.c = dying_star()

    def replay(self):
        raw = self.c.dumps()
        c = Chronicle.loads(raw)
        self.assertEqual(c.dumps(), raw)
        self.c = c
        return c

    def reject(self, fn, *args, **kwargs):
        raw = self.c.dumps()
        with self.assertRaises(ValueError):
            fn(self.c, *args, **kwargs)
        self.assertEqual(self.c.dumps(), raw)

    def test_two_days_recover_the_breath_but_leave_the_losses(self):
        c = self.c
        self.assertIn("one unbroken note", repr(c.known("caller")))
        self.assertNotIn("reef", repr(c.known("caller")))
        self.assertIn("a reef of loose stars", repr(c.known("pilot")))
        pursuit(c)
        c = self.replay()
        self.assertEqual(c.now, 2 * DAY)
        self.assertEqual(c.calendar.next("note").start - c.now, 60)
        for who in ("caller", "listener"):
            self.assertEqual(c.atlas.position(who), "mouth")
            self.assertEqual(c.people.experience(who).active, 2 * DAY)
            self.assertEqual([e.reserve.amount for e in c.reserves.history(who, "breath")],
                             [6, 4, 6])
        self.assertEqual(c.reserves.get("listener", "mantle").amount, 2)
        self.assertEqual(c.reserves.get("caller", "heel").amount, 0)
        self.assertFalse(c.arts.active("double"))
        self.assertFalse(c.arts.active("pursuit"))
        self.reject(pursuit)

    def test_lost_panels_and_a_sealed_art_change_the_pursuit_before_it_begins(self):
        c = self.c
        c.progression.influence("silence", "listener", "seal", ("cast a likeness",),
                                source="The skin of the star falls still.")
        self.reject(pursuit)
        c.progression.end("silence", reason="A fresh flare.")
        c.reserves.spend("listener", {"mantle": 3}, reason="Shielded the pilot.")
        self.reject(pursuit)
        self.assertEqual(c.reserves.get("caller", "breath").amount, 6)
        self.assertFalse(c.arts.assess("likeness", "listener").possible)
        self.assertEqual(self.replay().now, 0)

    def test_season_long_reconstruction_misses_the_note(self):
        c = self.c
        pursuit(c)
        c.advance(60)
        shatter(c, "listener")
        c = self.replay()
        self.assertEqual(c.people.experience("listener").state, "dormant")
        self.reject(take_note, "listener")
        self.reject(reconstruct, "listener")
        c.advance(SEASON - 1)
        self.reject(reconstruct, "listener")
        c.advance(1)
        reconstruct(c, "listener")
        c = self.replay()
        self.assertEqual(c.people.experience("listener").state, "active")
        self.assertEqual(c.people.experience("listener").active, FALL)
        self.assertEqual(c.longevity.exposure("listener").elapsed, FALL + SEASON)
        self.assertEqual(c.reserves.get("listener", "mantle").amount, 1)
        self.assertFalse(c.calendar.active("note"))
        self.reject(take_note, "listener")
        self.reject(reconstruct, "listener")

    def test_the_first_successful_capture_takes_the_whole_note(self):
        c = self.c
        pursuit(c)
        self.reject(take_note, "caller")
        c.advance(60 + Fraction(1, 2))
        take_note(c, "caller")
        c = self.replay()
        self.assertEqual(c.reserves.remaining("caller", "note"), 1)
        self.assertTrue(c.calendar.active("note", FALL))
        self.assertFalse(c.calendar.active("note"))
        self.reject(take_note, "listener")
        self.assertFalse(c.known("listener", "note"))
        self.assertFalse(c.known("pilot", "note"))
        self.assertEqual(c.atlas.position("pilot"), "deck")

    def test_a_broken_inscription_cannot_return_its_owner(self):
        c = self.c
        pursuit(c)
        shatter(c, "caller")
        self.reject(reconstruct, "caller", bell="mast")
        c.advance(3)
        self.reject(reconstruct, "caller", bell="heel")
        reconstruct(c, "caller", bell="mast")
        c = self.replay()
        self.assertEqual(c.atlas.position("caller"), "deck")
        self.assertEqual(c.reserves.get("caller", "mast").amount, 0)
        self.assertIsNone(c.gates.preview("answer", "signal"))
        c.advance(57)
        self.reject(take_note, "caller")
        take_note(c, "listener")
        self.assertEqual(c.reserves.remaining("listener", "note"), 1)

    def test_signal_requires_the_bearer_to_hear_and_allows_disagreement(self):
        c = self.c
        pursuit(c)
        old = c.people.body("caller")
        c.people.change_form("caller", Body("Immortal", senses=("sight",)), reason="Deafened")
        self.reject(parley)
        self.assertFalse(c.gates.history("answer"))
        c.people.change_form("caller", old, reason="The pressure lifts")
        parley(c)
        self.assertIn("Three quick beats", repr(c.known("caller", "echo")))
        self.assertNotIn("reef", repr(c.known("caller")))
        self.assertIn("bends twice", repr(c.known("listener", "echo")))
        self.assertFalse(c.social.answers("bearing"))
        c.social.answer("bearing", "listener", "accept")
        c.social.answer("bearing", "caller", "decline")
        self.assertFalse(self.replay().social.agreed("bearing"))
        self.reject(parley)

    def test_cooperation_leaves_the_navigator_free_to_avoid_the_reef(self):
        c = self.c
        pursuit(c)
        parley(c)
        for who in ("caller", "listener"):
            c.social.answer("bearing", who, "accept")
        self.assertTrue(c.social.agreed("bearing"))
        c.arts.invoke("home", "road", "caller", target="The Kite",
                      conditions=("ringing",), costs={"breath": 2}, duration=120,
                      result="Sai supplies a bearing. A road appears beside the Kite.")
        c.people.perceive("pilot", "sight", "crossing", "Under the bow",
                          "A bright road passes through the teeth of the reef.")
        c.people.direct("pilot", "Hold the ships back until the reef clears")
        c.advance(60)
        take_note(c, "listener")
        c = self.replay()
        self.assertTrue(c.arts.active("home"))
        self.assertEqual(c.atlas.position("pilot"), "deck")
        self.assertIn("Hold", c.people.mind("pilot").attachment("pilot").hold)
        self.assertEqual(c.reserves.remaining("listener", "note"), 1)

    def test_early_rupture_and_loss_of_the_last_support(self):
        c = self.c
        rupture(c)
        self.reject(pursuit)
        c.reserves.spend("listener", {"mantle": 4}, reason="All four panels lost to the blast")
        shatter(c, "listener")
        c.advance(FALL)
        self.assertIsNone(c.calendar.next("note"))
        self.assertEqual(c.atlas.place("mouth").name, "A hundred mouths")
        self.assertEqual(c.people.experience("listener").state, "ended")
        self.reject(reconstruct, "listener")
        self.assertFalse(c.known("pilot", "voice"))
        self.replay()
