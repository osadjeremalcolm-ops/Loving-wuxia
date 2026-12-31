"""XV.9–10, 15. Exercises in public honour and entirely private pleasures."""

from fractions import Fraction
import json
import unittest

from living_wuxia.borrowed_endings import ask_about_coat, borrowed_endings
from living_wuxia.chronicle import Chronicle
from living_wuxia.coloured_shadows import coloured_shadows, sit, wall
from living_wuxia.flying_sleeves import skimming_throw, flying_sleeves
from living_wuxia.gatherings import Cast
from living_wuxia.geography import Place
from living_wuxia.listening_hall import WEEK, bring, guess, listening_hall
from living_wuxia.starch_fleet import long_bend, starch_fleet
from living_wuxia.three_courts import fan, three_courts


class GatheringsTests(unittest.TestCase):
    def restored(self, c):
        raw = c.dumps()
        r = Chronicle.loads(raw)
        self.assertEqual(r.dumps(), raw)
        return r

    def refused(self, c, method, *args, **kwargs):
        raw = c.dumps()
        with self.assertRaises((TypeError, KeyError, ValueError)):
            method(*args, **kwargs)
        self.assertEqual(c.dumps(), raw)

    def test_scores_count_rings_after_the_final_beat(self):
        c = flying_sleeves()
        first = skimming_throw(c)
        self.assertEqual(first.rounds, ((2, 1),))
        self.assertEqual(first.rings, ())
        self.assertFalse(first.winners)
        for _ in range(6):
            c.gatherings.beat("wash", Cast("guest", 2), Cast("rival", 1))
        g = self.restored(c).gatherings
        self.assertEqual(g.sleeves("wash").scores, (8, 7))
        self.assertEqual(g.sleeves("wash").winners, ("guest",))
        self.assertEqual(first.rounds, ((2, 1),))
        self.refused(c, c.gatherings.beat, "wash", Cast("guest"), Cast("rival"))

    def test_sides_presence_and_genuine_target(self):
        c = flying_sleeves()
        g = c.gatherings
        good = Cast("rival", 2)
        for cast in (Cast("drummer"), Cast("guest", qi=True), Cast("guest", slide=2)):
            self.refused(c, g.beat, "wash", cast, good)
        g.beat("wash", Cast("guest", 1), Cast("rival"))
        self.refused(c, g.beat, "wash", Cast("guest", slide=1), good)
        c.people.set_state("guest", "dormant", reason="A long nap")
        self.refused(c, g.beat, "wash", Cast("guest"), good)

    def test_void_cast_cannot_knock_out_a_good_ring(self):
        c = flying_sleeves()
        result = c.gatherings.beat("wash", Cast("guest", 1),
                                   Cast("rival", 1, slide=1, outside=True))
        self.assertEqual(result.rings, ((1, 0),))
        c = self.restored(c)
        result = c.gatherings.beat("wash", Cast("guest", 1, 2), Cast("rival", 2, 2))
        self.assertEqual(result.rings, ((1, 0), (0, 0)))
        self.assertEqual(self.restored(c).gatherings.sleeves("wash"), result)

    def test_shared_and_deciding_rounds(self):
        c = flying_sleeves()
        for _ in range(9):
            c.gatherings.beat("wash", Cast("guest"), Cast("rival"))
        other = self.restored(c)
        self.assertEqual(other.gatherings.tie("wash").winners, ("guest", "rival"))
        self.refused(other, other.gatherings.tie, "wash")
        g = c.gatherings
        self.refused(c, g.beat, "wash", Cast("guest"), Cast("rival"))
        self.refused(c, g.tie, "wash", decider=True, agreed=("rival",))
        g.tie("wash", decider=True, agreed=("guest", "rival"))
        self.refused(c, g.beat, "wash", Cast("guest", 2), Cast("rival"))
        for _ in range(3):
            g.beat("wash", Cast("guest", 1), Cast("rival"))
        self.assertEqual(self.restored(c).gatherings.sleeves("wash").winners, ("guest",))

    def test_doubles_with_qi(self):
        c = flying_sleeves()
        g = c.gatherings
        self.refused(c, g.start, "team", "court", ["guest"], ["guest"], qi=False)
        g.start("team", "court", ("guest", "tailor"), ("rival", "cousin"), qi=True)
        g.beat("team", Cast("guest", 1, qi=True), Cast("rival"))
        g.beat("team", Cast("tailor"), Cast("cousin", 2))
        self.assertEqual(self.restored(c).gatherings.sleeves("team").rings, ((1, 0), (0, 2)))

    def test_requests_follow_local_clock(self):
        c = borrowed_endings()
        g = c.gatherings
        g.perform("tale", "brewer", "The prince gives up his crown for a night of singing.")
        ask_about_coat(c)
        self.assertTrue(c.known("brewer", "embroidery"))
        self.assertFalse(c.known("reader", "embroidery"))
        c.change_rate("lanes", 3, reason="The lamps draw the night together.")
        c.advance(479)
        self.refused(c, g.request, "tale", "host", "tailor")
        c.advance(1)
        self.refused(c, g.perform, "tale", "reader", "Too late")
        g.request("tale", "reader", "brewer")
        self.refused(c, g.request, "tale", "reader", "tailor")
        self.refused(c, g.request, "tale", "widow", "host")
        g.request("tale", "host", "judge")
        self.assertFalse(g.invited("tale"))
        c.advance(40)
        self.refused(c, g.request, "tale", "widow", "judge")
        self.assertEqual(self.restored(c).gatherings.invited("tale"), ("judge", "brewer"))

    def test_missing_audience_and_no_votes(self):
        c = borrowed_endings()
        c.atlas.add_place("far", Place("lanes", "The long road"))
        c.atlas.locate("reader", "far", reason="A family summons")
        c.advance(1440)
        self.refused(c, c.gatherings.request, "tale", "reader", "judge")
        c.advance(120)
        self.assertFalse(c.gatherings.invited("tale"))

    def test_match_loss_does_not_decide_the_invitation(self):
        c = three_courts()
        self.assertEqual(fan(c, "rain", "third").winner, "third")
        c.advance(180)
        c.gatherings.request("lesson", "pupil", "rain")
        c.advance(60)
        self.assertEqual(self.restored(c).gatherings.invited("lesson"), ("rain",))
        self.assertEqual(c.markets.balance("rain"), 0)
        self.assertFalse(c.known("pupil", "future"))

    def test_match_honours_an_earlier_refusal(self):
        c = three_courts()
        c.bouts.answer("jar", "first", "decline")
        self.refused(c, fan, c, "jar", "jar")
        self.refused(c, c.bouts.start, "jar", position="At the edge")

    def test_last_boat_gets_the_name_once(self):
        c = starch_fleet()
        g = c.gatherings
        self.refused(c, g.finish, "light", "reed")
        result = long_bend(c)
        self.assertEqual((result.winners, result.last), (("plum",), ("reed",)))
        self.refused(c, g.name_boat, "light", "plum", "Too Soon")
        g.name_boat("light", "reed", "Still Here")
        self.refused(c, g.name_boat, "light", "reed", "More")
        self.assertEqual(self.restored(c).gatherings.heat("light").next_name, "Still Here")

    def test_water_art_handicaps_and_true_order(self):
        c = starch_fleet()
        c.advance(1)
        g = c.gatherings
        self.refused(c, g.finish, "light", "reed", assisted=True)
        self.refused(c, g.launch, "deep", "tiles", "Hill", ("tide", "river"), handicaps={"tide": 1})
        g.launch("deep", "tiles", "Hill", ("tide", "river"),
                 handicaps={"tide": Fraction(3, 2), "river": 0})
        c.advance(1)
        self.assertFalse(g.finish("deep", "tide", assisted=True).winners)
        self.refused(c, g.finish, "deep", "tide")
        c.advance(1)
        res = g.finish("deep", "river")
        self.assertEqual(res.winners, ("river",))
        self.assertEqual(res.times["tide"], Fraction(5, 2))
        self.refused(c, g.name_boat, "deep", "river", "Mine")
        self.assertEqual(self.restored(c).gatherings.heat("deep"), res)

    def test_listener_can_decline_or_miss_the_next_gathering(self):
        c = listening_hall()
        guess(c, "There are two woods.", recognised=True, judgement="Tu nods.")
        self.refused(c, bring, c, "A cracked bowl")
        c.advance(WEEK)
        self.refused(c, bring, c, "A cracked bowl")
        c.social.answer("next", "listener", "accept")
        other = self.restored(c)
        self.assertTrue(bring(other, "A cracked bowl").fulfilled)
        self.refused(other, bring, other, "Again")
        c.advance(60)
        self.refused(c, bring, c, "Not quite")

    def test_wrong_guess_still_survives(self):
        c = listening_hall()
        guess(c, "The potter.", recognised=False, judgement="Tu shakes her head.")
        self.assertFalse(c.known("listener", "workshop"))
        c.advance(WEEK)
        self.refused(c, bring, c, "Tea")
        self.assertFalse(self.restored(c).gatherings.history("blue")[-1].fulfilled)

    def test_painter_uses_real_travel_and_retains_the_visit(self):
        c = coloured_shadows()
        self.refused(c, sit, c, "I am still in the first valley.")
        wall(c)
        self.assertEqual(c.now, 153)
        c.atlas.travel("painter", c.atlas.plan("blue", "palm", actor="painter").legs[0])
        self.assertTrue(sit(c, "A cricket waits for the rain.").fulfilled)
        self.refused(c, c.gatherings.record, "shade", "host", "palm",
                     purpose="Borrow", activity="Try", result="Enough")
        history = self.restored(c).gatherings.history("shade")
        self.assertEqual([e.place for e in history], ["red", "blue", "palm"])
        self.assertEqual(history[-1].when, 373)
        self.assertFalse(c.known("painter", "secret"))

    def test_replay_rejects_tampered_beat(self):
        c = flying_sleeves()
        skimming_throw(c)
        data = json.loads(c.dumps())
        data["events"][-1][-1]["outside"] = 1
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
