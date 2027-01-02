"""A screen buys an impact, a station needs a living operator and a seal follows local time."""

from fractions import Fraction as F
from unittest import TestCase

from living_wuxia import (Body, Chronicle, Crop, Gate, GearProfile, Installation, Interior,
                          Move, Passage, Person, Place, Ware)
from living_wuxia.combat_moves import response
from living_wuxia.endurance import Injury
from living_wuxia.formations import Anchor
from living_wuxia.husbandry import Cultivar
from tests.test_dao import loom
from tests.test_enduring_combat import river
from tests.test_spiritual_resources import port, school, stone


def work(c, key="wall", body="yu", roles=("guard",), **options):
    return c.formations.install(key, body, key.title(), kind=options.pop("kind", "array"),
                                grade=options.pop("grade", 25), rank=options.pop("rank", 11),
                                radius_m=options.pop("radius_m", 12), roles=roles,
                                evidence="River engineers", **options)


def ready(c, key="wall", body="yu", seconds=600, **options):
    c.formations.charge(key, body, 50 * 10**9, evidence="Feed the well")
    c.formations.activate(key, body, seconds, evidence="Strike the gong", **options)


class FormationTests(TestCase):
    def replay(self, c):
        other = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(other.dumps(), c.dumps())
        for name in ("_arrays", "_protected", "_permits", "_found", "_seals", "_impacts"):
            self.assertEqual(getattr(other.formations, name), getattr(c.formations, name))
        return other

    def reject(self, c, fn, *args, **kwargs):
        before = c.dumps()
        with self.assertRaises((ValueError, KeyError, TypeError)):
            fn(*args, **kwargs)
        self.assertEqual(c.dumps(), before)

    def test_all_grades_and_realms_real_footprints_costs_and_capacities(self):
        c = port()
        f = c.formations
        for n in range(1, 31):
            for g in range(1, 45):
                key = f"{n}/{g}"
                work(c, key, grade=g, rank=n, authority="The causeway crosses both branches",
                     radius_m=1, quality=1 + g % 5, complexity=1 + g % 8)
                self.assertGreater(f.quote(key, 2).total, 0)
                self.assertTrue(f.covers(key, 1))
                self.assertFalse(f.covers(key, 1, F(1, 1000)))
        self.reject(c, work, c, grade=45)
        self.reject(c, work, c, rank=31)
        self.reject(c, work, c, rank=30)
        self.replay(c)

    def test_built_core_consumes_real_iron_then_cannot_be_sold_or_reused(self):
        from living_wuxia import Blueprint, Design, Material, Requirement
        from living_wuxia.reed_workshop import abandoned_sect
        c = abandoned_sect()
        f = c.formations
        idea = Design("Cold bell", "Watch", ("rings",), "Resonance", "Iron prongs")
        spec = Blueprint(2, 1, (Requirement("fork", 2, ("clear",), "Iron"),),
                         labour=10, costs=(("stamina", 1),))
        c.studio.draft("fork", "yan", idea, spec, evidence="Template")
        n = c.harvest.available("metal")
        metal = Material("Holds", "Rings", "Cracks", "fork", "Sparks", ("clear",))
        c.creation.apply("fork", "metal", 2, metal)
        self.assertEqual(c.harvest.available("metal"), n - 2)
        c.advance(10)
        c.studio.finish("fork", quality=4, result="Both tines ring", evidence="Tap")
        terms = dict(kind="array", grade=2, rank=1, roles=("alarm",), quality=4,
                     core="fork", evidence="Set in the lintel")
        self.reject(c, f.install, "gong", "yan", "Wind alarm", **terms)
        c.creation.test("fork", "rain", met=("rings",), evidence="Both heard the note")
        self.reject(c, f.install, "gong", "lan", "Wind alarm", **terms)
        self.reject(c, f.install, "gong", "yan", "Wind alarm", **{**terms, "grade": 3})
        row = f.install("gong", "yan", "Wind alarm", **terms)
        self.assertEqual(row.core, "fork")
        self.reject(c, f.install, "again", "yan", "Double count", **terms)
        self.reject(c, c.creation.offer, "fork", "Fork", "Intact", reason="Already installed")
        self.reject(c, c.creation.give, "fork", "lan", "Already installed")
        f.charge("gong", "yan", 3, evidence="Wind the spring")
        f.activate("gong", "yan", 60, evidence="First watch")
        self.assertTrue(f.observe("gong", "yan", "lan", x_m=0, evidence="At the lintel"))
        self.replay(c)

    def test_exact_xi_well_two_full_hits_partial_and_no_refund(self):
        c = port()
        p = c.formations
        work(c)
        for amount in (50, 50, 20):
            p.charge("wall", "yu", amount * 10**9, evidence="Feed the well")
        self.reject(c, p.charge, "wall", "yu", 1, evidence="Overflow")
        price = p.activate("wall", "yu", 600, evidence="Alarm sounded")
        self.assertEqual((price.activation, price.upkeep, price.total),
                         (5_000_000_000, 15_000_000, 14_000_000_000))
        self.assertEqual(p.get("wall").stored, 106_000_000_000)
        for absorbed, expense in ((8, 48_000_000_000), (8, 48_000_000_000), (3, 6_750_000_000)):
            before = c.dumps()
            quote = p.estimate("wall", 8)
            self.assertEqual(c.dumps(), before)
            self.assertEqual(p.intercept("wall", 8, evidence="Another stone"), quote)
            self.assertEqual((quote.absorbed, quote.cost), (absorbed, expense))
        p.end("wall", "yu", evidence="Retreat")
        self.assertEqual(p.get("wall").stored, 3_250_000_000)
        self.replay(c)

    def test_actual_strike_and_automatic_screen_charge_only_on_commit(self):
        c = river()
        p = c.formations
        work(c, roles=("strike",), topology="directional")
        work(c, "veil", body="bo", spirit="Old bell", mandate="Protect the watch")
        ready(c)
        ready(c, "veil", "bo")
        p.protect("veil", "bo", "bo", evidence="Recognise a watchman")
        p.bind("bell", "wall", "yu", role="strike", purpose="strike", evidence="Fire east")
        move = Move("Strike", formation="bell")
        before = c.dumps()
        args = ("river", "yu", "bo", move)
        view = c.combat.preview(*args, reply=response("hold"))
        self.assertEqual(view.attack.aid.force, 1)
        self.assertEqual(c.dumps(), before)
        c.combat.resolve("cut", *args, reply=response("hold"), face=20)
        event = c.combat.get("river").history[-1]
        effect = p.impact(event.event, "bo")
        self.assertGreater(event.impact.warded, 0)
        self.assertEqual(event.impact.warded, effect.absorbed)
        self.assertLess(p.get("wall").stored, 36_000_000_000)
        self.assertLess(p.get("veil").stored, 36_000_000_000)
        self.replay(c)

    def test_direction_and_late_releases_fail_before_any_payment(self):
        c = river()
        f = c.formations
        work(c, roles=("strike",), topology="directional", facing=-1)
        ready(c)
        f.bind("west", "wall", "yu", role="strike", purpose="strike", evidence="Strike west")
        self.reject(c, c.combat.preview, "river", "yu", "bo",
                    Move("Strike", formation="west"), reply=response("hold"))
        work(c, "east", roles=("strike",), topology="directional")
        ready(c, "east", seconds=1)
        f.bind("now", "east", "yu", role="strike", purpose="strike", evidence="Strike east")
        self.reject(c, c.combat.preview, "river", "yu", "bo", Move("Hit", formation="now"),
                    reply=response("hold"), elapsed_ms=1000)
        self.replay(c)

    def test_named_seal_investigation_counter_repair_and_component_decay(self):
        c = port()
        p = c.formations
        c.reserves.recover("mei", "qi", 10**12, reason="Rested")
        work(c, kind="seal", roles=("seal",), functions=("circulate",),
             topology="ring", anchors=tuple(Anchor(k) for k in "abc"))
        ready(c, target="mei")
        self.assertTrue(c.progression.sealed("mei", "circulate"))
        self.reject(c, p.counter, "wall", "mei", "b", 100, evidence="Guess")
        p.investigate("wall", "mei", "b", evidence="A crack", success=False)
        self.assertEqual(p.known("wall", "mei"), ())
        p.investigate("wall", "mei", "b", evidence="Found the local circuit", success=True)
        self.reject(c, p.counter, "wall", "mei", "b", 100, evidence="Circulation sealed")
        p.counter("wall", "yu", "b", 100, evidence="Break the circle")
        self.assertFalse(c.progression.sealed("mei", "circulate"))
        self.assertFalse(p.get("wall").active)
        p.repair("wall", "yu", "b", 100, evidence="Replaced the copper")
        self.assertTrue(p.circuit("wall").strength)
        self.assertFalse(p.get("wall").active)
        self.replay(c)

    def test_prepaid_talisman_changes_hands_and_time_bound_loan(self):
        c = port()
        p = c.formations
        work(c, kind="talisman", trigger="rain", roles=("aid",), functions=("breathe water",))
        p.charge("wall", "yu", 10**10, evidence="Burn the cinnabar")
        p.hand_over("wall", "yu", "mei", evidence="At the ferry")
        self.reject(c, p.activate, "wall", "yu", 60, trigger="rain", evidence="No", target="yu")
        self.reject(c, p.activate, "wall", "mei", 60, trigger="sun", evidence="No", target="mei")
        p.activate("wall", "mei", 60, trigger="rain", evidence="Flood", target="mei")
        c.change_rate("sky", 2, "Summer")
        self.assertEqual(c.progression.available_until("mei", "breathe water"), F(1, 2))
        c.advance(F(1, 2))
        self.assertNotIn("breathe water", c.progression.available("mei"))
        self.reject(c, p.charge, "wall", "mei", 1, evidence="Spent")
        self.assertEqual(c.energy.profile("mei").amount, 0)
        self.replay(c)

    def test_military_fallback_requires_consent_and_living_operators(self):
        c = port()
        p = c.formations
        for name in ("lin", "li"):
            c.people.add_person(name, Person(name), Body("Human"), place="pier")
            c.progression.establish(name, 10, basis="Served", functions=("weave",))
        c.social.propose("staff", "yu", ("yu", "lin", "li"), "Serve at first bell")
        anchors = (Anchor("front", operators=("lin", "li"), function="weave", agreement="staff"),
                   Anchor("reserve"))
        work(c, kind="formation", topology="fallback", anchors=anchors)
        self.assertEqual(p.circuit("wall").live, ("reserve",))
        for who in ("yu", "lin", "li"):
            c.social.answer("staff", who, "accept")
        self.assertEqual(p.circuit("wall").operators, ("lin",))
        c.endurance.injure("lin", "cut", Injury("Hand", "Cut", "Blade", "Cannot weave", "Fever",
                                              "Rest", "At dawn", blocked=("weave",)), evidence="Cut")
        self.assertEqual(p.circuit("wall").operators, ("li",))
        c.social.answer("staff", "li", "withdraw")
        self.assertEqual(p.circuit("wall").operators, ())
        self.replay(c)

    def test_broken_network_requires_connected_quorum_and_dao(self):
        c = loom()
        p = c.formations
        work(c, topology="distributed", anchors=(Anchor("left", links=("bridge",)),
                                                 Anchor("bridge", links=("right",)), Anchor("right")),
             path="thread", stage=4)
        p.charge("wall", "yu", 10**10, evidence="Fill")
        self.reject(c, p.activate, "wall", "yu", 10, evidence="Unlearned")
        c.dao.establish("yu", "thread", 4, evidence="Measured both ends")
        p.activate("wall", "yu", 10, evidence="Strung")
        circuit = p.counter("wall", "yu", "bridge", 100, evidence="Lost the bridge")
        self.assertFalse(circuit.live)
        self.replay(c)

    def test_real_vein_stones_gathering_and_authorised_crop(self):
        c = port()
        p = c.formations
        school(c)
        c.husbandry.allocate("hall", {"formation": 10**8}, reason="Supply")
        c.advance(1)
        work(c, roles=("gather", "garden"))
        p.permit("wall", "yu", "mei", evidence="Keeper")
        self.reject(c, p.charge, "wall", "mei", 10**8, estate="hall", evidence="No title")
        p.charge("wall", "yu", 10**8, estate="hall", evidence="Title")
        self.assertEqual(c.husbandry.available("hall", "formation"), 0)
        stone(c)
        c.spiritual_resources.assay("pearl", 11, evidence="Measured")
        c.spiritual_resources.charge("pearl", "yu", 1, evidence="Pressed")
        p.charge("wall", "yu", 1, stone="pearl", evidence="Spent")
        self.assertEqual(c.spiritual_resources.remaining("pearl"), 0)
        p.activate("wall", "yu", 100, evidence="Cloud")
        p.gather("wall", "mei", "dew", 500, evidence="Condensed")
        self.assertEqual(c.reserves.remaining("mei", "dew"), 500)
        self.assertEqual(c.energy.profile("mei").amount, 0)
        c.estates.establish("yard", "yu", "pier", buildings=(Installation("garden", 10, 3),))
        c.harvest.reap("seed", Crop("Grain", "measure", "pier", "yu", 1, 10, "farmer",
                                    "yu", "yu", "None", "Sow"))
        c.husbandry.plant("bed", "yard", "yu", Cultivar("Herb", "sprig", 1, 10),
                          seed="seed", reason="Sow")
        p.nurture("wall", "yu", "bed", evidence="Shade and dew")
        c.advance(1)
        self.assertEqual(c.husbandry.pick("bed", "leaves").quality, 4)
        self.replay(c)

    def test_gate_and_bounded_child_clock(self):
        c = port()
        c.add_world("lake", 2, parent="sky")
        c.atlas.add_place("bank", Place("lake", "Bank"))
        c.interiors.found("lake", Interior("bank", "Sand", "Rain"), founder="yu", reason="Built")
        c.people.add_person("li", Person("Li"), Body("Human"), place="bank")
        c.progression.establish("li", 11, basis="Trained")
        c.energy.adopt("li", evidence="Measured")
        c.link("in", Passage("sky", "lake"))
        c.gates.open("in", Gate("pier", "bank", ("power",), 1), reason="Tether")
        f = c.formations
        work(c, roles=("passage",))
        ready(c)
        f.conduct("wall", "yu", "in", 1, effect="A flash", evidence="A beam")
        self.reject(c, f.conduct, "wall", "yu", "in", 1, effect="Second", evidence="Exhausted")
        work(c, "watch", "li", roles=("time",))
        ready(c, "watch", "li")
        self.reject(c, f.watch, "watch", "li", 60, factor=3, evidence="Too fast")
        f.watch("watch", "li", 60, factor=2, evidence="A swift hour")
        self.assertEqual((c.now, c.reading("lake"), c.ratio("sky", "lake")), (F(1, 4), 1, 2))
        self.replay(c)

    def test_weapon_group_inscription_alarm_and_veil(self):
        c = river()
        f = c.formations
        for k in ("left", "right"):
            c.markets.register(k, Ware(k, "Whole", "pier", "yu", "yu"), "In hand")
            c.armaments.survey(k, GearProfile("weapon", "iron"), evidence="Tested")
        work(c, kind="inscription", host="left", roles=("strike", "alarm"),
             anchors=(Anchor("a", weapon="left"), Anchor("b", weapon="right")))
        ready(c)
        f.volley("wall", "yu", target="bo", contact=True, evidence="A loud clash")
        self.assertLess(c.armaments.profile("right").condition, 100)
        work(c, "mist", "bo", roles=("conceal",), quality=4)
        ready(c, "mist", "bo")
        self.assertFalse(f.observe("wall", "yu", "bo", x_m=1, hidden_by="mist", evidence="Mist"))
        self.assertFalse(f.readings("wall"))
        self.assertTrue(f.observe("wall", "yu", "bo", x_m=1, evidence="Footfall"))
        self.replay(c)
