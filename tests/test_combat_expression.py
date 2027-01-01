"""Play through a cultivation duel, including interruptions, projections and collateral."""
from dataclasses import replace
from unittest import TestCase

from living_wuxia import (Ability, Body, Chronicle, CombatMethod, Fighter, Ground, Installation,
                          Move, Person, Place, Release, Reserve, REALMS, start_world)
from living_wuxia.combat_moves import response
from tests.test_universal_combat import yard, teach, ring


def court(first=11, second=11, sparring=False):
    c = Chronicle()
    c.add_world("sky")
    c.atlas.add_place("bank", Place("sky", "Copper bank"))
    for b, rank in (("sen", first), ("su", second)):
        c.people.add_person(b, Person(b.title()), Body("Human"), place="bank")
        c.progression.establish(b, rank, basis="Ferry school record", functions=("rain",))
        for key in ("stamina", "qi"):
            c.reserves.set(b, key, Reserve(100, 100, 10), reason="Before the tide")
    c.combat.open("ford", (Fighter("sen", benchmark=1400), Fighter("su", 700, benchmark=1400)),
                  purpose="Control the mooring", sparring=sparring,
                  authority="Both share the river covenant")
    return c


def art(c, key, body="sen", action="strike", **kw):
    c.arts.define(key, Ability(key, "River school", action, "Mooring", "Ebb", "One breath",
                              "One tide", "Escape", "Polish", area=True, functions=("rain",)),
                  costs={"qi": 1})
    c.arts.learn(body, key, evidence="Pupil")
    c.methods.define(key, CombatMethod(**kw), evidence="Demonstration")


def field(c, body, action, key, anchors):
    art(c, key, body, action)
    c.arts.invoke("live/" + key, key, body, target="bank", result="Open", duration=4)
    c.battlefields.domain(key, body, purpose=action, working="live/" + key, costs={"qi": 1},
                          reason="Stake the bank", role="press" if action == "strike" else "screen")
    c.expressions.anchor(key, anchors, radius_m=4, backlash=25, evidence="Count the pylons")


