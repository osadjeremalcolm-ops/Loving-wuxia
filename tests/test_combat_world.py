"""A battle draws on real allies, troops, beasts, terrain and spiritual support."""

from dataclasses import replace
from fractions import Fraction
from unittest import TestCase

from living_wuxia import (Behaviour, Body, Chronicle, Command, Crop, Habitat, Injury,
                          Installation, Objective, Person, Place, Reserve, start_world)
from living_wuxia.bright_parasols import PARASOLS, bright_parasols, roughen
from living_wuxia.combat_moves import Fighter, Move, response
from living_wuxia.combat_world import Wing
from living_wuxia.six_harvests import six_harvests


def band():
    c = Chronicle()
    c.add_world("sky")
    c.atlas.add_place("ford", Place("sky", "Reed ford"))
    for name in ("du", "he", "nan", "jin"):
        c.people.add_person(name, Person(name.title()), Body("Human"), place="ford")
        c.progression.establish(name, 2, basis="River school", functions=("braid",))
        c.reserves.set(name, "qi", Reserve(5, 5, 3), reason="Rested")
    c.forces.commission("east", Command("du", "Escort", "Ring", "Bell", "Flood", "Boats"),
                        promised=8000)
    c.forces.commission("west", Command("jin", "Block", "Wade", "Horn", "Flood", "Piers"),
                        promised=4000)
    c.forces.muster("east", ("a", "b", "c", "d", "e", "f", "du"), "ford", reason="Watch")
    c.forces.muster("west", ("w", "x", "y", "z"), "ford", reason="Watch")
    c.forces.ask("rescue", Objective("ford", "Will the ferry land?", ("east", "west"),
                                     "Clear the bank"))
    return c


