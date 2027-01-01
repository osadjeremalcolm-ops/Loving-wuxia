"""A hidden draw and an attained realm are independent at campaign entry."""

import unittest

from living_wuxia import (Body, Chronicle, Clause, Current, Person, Place, POTENTIAL_DOMAINS,
                          ROOT_GRADES, ROOTS, Reserve, Step, TALENT, TurnPractice)
from living_wuxia.starting_arts import BASES, TABLES, TRAINING, establish, training_weights


def entrant(**choices):
    profile = {field: weights[0][0] for field, weights in TABLES.items()}
    profile.update(name="Bao", age="30", training="untrained", household="ferry")
    profile.update(choices)
    c = Chronicle()
    c.add_world("sky", reading=380)
    for key in ("market", "ferry", "clinic", "kiln"):
        c.atlas.add_place(key, Place("sky", key))
    c.people.add_person("bao", Person("Bao"), Body("Human"), place=profile["household"])
    c.longevity.register("bao", int(profile["age"]), reason="Household roll")
    return c, profile


class StartingArtsTests(unittest.TestCase):
    def restored(self, c):
        raw = c.dumps()
        other = Chronicle.loads(raw)
        self.assertEqual(raw, other.dumps())
        return other

    def test_creation_weights_have_exact_scale_v_bins(self):
        self.assertEqual(TABLES.keys(), BASES.keys())
        self.assertEqual(TABLES["quality"], ROOTS.weights())
        self.assertEqual(tuple(dict(TABLES["quality"])), ROOT_GRADES)
        self.assertEqual(len(TABLES), len(POTENTIAL_DOMAINS) + 3)
        for field, choices in TABLES.items():
            if field not in ("root", "weapon", "quality"):
                self.assertEqual(choices, TALENT.weights())
        self.assertGreater(dict(TABLES["root"])["Water"], dict(TABLES["root"])["Space"])

    def test_local_training_depends_on_age_and_lesson_access(self):
        for age in range(12, 61):
            weights = dict(training_weights(age))
            self.assertEqual(sum(weights.values()), 1000)
            self.assertEqual("teacher" in weights, age >= 30)
            self.assertGreater(weights["untrained"], 750)
        for invalid in (True, 11, 61, 21.5, "thirty"):
            with self.assertRaises(ValueError):
                training_weights(invalid)

    def test_untested_primordial_quality_does_not_award_or_reveal_skills(self):
        c, draw = entrant(root="Water and Sound", quality="Primordial", age="12",
                          talent="Genius", weapon="Spear", weapon_potential="Above average")
        shown = establish(c, "bao", draw)
        self.assertEqual(set(shown), {"Realm", "Cultivation Progress"})
        self.assertFalse(c.known("bao"))
        self.assertEqual(c.progression.get("bao").rank, 0)
        self.assertFalse(c.progression.available("bao"))
        self.assertIsNone(c.training.get("foundation").target)
        self.assertEqual(c.channels.openings("bao").total, 0)
        with self.assertRaises(KeyError):
            c.reserves.get("bao", "qi")
        with self.assertRaises(KeyError):
            c.people.practice("bao", "Reed Balance")
        for i, (field, value) in enumerate(shown.items()):
            c.tell("bao", str(i), "Prior experience", value)
            c.lives.pin("bao", field, str(i), index=0, evidence="known")
        c = self.restored(c)
        for secret in ("Water", "Sound", "Genius", "Primordial", "Spear", "Above average"):
            self.assertNotIn(secret, c.lives.panel("bao"))
        root = c.roots.root("bao")
        self.assertEqual(root.affinities, ("Water", "Sound"))
        self.assertEqual(root.grade, "Primordial")
        self.assertEqual(c.roots.responses("bao"), root.affinities)
        self.assertEqual(c.roots.potential("bao", "cultivation").aptitude, "Genius")
        self.assertEqual(c.roots.potential("bao", "weapon").aptitude, "Above average")
        self.assertIn("Spear", c.roots.potential("bao", "weapon").conditions)
        for domain in POTENTIAL_DOMAINS:
            self.assertEqual(len(c.roots.appraisals("bao", domain)), 1)

    def test_every_local_draw_has_an_expression_separate_from_grade(self):
        descriptions = set()
        for i, (affinity, _) in enumerate(TABLES["root"]):
            grade = ROOT_GRADES[i % len(ROOT_GRADES)]
            c, draw = entrant(root=affinity, quality=grade)
            establish(c, "bao", draw)
            root = c.roots.root("bao")
            self.assertEqual(root.grade, grade)
            self.assertTrue(root.affinities)
            descriptions.add(root.expression)
        self.assertEqual(len(descriptions), len(TABLES["root"]))

    def test_foundation_is_live_on_first_turn_without_auto_promotion(self):
        for stage, rank in zip(TRAINING, (0, 0, 1, 2), strict=True):
            with self.subTest(stage=stage):
                c, draw = entrant(training=stage, household="clinic")
                establish(c, "bao", draw)
                course = c.training.get("foundation")
                self.assertEqual(course.spent, 0)
                self.assertIn("spoons", course.goal)
                if stage != "untrained":
                    expected = c.progression.get("bao").next_realm.name
                    self.assertEqual(course.target, expected)
                drill = TurnPractice("foundation", "balancing the tray", 3, "Flat stone",
                                     completed=("settle",))
                act = Clause("act", "Find my footing.")
                c.turns.plan("work", "bao", act.text, (Step(act, drill),), limits="One tray.")
                self.assertEqual(c.turns.run("work").reason, "complete")
                c = self.restored(c)
                self.assertEqual(c.training.get("foundation").completed, ("settle",))
                self.assertEqual(c.progression.get("bao").rank, rank)
                self.assertEqual(c.now, 3)

    def test_teacher_has_a_former_pupil_a_real_loop_and_finite_effort(self):
        c, draw = entrant(training="teacher", quality="Mortal", household="kiln")
        c.reserves.set("bao", "stamina", Reserve(1, 2, 1), reason="After loading the carts.")
        shown = establish(c, "bao", draw)
        self.assertIn("Fan Zhi", shown["Former pupil"])
        self.assertIn("bao", c.people.specialists("Reed Balance", teaching=True))
        self.assertEqual(c.atlas.position("former-pupil"), "market")
        self.assertEqual(c.known("former-pupil", "balance")[0].source, "Bao")
        self.assertIn("instruction", c.social.standing("former-pupil", "bao"))
        self.assertEqual(c.training.history("foundation"), ())
        self.assertEqual(c.progression.get("bao").rank, 2)
        self.assertIn("heel return", c.progression.available("bao"))
        path = (Current(("reed-step", "reed-return"), 1),)
        used = c.channels.use("bao", path, reason="Show one pulse.")
        self.assertEqual(used.loops, (0,))
        self.assertEqual(used.costs, (("stamina", 1),))
        c = self.restored(c)
        self.assertFalse(c.channels.preview("bao", path).possible)
        self.assertEqual(c.reserves.get("bao", "stamina").amount, 0)

    def test_bad_profile_or_existing_course_fails_before_any_effect(self):
        c, draw = entrant(age="17")
        for changed in (dict(training="teacher"), dict(quality="unknown"), dict(age="16"),
                        dict(name="Other"), dict(root="unknown")):
            raw = c.dumps()
            with self.assertRaises(ValueError):
                establish(c, "bao", dict(draw, **changed))
            self.assertEqual(c.dumps(), raw)
        c.training.begin("foundation", "bao", "Another exercise.")
        raw = c.dumps()
        with self.assertRaises(ValueError):
            establish(c, "bao", draw)
        self.assertEqual(c.dumps(), raw)

    def test_duplicate_entry_cannot_replace_hidden_roots(self):
        c, draw = entrant()
        establish(c, "bao", draw)
        raw = c.dumps()
        with self.assertRaises(ValueError):
            establish(c, "bao", dict(draw, root="Lightning"))
        self.assertEqual(c.dumps(), raw)
