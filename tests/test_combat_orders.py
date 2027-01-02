"""An order is a choice of action, never a bonus strike or an override of the player."""

import json
from dataclasses import replace
from unittest import TestCase

from living_wuxia import Ability, Chronicle, CombatMethod, Move, Release
from living_wuxia.combat_moves import response
from tests.test_regeneration import damage
from tests.test_sustained import cast, river


def school(c, body="yu"):
    cast(c, "flight", body)
    c.sustained.maintain("river", "flight", mode="autonomous", units=3, evidence="Three wings")
    for key, activation in (("sting", 10), ("trap", 20), ("screen", 1)):
        c.arts.define(key, Ability(key, "Silk", "duel", "Rival", "Weave",
                                   "One", "One pass", "Cut thread", "Refine"))
        c.arts.learn(body, key, evidence="Practised")
        c.methods.define(key, CombatMethod(activation=activation, reach=2), evidence="Measured")
        if c.energy._rank(body) > 1:
            c.energy.method(key, "ordinary", evidence="Measured")
        c.expressions.bind(key, Release(working="flight"), evidence="Uses the three wings")


sting = Move("Strike the hand", art="sting", action="duel", zone="left arm")
bind = Move("Weave a net", art="trap", action="duel", tactic="bind")
screen = Move("Catch the point", art="screen", action="duel", tactic="guard")


def order(c, *rules):
    return c.sustained.direct("river", "flight", "bo", *rules, evidence="A standing order")