class BattlefieldTests(TestCase):
    def restore(self, c):
        raw = c.dumps()
        new = Chronicle.loads(raw)
        self.assertEqual(new.dumps(), raw)
        return new

    def test_assistance_needs_active_people_consent_and_paid_effort(self):
        c = band()
        b = c.battlefields
        c.social.propose("plan", "du", ("du", "he", "nan"), "Help Du force the crossing")
        for who in ("du", "he", "nan"):
            c.social.answer("plan", who, "accept")
        for ally in ("he", "nan"):
            b.pledge("du", ally, agreement="plan", purpose="strike", until=10, role="flank",
                     costs={"qi": 2}, reason="Cover an approach")
        args = dict(site="ford", purpose="strike", allies=("he", "nan"))
        preview = b.support("du", "jin", **args)
        self.assertEqual(preview.circumstances, 2)
        self.assertEqual(preview.participants, ("he", "nan"))
        self.assertEqual(c.reserves.get("nan", "qi").amount, 5)
        b.commit("one", "du", "jin", **args, result="The crossing remains blocked.")
        self.assertEqual(c.reserves.get("he", "qi").amount, 3)
        with self.assertRaises(ValueError):
            b.commit("one", "du", "jin", **args, result="Repeat")
        c.social.answer("plan", "he", "withdraw")
        raw = c.dumps()
        with self.assertRaises(ValueError):
            b.commit("two", "du", "jin", **args, result="Repeat")
        self.assertEqual(c.dumps(), raw)
        self.assertEqual(self.restore(c).battlefields.use("one").support, preview)

    def test_formation_breaks_and_loses_the_anchor(self):
        c = band()
        b = c.battlefields
        c.estates.establish("fort", "du", "ford", buildings=[Installation("formation", 1, 4)])
        c.husbandry.link("fort", grade=2, reason="Under the stones")
        c.husbandry.allocate("fort", {"formation": 1}, reason="Fort")
        for name in ("du", "he", "nan"):
            c.forces.engage(name, "braid", authority="du", until=50, willing=True)
        b.formation("ring", "du", purpose="guard", objective="rescue",
                    duties={"a": "du", "b": "he", "c": "nan"}, function="braid", until=40,
                    costs={"qi": Fraction(3, 2)}, reason="Braided net", minimum=2,
                    estate="fort", draw=2)
        args = dict(site="ford", purpose="guard", formation="ring")
        with self.assertRaises(ValueError):
            b.support("du", "jin", **args)
        c.advance(4)
        p = b.support("du", "jin", **args)
        self.assertEqual(p.costs, (("qi", Fraction(3, 2)),))
        self.assertEqual(p.participants, ("he", "nan"))
        self.assertEqual(p.guard, 3)
        with self.assertRaises(ValueError):
            b.support("du", "he", **args)
        for name in ("first", "second"):
            b.commit(name, "du", "jin", **args, result="Stopped the wave")
        self.assertEqual(len(c.forces.history("rescue")), 2)
        self.assertEqual(c.reserves.get("nan", "qi").amount, 2)
        self.assertEqual(c.husbandry.available("fort", "formation"), 0)
        c.advance(5)
        lost = self.restore(c)
        lost.estates.wear("fort", "formation", 100, reason="Scoured away")
        with self.assertRaises(ValueError):
            lost.battlefields.support("du", "jin", **args)
        c.endurance.injure("nan", "arm", Injury("arm", "scar", "fall", "No grip",
                           "Tear", "Bandage", "Moonrise", ("braid",)), evidence="Fell")
        before = c.dumps()
        with self.assertRaises(ValueError):
            b.commit("third", "du", "jin", **args, result="Hold")
        self.assertEqual(c.dumps(), before)

    def test_beast_sense_environment_and_single_release(self):
        c = bright_parasols()
        b = c.battlefields
        b.hunt("sweep", "hook", method="draw", lures=PARASOLS, purpose="strike", reach=4,
               reason="Twin patches of colour")
        args = dict(site="ford", purpose="strike", hunt="sweep")
        self.assertEqual(b.support("hook", "weaver", **args).costs, (("pull", 3),))
        with self.assertRaises(ValueError):
            b.support("hook", "pilot", **args)
        failing = self.restore(c)
        roughen(failing)
        with self.assertRaises(ValueError):
            failing.battlefields.commit("catch", "hook", "weaver", **args, result="Hit")
        self.assertEqual(failing.reserves.get("hook", "pull").amount, 3)
        b.commit("catch", "hook", "weaver", **args, result="Missed")
        self.assertEqual(c.reserves.get("hook", "pull").amount, 0)
        self.assertEqual(self.restore(c).hunts.strikes("hook")[0].outcomes,
                         ("Missed", "Secondary cue only."))

    def test_exchange_uses_a_live_formation_on_the_defending_side(self):
        c = band()
        for name in ("du", "he", "nan"):
            c.forces.engage(name, "braid", authority="du", until=30, willing=True)
        c.battlefields.formation("ring", "du", purpose="guard", objective="rescue",
            duties={"a": "du", "b": "he", "c": "nan"}, function="braid", until=20,
            costs={"qi": 1}, reason="Wire stretched across the water")
        for name in ("du", "jin"):
            c.reserves.set(name, "stamina", Reserve(8, 8, 2), reason="Ready")
        c.combat.open("duel", (Fighter("jin"), Fighter("du", at_mm=800)), purpose="Line")
        push = Move("Shove the line")
        reply = Move("Hold", tactic="guard", action="guard", formation="ring")
        preview = c.combat.preview("duel", "jin", "du", push, reply=reply)
        self.assertEqual(preview.defence.aid.guard, 2)
        self.assertEqual(preview.defence.aid.participants, ("he", "nan"))
        c.combat.resolve("rush", "duel", "jin", "du", push, reply=reply, face=1)
        event = c.combat.get("duel").history[-1].event
        self.assertEqual(len(c.forces.history("rescue")), 1)
        for name in ("du", "he", "nan"):
            self.assertEqual(c.reserves.get(name, "qi").amount, 4)
        self.assertEqual(self.restore(c).battlefields.use(event + "/d").support,
                         preview.defence.aid)

    def test_one_hunting_release_can_expose_two_named_people(self):
        c = bright_parasols()
        c.battlefields.hunt("sweep", "hook", method="draw", lures=PARASOLS, purpose="strike",
                            reach=4, reason="Twin patches of colour")
        c.combat.open("ford", (Fighter("hook"), Fighter("weaver", at_mm=2800),
                              Fighter("bride", at_mm=1800)), purpose="A pull from below")
        move = Move("Draw the two reflections sideways.", hunt="sweep")
        c.combat.resolve("catch", "ford", "hook", "weaver", move, reply=response("hold"))
        self.assertEqual(c.combat.get("ford").history[-1].exposed, ("bride",))
        self.assertFalse(c.endurance.active("bride"))
        covered = self.restore(c)
        covered.combat.exposure("ford", "bride", sheltered=True, evidence="Behind the post")
        self.assertFalse(covered.endurance.active("bride"))
        c.combat.exposure("ford", "bride", sheltered=False, evidence="In the open boat")
        self.assertTrue(c.endurance.active("bride"))
        self.assertEqual(c.reserves.get("hook", "pull").amount, 0)
        self.assertEqual(len(self.restore(c).hunts.strikes("hook")), 1)

    def test_mount_is_an_independent_participant(self):
        c = bright_parasols()
        c.beasts.learn("dive", "hook", Behaviour("carry", "A red hand", "reflections",
                       "Two summers", "Smooth water", conditions=("flat",)), reliable=True,
                       evidence="Trained at the bend")
        c.companions.contact("cue", "hook", "pilot", "carry", allows=True, signal="Nod",
                             motive="Escape", way_out="Refuse", sense="sight")
        b = c.battlefields
        b.mount("ride", "pilot", purpose="escape", contact="cue", lesson="dive",
                costs={"pull": 1}, reason="The pilot answers", until=1, reach=3)
        c.advance(Fraction(1, 4))
        args = dict(site="ford", purpose="escape", mount="ride")
        with self.assertRaises(ValueError):
            b.support("pilot", "weaver", **args)
        refused = self.restore(c)
        refused.companions.contact("no", "hook", "pilot", "carry", allows=False, signal="Still",
                                   motive="Rest", way_out="Wait", sense="sight")
        with self.assertRaises(ValueError):
            refused.battlefields.support("pilot", "weaver", conditions=("flat",), **args)
        paid = b.commit("ride-out", "pilot", "weaver", **args, conditions=("flat",), result="Away")
        self.assertEqual((paid.reach, paid.participants), (3, ("hook",)))
        self.assertEqual(c.reserves.get("hook", "pull").amount, 2)
        with self.assertRaises(ValueError):
            b.support("pilot", "weaver", conditions=("flat",), **args)
        self.assertEqual(len(self.restore(c).beasts.responses("dive")), 1)

    def test_inner_projection_ends_when_the_feeding_habitat_is_lost(self):
        c = six_harvests()
        c.arts.define("domain", replace(c.arts.ability("screen"), area=True, establishes=("rain",)))
        c.inner_worlds.bind("domain", Fraction(8, 100), conditions=("spring water",),
                            evidence="The roots are wet")
        c.arts.learn("xu", "domain", evidence="Practised the curtain")
        c.arts.invoke("cast", "domain", "xu", target="garden", result="Dew covers the bank")
        b = c.battlefields
        b.domain("dew", "xu", purpose="guard", working="cast", costs={"qi": 1},
                 laws=("rain",), reason="Willow screen")
        args = dict(site="willowwake", purpose="guard", formation="dew")
        self.assertEqual(b.support("xu", "min", **args).guard, 2)
        b.commit("resist", "xu", "min", **args, result="Held")
        c.interiors.habitat("beds", Habitat(), reason="Drought")
        with self.assertRaises(ValueError):
            b.support("xu", "min", **args)
        self.restore(c)

    def test_field_frontage_supply_and_casualties(self):
        c = band()
        b = c.battlefields
        a, d = Wing("east"), Wing("west", "press")
        prior = b.field("rescue", a, d, frontage=3)
        self.assertEqual((prior.first.ready, prior.first.engaged, prior.second.engaged), (6, 3, 3))
        c.harvest.reap("sacks", Crop("Millet", "daily portion", "ford", "du", 1, 7,
                       "Estate", "Crew", "du", "None", "On hand"))
        c.forces.issue("east", "sacks", 1, reason="Rush the crossing")
        self.assertEqual(b.field("rescue", a, d, frontage=3).first.strength, prior.first.strength + 2)
        terms = dict(frontage=3, finding="The boat crossed", consequence="Arrows", reason="Hold")
        with self.assertRaises(ValueError):
            b.clash("rush", "rescue", a, d, **terms, losses=[("east", "du", "dead")])
        b.clash("rush", "rescue", a, d, **terms, losses=[("east", "a", "hurt"),
                                                       ("west", "w", "captive")])
        self.assertEqual(c.forces.tally("west").captive, 1)
        self.assertEqual(b.field("rescue", a, d, frontage=3).first.ready, 5)
        with self.assertRaises(ValueError):
            b.clash("repeat", "rescue", a, d, **terms)
        self.assertEqual(self.restore(c).battlefields.report("rush").finding, "The boat crossed")

    def test_destroyed_yard_no_longer_holds_the_gate(self):
        c = start_world(seed=4, blueprint=dict(age=22, people="human", coins=100, stamina=36,
                        rank=3, site="market", location=dict(land="Long Meridian")))
        c.exploration.go("low", seed="kelp")
        for way in ("city", "streets", "bazaar", "terrace", "compound", "rest", "convene",
                    "found:sect", "pact:ember", "raise:yard", "campaign:jade"):
            name, _, option = way.partition(":")
            c.exploration.go(name, option=option)
        town, = c.urban.history()
        banner = town.prefix + "/banner"
        intact = self.restore(c)
        self.assertIn("Neither", intact.exploration.go("sortie", option="jade").moment)
        c.estates.wear(banner, "yard", 100, reason="Earthquake")
        c.scenes.pause("player", "The earthquake has passed.", location="Compound")
        self.assertEqual(c.estates.capacity(banner, "yard"), 0)
        self.assertIn("Jade Sluice Sect holds", c.exploration.go("sortie", option="jade").moment)
        self.restore(c)
