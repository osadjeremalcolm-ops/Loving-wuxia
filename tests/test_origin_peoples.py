"""Regional residents bring their own bodies and histories into ordinary play."""

import unittest

from living_wuxia import (Chronicle, Clause, Current, POTENTIAL_DOMAINS, Person, Place,
                          Step, TurnPractice)
from living_wuxia.origin_peoples import KIN, body, development, establish, training_weights
from living_wuxia.starting_arts import TABLES


def resident(people="human", stage="untrained", age=50, **custom):
    p = {field: weights[0][0] for field, weights in TABLES.items()}
    p.update(people=people, appearance=KIN[people].appearances[0], training=stage,
             language="Road speech", name="Yin", age=str(age), work="selling cord",
             origin="roof", standing="common", root="Five Element", quality="Primordial",
             talent="Genius", weapon="Spear")
    p.update(custom)
    c = Chronicle()
    c.add_world("sky", reading=380)
    for key in ("market", "home"):
        c.atlas.add_place(key, Place("sky", key))
    c.lives.begin("yin", "Road households", concept="A resident of the district")
    c.lives.arrive("yin", Person(p["name"], languages=(p["language"],)), body(p),
                   age=age, place="home", reason="Household roll")
    return c, p


def pin(c, lines):
    c.lives.confirm("yin")
    for key, value in lines.items():
        topic = "opening/" + key.lower().replace(" ", "-")
        c.tell("yin", topic, "Prior experience", value)
        c.lives.pin("yin", key, topic, index=0, evidence="known")


