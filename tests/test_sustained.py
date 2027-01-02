"""Paid techniques share the combat clock with opponents, even through compressed time."""

from fractions import Fraction as F
from unittest import TestCase

from living_wuxia import (Ability, Body, Chronicle, CombatMethod, Fighter, Move,
                          Person, ProtectiveArt, Reserve)
from living_wuxia.combat_moves import response
from tests.test_enduring_combat import river


def cast(c, key="rain", body="yu", duration=None, *, functions=(), domain=False):
    c.arts.define(key, Ability(key, "Harbour", "maintain", "Sluice", "Close the gate",
                               "Heat", "Until released", "Cut the ropes", "Weave",
                               functions=functions, area=True))
    c.arts.learn(body, key, evidence="Trial")
    if c.methods.profile(body).rank > 1:
        c.energy.method(key, "domain" if domain else "ordinary", seconds=60 if domain else 0,
                        evidence="Release")
    c.arts.invoke(key, key, body, target="Sluice", result="Held", duration=duration)


def hold(c, key="tide", duration=F(1, 60), **kw):
    return c.combat.sustain(key, "river", duration, activity="Hold the harbour", **kw)


class SustainedTests(TestCase):
    def replay(self, c):
        fresh = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(fresh.sustained._terms, c.sustained._terms)
        self.assertEqual(fresh.dumps(), c.dumps())
        return fresh

    def test_all_realms_meter_once_and_stop_on_expiry(self):
        for n in range(1, 31):
            with self.subTest(rank=n):
                c = river(n)
                cast(c, duration=F(1, 60))
                c.sustained.maintain("river", "rain", evidence="Many threads", units=2)
                base = c.energy.cost("yu", "upkeep") if n > 1 else F(120, 600)
                rate, = c.sustained.paces(c.combat.get("river"))
                self.assertEqual(rate.draw, 2 * base)
                self.assertEqual(rate.pool, "qi" if n > 1 else "stamina")
                before = c.dumps()
                predicted = hold(c, duration=1, preview=True)
                self.assertEqual(c.dumps(), before)
                paid = hold(c, duration=1)
                self.assertEqual(predicted, paid)
                costs = {(p.pace.body, p.pace.pool): p.drawn for p in paid.effort.flows}
                self.assertEqual(costs["yu", rate.pool] - costs["bo", rate.pool], rate.draw)
                self.assertEqual(paid.elapsed, F(1, 60))
                self.assertEqual(paid.stops, ("working rain",))
                self.assertFalse(c.sustained.active("river", "yu"))
                self.replay(c)

    def test_domain_upkeep_was_prepaid_and_merged_pressure_can_break_a_channel(self):
        c = river()
        cast(c, domain=True)
        s = c.sustained
        s.maintain("river", "rain", evidence="Standard")
        f = c.combat.get("river")
        self.assertEqual(s.paces(f), ())
        s.maintain("river", "rain", evidence="Advance", intensity="high")
        upkeep = c.energy.cost("yu", "upkeep")
        self.assertEqual(s.paces(f)[0].draw, upkeep)
        cast(c, "reed")
        s.maintain("river", "reed", mode="linked", links=("rain",), evidence="Tie the strands")
        self.assertEqual(s.paces(f)[0].draw, upkeep * (F(5, 4) * 3 - 1))
        before = c.dumps()
        with self.assertRaises(ValueError):
            s.maintain("river", "reed", intensity="unsafe", units=300, evidence="Too many")
        self.assertEqual(c.dumps(), before)
        c.arts.end("rain", reason="Interrupt")
        with self.assertRaisesRegex(ValueError, "support"):
            hold(c)
        c.arts.end("reed", reason="Release")
        self.replay(c)

    def test_contest_integrates_on_local_clock_and_ignores_number_of_requests(self):
        c = river(15, rate=2)
        cast(c)
        cast(c, "fire", "bo")
        c.sustained.maintain("river", "fire", evidence="Furnace")
        c.sustained.maintain("river", "rain", evidence="Flood", mode="channelled",
                             opponent="bo", pressure=6, counter="fire")
        bills = c.sustained.paces(c.combat.get("river"))
        self.assertEqual([p.draw for p in bills],
                         [c.energy.cost("yu", "upkeep") + F(36 * 10**19, 80000)] * 2)
        d = self.replay(c)
        hold(c, duration=1)
        for n in range(6):
            hold(d, "tide" + str(n), F(1, 6))
        self.assertEqual(c.now, F(1, 2))
        for b in ("yu", "bo"):
            self.assertEqual(c.energy.profile(b), d.energy.profile(b))
        c.combat.close("river", reason="The water recedes")
        self.assertFalse(c.arts.active("rain") or c.arts.active("fire"))
        self.replay(c)

    def test_borrowed_support_stops_the_stretch_and_limits_exchange(self):
        c = river(17, rate=2)
        c.progression.influence("loan", "yu", "aid", ("lantern",), source="Oath", duration=F(1, 120))
        cast(c, functions=("lantern",))
        c.sustained.maintain("river", "rain", evidence="Shine")
        with self.assertRaisesRegex(ValueError, "expires"):
            c.combat.preview("river", "yu", "bo", Move("Palm"), reply=response("hold"), elapsed_ms=1001)
        row = hold(c, duration=5)
        self.assertEqual(row.elapsed, F(1, 60))
        self.assertIn("rain · lantern withdrawn", row.stops)
        with self.assertRaises(ValueError):
            hold(c, "after")
        self.replay(c)

    def test_real_decision_bills_an_idle_defender_and_a_third_party(self):
        c = river(15)
        c.combat.close("river", reason="A third arrives")
        c.people.add_person("wu", Person("Wu"), Body("Human"), place="pier")
        c.progression.establish("wu", 15, basis="Trained")
        c.energy.adopt("wu", evidence="Rested")
        c.reserves.set("wu", "stamina", Reserve(120, 120, 12), reason="Rested")
        c.combat.open("three", (Fighter("yu"), Fighter("bo", 800), Fighter("wu", 900)), purpose="Duel")
        for b in ("wu", "bo"):
            cast(c, b, body=b)
            c.sustained.maintain("three", b, evidence="Watch", intensity="relaxed")
        due = c.energy.profile("bo").amount - c.energy.cost("bo", "upkeep") / 4
        c.combat.resolve("hit", "three", "yu", "bo", Move("Feint", tactic="feint"),
                         reply=response("hold"), elapsed_ms=1000)
        for b in ("bo", "wu"):
            self.assertEqual(c.energy.profile(b).amount, due)
        self.replay(c)

    def test_sustained_contact_pays_only_until_the_guardians_reserve_floor(self):
        c = river(15)
        cast(c)
        c.arts.define("bell", Ability("Bell", "Monastery", "protect", "Body", "Dampen",
                                      "Qi", "Automatic", "Flank", "Mastery"))
        c.arts.learn("bo", "bell", evidence="Abbot")
        c.protection.define("bell", ProtectiveArt(("blunt",)), evidence="Practice")
        c.protection.attune("bo", "bell", keep=20, evidence="Keep enough to fly home")
        c.renewal_flow.connect("bo", evidence="Breathing")
        args = dict(evidence="Press a steady hammer against the bell", opponent="bo", pressure=8)
        c.sustained.maintain("river", "rain", **args)
        supply = c.energy.profile("bo")
        floor = supply.capacity / 5
        guard = next(p for p in c.sustained.paces(c.combat.get("river")) if p.body == "bo")
        self.assertEqual(guard.draw * 60, 480 * 10**15)
        split = self.replay(c)
        hold(split, duration=1)
        receipt = hold(c, duration=60)
        self.assertIn("bo · qi floor", receipt.stops)
        self.assertEqual(c.energy.profile("bo").amount, floor)
        hold(split, "next", duration=59)
        self.assertEqual(split.now, c.now)
        self.assertEqual(split.energy.profile("bo").amount, floor)
        before = c.dumps()
        with self.assertRaises(ValueError):
            hold(c, "more")
        self.assertEqual(before, c.dumps())
        c.sustained.maintain("river", "rain", evidence="No further pressure")
        self.replay(c)

    def test_a_piercing_or_uncovered_hit_needs_a_real_exchange(self):
        c = river(11)
        cast(c)
        c.methods.define("rain", CombatMethod(kind="spatial"), evidence="A parting edge")
        c.arts.define("shield", Ability("Glass", "Smith", "protect", "Body", "Parry",
                                        "Qi", "Automatic", "Flank", "Mastery"))
        c.arts.learn("bo", "shield", evidence="Forge")
        c.protection.define("shield", ProtectiveArt(("spatial",)), evidence="Practice")
        c.protection.attune("bo", "shield", evidence="Protect")
        c.protection.pierce("rain", 1, evidence="Slips between sheets")
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "uncovered"):
            c.sustained.maintain("river", "rain", opponent="bo", pressure=3, evidence="Edge")
        self.assertEqual(c.dumps(), before)

    def test_exact_stage_review_requires_new_terms_and_preserves_the_working(self):
        c = river(9, rate=2)
        cast(c)
        c.sustained.maintain("river", "rain", mode="staged", review_after=3,
                             evidence="A three second opening")
        with self.assertRaisesRegex(ValueError, "combat.sustain"):
            c.advance(1)
        first = hold(c)
        second = hold(c, "crest", 2)
        self.assertEqual(second.elapsed * 60, 2)
        self.assertIn("rain · stage review", second.stops)
        self.assertEqual(c.now, F(3, 120))
        d = self.replay(c)
        with self.assertRaisesRegex(ValueError, "next stage"):
            hold(d, "ignored")
        d.sustained.maintain("river", "rain", mode="staged", intensity="high",
                             evidence="Open the second sluice")
        last = hold(d, "open")
        self.assertTrue(d.arts.active("rain"))

        def draw(row):
            return next(p.drawn for p in row.effort.flows
                        if (p.pace.body, p.pace.pool) == ("yu", "qi"))

        self.assertEqual(draw(last) - draw(first), d.energy.cost("yu", "upkeep"))
        self.replay(d)

    def test_cannot_spend_the_charge_and_the_last_second_of_support_twice(self):
        for rank, pool, charge in ((1, "stamina", 3), (11, "qi", 10**10)):
            with self.subTest(rank=rank):
                c = river(rank)
                cast(c)
                c.arts.define("push", Ability("Push", "Pier", "strike", "Water", "Draw", "One",
                                               "One", "Wind", "Strength"), costs={pool: charge})
                c.arts.learn("yu", "push", evidence="Practice")
                c.methods.define("push", CombatMethod(reach=2), evidence="Palm")
                args = ("river", "yu", "bo", Move("Push", art="push"))
                kw = dict(reply=response("hold"), elapsed_ms=1000)
                c.sustained.maintain("river", "rain", evidence="Streams", units=2)
                forecast = c.combat.preview(*args, **kw)
                pace = next(p for p in forecast.paces if p.body == "yu" and p.pool == pool)
                leave = charge + pace.draw / (pace.per * 60) - F(1, 100)
                store = c.reserves.get("yu", pool)
                while store.amount > leave:
                    c.reserves.spend("yu", {pool: min(store.outlet, store.amount - leave)},
                                     reason="Earlier efforts")
                    store = c.reserves.get("yu", pool)
                before = c.dumps()
                with self.assertRaisesRegex(ValueError, "interval and the release"):
                    c.combat.resolve("unavailable", *args, **kw)
                self.assertEqual(c.dumps(), before)
                c.arts.end("rain", reason="Release the waters")
                self.assertFalse(c.sustained.running())
                c.combat.preview(*args, **kw)
                self.replay(c)

    def test_direct_output_is_timed_paid_and_never_a_permanent_buff(self):
        from tests.test_energy import teach
        c = river()
        teach(c, method=CombatMethod(force=1, activation=100, reach=2, area=1))
        args = "river", "yu", "bo", Move("Drive", art="cut")
        def preview():
            return c.combat.preview(*args, reply=response("hold")).attack
        standard = preview()
        for aspect in ("guard", "speed", "reach", "area", "penetration", "force"):
            c.sustained.push("river", "yu", "cut", aspect, steps=2, evidence="Tighten the current")
            changed = preview()
            self.assertGreater(dict(changed.costs)["qi"], dict(standard.costs)["qi"])
            if aspect == "speed":
                self.assertLess(changed.ready_us, standard.ready_us)
            elif aspect == "penetration":
                self.assertGreater(changed.equipment.penetration, standard.equipment.penetration)
            else:
                self.assertGreater(getattr(changed.method, aspect), getattr(standard.method, aspect))
        c = self.replay(c)
        before = c.energy.profile("yu").amount
        c.combat.resolve("boost", *args, reply=response("hold"))
        elapsed_cost = c.now * changed.qi_pace.draw / changed.qi_pace.per
        self.assertEqual(before - c.energy.profile("yu").amount, dict(changed.costs)["qi"] + elapsed_cost)
        self.assertEqual(preview().method.force, standard.method.force)
        self.replay(c)
