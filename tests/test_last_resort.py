"""Desperation is a paid choice. The person and the wounded vessel remain distinct."""
from fractions import Fraction
from unittest import TestCase

from living_wuxia import Body, Chronicle, Fighter, Move, Person, Place, Renewal, Reserve
from living_wuxia.combat_moves import response
from tests.test_renewal_flow import bank, spring


def trial(rank=11):
    c = bank(rank, full=True)
    c.people.add_person("bao", Person("Bao"), Body("Human"), place="pier")
    c.progression.establish("bao", rank, basis="Bridge guardian")
    c.energy.adopt("bao", evidence="Rested")
    for b in ("yu", "bao"):
        c.reserves.set(b, "stamina", Reserve(120, 120, 12), reason="Rested")
    c.combat.open("rain", (Fighter("yu", benchmark=10), Fighter("bao", 500, benchmark=10)),
                  authority="One body each in the river", purpose="Guard the ferry")
    return c


def tether(c):
    c.atlas.add_place("house", Place("sky", "Reed house"))
    c.people.attach("yu", "jade", Body("Jade"), place="house", reason="Second incarnation")
    c.progression.change("yu", "adaptation", basis="Two channels", reason="Training",
                         functions=("reflection",))
    return c.last_resort.prepare("yu", "jade", function="reflection", evidence="Polish the jade")


