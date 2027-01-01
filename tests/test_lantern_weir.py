"""One ballot changes who reaches the ferry and what they can ask."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from living_wuxia import Chronicle
from living_wuxia.archives import Archive, open_book
from living_wuxia.lantern_weir import before_weir, lantern_weir


class LanternWeirTests(unittest.TestCase):
    def test_the_farm_ballot_is_the_only_difference_at_dawn(self):
        yes = json.loads(before_weir().dumps())
        no = json.loads(before_weir(divert=False).dumps())
        vote, = (e for e in yes["events"] if e[:3] == ["statecraft", "plan", "vote"])
        action, = vote[3]["options"]
        self.assertEqual((action[0], action[1]["seal"], action[1]["choice"]),
                         ("Ballot", "farm", "yes"))
        action[1]["choice"] = "no"
        self.assertEqual(yes, no)
        with self.assertRaises(TypeError):
            before_weir(divert=1)

    def test_the_shared_spring_funds_one_crossing_and_leaves_a_pear_short(self):
        c = lantern_weir()
        self.assertTrue(c.courts.motion("share").passed)
        self.assertEqual(c.atlas.delivered_at("root", 371), {"grove": 16, "school": 6})
        self.assertEqual(c.wilds.history("trees")[0].available("Lamp pear"), 4)
        self.assertFalse(c.simulation.history("pick"))
        self.assertFalse(c.commerce.sales("market"))
        self.assertEqual(c.markets.balance("mei"), 40)
        self.assertEqual(c.households.claim("clay").remaining, 40)
        self.assertEqual(c.households.holder("xie", "boats"), "old")
        self.assertFalse(c.households.can_act("xie", "boats", "old"))
        self.assertFalse(c.households.can_act("xie", "boats", "yun"))
        self.assertFalse(c.social.agreed("activity/petition/1"))
        changes = c.reserves.history("su", "qi")
        self.assertEqual([(r.when, r.delta) for r in changes], [(0, 0), (9, 3), (14, -1), (15, -2)])
        self.assertEqual((changes[1].consumed, changes[1].yielded), (4, 3))
        self.assertEqual(c.reserves.remaining("su", "activity/charge/1"), 0)
        self.assertEqual(c.training.get("ember").completed, ("carry",))
        self.assertEqual(c.progression.get("su").rank, 3)
        self.assertIn("travel flame", c.progression.available("su"))
        self.assertEqual(c.simulation.trace("lantern"), tuple(
            f"activity/{key}/1" for key in ("count", "valve", "charge", "drill", "light")))

    def test_the_unbroken_seal_leaves_a_seed_pear_and_pays_for_the_boats(self):
        c = lantern_weir(divert=False)
        self.assertFalse(c.courts.motion("share").passed)
        self.assertFalse(c.simulation.history("valve"))
        self.assertEqual(c.atlas.delivered_at("root", 371), {"grove": 22})
        self.assertEqual(c.progression.get("su").rank, 2)
        self.assertFalse(c.training.get("ember").history)
        season, = c.wilds.history("trees")
        self.assertEqual((season.formed, season.available("Lamp pear")), (5, 1))
        sale, = c.commerce.sales("market")
        self.assertEqual((sale.when, sale.seller, sale.buyer, sale.quantity, sale.total),
                         (17, "yun", "mei", 4, 40))
        self.assertEqual(c.harvest.lot(sale.share).holder, "mei")
        self.assertEqual([c.markets.balance(p) for p in ("mei", "yun", "shi")], [0, 0, 40])
        self.assertEqual(c.households.claim("clay").remaining, 0)
        self.assertTrue(c.social.agreed("activity/petition/1"))
        self.assertTrue(c.households.can_act("xie", "boats", "yun"))
        launch, = c.simulation.history("launch")
        self.assertEqual([(r.plan, r.when) for r in launch.evidence],
                         [("pay", 18), ("judgement", 20)])
        self.assertEqual((launch.when, launch.local), (20, 390))
        self.assertEqual(c.recap.keeper().entries[-1].causes,
                         ("activity/pay/1", "activity/judgement/1"))

    def test_no_buyer_leaves_the_boats_idle_despite_a_full_crop(self):
        c = before_weir(divert=False)
        c.background.cancel("buy", reason="The inn has closed for repairs.")
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertEqual(c.harvest.available("activity/pick/1"), 4)
        self.assertEqual(c.households.claim("clay").remaining, 40)
        self.assertFalse(c.households.can_act("xie", "boats", "yun"))
        self.assertFalse(c.simulation.history("launch"))
        self.assertFalse(c.recap.observer("keeper"))

    def test_an_independent_payment_produces_two_real_requests_at_the_same_instant(self):
        c = before_weir()
        c.markets.fund("yun", 40, "A passenger prepays for winter.")
        stop = c.background.run()
        self.assertEqual((stop.reason, stop.when, stop.disputed),
                         ("conflict", 30, ("person/keeper",)))
        self.assertEqual(stop.due, ("lantern", "launch"))
        self.assertTrue(c.households.can_act("xie", "boats", "yun"))
        self.assertIn("travel flame", c.progression.available("su"))
        self.assertFalse(c.commerce.sales("market"))
        self.assertFalse(c.recap.observer("keeper"))
        self.assertFalse(c.recap.keeper().pending)
        for key, source in (("launch", "Xie Yun"), ("lantern", "Su")):
            book = Chronicle.loads(c.dumps())
            self.assertEqual(book.background.run().disputed, stop.disputed)
            decision = book.background.act(key, reason="This speaker reaches the ferry first.")
            self.assertEqual(book.background.run().reason, "question")
            self.assertEqual(book.recap.keeper().pending, (decision.review,))
            self.assertEqual([a.source for a in book.recap.observer("keeper")], [source])

    def test_reloading_between_every_decision_preserves_the_calendar_and_recap(self):
        for divert in (True, False):
            c = before_weir(divert=divert)
            direct = Chronicle.loads(c.dumps())
            expected = direct.background.run()
            for decision in expected.decisions:
                cut = c.recap.mark()
                step = c.background.run(limit=1)
                self.assertEqual(step.decisions, (decision,))
                c = Chronicle.loads(c.dumps())
                entry, = c.recap.keeper(cut).entries
                self.assertEqual(entry.decision, decision)
            self.assertEqual(c.background.run().due, expected.due)
            self.assertEqual(c.recap.keeper(), direct.recap.keeper())
            self.assertEqual(c.dumps(), direct.dumps())
            self.assertEqual([(e.decision.key, e.decision.when)
                              for e in c.recap.keeper(system="statecraft").entries],
                             [("table", 1), ("first", 2), ("vote", 3), ("count", 4)])

    def test_archive_restores_only_the_request_to_the_player_and_leaves_the_answer_open(self):
        for divert, key, actor in ((True, "lantern", "su"), (False, "launch", "yun")):
            original = lantern_weir(divert=divert)
            with TemporaryDirectory() as path:
                db = Archive(Path(path) / "weir.db", "Landing", rules="Scale IX")
                start = db.start(original, handover="A caller waits at the ferry.")
                book = Path(path) / "book"
                rules = Path(__file__).resolve().parents[1] / "rules"
                db.transfer_book(start, book, rules_dir=rules)
                c = open_book(book, rules_dir=rules).session()
            self.assertEqual(c.dumps(), original.dumps())
            self.assertEqual(c.scenes.resume(), original.scenes.resume())
            scene = c.scenes.resume()
            self.assertEqual((scene.when, scene.local), (30, 390))
            self.assertEqual(scene.company, (c.people.person(actor).name,))
            self.assertEqual(c.recap.observer("keeper"), (scene.last,))
            self.assertEqual(scene.last.subject, "river")
            self.assertIn("boom" if divert else "Father", scene.last.statement)
            self.assertEqual(c.known("su", "ruling/share")[0].received, 4)
            self.assertEqual(c.known("yun", "harvest")[0].received, 12)
            self.assertFalse(c.known("su", "harvest"))
            self.assertFalse(c.known("yun", "ruling/share"))
            for hidden in ("Lamp pear", "clay", "qi", "boat seal", "ruling/share"):
                self.assertNotIn(hidden, c.scenes.inspect())
            event, review = f"activity/{key}/1", f"review/{key}/1"
            self.assertEqual(c.background.run().due, (review,))
            self.assertEqual([a.person for a in c.social.answers(event)], [actor])
            self.assertEqual(c.dumps(), original.dumps())
            c.social.answer(event, "keeper", "decline")
            c.intervals.resolve(review, "The ferry stays tied up.")
            c.intervals.end("Wait for the mist to clear.")
            answered = Chronicle.loads(c.dumps())
            self.assertFalse(answered.social.agreed(event))
            self.assertFalse(answered.recap.keeper().pending)