class OrdersTests(TestCase):
    def replay(self, c):
        d = Chronicle.loads(c.dumps())
        self.assertEqual(c.dumps(), d.dumps())
        return d

    def test_all_thirty_realms_use_ordinary_time_and_one_move(self):
        for rank in range(1, 31):
            with self.subTest(rank=rank):
                c = river(rank)
                school(c)
                order(c, ("opening", bind), ("pursue", sting))
                before = c.dumps()
                choice = c.combat.propose("river", "yu", "bo")
                self.assertEqual(choice, sting)
                self.assertEqual(c.dumps(), before)
                resp = response("hold")
                row = c.combat.preview("river", "yu", "bo", choice, reply=resp)
                pool = "stamina" if rank == 1 else "qi"
                start = c.reserves.get("yu", pool).amount
                rate = next(p for p in row.paces if (p.body, p.pool) == ("yu", pool))
                c.combat.resolve("one", "river", "yu", "bo", choice, reply=resp)
                self.assertEqual(start - c.reserves.get("yu", pool).amount,
                                 row.duration * rate.draw / rate.per + dict(row.attack.costs).get(pool, 0))
                self.assertEqual(len(c.combat.get("river").history), 1)
                self.replay(c)

    def test_interruption_only_while_a_specific_support_is_live(self):
        c = river(16)
        school(c)
        cast(c, "mirror", "bo")
        disrupt = Move("Cut the mirror", tactic="interrupt", working="mirror", art="trap", action="duel")
        order(c, ("disrupt", disrupt), ("pursue", sting))
        c = self.replay(c)
        self.assertEqual(c.combat.propose("river", "yu", "bo"), disrupt)
        c.combat.resolve("one", "river", "yu", "bo", disrupt, reply=response("hold"))
        self.assertFalse(c.arts.active("mirror"))
        self.assertEqual(c.combat.propose("river", "yu", "bo"), sting)
        c.arts.end("flight", reason="Wings cut")
        self.assertIsNone(c.sustained.instruction("river", "yu", "bo"))
        self.replay(c)

    def test_a_bound_counter_needs_an_incoming_attack_and_owner_permission(self):
        c = river()
        school(c)
        order(c, ("threat", screen))
        self.assertIsNone(c.sustained.instruction("river", "yu", "bo"))
        swing = Move("Swing")
        self.assertEqual(c.combat.decide("river", "bo", "yu", swing).reply, screen)
        c.background.protect("yu")
        with self.assertRaisesRegex(ValueError, "player"):
            c.combat.decide("river", "bo", "yu", swing)
        with self.assertRaisesRegex(ValueError, "player"):
            c.combat.propose("river", "yu", "bo")
        self.assertEqual(c.sustained.instruction("river", "yu", "bo", incoming=swing), screen)
        self.assertIsNone(c.sustained.instruction("river", "yu", "bo", incoming=response("surrender")))
        self.replay(c)

    def test_cover_repair_and_recall_without_losing_the_working(self):
        c = river(16)
        school(c)
        order(c, ("repair", bind), ("pursue", sting))
        damage(c)
        self.assertEqual(c.combat.propose("river", "yu", "bo"), sting)
        c.regeneration.begin("knit", "yu", "arm", evidence="Under cover")
        self.assertEqual(c.combat.propose("river", "yu", "bo"), bind)
        c = self.replay(c)
        c.sustained.recall("river", "flight", reason="Keep flying without closing in")
        self.assertTrue(c.arts.active("flight"))
        self.assertIsNone(c.sustained.instruction("river", "yu", "bo"))
        self.replay(c)

    def test_mode_changes_and_invalid_authority(self):
        c = river()
        school(c)
        before = c.dumps()
        for rule in (("pursue", Move("Free hit")), ("unknown", sting), ("threat", bind),
                     ("pursue", Move("Ride", art="sting", mount="ox")),
                     ("pursue", Move("Drink", art="sting", pill="elixir"))):
            with self.assertRaises(ValueError):
                order(c, rule)
        self.assertEqual(before, c.dumps())
        order(c, ("pursue", sting))
        save = json.loads(c.dumps())
        save["format"] = "lw-54"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(save))
        c.sustained.maintain("river", "flight", evidence="Change to manual control")
        with self.assertRaises(ValueError):
            order(c, ("pursue", sting))
        c.sustained.maintain("river", "flight", mode="autonomous", evidence="Fly again")
        self.assertIsNone(c.sustained.instruction("river", "yu", "bo"))
        self.replay(c)

    def test_own_projected_domain_costs_qi_and_losing_it_changes_the_choice(self):
        c = river(16)
        school(c)
        cast(c, "terraces")
        c.battlefields.domain("court", "yu", purpose="duel", working="terraces",
                              costs={"qi": 1500}, role="flank", reason="Root the threads")
        projected = replace(bind, formation="court")
        order(c, ("pursue", projected), ("pursue", sting))
        c = self.replay(c)
        self.assertEqual(c.combat.propose("river", "yu", "bo"), projected)
        row = c.combat.preview("river", "yu", "bo", projected, reply=response("hold"))
        self.assertEqual(dict(row.attack.aid.costs), {"qi": 1500})
        c.arts.end("terraces", reason="Projection severed")
        self.assertEqual(c.combat.propose("river", "yu", "bo"), sting)
        self.replay(c)

    def test_concealment_and_cues_survive_an_automatic_repertoire_review(self):
        c = river(16)
        school(c)
        c.arts.define("edge", Ability("Edge", "Silk", "strike", "Rival", "Cut",
                                      "Qi", "Instant", "Deflect", "Polish"))
        c.arts.learn("yu", "edge", evidence="Trial")
        c.methods.define("edge", CombatMethod(reach=2), evidence="Measure")
        c.expressions.bind("edge", Release(working="flight"), evidence="Two wings")
        self.assertIn("edge", [m.art for m in c.combat.repertoire("river", "yu")])
        order(c, ("opening", Move("Wing edge", art="edge")), ("threat", screen))
        self.assertNotIn("edge", [m.art for m in c.combat.repertoire("river", "yu")])
        swing = Move("Flick", concealed=True, evidence="Beneath the boat")
        self.assertIsNone(c.sustained.instruction("river", "yu", "bo", incoming=swing))
        self.assertIsNone(c.sustained.instruction("river", "yu", "bo"))
        self.replay(c)