class LastResortTests(TestCase):
    def replay(self, c):
        r = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(c.dumps(), r.dumps())
        self.assertEqual(c.combat.get("rain"), r.combat.get("rain"))
        self.assertEqual(tuple(c.last_resort.brief("yu")), tuple(r.last_resort.brief("yu")))
        return r

    def test_every_realm_can_pay_once_and_a_preview_never_commits_it(self):
        for rank in range(1, 31):
            with self.subTest(rank=rank):
                c = trial(rank)
                args = ("rain", "yu", "bao", Move("Break the defence"))
                guard = response("guard")
                first = c.combat.preview(*args, reply=guard).attack.force
                if rank < 19:
                    c.longevity.register("yu", 12, reason="Baptismal register")
                    c.longevity.revise("yu", Renewal(500), reason="A finite fate")
                    offer = c.last_resort.burn("rain", "yu", evidence="Consume the last candle")
                    self.assertEqual(c.longevity.forecast("yu").remaining, 483)
                else:
                    offer = c.last_resort.burn("rain", "yu", source="anchor",
                                               evidence="Tear the knot of return")
                    self.assertEqual(c.integrity.assess("yu").anchor, 94)
                c = self.replay(c)
                before = c.dumps()
                self.assertEqual(c.combat.preview(*args, reply=guard).attack.force, first + 2)
                self.assertEqual(c.last_resort.pending("rain", "yu"), offer)
                with self.assertRaisesRegex(ValueError, "one sacrifice"):
                    c.last_resort.burn("rain", "yu", evidence="Double")
                self.assertEqual(c.dumps(), before)
                c.combat.resolve("cut", *args, reply=guard, face=1)
                self.assertIsNone(self.replay(c).last_resort.pending("rain", "yu"))

    def test_horizon_does_not_restart_and_irreplaceable_years_cannot_be_spent_twice(self):
        c = trial()
        c.longevity.register("yu", 600, year_minutes=100, reason="Founder's record")
        c.longevity.revise("yu", Renewal(2500, loss=70, decline="Curse", horizon=30),
                           reason="Consultation")
        c.advance(200)
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "insufficient"):
            c.last_resort.burn("rain", "yu", steps=2, evidence="Too late")
        self.assertEqual(c.dumps(), before)
        price = c.last_resort.burn("rain", "yu", evidence="Burn twenty-five years")
        self.assertEqual(price.years, 25)
        f = self.replay(c).longevity.forecast("yu")
        self.assertEqual((f.age, f.renewal.loss, f.remaining), (602, 95, 3))

    def test_conditional_immortality_does_not_confer_infinite_spending(self):
        c = trial(30)
        c.longevity.register("yu", 1000, reason="Tablet")
        c.longevity.revise("yu", Renewal(depends_on="Pillar"), reason="Anchored")
        with self.assertRaisesRegex(ValueError, "finite"):
            c.last_resort.burn("rain", "yu", evidence="Spend eternity")
        c.longevity.revise("yu", Renewal(depends_on="Pillar", decline="Rot", horizon=200),
                           reason="Fracture")
        c.last_resort.burn("rain", "yu", evidence="Hasten the decay")
        self.assertEqual(self.replay(c).longevity.forecast("yu").remaining, 188)

    def test_injuring_a_world_reduces_actual_spring_output_and_leaves_a_record(self):
        c = trial()
        spring(c)
        args = dict(source="world", place="east", world="lake", steps=2, evidence="Burn the bank")
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "host"):
            c.last_resort.burn("rain", "bao", **args)
        self.assertEqual(c.dumps(), before)
        flow = c.renewal_flow.production("rain")
        c.last_resort.burn("rain", "yu", **args)
        c.advance(1)
        r = self.replay(c)
        self.assertEqual(r.integrity.assess("yu").inner_world, 76)
        self.assertEqual(r.renewal_flow.spring("rain").stock, flow * Fraction(76, 100) * 120)
        self.assertEqual(r.interiors.get("lake").place, "east")
        self.assertEqual(r.interiors.get("lake").cause, "Burn the bank")
        self.assertEqual(r.last_resort.pending("rain", "yu").bonus, 4)
        r.combat.close("rain", reason="Parley")
        self.assertIsNone(self.replay(r).last_resort.pending("rain", "yu"))

    def test_a_guard_can_use_the_price_even_on_a_failed_defence(self):
        c = trial()
        args = ("rain", "bao", "yu", Move("Cross"))
        guard = response("guard")
        old = c.combat.preview(*args, reply=guard).defence.profile.guard
        c.longevity.register("yu", 20, reason="Diary")
        c.longevity.revise("yu", Renewal(500), reason="Assessment")
        c.last_resort.burn("rain", "yu", steps=3, evidence="Hold the gate")
        self.assertEqual(c.combat.preview(*args, reply=guard).defence.profile.guard, old + 6)
        self.assertEqual(c.combat.preview(*args, reply=response("hold")).defence.profile.guard, old)
        c.combat.resolve("push", *args, reply=guard, face=20)
        self.assertIsNone(self.replay(c).last_resort.pending("rain", "yu"))

    def test_spirit_withdrawal_uses_a_real_prepared_body_and_keeps_damage(self):
        for n in (1, 11, 30):
            with self.subTest(n=n):
                c = trial(n)
                bond = tether(c)
                if n == 1:
                    self.assertEqual(c.reserves.get("yu", "stamina").amount, 114)
                else:
                    self.assertEqual(bond.paid, c.energy.cost("yu", "signature"))
                    self.assertEqual(c.energy.profile("yu").amount, c.energy.profile("yu").capacity - bond.paid)
                c.integrity.harm("yu", "cut", losses={"physical": 55}, evidence="Blade",
                                 site="spine", blocked=("combat", "invoke"))
                c = self.replay(c)
                c.last_resort.escape("rain", "yu", evidence="Wake in the reed house")
                r = self.replay(c)
                self.assertTrue(r.combat.get("rain").closed)
                self.assertEqual(r.combat.get("rain").positions["yu"].status, "withdrawn")
                self.assertEqual(r.people.mind("yu").focus, ("jade",))
                self.assertEqual(r.people.experience("yu").clock_body, "jade")
                self.assertFalse(r.people.mind("yu").attachment("yu").connected)
                self.assertEqual(r.atlas.position("yu"), "pier")
                self.assertEqual(r.atlas.position("jade"), "house")
                self.assertEqual(r.integrity.assess("yu").physical, 45)
                self.assertEqual(r.integrity.assess("jade").spirit, 88)
                self.assertEqual(tuple(r.last_resort.brief("yu")), ())

    def test_no_retroactive_escape_into_foreign_lost_or_blocked_vessels(self):
        for failure in ("foreign", "lost", "sealed", "disconnected", "damaged", "changed"):
            with self.subTest(reason=failure):
                c = trial()
                with self.assertRaisesRegex(ValueError, "prepare"):
                    c.last_resort.escape("rain", "yu", evidence="No bond")
                tether(c)
                if failure == "foreign":
                    c.people.separate("jade", Person("Jade"), share_memories=False, reason="Freedom")
                if failure == "lost":
                    c.people.lose_body("jade", reason="Flame")
                if failure == "sealed":
                    c.progression.influence("bell", "yu", "seal", ("reflection",), source="Enemy")
                if failure == "disconnected":
                    c.people.link("jade", False, reason="Silence")
                if failure == "damaged":
                    c.integrity.harm("jade", "stab", losses={"spirit": 80}, evidence="Spear", site="soul")
                if failure == "changed":
                    c.people.change_form("jade", Body("Reed"), reason="Change")
                old = c.dumps()
                with self.assertRaises(ValueError):
                    c.last_resort.escape("rain", "yu", evidence="Impossible")
                self.assertEqual(c.dumps(), old)
                self.replay(c)

    def test_a_generated_player_resumes_in_the_second_body_with_the_same_identity(self):
        from living_wuxia import start_world, verify_campaign
        c = start_world(seed=82, blueprint={
            "rank": 11, "age": 600, "people": "human", "site": "home", "functions": ["reflection"],
            "contacts": [{"name": "Yu", "history": "We built the ferry.", "role": "partner",
                          "site": "home", "view": "Curious", "age": 618, "rank": 11}]})
        c.people.attach("player", "jade", Body("Jade"), place="home", reason="Backup")
        c.last_resort.prepare("player", "jade", function="reflection", evidence="Gift")
        c.combat.open("rain", (Fighter("player"), Fighter("contact/0", 100)), purpose="Hold")
        c.integrity.harm("player", "cut", losses={"physical": 55}, evidence="Blade",
                         site="spine", blocked=("combat",))
        with self.assertRaises(ValueError):
            c.last_resort.prepare("player", "jade", function="reflection", evidence="Too late")
        c.last_resort.escape("rain", "player", evidence="Last breath")
        c.scenes.pause("jade", "The jade shell wakes.", location="Home")
        self.assertEqual(c.scenes.player(), "player")
        self.assertEqual(c.scenes.body(), "jade")
        self.assertEqual(verify_campaign(c.dumps()).stop, "scene")
