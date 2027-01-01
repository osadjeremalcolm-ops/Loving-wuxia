"""A keeper frames one contested touch. The die, injuries and courses have separate owners."""

from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from living_wuxia import (Archive, Body, Chronicle, Clause, CombatPace, Demonstration,
                          Factor, Injury, Step, TurnAttempt, new_campaign)
from living_wuxia.wayfarer_lands import HOME


def spar(c, opponent, face):
    rank = c.progression.get("player").rank
    pace = CombatPace("player", "stamina", "intense", cycle=F(1, 4), use="guard",
                      benchmark="low" if rank else 3)
    effort, = c.combat_balance.budget(pace).stores
    strike = TurnAttempt(
        "Break the guard with a feint.", "You brush the far marker first.",
        scale="One exchange", stake="First touch", danger="An awkward landing",
        partial="You reach the marker together.", failure="Your partner sweeps your support away.",
        opponent=opponent, terms=(Factor("skill", 2, "Practised feint"),),
        defence=(Factor("technique", 2, "Private counter"),),
        requires=("tempered balance",) if rank else ())
    step = Step(Clause("act", strike.goal), strike, duration=1, paces=(effort.pace,), face=face)
    return dict(key="spar", words=strike.goal, steps=[step.record()],
                limits="Stop after one exchange.")


def examine(c):
    injury = Injury("flank", "A bruise", "Impact with the post", "Cannot brace",
                    "A fall", "Rest", "At the next bell",
                    blocked=("guard", "practice", "tempered balance"))
    c.endurance.injure("player", "post", injury, evidence="A broken slat.")
    c.scenes.pause("player", "You cannot brace against the rail.", location="Practice yard")


def clear(c):
    c.endurance.reassess("player", "post", None, evidence="A stable stance against the rail.")
    c.scenes.pause("player", "You can brace without pain.", location="Practice yard")


class CampaignConflictTests(TestCase):
    def test_injury_checks_the_exam_body_before_success_or_payment(self):
        c = new_campaign(origin="crown", choices={"people": "eel", "training": "adept"}, seed=4)
        for task in ("settle", "shift", "recover"):
            step = c.balance.step("player", face=20)
            c.turns.submit(key=task, words=step.clause.text, steps=[step.record()], limits="Once.")
        c.balance.offer("coil", "foundation", "Keep the return when the support shifts.",
                        risk="A fall.", requires=("tempered balance",))
        c.progression.answer("coil", "player", "accept")
        examine(c)
        before = c.dumps()
        proof = Demonstration("The return holds.", "After the support moved.",
                              "independent", "A lasting correction.")
        live = Chronicle.loads(before)
        with self.assertRaisesRegex(ValueError, "Cannot brace"):
            live.progression.resolve("coil", "success", proof, body="player",
                                     changes="Balance holds.", costs={"qi": 1})
        self.assertEqual(live.dumps(), before)
        live.people.attach("player", "echo", Body("Mirror"), place="home", reason="A second body.")
        live.people.attend("player", ("echo",))
        live.progression.resolve("coil", "success", proof, body="echo", changes="Balance holds.")
        self.assertEqual(Chronicle.loads(live.dumps()).progression.get("player").rank, 4)

        # Earlier keepers could attest a crossing independently of the injury record.
        with patch.object(c.endurance, "require"):
            c.progression.resolve("coil", "success", proof, body="player",
                                  changes="Balance holds.", costs={"qi": 1})
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_opposed_exchange_in_every_opening_preserves_results_and_private_factors(self):
        for origin in HOME:
            opponent = "cousin" if origin == "tern" else "housemate"
            first = new_campaign(origin=origin, seed=4)
            reserve = first.reserves.get("player", "stamina")
            for face, result in ((7, "failure"), (10, "partial"), (11, "success")):
                with self.subTest(origin=origin, face=face):
                    c = Chronicle.loads(first.dumps())
                    scene = c.turns.submit(**spar(c, opponent, face))
                    row, = c.turns.history("spar")
                    self.assertEqual((row.result, row.face), (result, face))
                    self.assertIn(row.text, scene.render())
                    self.assertNotIn("Private counter", scene.render())
                    self.assertNotIn("Private counter", c.panels.folio())
                    copy = Chronicle.loads(c.dumps())
                    self.assertEqual(copy.dumps(), c.dumps())
                    self.assertEqual(copy.now - first.now, 1)
                    self.assertEqual(copy.rulings.attempt(row.event).opponent, opponent)
                    self.assertEqual(copy.rulings.result(row.event).face, face)
                    self.assertEqual(copy.reserves.get("player", "stamina").amount,
                                     reserve.amount - reserve.capacity / 3)
                    self.assertFalse(copy.endurance.active("player"))
                    self.assertEqual(copy.training.get("foundation"), first.training.get("foundation"))

    def test_interrupted_exchange_injury_and_assessed_recovery_before_pulse_training(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        path = Path(temp.name) / "yard.db"
        book = Archive(path, "Yard", rules="IX")
        c = new_campaign(origin="crown", choices={"people": "eel", "training": "adept"}, seed=4)
        start = book.start(c)
        bell = book.play(start, "bell", "remember", key="Check the mat", after=F(1, 2))
        paused = book.play(bell.point, "exchange", "turn", **spar(c, "housemate", 5))
        half = paused.point.session()
        self.assertEqual(half.now, F(1, 2))
        self.assertEqual(half.reserves.get("player", "stamina").amount, 18 - F(9, 20))
        self.assertFalse(half.turns.history("spar"))

        book = Archive(path, "Yard", rules="IX")
        finish = book.play(book.load(), "sweep", "continue")
        self.assertIn("sweeps", finish.text)
        self.assertTrue(book.play(paused.point, "sweep", "continue").repeated)
        hurt = book.apply(finish.point, "hurt", "Check the impact.", examine)
        self.assertEqual(hurt.session().reserves.get("player", "stamina").amount, 18 - F(9, 10))
        for way in ("guard", "practice"):
            with self.assertRaisesRegex(ValueError, "Cannot brace"):
                book.play(hurt, way, "journey", way=way)
            self.assertEqual(book.load(), hurt)
        rested = book.play(hurt, "rest", "journey", way="rest")
        self.assertIn("post", rested.point.session().endurance.active("player"))
        cleared = book.apply(rested.point, "reassess", "Check the stance.", clear)
        lesson = cleared.session().balance.step("player", mode="pulse", face=20)
        end = book.play(cleared, "lesson", "turn", key="lesson", words=lesson.clause.text,
                        steps=[lesson.record()], limits="One exercise only.")
        resumed = Archive(path, "Yard", rules="IX").load().session()
        self.assertEqual(resumed.dumps(), end.point.journal)
        self.assertEqual(resumed.now, 51)
        self.assertEqual(len(resumed.endurance.history("player", "post")), 2)
        self.assertFalse(resumed.endurance.active("player"))
        self.assertEqual(resumed.training.get("foundation").completed, ("settle",))
        self.assertEqual(resumed.reserves.get("player", "stamina").amount, 17)
        self.assertEqual(resumed.reserves.get("player", "qi").amount, 1)
        self.assertEqual(resumed.progression.get("player").rank, c.progression.get("player").rank)
