"""Reed Sky years, clocks for distinct bodies and evidence behind a forecast."""

from dataclasses import FrozenInstanceError
from fractions import Fraction as F
import json
import unittest

from living_wuxia import Body, Chronicle, Person, Place, Route
from living_wuxia.longevity import Renewal
from living_wuxia.reserves import Reserve


class LongevityTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky", reading=900)
        c.add_world("dream", 6, parent="sky", reading=10_000)
        c.atlas.add_place("hall", Place("sky", "Sleeping hall"))
        c.atlas.add_place("spring", Place("sky", "Warm spring"))
        c.atlas.add_place("grove", Place("dream", "A grove under unfamiliar stars"))
        c.atlas.add_route("path", Route("hall", "spring", duration=15))
        c.people.add_person("ren", Person("Ren"), Body("Human"), place="hall")
        self.l = c.longevity

    def replay(self):
        saved = self.c.dumps()
        copy = Chronicle.loads(saved)
        self.assertEqual(json.loads(saved)["format"], "lw-7")
        self.assertEqual(saved, copy.dumps())
        self.assertEqual(self.l.exposure("ren"), copy.longevity.exposure("ren"))
        self.assertEqual(self.l.history("ren"), copy.longevity.history("ren"))
        self.assertEqual(self.l.forecast("ren"), copy.longevity.forecast("ren"))
        return copy

    def test_foundation_replaces_lifetime_forecast_and_keeps_lived_years(self):
        c, life = self.c, self.l
        initial = life.register("ren", 152, reason="Family register")
        self.assertIsNone(life.forecast("ren"))
        life.revise("ren", Renewal(170), reason="Gatherer's examination")
        first = life.forecast("ren")
        self.assertEqual(first.remaining, 18)
        life.revise("ren", Renewal(245, loss=20), reason="Old crack survived establishment")
        second = life.forecast("ren")
        self.assertEqual((second.age, second.remaining, second.overrun), (152, 73, 0))
        self.assertEqual(first.remaining, 18)
        c.advance(365 * 24 * 30)
        c.people.change_form("ren", Body("Crane"), reason="Travelling unseen")
        self.assertEqual(life.forecast("ren").remaining, F(145, 2))
        self.assertEqual(life.exposure("ren").age, F(305, 2))
        self.assertEqual(initial.age, 152)
        self.assertEqual(life.history("ren")[0].renewal.total, 170)
        self.assertEqual(c.known("ren"), ())
        self.replay()

    def test_sleeping_body_and_practising_mind_age_on_different_clocks(self):
        c, life = self.c, self.l
        c.people.attach("ren", "bird", Body("Night bird"), place="grove", reason="Training")
        c.people.attend("ren", ("bird",))
        c.people.set_clock_body("ren", "bird", reason="Attention in the grove")
        life.register("ren", 60, year_minutes=120, reason="Old body")
        life.register("bird", 1, year_minutes=120, reason="New vessel")
        c.advance(20)
        first = life.exposure("ren")
        self.assertEqual((first.elapsed, first.mind_active, first.mind_elapsed), (20, 120, 120))
        self.assertEqual((first.age, life.exposure("bird").age), (60 + F(1, 6), 2))
        c.people.set_state("ren", "dormant", reason="Both bodies rest")
        c.change_rate("dream", F(3, 2), "The stars fade")
        c.change_rate("sky", F(1, 3), "Winter slows")
        c.advance(60)
        after = life.exposure("ren")
        self.assertEqual((after.elapsed, after.mind_active, after.mind_elapsed), (40, 120, 150))
        self.assertEqual(life.exposure("bird").age, F(9, 4))
        c.people.set_state("ren", "active", reason="Wakes")
        c.people.set_clock_body("ren", "ren", reason="Returns to the hall")
        c.advance(F(1, 2))
        self.assertEqual(life.exposure("ren").mind_active, 120 + F(1, 6))
        copy = self.replay()
        self.assertEqual(copy.longevity.exposure("bird"), life.exposure("bird"))
        self.assertEqual(life.exposure("bird").elapsed, 150 + F(1, 4))

    def test_uses_location_at_each_interval_and_never_recharges_prior_time(self):
        c, life = self.c, self.l
        c.advance(90)
        life.register("ren", F(3, 2), year_minutes=60, reason="Age on arrival")
        c.change_rate("sky", 2, "Sky accelerates")
        leg = c.atlas.plan("hall", "spring", actor="ren").legs[0]
        c.atlas.travel("ren", leg)
        self.assertEqual(life.exposure("ren").elapsed, 15)
        self.assertEqual(life.exposure("ren").mind_elapsed, 105)
        c.atlas.locate("ren", "grove", reason="Passage opens at the spring")
        c.advance(F(5, 4))
        self.assertEqual(life.exposure("ren").age, 2)
        self.assertEqual(life.exposure("ren").registered, 90)
        self.replay()

    def test_fracture_and_short_horizon_do_not_kill_an_elder(self):
        c, life = self.c, self.l
        life.register("ren", 1800, year_minutes=100, reason="Old core")
        life.revise("ren", Renewal(1350, decline="Return tide gone", horizon=F(1, 10)),
                    reason="Core no longer coordinates")
        first = life.forecast("ren")
        self.assertEqual((first.overrun, first.remaining), (450, F(1, 10)))
        c.advance(5)
        self.assertEqual(life.forecast("ren").remaining, F(1, 20))
        copy = self.replay()
        copy.advance(6)
        self.assertEqual(copy.longevity.forecast("ren").remaining, 0)
        self.assertEqual(copy.people.experience("ren").state, "active")
        copy.longevity.revise("ren", Renewal(1300), reason="A second physician's estimate")
        self.assertEqual(copy.longevity.forecast("ren").remaining, 0)
        self.assertEqual(copy.longevity.forecast("ren").overrun, 500 + F(11, 100))

    def test_open_ended_conditional_and_paid_rejuvenation_preserve_the_past(self):
        c, life = self.c, self.l
        life.register("ren", 40000, reason="The witness remembers the first harbour")
        life.revise("ren", Renewal(), reason="No present natural end")
        self.assertIsNone(life.forecast("ren").remaining)
        life.revise("ren", Renewal(depends_on="North star"), reason="Found the anchor")
        self.assertIsNone(life.forecast("ren").remaining)
        self.assertEqual(life.forecast("ren").renewal.depends_on, "North star")
        life.revise("ren", Renewal(40010, loss=9), reason="Cracked shell")
        self.assertEqual(life.forecast("ren").remaining, 1)
        c.reserves.set("ren", "dew", Reserve(2, 2, 1), reason="Stored before the crossing")
        c.reserves.spend("ren", {"dew": 1}, reason="Remake the shell")
        prior = life.history("ren")
        repaired = life.rejuvenate("ren", Renewal(40010), restored="Seamless shell",
                                   cost="One flask of dew, already spent")
        self.assertEqual((repaired.age, life.forecast("ren").remaining), (40000, 10))
        self.assertEqual(len(prior), 3)
        self.assertEqual(prior[-1].renewal.loss, 9)
        with self.assertRaises(FrozenInstanceError):
            repaired.cost = "Nothing"
        copy = self.replay()
        self.assertEqual(copy.reserves.get("ren", "dew").amount, 1)
        self.assertEqual(copy.longevity.history("ren")[-1], repaired)

    def test_separation_preserves_body_exposure_and_lost_bodies_stop_aging(self):
        c, life = self.c, self.l
        life.register("ren", 4, year_minutes=30, reason="Rings")
        for key in ("moth", "fly"):
            c.people.attach("ren", key, Body("Insect"), place="grove", reason="Gift")
            life.register(key, 0, year_minutes=30, reason="Hatched")
        c.advance(5)
        c.people.separate("moth", Person("Snow"), share_memories=True, reason="Independent")
        c.people.lose_body("fly", reason="Caught by a fish")
        c.people.set_state("ren", "ended", reason="The tree burned")
        c.advance(5)
        copy = self.replay()
        moth, fly = (copy.longevity.exposure(k) for k in ("moth", "fly"))
        self.assertEqual((moth.age, moth.owner, moth.mind_elapsed), (2, "moth", 30))
        self.assertEqual((fly.age, fly.owner, fly.state), (1, None, "lost"))
        self.assertEqual((life.exposure("ren").age, life.exposure("ren").state), (4 + F(1, 6), "ended"))
        for body in ("fly", "ren"):
            with self.assertRaises((KeyError, ValueError)):
                life.revise(body, Renewal(80), reason="Too late")

    def test_invalid_quantities_and_incomplete_rejuvenation_are_atomic(self):
        c, life = self.c, self.l
        before = c.dumps()
        for bad in (True, -1, 1.5, "2"):
            for call in (lambda: life.register("ren", bad, reason="Age"),
                         lambda: life.register("ren", 1, year_minutes=bad, reason="Year"),
                         lambda: Renewal(bad), lambda: Renewal(90, loss=bad),
                         lambda: Renewal(horizon=bad, decline="Fading")):
                with self.assertRaises((TypeError, ValueError)):
                    call()
        for call in (lambda: life.register("ren", 0, year_minutes=0, reason="Invalid"),
                     lambda: life.register("ghost", 1, reason="No body"),
                     lambda: life.revise("ren", Renewal(1), reason="No registration"),
                     lambda: Renewal(loss=1), lambda: Renewal(10, loss=11),
                     lambda: Renewal(horizon=0, decline=" ")):
            with self.assertRaises((KeyError, TypeError, ValueError)):
                call()
        self.assertEqual(c.dumps(), before)
        life.register("ren", 0, reason="Born")
        saved = c.dumps()
        for call in (lambda: life.register("ren", 2, reason="Reset"),
                     lambda: life.revise("ren", 90, reason="Number"),
                     lambda: life.rejuvenate("ren", Renewal(90), restored="Skin", cost=" "),
                     lambda: life.rejuvenate("ren", Renewal(90), restored="", cost="Pearl")):
            with self.assertRaises((TypeError, ValueError)):
                call()
        self.assertEqual(c.dumps(), saved)
        self.assertEqual(life.history("ren"), ())

    def test_replay_requires_exact_and_consistent_values(self):
        life = self.l
        life.register("ren", 75, reason="Winter")
        life.revise("ren", Renewal(80, loss=3), reason="Frost")
        life.rejuvenate("ren", Renewal(80), restored="Clear sight", cost="Last pearl")
        saved = self.c.dumps()
        for field, value in (("total", 80), ("loss", "81"), ("horizon", "1"),
                             ("total", "1/0"), ("depends_on", [])):
            data = json.loads(saved)
            data["events"][-1][3][field] = value
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
        data = json.loads(saved)
        data["events"][-1].pop()
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        self.assertEqual(self.c.dumps(), saved)
        self.replay()