class OriginPeoplesTests(unittest.TestCase):
    def restored(self, c):
        raw = c.dumps()
        restored = Chronicle.loads(raw)
        self.assertEqual(restored.dumps(), raw)
        return restored

    def test_rolls_cover_each_year_and_respect_local_maturity(self):
        self.assertEqual(set(KIN), {"human", "fox", "crane", "eel", "ember", "sapling"})
        self.assertEqual(len(set(k.tag for k in KIN.values())), 6)
        for key, kin in KIN.items():
            first, last = int(kin.ages[0][0]), int(kin.ages[-1][0])
            self.assertEqual([a for a, _ in kin.ages], list(map(str, range(first, last + 1))))
            self.assertLessEqual(first, 18)
            self.assertGreaterEqual(last, 80 if key == "human" else 101)
            self.assertEqual(len({development(key, age) for age, _ in kin.ages}), 3)
            for age, size in kin.ages:
                weights = dict(training_weights(key, age))
                self.assertGreater(size, 0)
                self.assertEqual(sum(weights.values()), 10000)
                self.assertGreater(weights["untrained"], 7500)
                self.assertTrue(all(x > 0 for x in weights.values()))
                self.assertEqual("teacher" in weights, int(age) >= kin.teacher)
                self.assertEqual("adept" in weights, int(age) >= kin.adult + 6)
                self.assertLess(weights.get("adept", 0), 10)
            for invalid in (True, first - 1, last + 1, "old", 50.1):
                with self.assertRaises(ValueError):
                    training_weights(key, invalid)

    def test_each_form_can_be_untrained_and_retains_private_assessments(self):
        for key, kin in KIN.items():
            with self.subTest(people=key):
                c, p = resident(key, age=int(kin.ages[-1][0]))
                lines = establish(c, "yin", p)
                self.assertFalse(c.known("yin"))
                pin(c, lines)
                c = self.restored(c)
                panel = c.lives.panel("yin", classic=True)
                for private in ("Primordial", "Five Element", "Spear", "Genius"):
                    self.assertNotIn(private, panel)
                self.assertEqual(c.roots.root("yin").grade, "Primordial")
                self.assertEqual(len(c.roots.root("yin").affinities), 5)
                for domain in POTENTIAL_DOMAINS:
                    self.assertEqual(len(c.roots.appraisals("yin", domain)), 1)
                self.assertIn(p["work"], c.roots.potential("yin", "profession").conditions)
                self.assertFalse(c.progression.available("yin"))
                self.assertIsNone(c.training.get("foundation").target)
                form = c.people.body("yin")
                self.assertIn("hearing", form.senses)
                self.assertIn(p["appearance"], form.traits)
                self.assertEqual(form.travel_tags, () if key == "human" else (kin.tag,))
                self.assertEqual(c.atlas.budgets("yin"), {"walk": 12 * kin.minutes_per_effort})

    def test_every_history_can_practise_without_promoting_itself(self):
        for stage, rank in (("untrained", 0), ("initiate", 0), ("practitioner", 1),
                            ("teacher", 2), ("adept", 3)):
            with self.subTest(stage=stage):
                c, p = resident("eel", stage)
                pin(c, establish(c, "yin", p))
                course = c.training.get("foundation")
                self.assertFalse(course.spent)
                if stage != "untrained":
                    self.assertEqual(course.target, c.progression.get("yin").next_realm.name)
                    self.assertEqual(c.people.practice("yin", "Second Chime").qualified, rank > 0)
                if rank < 2:
                    self.assertEqual(c.channels.openings("yin").total, 0)
                if rank < 3:
                    with self.assertRaises(KeyError):
                        c.reserves.get("yin", "qi")
                drill = TurnPractice("foundation", "Bowl drill", 2, "On the bank",
                                     completed=("settle",))
                act = Clause("act", "Settle between taps")
                c.turns.plan("test", "yin", act.text, (Step(act, drill),), limits="One sequence")
                self.assertEqual(c.turns.run("test").reason, "complete")
                c = self.restored(c)
                self.assertEqual(c.training.get("foundation").completed, ("settle",))
                self.assertEqual(c.progression.get("yin").rank, rank)
                self.assertIn("1 of 3", c.lives.panel("yin"))

    def test_teachers_have_an_independent_witness_and_use_physical_effort(self):
        c, p = resident("fox", "teacher")
        pin(c, establish(c, "yin", p))
        self.assertIn("yin", c.people.specialists("Second Chime", teaching=True))
        self.assertEqual(c.atlas.position("former-pupil"), "market")
        self.assertEqual(c.known("former-pupil", "chime")[0].source, "Yin")
        self.assertIn("instruction", c.social.standing("former-pupil", "yin"))
        pulse = (Current(("chime-out", "chime-return"), 1),)
        use = c.channels.use("yin", pulse, reason="One quiet demonstration")
        self.assertEqual(use.costs, (("stamina", 1),))
        c = self.restored(c)
        self.assertIn("17/18", c.lives.panel("yin"))

    def test_adepts_depend_on_a_finite_reserve_in_their_own_body(self):
        for key, kin in KIN.items():
            with self.subTest(people=key):
                c, p = resident(key, "adept", kin.adult + 6)
                pin(c, establish(c, "yin", p))
                self.assertIn("Qi Gathering", c.lives.panel("yin"))
                self.assertEqual(c.reserves.get("yin", "qi").centre, kin.centre)
                self.assertFalse(c.people.practice("yin", "Second Chime").teaching)
                pulse = (Current(("chime-out", "chime-return"), 1),)
                for _ in range(2):
                    use = c.channels.use("yin", pulse, reason="Bowl drill")
                    self.assertEqual(use.costs, (("qi", 1),))
                    self.assertEqual(use.loops, (0,))
                c = self.restored(c)
                self.assertEqual(c.reserves.get("yin", "stamina").amount, 18)
                self.assertFalse(c.channels.preview("yin", pulse).possible)
                self.assertIn("0/3", c.lives.panel("yin", fields=("Qi",)))

    def test_personal_details_preserve_body_limits(self):
        c, p = resident("fox", "teacher", name="Jun of the Fifth Ford",
                        appearance="Black coat with a wing-shaped blaze", work="carving seals")
        pin(c, establish(c, "yin", p))
        c = self.restored(c)
        self.assertEqual(c.known("former-pupil", "chime")[0].source, p["name"])
        self.assertIn(p["work"], c.roots.potential("yin", "profession").conditions)
        self.assertIn(p["appearance"], c.people.body("yin").traits)
        self.assertEqual(c.people.body("yin").travel_tags, ("narrow-footing",))

    def test_bad_age_form_or_aptitude_does_not_write_a_partial_record(self):
        c, p = resident("sapling", age=18)
        raw = c.dumps()
        for changes in (dict(people="fox"), dict(appearance="Wings"), dict(appearance=" "),
                        dict(work=" "), dict(training="teacher"),
                        dict(training="adept"), dict(quality="Bad"), dict(language="Lost")):
            with self.assertRaises(ValueError):
                establish(c, "yin", dict(p, **changes))
            self.assertEqual(c.dumps(), raw)
        establish(c, "yin", p)
        raw = c.dumps()
        with self.assertRaises(ValueError):
            establish(c, "yin", dict(p, root="Time"))
        self.assertEqual(c.dumps(), raw)
