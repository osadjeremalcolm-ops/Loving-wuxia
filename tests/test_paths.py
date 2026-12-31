"""IX.1–4. A private history of interpretation, separate from public teaching."""

import json
import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.geography import Place
from living_wuxia.identity import Body, Person
from living_wuxia.paths import Dao


class PathsTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("court")
        c.atlas.add_place("north", Place("court", "North Window"))
        for who in ("student", "master"):
            c.people.add_person(who, Person(who), Body("Human"), place="north")
        self.paths = c.paths
        self.paths.define("blade", Dao("First turn", "Turn the wrist", "Lift a leaf",
                                       "The flat of a blade", "The wind changes."))

    def reject(self, operation, *args, **kwargs):
        before = self.c.dumps()
        with self.assertRaises((KeyError, TypeError, ValueError)):
            operation(*args, **kwargs)
        self.assertEqual(self.c.dumps(), before)

    def test_disagreement_and_later_synthesis_do_not_erase_either_school(self):
        paths = self.paths
        paths.define("window", Dao("North Window", "Part what was joined.", "Part two leaves",
                                   "Discernible flows", "One flow may sustain another.",
                                   parents=("blade",)))
        paths.define("door", Dao("Painted Door", "Keep a light within the boundary.",
                                 "Turn the wind from a wick", "A visible boundary",
                                 "What escaped stays outside.", parents=("blade",)))
        parents = ["window", "door"]
        paths.define("lamp", Dao("Open lamp", "Separate smoke from flame", "Lift a wick",
                                 "Two lines of attention", "The smoke can hide the wick.",
                                 parents=parents))
        parents.clear()
        self.assertEqual(paths.lineage("lamp"), ("blade", "window", "door", "lamp"))
        self.assertEqual(paths.get("lamp").parents, ("window", "door"))
        self.assertFalse(paths.history("student", "lamp"))
        self.reject(paths.define, "blade", paths.get("door"))
        self.reject(paths.define, "lost", Dao("A", "B", "C", "D", "E", parents=("lost",)))
        again = Chronicle.loads(self.c.dumps())
        self.assertEqual(again.paths.get("door"), paths.get("door"))
        self.assertEqual(again.paths.lineage("lamp"), paths.lineage("lamp"))

    def test_transfer_needs_scope_and_another_case_but_no_required_number_of_clues(self):
        investigate = self.paths.examine
        args = ("student", "blade", "A leaf rose at the end of the turn.")
        context = dict(interpretation="The wrist lifts late.", conditions="Wet leaves")
        self.reject(investigate, *args, **context, finding="partial")
        self.reject(investigate, *args, **context, finding="understood", scope="Lift a leaf")
        self.reject(investigate, *args, **context, finding="clue", transfer="Silk")
        self.reject(investigate, *args, **context, finding="enlightened")
        self.reject(investigate, *args, **context, art="missing")
        proof = investigate(*args, **context, finding="understood", scope="Lift a wet layer",
                            transfer="Found the same instant with a soaking sleeve.")
        self.assertEqual(self.paths.history("student", "blade"), (proof,))
        self.assertFalse(self.c.known("student"))
        self.assertFalse(self.c.known("master"))
        self.c.people.set_state("student", "dormant", reason="Retreat")
        self.reject(investigate, *args, **context)
        self.assertEqual(Chronicle.loads(self.c.dumps()).paths.history("student", "blade"), (proof,))

    def test_citations_require_actual_work_or_an_edition_the_observer_learned(self):
        c = self.c
        c.training.begin("leaves", "student", "Lift two leaves")
        c.letters.write("leaf", "master", "stances", "Take two leaves.", source="The master",
                        carrier="student")
        args = ("student", "blade", "The two leaves bent in the wind.")
        kwargs = dict(conditions="At the window", interpretation="There is a moment of stillness.")
        self.reject(self.paths.examine, *args, **kwargs, course="leaves")
        self.reject(self.paths.examine, *args, **kwargs, edition="leaf")
        c.letters.deliver("leaf", ("student",))
        c.advance(60)
        c.training.record("leaves", "Held the wrist still", spent=12, conditions="Light breeze")
        self.reject(self.paths.examine, "master", *args[1:], **kwargs, course="leaves")
        entry = self.paths.examine(*args, **kwargs, course="leaves", edition="leaf")
        self.assertEqual((entry.when, entry.course, entry.edition), (60, "leaves", "leaf"))
        self.assertEqual(len(c.known("student")), 1)
        raw = json.loads(c.dumps())
        self.assertEqual(raw["format"], "lw-9")
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
        raw["events"][-1][7] = "understood"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(raw))
