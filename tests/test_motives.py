"""Personal evidence must stay directional, time-sensitive and private."""

from dataclasses import asdict, replace
from fractions import Fraction
import json
import unittest

from living_wuxia import Body, Chronicle, Institution, Opportunity, Person, Place
from living_wuxia.motives import CONDITIONS, Affiliation, Crossing, Heard, Identity, Interest, Pursuing, View


class MotivesTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("grotto", 4)
        c.atlas.add_place("gate", Place("grotto", "Water Gate"))
        for key in ("li", "su", "an"):
            c.people.add_person(key, Person(key.title()), Body("Human", senses=("hearing",)),
                                place="gate")
        c.leads.offer("exam", Opportunity("gate", "School", "Few pilots", "Recruit pilots",
                                         "Dangerous strait", "trial"), closes=12)

    def check(self, condition, match, owner="li"):
        c = self.c
        snapshot = c.dumps()
        condition.validate(c, owner)
        proof = condition.evidence(c, owner)
        self.assertEqual(bool(proof), match)
        self.assertEqual(c.dumps(), snapshot)
        clone = Chronicle.loads(snapshot)
        self.assertEqual(condition.evidence(clone, owner), proof)
        return proof

    def test_report_is_personal_even_if_the_keeper_has_the_answer(self):
        c = self.c
        c.establish("trial", "The teacher has fled.")
        c.tell("su", "trial", "Peddler", "Doors open at noon.")
        heard = Heard("trial", statement="Doors open at noon.")
        self.check(heard, False)
        proof = self.check(heard, True, "su")
        self.assertIn("Peddler", proof)
        self.assertNotIn("fled", proof)
        self.check(Heard("trial", statement="The teacher has fled."), False, "su")

    def test_only_the_latest_word_in_scope_counts_even_in_the_same_minute(self):
        c = self.c
        c.tell("li", "trial", "Bell", "Open")
        c.tell("li", "trial", "Watch", "Closed")
        self.check(Heard("trial", statement="Open"), False)
        self.check(Heard("trial", statement="Closed"), True)
        by_bell = Heard("trial", statement="Open", source="Bell")
        self.check(by_bell, True)
        c.tell("li", "trial", "Bell", "Closed")
        self.check(by_bell, False)
        self.check(Heard("trial", source="Bell", statement="Closed"), True)

    def test_verbatim_speech_and_reference_age(self):
        c = self.c
        c.scenes.say("call", "an", "trial", " On my word. ", source="An", to=("li",))
        self.check(Heard("trial", statement="On my word."), False)
        heard = Heard("trial", statement=" On my word. ", within=3)
        self.check(replace(heard, within=0), True)
        c.advance(3)
        self.assertEqual(c.reading("grotto"), 12)
        self.check(heard, True)
        c.advance(Fraction(1, 10))
        self.check(heard, False)
        self.check(replace(heard, within=None), True)

    def test_the_other_direction_and_other_aspects_are_separate(self):
        c = self.c
        view = View("su", "piloting", "reliable")
        c.social.record("su", "li", "piloting", "reliable", reason="Secret debt")
        c.social.record("li", "su", "payments", "reliable", reason="Paid me fairly")
        self.check(view, False)
        c.social.record("li", "su", "piloting", "reliable", reason="Private voyage")
        self.assertNotIn("voyage", self.check(view, True))
        c.social.record("li", "su", "piloting", "untrained", reason="Hit a rock")
        self.check(view, False)
        self.check(View("su", "payments", "reliable"), True)

    def test_exact_affiliations_follow_the_person_across_revisions(self):
        c = self.c
        original = replace(c.people.person("li"), occupations=("junior pilot",),
                           loyalties=("Red School",), ancestry=("secret line",))
        c.people.revise_person("li", original, reason="Hired")
        loyalty = Identity("loyalties", "Red School")
        self.check(Identity("occupations", "pilot"), False)
        self.check(Identity("occupations", "junior pilot"), True)
        self.assertNotIn("secret line", self.check(loyalty, True))
        self.check(loyalty, False, "su")
        c.people.revise_person("li", replace(original, loyalties=()), reason="Resigned")
        self.check(loyalty, False)

    def test_only_the_observers_last_interest_counts_after_a_hidden_closure(self):
        c = self.c
        desire = Interest("exam", intent="enter", belief="plausible")
        for name in ("li", "su"):
            c.tell(name, "trial", "Notice", "The school seeks pilots.")
        c.leads.interest("exam", "su", index=0, belief="plausible", intent="enter")
        with self.assertRaises(KeyError):
            desire.evidence(c, None)
        self.check(desire, False)
        c.leads.interest("exam", "li", index=0, belief="plausible", intent="enter")
        original = self.check(desire, True)
        c.leads.close("exam", cause="Teacher fled")
        self.assertEqual(self.check(desire, True), original)
        c.leads.interest("exam", "li", index=0, belief="uncertain", intent="wait")
        self.check(desire, False)
        self.check(Interest("exam", intent="wait"), True)
        self.check(Interest("exam", belief="plausible"), False)
        self.check(desire, True, "su")

    def test_condition_keys_are_checked_before_use(self):
        with self.assertRaises(ValueError):
            View("li", "trust", "low").validate(self.c, "li")
        with self.assertRaises(KeyError):
            View("absent", "trust", "low").validate(self.c, "li")
        with self.assertRaises(KeyError):
            Interest("unknown").validate(self.c, "li")
        with self.assertRaises(KeyError):
            Affiliation("unknown").validate(self.c, "li")
        with self.assertRaises(ValueError):
            Affiliation("hall", "secret lineage")
        self.c.groups.prepare("hall", Institution("Oar", "Guild", "gate", "Train pilots",
                                                  "Fares", "Students", "One vote each"))
        self.check(Affiliation("hall"), False)
        self.c.progression.establish("li", 0, basis="Piloting lessons.")
        self.c.training.begin("footing", "li", "Stand amid the waves", target=1, steps=("rock",))
        self.check(Pursuing("footing", step="rock"), True)
        with self.assertRaises(ValueError):
            Pursuing("footing").validate(self.c, "su")
        examples = (Heard("trial", within=3), View("su", "trust", "low"),
                    Identity("loyalties", "Crews"), Interest("exam", intent="enter"),
                    Crossing("failure"), Affiliation("hall", "leader"), Pursuing("footing"))
        self.assertEqual(set(CONDITIONS), {type(item) for item in examples})
        for item in examples:
            with self.assertRaises(KeyError):
                item.validate(self.c, "absent")
            self.assertEqual(type(item)(**json.loads(json.dumps(asdict(item)))), item)

    def test_reject_invalid_inputs_and_private_or_arbitrary_attributes(self):
        for invalid in (True, -1, 1.2, "3", [], Fraction(1, 2)):
            with self.subTest(within=invalid), self.assertRaises(ValueError):
                Heard("trial", within=invalid)
        for field in ("ancestry", "inherited", "spiritual_source", "development", "__dict__"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                Identity(field, "secret")
        for invalid in (1, None, False, " ", ["name"]):
            with self.assertRaises(ValueError):
                View("su", invalid, "low")
            with self.assertRaises(ValueError):
                Heard("trial", statement=invalid)
            with self.assertRaises(ValueError):
                Interest("exam", belief=invalid)
