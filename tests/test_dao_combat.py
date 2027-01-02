"""The ferry sword must pay for its advantage and leave a real, treatable injury."""

from fractions import Fraction as F
from unittest import TestCase

from living_wuxia import Ability, Chronicle, CombatMethod, Move, energy_scale
from living_wuxia.combat_moves import response
from living_wuxia.paths import Dao
from tests.test_enduring_combat import river
from tests.test_energy import teach
from tests.test_protection import guard, strike
from tests.test_regeneration import damage


def path(c):
    c.paths.define("part", Dao("Dividing sword", "A joined current can be parted",
                               "Cut two strands apart", "The old weir", "Needs a visible joint"))


def master(c, person="yu", stage=6):
    c.dao.establish(person, "part", stage, degree=4, intent=7, unity=5,
                    heart=6, conviction="Always leave a path for the ferry",
                    evidence="Three generations of gatekeepers witnessed the separation")


def blade(c, name="edge", **params):
    c.arts.define(name, Ability(name, "Sluice guards", "strike", "A rope", "Part two strands",
                                "One breath", "An instant", "Conceal the joint", "Cut finer",
                                path="part", area=True))
    c.arts.learn("yu", name, evidence="Weir teacher")
    c.methods.define(name, CombatMethod(reach=2, **params), evidence="Pole test")


