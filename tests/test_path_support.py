"""Practice uses the chapter and uninterrupted support of the finished interval."""
from dataclasses import replace
from unittest import TestCase

from living_wuxia import Chronicle, Reserve
from tests.test_method_support import equip, learn, page, register
from tests.test_pathcraft import ARC
from tests.test_spiritual_resources import port


class PathSupportTests(TestCase):
    def setUp(self):
        self.c = c = port()
        self.a = c.cultivation
        for body in ("yu", "mei"):
            c.reserves.set(body, "stamina", Reserve(30, 30, 5), reason="Rested")
            self.a.begin(body, path="River", evidence="Learned in the shallows")
            c.training.begin(body, body, "Make the return")

    def train(self, **options):
        return self.a.train("yu", "turn", course="yu", evidence="Return at high tide",
                            amount=1, **{"minutes": 60, **options})

    def reject(self, call, *args, **opts):
        previous = self.c.dumps()
        with self.assertRaises(ValueError):
            call(*args, **opts)
        self.assertEqual(previous, self.c.dumps())

    def replay(self):
        restored = Chronicle.loads(self.c.dumps(compact=True))
        self.assertEqual(restored.dumps(), self.c.dumps())
        self.assertEqual(restored.cultivation.contributions("yu"), self.a.contributions("yu"))
        return restored

    def test_natural_expiry_and_manual_release_with_no_method(self):
        c = self.c
        c.progression.influence("chain", "yu", "seal", ("practice",), source="Storm", duration=58)
        c.progression.influence("fog", "yu", "seal", ("River",), source="Mist")
        c.advance(60)
        self.reject(self.train)
        c.progression.end("fog", reason="Cleared")
        c.advance(2)
        self.reject(self.train, minutes=3)
        self.assertEqual(self.train(minutes=2).minutes, 2)
        self.replay()

    def test_expired_seal_alone_resets_sitting(self):
        c = self.c
        c.progression.influence("seal", "yu", "seal", ("practice",), source="Mud", duration=58)
        c.advance(60)
        self.reject(self.train)
        self.assertEqual(self.train(minutes=2).minutes, 2)
        self.replay()

    def test_current_chapter_loan_is_rehearsal_only(self):
        c = self.c
        c.progression.influence("loan", "yu", "aid", ("brace",), source="Teacher", duration=65)
        register(c, "mist", (page(11, requires=("brace",)),))
        equip(c, "mist", 11)
        c.advance(60)
        self.reject(self.train, faculty="brace")
        entry = self.train()
        self.assertFalse(entry.independent)
        self.assertGreater(entry.refinement, 0)
        c.advance(6)
        self.assertNotIn("brace", self.replay().cultivation.functions("yu"))

    def test_expiry_during_training_cannot_silently_turn_a_loan_into_free_practice(self):
        c = self.c
        c.progression.influence("loan", "yu", "aid", ("brace",), source="Teacher", duration=59)
        register(c, "mist", (page(11, requires=("brace",)),))
        equip(c, "mist", 11)
        c.advance(60)
        self.reject(self.train, faculty="brace")
        c.pathcraft.switch("yu", bridge="Set down the borrowed brace", evidence="Rebuild alone")
        self.reject(self.train)
        c.advance(60)
        self.assertTrue(self.train().independent)
        self.replay()

    def test_art_requires_continuous_support_before_pair_or_personal_credit(self):
        c = self.c
        c.arts.define("hook", replace(ARC, functions=("brace",)))
        c.arts.learn("yu", "hook", evidence="Turn the wrist")
        register(c, "reed", (page(11, techniques=("hook",)),))
        equip(c, "reed", 11)
        proposal = self.a.invite("tow", "yu", "mei", faculty="Towing")
        for b in ("yu", "mei"):
            c.social.answer(proposal, b, "accept")
        c.advance(50)
        self.reject(self.train, minutes=50)
        c.progression.influence("lesson", "yu", "aid", ("brace",), source="Loan")
        c.advance(10)
        self.reject(self.train)
        self.reject(self.train, minutes=10, faculty="Towing")
        options = dict(courses=("yu", "mei"), minutes=10, amount=1,
                       pools=("stamina", "stamina"), faculty="Towing", evidence="Two boats")
        self.reject(self.a.pair, "tow", "yu", "mei", **options)
        self.assertFalse(self.a.contributions("mei"))
        self.assertFalse(self.train(minutes=10).independent)
        c.progression.change("yu", "adaptation", basis="Reliable crossing", reason="Own grip",
                             functions=("brace",))
        c.advance(10)
        self.a.pair("tow", "yu", "mei", **options)
        self.assertIn("Towing", self.replay().cultivation.functions("yu"))

    def test_requirement_of_future_chapter_does_not_block_current_work(self):
        c = self.c
        register(c, "tide", (page(11), page(12, requires=("oar",))))
        c.progression.influence("help", "yu", "aid", ("oar",), source="Boat")
        equip(c, "tide", 11)
        c.advance(60)
        self.assertTrue(self.train(faculty="Wake").independent)
        self.assertIn("Wake", self.replay().cultivation.functions("yu"))

    def test_binding_revalidates_slot_after_role_change_and_regression(self):
        c = self.c
        for k in ("wind", "tide"):
            register(c, k, (page(10), page(11)))
            learn(c, k, chapter=10)
            learn(c, k, chapter=11)
        c.pathcraft.switch("yu", "wind", integrated=("tide",), bridge="Meeting", evidence="Spring")
        self.a.discipline("yu", "Sea", role="integrated", method="tide", rank=11, stage="early",
                          bridge="Seam", evidence="Return")
        c.pathcraft.switch("yu", "wind", auxiliary=("tide",), bridge="Separate", evidence="Winter")
        c.advance(60)
        self.reject(self.train, path="Sea")
        self.a.discipline("yu", "Sea", role="auxiliary", method="tide", rank=11, stage="early",
                          evidence="Separate")
        c.progression.change("yu", "regression", reason="Loss", basis="Winter",
                             functions=(), surviving=10)
        c.pathcraft.switch("yu", "wind", auxiliary=("tide",), bridge="New form", evidence="Low tide")
        c.advance(60)
        self.reject(self.train, path="Sea")
        self.a.discipline("yu", "Sea", role="auxiliary", method="tide", rank=10, stage="early",
                          evidence="Recovered a lesser circuit")
        c.advance(60)
        self.assertEqual(self.train(path="Sea").path, "Sea")
        self.replay()
