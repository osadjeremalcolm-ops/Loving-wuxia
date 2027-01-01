"""The same festival can leave a new cultivator, a guarded blade, a tile or a private form."""

import unittest

from living_wuxia import Chronicle
from living_wuxia.ink_fan import ink_fan


class InkFanTests(unittest.TestCase):
    def setUp(self):
        self.c = ink_fan()

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def reply(self, decision, words):
        c = self.c
        request, = c.requests.pending()
        before = c.now
        reply = c.requests.reply(request.review, "keeper", decision, words, source="Seal keeper")
        self.assertEqual(c.now, before)
        self.assertEqual(c.scenes.speech(reply.line).to, ("yan",))
        self.assertEqual(c.requests.pending(), (request,) if decision == "ask" else ())
        self.replay()

    def second(self, choice):
        self.reply(choice, "Open the ring." if choice == "accept" else "Keep the ring closed.")
        c = self.c
        self.assertEqual(c.reserves.get("yan", "qi").amount, 5)
        self.assertEqual(c.legacies.remaining("hinge"), 1)
        stop = c.background.run()
        c = self.replay()
        request, = c.requests.pending()
        self.assertEqual((request.guest, request.speaker), ("keeper", "yan"))
        self.assertEqual((stop.reason, stop.due), ("question", (request.review,)))
        name, when = ("trial", 6) if choice == "accept" else ("tile", 7)
        self.assertEqual((request.plan, request.subject, c.now), (name, name, when))
        self.assertEqual(c.known("keeper", name)[-1].statement, request.words)
        self.assertEqual(c.progression.get("yan").rank, 2)
        self.assertFalse(any(a.subject.startswith("verse/") for a in c.known("keeper")))
        return c

    def ending(self, choice, verse, when):
        self.reply(choice, "The seal permits it." if choice == "accept" else "I refuse the petition.")
        stop = self.c.background.run()
        c = self.replay()
        review = f"review/{verse}/1"
        self.assertEqual((stop.reason, stop.due, c.now), ("question", (review,), when))
        self.assertFalse(c.requests.pending())
        self.assertEqual(c.background.run().due, (review,))
        lines = [a.subject for a in c.known("keeper") if a.subject.startswith("verse/")]
        self.assertEqual(lines, [f"verse/{verse}"])
        self.assertEqual(c.known("keeper", lines[0])[0].source, "Yan, quoting Master Luo")
        self.assertEqual(c.atlas.position("keeper"), "court")
        self.assertFalse(c.calendar.busy("keeper", "sky", 720, 735))
        self.assertEqual(c.markets.balance("keeper"), 0)
        # The song leaves room for free play. Only an explicit ruling resumes the interval.
        c.intervals.resolve(review, "The last note dies away.")
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertEqual(c.now, 15)
        return self.replay()

    def test_the_first_drum_never_supplies_an_answer(self):
        c = self.replay()
        ask, = c.requests.pending()
        self.assertEqual((ask.subject, ask.words, c.now), ("fan", c.scenes.resume().last.statement, 1))
        self.assertEqual(c.intervals.current().body, "keeper")
        self.assertEqual(len(c.known("keeper")), 1)
        raw = c.dumps()
        self.assertEqual(c.background.run().due, ("review/fan/1",))
        self.assertEqual(c.dumps(), raw)
        self.reply("ask", "How many readings remain?")
        c = self.c
        self.assertEqual(c.background.run().due, (ask.review,))
        self.assertFalse(c.simulation.history("cut"))
        self.assertFalse(c.simulation.history("warm"))
        self.assertEqual(c.now, 1)
        self.second("decline")

    def test_open_ring_then_trial_spends_exactly_five_and_leaves_the_hinge_intact(self):
        c = self.second("accept")
        self.assertEqual(c.training.get("moth").completed, ("part the ash",))
        self.assertEqual(c.reserves.get("yan", "qi").amount, 3)
        self.assertFalse(c.simulation.history("warm"))
        c = self.ending("accept", "chime", 8)
        self.assertEqual(c.progression.get("yan").rank, 3)
        self.assertIn("gather a thread", c.progression.available("yan"))
        self.assertEqual(c.reserves.get("yan", "qi").amount, 0)
        self.assertEqual(c.legacies.remaining("hinge"), 1)
        self.assertFalse(c.simulation.history("brake"))

    def test_refusing_the_bell_keeps_the_paid_drill_and_completes_a_different_guard(self):
        self.second("accept")
        self.reply("ask", "Where would the channel burn?")
        self.assertFalse(self.c.simulation.history("brake"))
        self.assertFalse(self.c.simulation.history("ring"))
        c = self.ending("decline", "hush", 10)
        self.assertEqual(c.training.get("moth").spent, 4)
        self.assertEqual(c.training.get("guard").completed, ("brake",))
        self.assertEqual(c.progression.get("yan").rank, 2)
        self.assertEqual(c.reserves.get("yan", "qi").amount, 2)
        self.assertFalse(c.progression.pending("yan"))

    def test_closed_ring_can_leave_three_impressions_for_the_novices(self):
        c = self.second("decline")
        self.assertEqual(c.legacies.remaining("hinge"), 0)
        self.assertEqual(c.legacies.understood("hinge", "yan"), {"grip"})
        self.assertFalse(c.legacies.understood("hinge", "keeper"))
        self.assertFalse(c.simulation.history("cut"))
        c = self.ending("accept", "clay", 12)
        item = c.legacies.excerpt("lesson")
        self.assertEqual((item.source, item.branch, item.author), ("hinge", "novices", "yan"))
        self.assertEqual(item.text, c.legacies.glosses("hinge", "yan")[-1].meaning)
        self.assertEqual(c.legacies.remaining("lesson"), 3)
        self.assertEqual(c.legacies.remaining("hinge"), 0)
        self.assertEqual(c.reserves.get("yan", "qi").amount, 5)
        self.assertFalse(c.simulation.history("turn"))

    def test_private_practice_makes_no_tile_and_restores_no_exposure(self):
        self.second("decline")
        c = self.ending("decline", "silk", 11)
        self.assertEqual(c.legacies.remaining("hinge"), 0)
        self.assertEqual(c.training.get("thumb").completed, ("release",))
        self.assertEqual(c.reserves.get("yan", "qi").amount, 4)
        self.assertFalse(c.simulation.history("inscribe"))
        with self.assertRaises(KeyError):
            c.legacies.get("lesson")

    def test_permission_cannot_pay_the_trial_cost_or_announce_a_false_victory(self):
        c = self.second("accept")
        c.reserves.spend("yan", {"qi": 1}, reason="Reinforce a cracked rib.")
        self.reply("accept", "Try for the bell.")
        self.assertEqual(self.c.background.run().reason, "endpoint")
        c = self.replay()
        self.assertEqual(c.progression.get("yan").rank, 2)
        self.assertEqual(c.reserves.get("yan", "qi").amount, 2)
        self.assertEqual(c.background.history("ring")[-1].stalled, 1)
        self.assertFalse(c.simulation.history("chime"))
        self.assertFalse(c.known("keeper", "verse/chime"))

    def test_a_withdrawal_before_the_cut_blocks_the_drill_and_its_followup(self):
        ask, = self.c.requests.pending()
        self.reply("accept", "Open the ring.")
        self.c.social.answer(ask.event, "keeper", "withdraw")
        self.assertEqual(self.c.background.run().reason, "endpoint")
        c = self.replay()
        self.assertEqual(c.training.get("moth").spent, 0)
        self.assertEqual(c.reserves.get("yan", "qi").amount, 5)
        self.assertFalse(c.simulation.history("trial"))
        self.assertFalse(c.simulation.history("warm"))

    def test_playable_turns_show_only_the_two_delivered_scenes_across_a_reload(self):
        initial = self.c.dumps()
        paths = (("accept", "accept", "trial", "chime", "empty hands"),
                 ("accept", "decline", "trial", "hush", "pendulum blade"),
                 ("decline", "accept", "tile", "clay", "red clay"),
                 ("decline", "decline", "tile", "silk", "other hand"))
        for first, second, offer, verse, sight in paths:
            with self.subTest(first=first, second=second):
                self.c = Chronicle.loads(initial)
                scene = self.c.requests.turn(first, f"I {first}.", advance=True)
                self.assertEqual(scene.last.subject, offer)
                self.assertIn("furrow" if offer == "trial" else "tile cutter", scene.moment)
                self.assertFalse(any(outcome[-1] in scene.render() for outcome in paths))
                scene = self.replay().requests.turn(second, f"I {second}.", advance=True)
                self.assertEqual(scene.last.subject, f"verse/{verse}")
                self.assertIn(sight, scene.moment)
                self.assertEqual(self.replay().scenes.resume(), scene)