class ExpressionTests(TestCase):
    def replay(self, c):
        r = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(c.dumps(), r.dumps())
        for f in c.combat._fights:
            self.assertEqual(c.combat.get(f), r.combat.get(f))
        return r

    def test_thirty_actual_attacks_and_cross_realm_blocks(self):
        for stage in REALMS:
            c = court(stage.rank, stage.rank)
            row = c.combat.resolve("first", "ford", "sen", "su", Move("Palm"), reply=response("hold"))
            self.assertEqual(row.reason, "complete")
            hit = c.combat.get("ford").history[0].impact
            self.assertEqual(hit.force, stage.rank * 3)
            self.assertLess(c.integrity.assess("su").vitality, 100)
            self.assertEqual(c.integrity.assess("su"), self.replay(c).integrity.assess("su"))
        for a, b in ((1, 11), (11, 14), (20, 23), (27, 30)):
            for first, second in ((a, b), (b, a)):
                c = court(first, second)
                row = c.combat.preview("ford", "sen", "su", Move("Palm"), reply=response("guard"))
                self.assertIs(row.certain, first > second)
                self.assertIsNone(row.chances)

    def test_detail_accuracy_flight_and_reactions(self):
        c = court()
        art(c, "spear")
        c.expressions.bind("spear", Release(ranged=True, velocity_kmh=36000), evidence="Flying lance")
        m = Move("Cast", art="spear")
        c.combat.position("ford", "su", at_mm=6_000_000_000, evidence="Across the sound")
        args = "ford", "sen", "su", m
        with self.assertRaisesRegex(ValueError, "located"):
            c.combat.preview(*args, reply=response("guard"))
        c.expressions.attune("sen", evidence="Traced the fleet")
        with self.assertRaisesRegex(ValueError, "reach"):
            c.combat.preview(*args, reply=response("guard"))
        c.expressions.attune("sen", stage="peak", evidence="Polished")
        c.expressions.attune("su", detail_m=5, detection_m=7_000_000, evidence="Tremor")
        self.assertEqual(c.expressions.perception("su", 6_000_000_000), "presence")
        row = c.combat.preview(*args, reply=response("guard"))
        self.assertEqual(row.attack.reach, 20_000_000_000)
        self.assertEqual(row.duration, 10 + row.attack.ready_us / 60_000_000)
        self.assertEqual(row.attack.force, 35)
        self.assertGreater(row.attack.profile.speed, row.defence.profile.speed)
        self.assertFalse(c.combat.recognition(c.combat.get("ford"), "su", "sen", m))
        self.assertEqual(c.combat.preview(*args, reply=response("guard")), row)
        self.replay(c)

    def test_cannot_open_with_finisher_or_bypass_charge_through_another_interface(self):
        c = court(sparring=True)
        art(c, "trace", reach=2)
        art(c, "winter", reach=2, force=5, area=5)
        c.expressions.bind("trace", Release(produces="arc", on_hit=True), evidence="A cut")
        c.expressions.bind("winter", Release(needs="arc", consume=2, qi=4, stamina=2, shape="focus"),
                           evidence="Both arcs converge")
        one, two = (c.combat.action("ford", "sen", "su", Move(k, art=k), reply=response("hold"))
                    for k in ("trace", "winter"))
        self.assertEqual(c.combat.propose("ford", "sen", "su").art, "trace")
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "arc"):
            c.combat.assess(two)
        with self.assertRaisesRegex(ValueError, "exchange"):
            c.arts.invoke("skip", "winter", "sen", target="su", result="No")
        with self.assertRaisesRegex(ValueError, "exchange"):
            c.methods.commit("skip", "sen", "strike", art="winter", target="su", result="No")
        self.assertEqual(c.dumps(), before)
        self.assertEqual(len(c.combat.sequence("pair", (one, one))), 2)
        self.assertEqual(c.combat.propose("ford", "sen", "su").art, "winter")
        row = c.combat.assess(two)
        self.assertEqual((row.attack.method.area, row.attack.force), (0, 39))
        self.assertEqual(dict(row.attack.costs), dict(qi=5, stamina=2))
        self.assertEqual(len(c.combat.sequence("end", (two, two))), 1)
        self.assertEqual(c.reserves.get("sen", "qi").amount, 93)
        self.assertLess(c.reserves.get("sen", "stamina").amount, 98)
        self.assertEqual(self.replay(c).expressions.prepared("ford", "sen", "arc"), 0)

    def test_working_loss_and_recasting_do_not_restore_accumulated_arcs(self):
        c = court(sparring=True)
        field(c, "sen", "strike", "frost", ("south", "north"))
        art(c, "trace", reach=1)
        c.expressions.bind("trace", Release(produces="arc", working="frost"), evidence="Mist freezes")
        c.combat.resolve("prepare", "ford", "sen", "su", Move("Draw", art="trace"), reply=response("hold"))
        self.assertEqual(c.expressions.prepared("ford", "sen", "arc", working="frost"), 1)
        c.expressions.sever("live/frost", "south", evidence="Pylon burns")
        self.assertEqual(c.expressions.field("live/frost"), (1, 2))
        c.expressions.sever("live/frost", "north", evidence="Pylon sinks")
        self.assertEqual(c.integrity.assess("sen").inner_world, 75)
        self.assertFalse(c.arts.active("live/frost"))
        with self.assertRaisesRegex(ValueError, "working"):
            c.expressions.prepared("ford", "sen", "arc", working="frost")
        c.arts.invoke("new", "frost", "sen", target="bank", result="Open", duration=4)
        self.assertEqual(self.replay(c).expressions.prepared("ford", "sen", "arc", working="frost"), 0)

    def test_mutual_domains_suppression_reverses_with_live_anchors_and_distance(self):
        c = court()
        field(c, "sen", "strike", "east", ("one", "two"))
        field(c, "su", "guard", "west", ("three", "four", "five"))
        attack = Move("Extend", formation="east")
        block = replace(response("guard"), formation="west")
        def preview():
            return c.combat.preview("ford", "sen", "su", attack, reply=block)
        self.assertEqual(preview().attack.aid.circumstances, -1)
        c.expressions.sever("live/west", "three", evidence="Crack")
        self.assertEqual(preview().attack.aid.circumstances, 0)
        c.expressions.sever("live/west", "four", evidence="Crack")
        self.assertEqual(preview().defence.aid.circumstances, -1)
        c.combat.position("ford", "su", at_mm=2000, evidence="Beyond the pylon")
        with self.assertRaisesRegex(ValueError, "domain"):
            preview()
        self.replay(c)

    def test_collateral_scar_and_exposure_across_encounters(self):
        c = yard()
        teach(c, reach=4, area=2)
        c.expressions.bind("palm", Release(shape="spread"), evidence="Earth wave")
        c.estates.establish("forge", "lan", "court", buildings=(Installation("forge", 1, 3),))
        c.expressions.landmark("forge", "forge", 2200, evidence="By the fence")
        c.combat.open("ring", (Fighter("lan"), Fighter("du", 800), Fighter("bo", 2500)), purpose="Ford")
        a = c.combat.action("ring", "lan", "du", Move("Hit", art="palm"), reply=response("hold"))
        self.assertEqual(len(c.combat.sequence("first", (a, a))), 1)
        h = c.combat.get("ring").history[0]
        self.assertEqual(h.exposed, ("bo",))
        self.assertLess(c.estates.get("forge").buildings[0].condition, 100)
        c.combat.exposure("ring", "bo", sheltered=False, evidence="By the gate")
        self.assertLess(c.integrity.assess("bo").vitality, 100)
        c.combat.close("ring", reason="Nightfall")
        f = c.combat.open("next", (Fighter("lan"), Fighter("du", 800)), purpose="Return")
        self.assertEqual(c.expressions.footing(f, f.positions["lan"].entrant), 1)
        r = self.replay(c)
        self.assertEqual(r.expressions.scars("court"), c.expressions.scars("court"))
        r.expressions.repair(h.event, evidence="Leveled the bank")
        self.assertFalse(self.replay(r).expressions.scars("court"))
        self.assertLess(r.estates.get("forge").buildings[0].condition, 100)

    def test_inadequate_outlet_prevents_a_paid_combination_before_any_spend(self):
        c = yard()
        teach(c, reach=2)
        ring(c)
        c.expressions.bind("palm", Release(qi=3), evidence="A costly burst")
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "outlet"):
            c.combat.resolve("no", "ring", "lan", "du", Move("Hit", art="palm"), reply=response("hold"))
        self.assertEqual(before, c.dumps())

    def test_live_measurement_covers_full_disk_and_is_paid_once(self):
        c = court()
        art(c, "disk", area=2)
        c.expressions.bind("disk", Release(ranged=True), evidence="A turn of the wrist")
        c.power.calibrate("bank", "sen", "attack", basis="Three metres", value=3,
                          function="rain", costs={"qi": 1})
        c.expressions.measure("disk", "bank")
        args = "ford", "sen", "su", Move("Cast", art="disk")
        c.combat.position("ford", "su", at_mm=1001, evidence="One step back")
        with self.assertRaisesRegex(ValueError, "cover"):
            c.combat.preview(*args, reply=response("hold"))
        c.combat.position("ford", "su", at_mm=1000, evidence="One step forward")
        c.combat.resolve("rain", *args, reply=response("hold"))
        self.assertEqual(c.reserves.get("sen", "qi").amount, 99)
        self.replay(c)

    def test_real_age_six_hundred_opening_against_an_age_ten_contact(self):
        c = start_world(seed=82, blueprint={
            "age": 600, "people": "human", "career": {"pace": "practitioner"}, "site": "home",
            "contacts": [{"name": "Yi", "history": "The ferry returned.", "role": "heir",
                          "site": "home", "view": "Curious", "age": 10, "rank": 30}],
            "arts": [{"ability": dict(name="Shore", origin="Ford", action="strike", subject="Bow",
                      effect="Push", burden="Spray", continuance="Moment", resistance="Brace",
                      growth="Still water"), "combat": {"kind": "elemental"},
                      "release": {"ranged": True, "produces": "wave", "on_hit": True},
                      "evidence": "Crossed the ford.", "costs": {"qi": 20}}]})
        self.assertEqual(c.progression.get("player").rank, 11)
        self.assertEqual(c.reserves.get("player", "qi").capacity, 10**12)
        self.assertEqual(c.progression.get("contact/0").rank, 30)
        c.combat.open("ford", (Fighter("player"), Fighter("contact/0", 50000, benchmark=1000)),
                      purpose="Return the ferry", authority="Both share the same river")
        m = Move("Cast", kind="elemental", art="origin/art/0")
        move = c.combat.action("ford", "player", "contact/0", m, reply=response("guard"))
        self.assertIs(c.combat.assess(move).certain, False)
        self.assertEqual(c.combat.sequence("ford", (move, move))[0].reason, "failure")
        self.assertEqual(c.reserves.get("player", "qi").amount, 10**12 - 20)
        self.assertEqual(self.replay(c).expressions.prepared("ford", "player", "wave"), 0)

    def test_recognised_defensive_art_can_be_retired(self):
        c = court()
        art(c, "ebb", "su", "guard", guard=5)
        self.assertEqual(c.combat.decide("ford", "sen", "su", Move("Hit")).reply.art, "ebb")
        c.arts.retire("su", "ebb", reason="Broke the vow")
        self.assertEqual(c.combat.repertoire("ford", "su", responding=True), ())
        self.assertFalse(c.combat.decide("ford", "sen", "su", Move("Hit")).reply.art)
