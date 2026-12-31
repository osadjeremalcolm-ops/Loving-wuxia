"""A root, a prognosis, an examiner's report and a public inscription may differ."""

from dataclasses import replace
import json
import unittest

from living_wuxia import Body, Chronicle, Community, Person, Place
from living_wuxia.roots import POTENTIAL_DOMAINS, ROOT_GRADES, Potential, RootTest, SpiritRoot


class RootTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("hill")
        c.atlas.add_place("hut", Place("hill", "Bell Hut"))
        c.atlas.add_place("town", Place("hill", "Workshop"))
        c.people.add_community("guild", Community("Bell Casters"), reason="Founded")
        for name in ("pupil", "teacher", "scribe"):
            c.people.add_person(name, Person(name), Body("human"), place="hut")
        self.r = c.roots
        self.test = RootTest("Three bells", "Strike each bell.", "Response to brass.",
                             "Pitch and size are confounded.")
        self.fire = SpiritRoot(("Fire",), "Earth", "Draws heat from basalt.", "Needs warm rock.")

    def examine(self, key="one"):
        return self.r.examine(key, "The lowest bell rang twice.",
                              interpretation="Possible Metal.", confidence="Low.")

    def test_grades_breadth_and_latent_causes(self):
        self.assertEqual(ROOT_GRADES, ("Mortal", "Common", "Good", "Excellent", "Earth",
                                      "Heaven", "Saint", "Divine", "Immortal", "Primordial"))
        for grade in ROOT_GRADES:
            self.assertEqual(replace(self.fire, grade=grade).grade, grade)
        for changes in (dict(grade="Perfected"), dict(affinities=()), dict(affinities="Fire"),
                        dict(latent="Answers a distant flame."), dict(refinement=" ")):
            with self.assertRaises((ValueError, TypeError)):
                replace(self.fire, **changes)
        names = ["Sound", "Water"]
        root = SpiritRoot(names, "Common", "Receives a tone across still pools.",
                          "Fails in rain.", scarcity="Unique in this district.",
                          latent="Carries the note to a connected well.",
                          concealed_by="The well dried up at birth.")
        names.clear()
        self.r.set_root("pupil", root, cause="A line of well keepers")
        self.assertEqual(self.r.root("pupil").affinities, ("Sound", "Water"))
        before = self.c.dumps()
        with self.assertRaises(ValueError):
            self.r.set_root("pupil", self.fire, cause="The examiner changed her mind")
        with self.assertRaises(ValueError):
            self.r.set_root("pupil", self.fire, cause=" ", signs="Heat")
        self.assertEqual(self.c.dumps(), before)
        self.c.advance(18)
        self.r.set_root("pupil", self.fire, cause="Graft", signs="Basalt cools at a touch.")
        restored = Chronicle.loads(self.c.dumps())
        self.assertEqual(restored.roots.root("pupil"), self.fire)
        first, last = restored.roots.history("pupil")
        self.assertEqual((first.root, last.when, last.cause), (root, 18, "Graft"))
        self.assertFalse(restored.known("pupil"))

    def test_independent_kinds_of_potential(self):
        self.assertEqual(POTENTIAL_DOMAINS, ("overall", "cultivation", "comprehension",
                                             "combat", "profession", "weapon", "dao",
                                             "leadership", "beast"))
        beast = Potential("Slow to learn calls.", "Three winters riding.",
                          "Reads a mare's gait.", "Familiar ground.", "No sign of a pact yet.")
        self.r.set_potential("pupil", "beast", beast, reason="Stable watch")
        self.r.set_potential("pupil", "overall", replace(beast, outlook="Promising."),
                             reason="Tutor's broad assessment")
        self.assertEqual(self.r.potential("pupil", "beast"), beast)
        self.r.set_potential("pupil", "beast", replace(beast, capability="Answers the herd."),
                             reason="First successful call")
        with self.assertRaises(ValueError):
            self.r.set_potential("pupil", "combined score", beast, reason="Add all")
        copy = Chronicle.loads(self.c.dumps())
        self.assertEqual(copy.roots.appraisals("pupil", "beast")[0].potential, beast)
        self.assertFalse(copy.roots.appraisals("pupil", "weapon"))
        self.assertFalse(copy.people.specialists("riding"))
        self.assertFalse(copy.roots.history("pupil"))

    def test_no_observation_without_current_agreement_and_presence(self):
        r, c = self.r, self.c
        exam = r.offer("one", "pupil", "teacher", self.test)
        for choice in ("undecided", "decline", "accept", "withdraw"):
            r.answer("one", choice)
            if choice != "accept":
                with self.assertRaises(ValueError):
                    self.examine()
        r.answer("one", "accept")
        c.atlas.locate("teacher", "town", reason="Another client")
        with self.assertRaises(ValueError):
            self.examine()
        c.atlas.locate("teacher", "hut", reason="Back")
        c.people.set_state("pupil", "dormant", reason="Sleep")
        with self.assertRaises(ValueError):
            self.examine()
        c.people.set_state("pupil", "active", reason="Waking")
        result = self.examine()
        self.assertEqual(result.examination, exam)
        self.assertFalse(r.history("pupil"))
        before = c.dumps()
        for action in (self.examine, lambda: r.answer("one", "withdraw"),
                       lambda: r.offer("one", "pupil", "teacher", self.test)):
            with self.assertRaises(ValueError):
                action()
        self.assertEqual(c.dumps(), before)
        self.assertEqual(Chronicle.loads(before).roots.report("one"), result)

    def test_permission_does_not_follow_a_body_into_a_new_life(self):
        c, r = self.c, self.r
        c.people.attach("pupil", "echo", Body("bell"), place="hut", reason="Resonance")
        r.set_root("echo", self.fire, cause="Flame in the forge")
        r.offer("one", "echo", "teacher", self.test)
        r.answer("one", "accept")
        with self.assertRaises(ValueError):
            self.examine()  # The participating body is outside the pupil's focus.
        c.people.separate("echo", Person("Echo"), share_memories=True, reason="Awakening")
        self.assertEqual(r.root("echo"), self.fire)
        self.assertTrue(c.social.agreed(r.request("one").proposal))
        with self.assertRaises(ValueError):
            self.examine()
        with self.assertRaises(ValueError):
            r.answer("one", "accept")
        r.offer("two", "echo", "teacher", self.test)
        r.answer("two", "accept")
        self.assertEqual(self.examine("two").examination.person, "echo")
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_replay_cannot_move_a_line_between_the_agreed_fields(self):
        test = replace(self.test, stimulus="Ring.\nPress.", scope="Listen.")
        self.r.offer("one", "pupil", "teacher", test)
        self.r.answer("one", "accept")
        self.examine()
        saved = self.c.dumps()
        self.assertEqual(Chronicle.loads(saved).dumps(), saved)
        data = json.loads(saved)
        self.assertEqual(data["format"], "lw-6")
        data["format"] = "lw-5"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        data["format"] = "lw-6"
        offer = next(e for e in data["events"] if e[:2] == ["root", "offer"])
        offer[-1].update(stimulus="Ring.", scope="Press.\nListen.")
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_copy_only_selected_details_and_preserve_the_original_error(self):
        r, c = self.r, self.c
        r.set_root("pupil", self.fire, cause="First known")
        r.offer("one", "pupil", "teacher", self.test)
        r.answer("one", "accept")
        self.examine()
        c.people.set_state("scribe", "ended", reason="Loss")
        saved = c.dumps()
        with self.assertRaises(ValueError):
            r.disclose("one", "scribe", source="Teacher")
        for fields in ((), ("grade",), ("interpretation", "body")):
            with self.assertRaises(ValueError):
                r.disclose("one", "pupil", fields=fields, source="Teacher")
        self.assertEqual(c.dumps(), saved)
        self.assertFalse(r.copies("one"))
        r.disclose("one", "pupil", source="Public slip", fields=("observation", "limit"))
        account, = c.known("pupil")
        self.assertIn("twice", account.statement)
        self.assertIn("size", account.statement)
        for hidden in ("Metal", "teacher", "Fire", "Earth"):
            self.assertNotIn(hidden, repr(account))
        self.assertEqual(r.root("pupil"), self.fire)
        self.assertFalse(r.registered("guild", "pupil"))
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(copy.roots.copies("one"), r.copies("one"))
        self.assertEqual(copy.known("pupil"), (account,))