class DaoCombatTests(TestCase):
    def replay(self, c):
        other = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(c.dumps(), other.dumps())
        self.assertEqual(c.combat._fights, other.combat._fights)
        return other

    def test_earned_expression_in_a_real_exchange_at_every_rank(self):
        for rank in range(1, 31):
            with self.subTest(rank=rank):
                c = river(rank)
                path(c)
                master(c)
                blade(c, activation=100)
                if rank > 1:
                    c.energy.method("edge", "signature", evidence="Opening the sluice")
                c.dao.bind("edge", "part", stage=6, intent=7, unity=3, strike=1, scar=True,
                           evidence="The two currents refuse to rejoin")
                before = c.dumps()
                args = "river", "yu", "bo", Move("Part", art="edge", zone="arm")
                view = c.combat.preview(*args, reply=response("hold"))
                self.assertEqual(view.attack.method.activation, 40)
                self.assertEqual(view.attack.method.force, 4 if rank > 1 else 1)
                if rank > 1:
                    cost = energy_scale(rank).cost("signature") * F(82, 100)
                    self.assertEqual(dict(view.attack.costs)["qi"], cost)
                else:
                    self.assertNotIn("qi", dict(view.attack.costs))
                self.assertEqual(c.dumps(), before)
                c.combat.resolve("gate", *args, reply=response("hold"), elapsed_ms=1000)
                wound = c.combat.get("river").history[-1].impact.injury
                self.assertTrue(wound)
                self.assertTrue(self.replay(c).dao.obstruction("bo", wound))

    def test_available_flow_can_decide_the_reply_at_xi_and_xvi(self):
        for rank, savings in ((11, 18), (16, 24)):
            for refined in (True, False):
                with self.subTest(rank=rank, refined=refined):
                    c = river(rank)
                    guard(c)
                    c.protection.attune("bo", "bell", reserve_flow=40, evidence="Keep room")
                    teach(c, tier="signature", method=CombatMethod(force=2))
                    teach(c, name="reply", tier="signature")
                    c.arts.learn("bo", "reply", evidence="Counter drill")
                    if refined:
                        path(c)
                        master(c, "bo", 6 if rank == 11 else 8)
                        c.dao.bind("reply", "part", stage=6, evidence="A narrower riposte")
                    args = "river", "yu", "bo", Move("Press", art="cut")
                    reply = Move("Answer", tactic="counter", art="reply")
                    row = c.combat.preview(*args, reply=reply)
                    fraction = F(100 - savings, 100) if refined else 1
                    self.assertEqual(dict(row.defence.costs)["qi"],
                                     energy_scale(rank).cost("signature") * fraction)
                    estimate = c.protection.preview(c.combat.action(*args, reply=reply), margin=0)
                    c.combat.resolve("pass", *args, reply=reply, face=row.threshold)
                    report = c.combat.get("river").history[-1]
                    self.assertEqual(report.impact.interception, estimate)
                    self.assertEqual(estimate.absorbed, 7 if refined else 6)
                    self.assertEqual(bool(report.impact.injury), not refined)
                    self.replay(c)

    def test_measured_floors_and_intent_gate_both_apply(self):
        c = river()
        path(c)
        c.arts.define("fixed", Ability("Oath", "School", "strike", "Ward", "Split", "Offering",
                                       "One beat", "Step out", "Pierce", path="part"),
                      costs={"qi": 14_000_000_000})
        c.arts.learn("yu", "fixed", evidence="Teacher")
        c.energy.method("fixed", "signature", evidence="School price")
        c.dao.bind("fixed", "part", stage=5, intent=4, evidence="Manifested edge")
        before = c.dumps()
        self.assertFalse(c.arts.assess("fixed", "yu").possible)
        with self.assertRaises(ValueError):
            c.energy.gather("yu", "fixed", 1, evidence="Not yet")
        self.assertEqual(c.dumps(), before)
        master(c)
        self.assertEqual(c.energy.price("yu", "fixed").total, 14_000_000_000)
        check = c.arts.assess("fixed", "yu")
        self.assertTrue(check.possible)
        self.assertEqual(dict(check.costs)["qi"], 14_000_000_000)

    def test_foreign_intent_blocks_repair_but_not_stabilisation(self):
        c = river()
        path(c)
        master(c)
        blade(c)
        c.dao.bind("edge", "part", scar=True, intent=6, evidence="Barbed imprint")
        hit = strike(c, art="edge", zone="arm")
        wound = hit.injury
        self.assertTrue(wound)
        c = self.replay(c)
        with self.assertRaisesRegex(ValueError, "Dao scar"):
            c.regeneration.quote("bo", wound)
        with self.assertRaisesRegex(ValueError, "Dao scar"):
            c.endurance.reassess("bo", wound, None, evidence="The pain has passed")
        c.arts.define("needle", Ability("Needle", "Weir", "heal", "Arm", "Stitch",
                                      "Effort", "One hour", "Move", "Steady"), costs={"stamina": 1})
        c.arts.learn("yu", "needle", evidence="Medical training")
        c.integrity.remedy("needle", repairs={"physical": 20}, duration=60, evidence="One suture")
        with self.assertRaisesRegex(ValueError, "Dao scar"):
            c.integrity.begin("sew", "yu", "bo", wound, art="needle", evidence="Too early")
        pulse = c.regeneration.begin("bind", "bo", wound, mode="stabilise", evidence="Bandage")
        c.advance(pulse.due - c.now)
        c.regeneration.finish("bind", evidence="Secure")
        c.dao.heal("bo", wound, evidence="The sage lifted the foreign trace")
        self.assertFalse(c.dao.obstruction("bo", wound))
        pulse = c.regeneration.begin("repair", "bo", wound, evidence="Close")
        c.advance(pulse.due - c.now)
        c.regeneration.finish("repair", evidence="Sealed")
        self.assertFalse(self.replay(c).integrity.losses("bo", wound))

    def test_repair_loses_support_and_will_not_refund_paid_pulse(self):
        c = river()
        path(c)
        master(c)
        damage(c)
        c.arts.define("mend", Ability("Suture", "Weir", "heal", "Arm", "Unite", "One breath",
                                      "One pulse", "Cut", "Repeat", path="part"))
        c.arts.learn("yu", "mend", evidence="Wound closed at the bank")
        c.dao.bind("mend", "part", repair=2, evidence="Distinguish good tissue")
        pulse = c.regeneration.begin("care", "yu", "arm", art="mend", evidence="Rejoin")
        self.assertEqual(pulse.due, F(2, 60) * F(8, 10))
        paid = c.energy.profile("yu").amount
        c.dao.scar("yu", "part", wound="arm", evidence="The original mark flared")
        c.advance(pulse.due)
        with self.assertRaisesRegex(ValueError, "obstructs"):
            c.regeneration.finish("care", evidence="Not possible")
        c.regeneration.interrupt("care", reason="Foreign intent")
        self.assertEqual(self.replay(c).energy.profile("yu").amount, paid)

    def test_bound_ward_requires_understanding_and_charges_only_on_impact(self):
        c = river()
        path(c)
        master(c)
        guard(c)
        blade(c)
        c.dao.bind("edge", "part", scar=True, intent=6, evidence="Barbed imprint")
        c.dao.bind("bell", "part", guard=2, intent=3, evidence="Deflect through the seam")
        self.assertEqual(c.protection.ready("bo"), ())
        master(c, "bo")
        self.assertEqual(c.protection.ready("bo"), ("bell",))
        self.assertEqual(c.energy.profile("bo").amount, 10**12)
        impact = strike(c, art="edge")
        self.assertFalse(impact.injury)
        self.assertEqual(impact.interception.spent, 3_000_000_000 * F(8, 10))
        self.assertEqual(self.replay(c).energy.profile("bo").amount,
                         10**12 - impact.interception.spent)

    def test_simultaneous_manifestations_pay_once_per_source(self):
        for domain in (False, True):
            c = river()
            path(c)
            master(c)
            blade(c)
            tier = "domain" if domain else "ordinary"
            c.energy.method("edge", tier, seconds=60 if domain else 0, evidence="Palace")
            c.dao.bind("edge", "part", stage=6, evidence="Living arch")
            c.arts.invoke("road", "edge", "yu", target="Crossing", result="Open")
            c.sustained.maintain("river", "road", units=2, mode="autonomous", evidence="Two gates")
            rate, = c.sustained.paces(c.combat.get("river"))
            self.assertEqual(rate.draw, c.energy.cost("yu", "upkeep") * F(82, 100)
                             * (1 if domain else 2))
            self.replay(c)

    def test_same_path_uses_one_bounded_edge_and_heart_defends_identity(self):
        c = river()
        path(c)
        master(c, stage=6)
        master(c, "bo", stage=10)
        blade(c, actions=("strike", "parry"))
        c.arts.learn("bo", "edge", evidence="Rival school")
        c.dao.bind("edge", "part", evidence="Same claimed principle")
        mental = Move("Shake the vow", art="edge", kind="mental")
        physical = Move("Press the blade", art="edge")
        guard_move = Move("Divert", art="edge", action="parry", tactic="parry")
        def threshold(move, reply):
            return c.combat.preview("river", "yu", "bo", move, reply=reply).threshold
        self.assertEqual(threshold(mental, guard_move), 14)
        self.assertEqual(threshold(physical, guard_move), 14)
        self.assertEqual(threshold(physical, response("guard")), 11)
        self.assertEqual(threshold(mental, response("guard")), 14)
        c.dao.revise("bo", "part", condition="fractured", evidence="Abandoned the ferryman")
        self.assertEqual(threshold(mental, response("guard")), 11)
        self.assertEqual(threshold(mental, guard_move), 14)
        self.replay(c)

    def test_suppression_has_local_effect_and_lifts_with_its_working(self):
        c = river()
        path(c)
        master(c)
        master(c, "bo", stage=9)
        c.dao.revise("bo", "part", authority=5, evidence="Custodian of the gate")
        blade(c, activation=100, force=2)
        c.dao.bind("edge", "part", stage=5, evidence="Witnessed at sunrise")
        c.arts.learn("bo", "edge", evidence="River school")
        c.arts.invoke("net", "edge", "bo", target="yu", result="Pin", duration=2)
        for n in range(1, 6):
            c.dao.suppress("net", "yu", "part", n, evidence="Tighten the weave")
            if n < 4:
                view = c.methods.ready("yu", "strike", art="edge")
                self.assertEqual(view.technique, -1)
                self.assertEqual(view.activation, 100 if n == 1 else 125)
                self.assertEqual(view.force, 2 if n < 3 else 0)
            else:
                with self.assertRaises(ValueError):
                    c.methods.ready("yu", "strike", art="edge")
        c = self.replay(c)
        c.arts.end("net", reason="Cut free")
        view = c.methods.ready("yu", "strike", art="edge")
        self.assertEqual((view.technique, view.activation, view.force), (0, 100, 2))
        self.replay(c)

    def test_innate_guard_is_once_even_when_ward_uses_the_same_expression(self):
        c = river()
        path(c)
        master(c, "bo")
        c.dao.develop("bo", "part", "Reed bone", kind="embodiment", guard=1,
                      effect="Flex under a sudden load", evidence="Struck the pillar")
        guard(c)
        c.dao.bind("bell", "part", guard=1, refine=False, evidence="Same mechanism")
        hit = strike(c, art="")
        self.assertEqual(hit.interception.absorbed, 1)
        self.assertEqual(hit.interception.spent, 750_000_000)
        c.dao.disable("bo", "part", "Reed bone", evidence="Torn attachment")
        hit = strike(c, key="new", art="")
        self.assertEqual(hit.interception.absorbed, 2)
        self.assertEqual(hit.interception.spent, 2_700_000_000)
        self.replay(c)

    def test_an_unbound_ward_can_carry_a_reactive_body_property(self):
        c = river()
        path(c)
        master(c, "bo")
        guard(c)
        c.dao.develop("bo", "part", "Yielding reed", kind="reactive", art="bell", guard=2,
                      effect="Let the impact ring out", evidence="Resonant practice")
        self.assertEqual(c.dao.profile("bo").guard, 0)
        self.assertEqual(strike(c, art="").interception.spent, 2_400_000_000)
        c.dao.disable("bo", "part", "Yielding reed", evidence="Cracked stem")
        self.assertEqual(strike(c, key="again", art="").interception.spent, 3_000_000_000)
        self.replay(c)

    def test_original_blade_imprints_uncovered_bystander_after_reload(self):
        from living_wuxia import Body, Fighter, Person
        c = river()
        c.combat.close("river", reason="A third fighter arrives")
        c.people.add_person("liu", Person("Liu"), Body("Human"), place="pier")
        c.progression.establish("liu", 11, basis="Temple guard")
        c.combat.open("bank", (Fighter("yu"), Fighter("bo", 900), Fighter("liu", 1000)),
                      purpose="Hold the gate")
        path(c)
        master(c)
        blade(c, area=2)
        c.dao.bind("edge", "part", scar=True, intent=6, evidence="Mark the cut")
        c.combat.resolve("signal", "bank", "yu", "bo", Move("Signal", art="edge"),
                         reply=response("hold"))
        h = c.combat.get("bank").history[-1]
        self.assertEqual(h.exposed, ("liu",))
        self.assertEqual(h.scar_path, "part")
        c = self.replay(c)
        c.dao.revise("yu", "part", intent=1, evidence="The pressure exhausted his intent")
        c.combat.exposure("bank", "liu", sheltered=False, evidence="The arch was open")
        area = c.combat.get("bank").history[-1].effects[-1]
        self.assertTrue(area.injury)
        self.assertTrue(self.replay(c).dao.obstruction("liu", area.injury))

    def test_disabled_embodiment_closes_the_real_channel_and_adaptations(self):
        from living_wuxia import Channel, Current
        c = river()
        path(c)
        master(c)
        road = Channel("heart", "hand", 10**7, "Pulse", "independent", traits=("silver bone",))
        c.channels.set("yu", "wrist", road, reason="Tempered route")
        teach(c, path=("wrist",))
        c.energy.adapt("yu", "trait", "silver bone", renewal=2, evidence="New circulation")
        c.methods.adapt("yu", "trait", "silver bone", guard=1, evidence="Braced wrist")
        def check(c, live):
            self.assertEqual(c.channels.preview("yu", (Current(("wrist",), 1),)).possible, live)
            self.assertEqual(c.arts.assess("cut", "yu").possible, live)
            self.assertEqual(c.energy.profile("yu").regeneration_per_second, 500000 * (1 + live))
            self.assertEqual(c.methods.profile("yu").guard, 33 + live)
        check(c, False)
        c.dao.develop("yu", "part", "Silver wrist", kind="embodiment", degree=3,
                      effect="Silver bone", evidence="A winter at the forge", trait="silver bone")
        check(c, True)
        c.dao.disable("yu", "part", "Silver wrist", evidence="Sealed")
        check(self.replay(c), False)
