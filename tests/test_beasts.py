"""XIII.1–7. What survived, what changed and what a witness really learnt."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia import Behaviour, ChangePath, Chronicle, Environment, SignOfPassage
from living_wuxia.cliff_bells import WINTER, cliff_bells, listen
from living_wuxia.kiln_lion import follow, kiln_lion, look
from living_wuxia.lacquer_otters import lacquer_otters, trial
from living_wuxia.pale_hoof import discover, hold, pale_hoof


class Fieldwork(unittest.TestCase):
    def replay(self, c):
        raw = c.dumps()
        newer = Chronicle.loads(raw)
        self.assertEqual(newer.dumps(), raw)
        return newer

    def reject(self, c, fn, *args, **kwargs):
        raw = c.dumps()
        with self.assertRaises((KeyError, TypeError, ValueError)):
            fn(*args, **kwargs)
        self.assertEqual(c.dumps(), raw)

    def test_three_reports_and_three_local_signs_need_only_one_youngster(self):
        c = kiln_lion()
        self.assertEqual(len(c.known("walker", "search")), 3)
        self.assertFalse(c.traces.makers("walker", "search"))
        self.assertEqual(look(c, behind=True).found, ("front", "back", "ash"))
        self.assertEqual(c.traces.makers("walker", "search"), {"cub"})
        self.assertEqual(c.atlas.position("cub"), "bank")
        self.assertFalse(any("Cinder" in a.statement for a in c.known("walker")))
        self.assertEqual(follow(c).found, ("tail",))
        self.assertEqual(self.replay(c).traces.makers("walker", "search"), {"cub", "foster"})

    def test_looking_in_the_wrong_place_or_using_an_absent_sense_spends_nothing(self):
        c = kiln_lion()
        for senses, marks in ((("sight",), ("tail",)), (("heat",), ("ash",))):
            self.reject(c, c.traces.search, "walker", "search", method="Look", senses=senses,
                        examined=marks, spent=5)
        self.reject(c, c.traces.leave, "new", "yard", c.traces.get("front").sign, maker="cub")
        self.assertEqual(c.now, 0)
        self.assertEqual(look(c).found, ("front", "ash"))

    def test_scent_window_closes_on_the_local_clock(self):
        c = kiln_lion()
        c.advance(20)
        c.change_rate("hills", 2, "A first stirring of the sky.")
        s = c.traces.search("walker", "print", method="Measure pad", senses=("sight",),
                            examined=("front",), spent=5)
        self.assertEqual(c.now, Fraction(45, 2))
        self.assertFalse(s.found)
        self.assertEqual(self.replay(c).traces.visits("walker", "print")[0].local, 25)

    def test_smoke_may_hide_a_print_before_a_later_observer_erases_it(self):
        c = kiln_lion()
        search = c.traces.search
        self.assertFalse(search("walker", "fern", method="Squint", senses=("sight",),
                                examined=("front",), context=("thick smoke",)).found)
        look(c)
        c.traces.erase("front", reason="Roll a jar across it.")
        self.assertEqual(look(c).found, ("ash",))
        self.assertEqual(self.replay(c).traces.makers("walker", "search"), {"cub"})

    def test_even_a_miss_costs_actual_time(self):
        c = kiln_lion()
        c.advance(15)
        self.assertFalse(follow(c).found)
        self.assertEqual(c.now, 30)
        self.assertEqual(len(self.replay(c).known("walker")), 3)

    def test_an_intentional_deception_can_leave_a_real_trace(self):
        c = kiln_lion()
        c.traces.leave("fake", "yard", SignOfPassage(
            "Red clay", "A fifth toe.", "touch", "A traveller's carved seal."), maker="walker")
        c.traces.search("walker", "mould", method="Test by hand", senses=("touch",),
                        examined=("fake",))
        self.assertEqual(self.replay(c).traces.makers("walker", "mould"), {"walker"})

    def test_body_and_experience_are_individual(self):
        c = lacquer_otters()
        b = c.beasts
        self.assertFalse(b.lesson("roll").reliable)
        self.assertEqual(b.missing("roll", "pup"), ("steady flow",))
        self.reject(c, b.missing, "roll", "elder")
        self.reject(c, b.respond, "roll", "pup", attempted=True, outcome="Steady.")
        b.respond("roll", "pup", attempted=False, outcome="Dot hides from the eddy.")
        b.respond("roll", "pup", attempted=True, outcome="The edge leaks.",
                  costs={"air": 1}, context=("steady flow",))
        self.assertEqual(c.reserves.get("pup", "air").amount, 2)
        self.assertEqual(len(self.replay(c).beasts.responses("roll")), 2)
        trial(c)
        self.assertFalse(c.creation.proven("hood"))
        self.assertEqual(c.reserves.get("elder", "air").amount, 1)

    def test_missing_means_and_borrowed_practice_cannot_prove_a_skill(self):
        c = lacquer_otters()
        skill = c.beasts.lesson("roll").behaviour
        self.reject(c, c.beasts.learn, "mine", "elder", skill, evidence="Watched",
                    reliable=True, course="turn")
        self.reject(c, c.beasts.learn, "test", "pup", replace(skill, traits=("long fins",)),
                    reliable=True, evidence="Tried")
        self.reject(c, c.beasts.learn, "call", "pup", replace(skill, sense="echo"),
                    reliable=False, evidence="Could not hear")
        self.reject(c, c.beasts.open, "turn", "elder",
                    ChangePath("a", "b", "c", "d", "e"), lessons=("roll",))

    def test_same_form_different_aim_and_no_promotion(self):
        for faculty in ("keeper", "runner", "gardener"):
            with self.subTest(faculty=faculty):
                c = pale_hoof()
                change = discover(c, faculty)
                self.assertEqual(change.after.form, change.before.form)
                self.assertIn(faculty, change.after.traits)
                self.assertEqual(c.progression.get("blue").rank, 0)
                self.assertEqual(c.harvest.available("salt"), 0)
                self.reject(c, discover, c, faculty)
                if faculty == "gardener":
                    self.assertEqual(c.harvest.available("flowers"), 3)
                if faculty != "keeper":
                    self.reject(c, hold, c)
                self.assertEqual(self.replay(c).beasts.changes("blue"), (change,))

    def test_keeper_pays_once_and_releases_the_road(self):
        c = pale_hoof()
        discover(c, "keeper")
        hold(c)
        self.assertEqual(c.now, 4)
        self.assertEqual(c.atlas.position("blue"), "lake")
        self.assertEqual(c.atlas.position("merchant"), "bank")
        self.assertTrue(c.atlas.conditions("prints").closed)
        self.assertEqual(self.replay(c).reserves.get("blue", "weight").amount, 1)

    def test_keeping_prints_cannot_remove_an_unrelated_storm(self):
        c = pale_hoof()
        discover(c, "keeper")
        c.atlas.set_environment("storm", Environment("lake", "storm", "Wind", "East pressure",
                                routes=("prints",), closed=True), reason="Wind turns.")
        self.reject(c, hold, c)
        self.assertEqual(c.reserves.get("blue", "weight").amount, 4)
        self.assertTrue(c.atlas.conditions("prints").closed)

    def test_an_unaffordable_change_leaves_the_finite_lot_intact(self):
        c = pale_hoof()
        c.reserves.spend("blue", {"weight": 3}, reason="Run.")
        c.reserves.spend("blue", {"weight": 2}, reason="Run again.")
        self.reject(c, discover, c, "runner")
        self.assertEqual(c.harvest.available("salt"), 1)
        self.assertIsNone(c.beasts.evolution("turn").resolved)

    def test_sleep_counts_for_maturation_but_cannot_buy_training(self):
        c = cliff_bells()
        life = c.people.experience("ray")
        self.assertEqual(life.active, 0)
        self.assertEqual(life.elapsed, 90 * WINTER)
        self.assertEqual(listen(c).outcome, "temporary")
        self.assertEqual(c.beasts.missing("veer", "ray", context=("open water",)), ("wide fins",))
        self.reject(c, c.forms.restore, "ray", duration=0, costs={}, reason="Too early")
        c.advance(3)
        c.forms.restore("ray", duration=0, costs={}, reason="Fin unfolds")
        self.assertFalse(self.replay(c).beasts.missing("veer", "ray", context=("open water",)))
        self.assertEqual(c.reserves.get("ray", "tide").amount, 1)

    def test_the_outcome_has_to_match_an_actual_reversible_form(self):
        c = cliff_bells()
        self.reject(c, c.beasts.resolve, "echo", "temporary", evidence="Wait", cost="Air",
                    limits="Unknown", legacy="Unknown")
        c.beasts.resolve("echo", "declined", evidence="Folds away", cost="Lost time",
                         limits="No new faculty", legacy="None")
        self.assertEqual(self.replay(c).beasts.evolution("echo").outcome, "declined")

    def test_only_the_actual_interval_and_actual_material_can_support_a_change(self):
        c = pale_hoof()
        c.beasts.open("test", "blue", ChangePath("Heel", "Summer", "Wet salt", "Blue", "Fall"),
                      interval=5)
        args = dict(evidence="Heel shines", cost="Lost crystal", limits="Once", legacy="Unknown",
                    lot="salt", quantity=1)
        self.reject(c, c.beasts.resolve, "test", "partial", **args)
        c.advance(5)
        c.beasts.resolve("test", "partial", **args)
        self.reject(c, discover, c, "gardener")
        self.assertEqual(self.replay(c).harvest.balance("salt").used, 1)

    def test_a_later_injury_is_preserved_and_disruption_can_end_a_change(self):
        c = pale_hoof()
        body = replace(c.people.body("blue"), conditions=("cracked heel",))
        c.people.change_form("blue", body, reason="The salt shifts.")
        self.reject(c, discover, c, "keeper")
        c.beasts.resolve("turn", "interrupted", evidence="Stumbles", cost="A crack",
                         limits="Cannot keep contact", legacy="A warning to the calf")
        self.assertEqual(self.replay(c).people.body("blue"), body)

    def test_a_failure_can_cost_a_material_without_a_new_ability(self):
        c = pale_hoof()
        b = c.beasts
        b.resolve("turn", "failed", evidence="Nothing blooms", cost="Flake and effort",
                  limits="Old hoof", legacy="Try finer grains", lot="salt", quantity=1,
                  costs={"weight": 2})
        self.assertEqual(c.harvest.available("salt"), 0)
        self.assertEqual(self.replay(c).reserves.get("blue", "weight").amount, 3)
        data = json.loads(c.dumps())
        data["events"][-1][-2] = {"weight": "6"}
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_a_later_life_has_its_own_choices(self):
        c = kiln_lion()
        b = c.beasts
        old = b.get("cub")
        b.revise("cub", replace(old, aim="Stay with Reed Smoke"), reason="A warning growl")
        c.people.set_state("cub", "ended", reason="Many winters later")
        self.reject(c, b.revise, "cub", old, reason="Impossible")
        self.reject(c, b.learn, "trick", "cub", Behaviour(
            "Follow", "Call", "hearing", "Parent", "Only on ash"), reliable=True, evidence="How?")
        self.assertEqual(self.replay(c).beasts.history("cub")[0].beast, old)
