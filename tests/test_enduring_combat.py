"""Close duels, prolonged pressure and exact campaign decisions on the same clock."""

from dataclasses import replace
from fractions import Fraction as F
import json
from unittest import TestCase

from living_wuxia import (Chronicle, CombatMethod, Demonstration, Fighter, GearProfile,
                          Move, Turning, Ware, start_world)
from living_wuxia.combat_moves import response
from tests.test_combat_expression import art, field
from tests.test_energy import ford, teach
from tests.test_regeneration import damage


def river(rank=11, *, rate=1):
    c = ford(rank)
    c.combat.close("ford", reason="Change from training to a real encounter")
    if rate != 1:
        c.change_rate("sky", rate, reason="The flood doubles the local rate")
    c.combat.open("river", (Fighter("yu"), Fighter("bo", 800)), purpose="Defend the pier",
                  authority="Both masters embody their law on the same bank")
    return c


class EnduringCombatTests(TestCase):
    def replay(self, c):
        r = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(c.dumps(), r.dumps())
        self.assertEqual(r.combat._fights, c.combat._fights)
        self.assertEqual(r.combat._stretches, c.combat._stretches)
        self.assertEqual(r.defences._wards, c.defences._wards)
        return r

    def test_real_protection_and_continuous_effort_across_thirty_realms(self):
        for n in range(1, 31):
            with self.subTest(n=n):
                c = river(n)
                layer = "brace" if n == 1 else "mantle"
                before = c.dumps()
                quote = c.defences.quote("river", "bo", layer, evidence="Guard")
                self.assertEqual(c.dumps(), before)
                old = c.reserves.get("bo", quote.pool).amount
                paid = c.defences.raise_ward("river", "bo", layer, evidence="Guard")
                self.assertEqual(quote, paid)
                self.assertEqual(c.reserves.get("bo", quote.pool).amount, old - paid.price)
                with self.assertRaises(ValueError):
                    c.defences.raise_ward("river", "bo", layer, evidence="Overlap")
                args = ("river", "yu", "bo", Move("Palm"))
                self.assertGreater(c.combat.preview(*args, reply=response("hold")).defence.ward, 0)
                c.combat.resolve("strike", *args, reply=response("hold"))
                hit = c.combat.get("river").history[-1].impact
                self.assertEqual((hit.severity, hit.warded), ("absorbed", 2))
                self.assertEqual(c.defences.active("river", "bo").remaining, paid.remaining - 2)
                receipt = c.combat.sustain("next", "river", F(1, 60), activity="Trading blows")
                self.assertEqual(len(receipt.effort.flows), 2 if n == 1 else 4)
                self.assertEqual(receipt.elapsed, F(1, 60))
                self.replay(c)

    def test_at_equal_rank_an_unprotected_crucial_hit_can_end_a_duel(self):
        for ward in (False, True):
            c = river()
            teach(c, tier="signature", method=CombatMethod(kind="dao", force=5))
            if ward:
                c.defences.raise_ward("river", "bo", "spirit", evidence="Cover the heart")
            c.combat.resolve("hit", "river", "yu", "bo", Move("Sever", kind="dao", art="cut"),
                             reply=response("hold"))
            hit = c.combat.get("river").history[-1].impact
            self.assertEqual(hit.warded, 4 if ward else 0)
            self.assertEqual(hit.severity, "serious" if ward else "critical")
            self.assertEqual("combat" in c.integrity.assess("bo").blocked, not ward)
            self.replay(c)

    def test_reinforcement_preserves_function_and_a_wrong_ward_stays_charged(self):
        c = river()
        c.energy.stance("river", "bo", "reinforcement", evidence="Quench")
        quote = c.defences.raise_ward("river", "bo", "spirit", evidence="Seal")
        c.combat.resolve("glance", "river", "yu", "bo", Move("Fist"), face=20,
                         reply=response("guard"))
        hit = c.combat.get("river").history[-1].impact
        self.assertEqual((hit.warded, hit.reinforced, hit.severity), (0, 2, "absorbed"))
        self.assertEqual(c.defences.active("river", "bo"), quote)
        self.assertIn("reinforcement absorbed 2", " ".join(c.combat.brief("bo")))
        self.replay(c)

    def test_critical_forearm_hit_differs_from_a_collapsed_core(self):
        c = river()
        teach(c, tier="signature", method=CombatMethod(kind="slash", force=5))
        c.combat.resolve("cut", "river", "yu", "bo",
                         Move("Slice", kind="slash", art="cut", zone="right forearm"),
                         reply=response("hold"))
        hit = c.combat.get("river").history[-1].impact
        self.assertEqual(hit.severity, "critical")
        self.assertIn("right grip", hit.blocked)
        with self.assertRaises(ValueError):
            c.combat.preview("river", "bo", "yu", Move("Punch"), reply=response("guard"))
        c.combat.position("river", "bo", hand="left", evidence="Switch sides")
        c.combat.preview("river", "bo", "yu", Move("Punch"), reply=response("guard"))
        self.replay(c)

    def test_guard_expires_and_an_unsupported_anchor_cannot_be_invented(self):
        c = river(17)
        with self.assertRaises(ValueError):
            c.defences.raise_ward("river", "bo", "anchor", function="rebirth", evidence="Guess")
        c.progression.change("bo", "adaptation", basis="Taught", functions=("thread",), reason="Proof")
        w = c.defences.raise_ward("river", "bo", "anchor", function="thread", evidence="Thread")
        receipt = c.combat.sustain("hold", "river", 10, activity="Seal")
        self.assertEqual(receipt.elapsed, w.until)
        self.assertIn("bo · anchor expires", receipt.stops)
        self.assertIsNone(self.replay(c).defences.active("river", "bo"))

    def test_clock_limits_both_parties_recovery_and_replay(self):
        c = river(rate=2)
        c.renewal_flow.connect("yu", evidence="Continuous cycling")
        pace = c.energy.exertion("yu")
        self.assertEqual(c.combat_balance.budget(pace).duration * 120, F(2_000_000, 3))
        args = ("long", "river", 4 * 24 * 60)
        before = c.dumps()
        predicted = c.combat.sustain(*args, activity="Hold the river", preview=True)
        self.assertEqual(before, c.dumps())
        actual = c.combat.sustain(*args, activity="Hold the river")
        self.assertEqual(predicted, actual)
        self.assertEqual((actual.elapsed, c.now), (4320, 2160))
        self.assertCountEqual(actual.effort.depleted, (("yu", "stamina"), ("bo", "stamina")))
        self.assertEqual(c.energy.profile("yu").amount, 10**12 - 259200 * 1_500_000)
        self.assertEqual(c.energy.profile("bo").amount, 10**12 - 259200 * 2_000_000)
        self.assertFalse(c.combat.get("river").closed)
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.combat.sustain("past", "river", 1, activity="Keep pressing")
        self.assertEqual(before, c.dumps())
        self.replay(c)

    def test_a_two_day_stalemate_can_be_followed_by_a_paid_release(self):
        c = river()
        for b in ("yu", "bo"):
            c.renewal_flow.connect(b, evidence="Innate circulation")
        c.combat.sustain("tides", "river", 2880, activity="Hold the two banks")
        teach(c, tier="signature", method=CombatMethod(force=4))
        c.combat.resolve("break", "river", "yu", "bo", Move("Cut", art="cut"),
                         reply=response("hold"), elapsed_ms=1000)
        self.assertEqual(c.energy.profile("yu").amount, 10**12 - 172801 * 1_500_000 - 15*10**9)
        self.assertEqual(c.combat.get("river").history[0].impact.severity, "critical")
        self.replay(c)

    def test_interruptions_include_other_worlds_healing_and_recommitment(self):
        c = river()
        damage(c)
        c.add_world("tower", 30)
        c.intervals.schedule("bell", Turning("tower", 1, "Bell", "Who intervened?"))
        c.regeneration.begin("knit", "yu", "arm", evidence="Split bone")
        receipt = c.combat.sustain("hold", "river", 7, activity="Defend the far bank")
        self.assertEqual(receipt.elapsed, F(1, 30))
        self.assertCountEqual(receipt.stops, ("knit", "bell"))
        c = self.replay(c)
        c.regeneration.finish("knit", evidence="The bone starts to set")
        c.intervals.resolve("bell", "The ferry arrives")
        c.intervals.end("Return to individual moves")
        self.assertEqual(c.integrity.assess("yu").physical, 87)
        self.assertEqual(c.combat.sustain("again", "river", 1, activity="Press").elapsed, 1)
        self.replay(c)

    def test_anchor_loss_drops_a_domain_ward_and_the_working_expiry_stops_pressure(self):
        c = river()
        for b in ("yu", "bo"):
            c.progression.change(b, "adaptation", basis="River arts", functions=("rain",),
                                 reason="Learned by the bank")
        field(c, "bo", "guard", "ice", ("north",))
        c.defences.raise_ward("river", "bo", "domain", working="live/ice", evidence="Overlapping law")
        self.assertIsNotNone(c.defences.active("river", "bo"))
        c.expressions.sever("live/ice", "north", evidence="Broken")
        self.assertIsNone(c.defences.active("river", "bo"))
        art(c, "storm", "yu", "strike")
        c.arts.invoke("gale", "storm", "yu", target="pier", result="Open", duration=3)
        stop = c.combat.sustain("bank", "river", 300, activity="Guard the landing")
        self.assertIn("working gale", stop.stops)
        self.assertEqual(stop.elapsed, 3)
        self.replay(c)

    def test_gathered_finisher_has_two_deadlines_and_no_refund(self):
        c = river()
        teach(c, tier="ultimate")
        c.energy.gather("yu", "cut", 50*10**9, evidence="Gather")
        first = c.combat.sustain("one", "river", 5, activity="Deflect")
        self.assertEqual(first.elapsed, F(1, 60))
        self.assertIn("yu · next release", first.stops)
        second = c.combat.sustain("two", "river", 5, activity="Hold")
        self.assertEqual(second.elapsed, F(59, 60))
        self.assertIn("yu · cut dissipates", second.stops)
        self.assertEqual(c.energy.price("yu", "cut").gathered, 0)
        self.assertEqual(c.energy.profile("yu").amount, 950*10**9 - 120*10**6)
        self.replay(c)

    def test_equipment_grade_quality_toughness_and_actual_contact(self):
        wear = []
        for grade, quality, toughness in ((1, 1, 1), (1, 5, 5), (6, 5, 5), (11, 5, 5)):
            c = river()
            c.markets.register("silk", Ware("Silk", "Sound", "pier", "bo", "bo"), reason="Vest")
            c.armaments.survey("silk", GearProfile("armour", "Silk", grade=grade, quality=quality,
                                                  toughness=toughness), evidence="Proof")
            c.combat.position("river", "bo", evidence="Dressed", armour="silk")
            c.combat.resolve("miss", "river", "yu", "bo", Move("Miss"), face=1, reply=response("guard"))
            self.assertEqual(c.armaments.profile("silk").condition, 100)
            c.combat.resolve("hit", "river", "yu", "bo", Move("Punch"), reply=response("hold"))
            wear.append(100 - self.replay(c).armaments.profile("silk").condition)
        self.assertGreater(wear[0], wear[1])
        self.assertGreater(wear[1], wear[2])
        self.assertEqual(wear[3], 1)

    def test_sacrificed_years_remain_spent_after_a_finite_breakthrough(self):
        c = start_world(seed=82, blueprint={"age": 600, "rank": 11, "people": "human",
                        "contacts": [{"name": "Yun", "age": 99, "history": "On the ferry",
                                      "rank": 9, "role": "partner", "view": "Wary", "site": "home"}],
                        "site": "home"})
        c.combat.open("port", (Fighter("player"), Fighter("contact/0")), purpose="Keep the bridge")
        offer = c.last_resort.burn("port", "player", evidence="White hair")
        self.assertEqual(offer.years, 25)
        c.combat.close("port", reason="Bell")
        c.progression.offer("dawn", "player", "Tide", kind="natural")
        proof = Demonstration("Current", "One pass", "independent", "Held")
        c.progression.resolve("dawn", "success", proof, changes="A new coast")
        self.assertEqual(self.replay(c).longevity.forecast("player").remaining, 3625)

    def test_old_hits_keep_their_journal_shape_and_local_rules(self):
        c = ford()
        c.combat.close("ford", reason="Trial")
        c.combat.open("old", (Fighter("yu"), Fighter("bo", 800)), purpose="Legacy", _cultivate=True)
        c.combat.resolve("bite", "old", "yu", "bo", Move("Bite"), reply=response("hold"))
        j = json.loads(c.dumps())
        self.assertNotIn("warded", json.dumps(j["events"][-1]))
        self.assertFalse(self.replay(c).combat.get("old").enduring)
        with self.assertRaises(ValueError):
            c.combat.sustain("wait", "old", 1, activity="Legacy")
