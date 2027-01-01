"""A race to a vanishing stair, the fate of a witness and the keeper's answer."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from living_wuxia import Chronicle, Opportunity
from living_wuxia.archives import Archive, open_book
from living_wuxia.drowned_register import before_ebb, drowned_register


class DrownedRegisterTests(unittest.TestCase):
    def test_first_to_arrive_changes_the_site_and_what_the_latecomer_can_do(self):
        trusted = drowned_register()
        doubted = drowned_register(trust=False)
        for c in (trusted, doubted):
            self.assertEqual(c.now, 46)
            self.assertEqual(c.atlas.position("su"), "jetty")
            self.assertEqual(c.atlas.budgets("su")["walk"], 1)
            self.assertEqual(len(c.known("keeper")), 1)
            self.assertEqual(c.background.run().due, ("review/request/1",))
            self.assertEqual(len(c.surveys.history("lock")), 2)
            self.assertFalse(c.known("keeper", "footprint"))
            self.assertFalse(c.legacies.glimpses("shell", "su"))
        self.assertEqual(trusted.leads.accepted("bell"), {"nian"})
        self.assertEqual(trusted.leads.meetings("bell")[-1].state, "filled")
        self.assertEqual(trusted.adventures.state("divers"), "latent")
        self.assertEqual(trusted.leads.lineage("witness"), ("bell", "witness"))
        self.assertEqual(trusted.leads.accepted("witness"), {"su"})
        self.assertEqual(trusted.markets.balance("su"), 4)
        self.assertEqual(trusted.markets.balance("pilot chest"), 0)
        self.assertEqual(trusted.legacies.remaining("shell"), 0)
        self.assertEqual(trusted.legacies.understood("shell", "nian"), {"names"})
        self.assertIn("gate shut", trusted.scenes.resume().last.statement)
        self.assertEqual(doubted.leads.accepted("bell"), {"su"})
        self.assertEqual(doubted.adventures.state("witness"), "latent")
        self.assertEqual(doubted.leads.lineage("divers"), ("bell", "divers"))
        self.assertEqual(doubted.atlas.position("nian"), "jetty")
        self.assertEqual(doubted.reserves.get("su", "qi").amount, 2)
        self.assertIn("activity/work-su/1", doubted.endurance.active("su"))
        self.assertEqual(doubted.legacies.remaining("shell"), 1)
        self.assertEqual(doubted.markets.balance("pilot chest"), 4)
        self.assertIn("bell rope", doubted.scenes.resume().last.statement)

    def test_a_blocked_route_changes_the_winner_without_rewriting_the_rumour(self):
        c = before_ebb()
        c.atlas.set_route_conditions("steps", closed=True, reason="The flight has collapsed.")
        self.assertEqual(c.background.run().reason, "question")
        self.assertTrue(c.known("nian", "ebb"))
        self.assertFalse(c.known("nian", "footprint"))
        self.assertEqual(c.atlas.budgets("nian")["walk"], 26)
        self.assertEqual(c.leads.accepted("bell"), {"su"})
        self.assertEqual(c.leads.get("divers").when, 25)
        self.assertEqual(c.markets.balance("su"), 0)

    def test_the_unvisited_site_survives_and_never_needs_a_protagonist(self):
        c = before_ebb()
        for route in ("steps", "towpath"):
            c.atlas.set_route_conditions(route, closed=True, reason="Ice")
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertEqual(c.leads.state("bell"), "expired")
        self.assertFalse(c.known("keeper"))
        self.assertEqual(len(c.surveys.history("lock")), 1)
        self.assertEqual(c.legacies.remaining("shell"), 1)
        self.assertEqual(c.adventures.state("witness"), "latent")
        self.assertEqual(c.adventures.state("divers"), "latent")

    def test_one_decision_at_a_time_is_identical_to_a_continuous_run(self):
        for trust in (True, False):
            c = before_ebb(trust=trust)
            direct = Chronicle.loads(c.dumps())
            direct.background.run()
            for _ in range(25):
                result = c.background.run(limit=1)
                c = Chronicle.loads(c.dumps())
                if result.reason == "question":
                    break
            self.assertEqual(c.dumps(), direct.dumps())
            self.assertEqual(len(c.social.answers("activity/request/1")), 1)
            c.social.answer("activity/request/1", "keeper", "decline")
            c.intervals.resolve("review/request/1", "The river takes no more lives today.")
            c.intervals.end("Finish splicing the rope.")
            self.assertFalse(Chronicle.loads(c.dumps()).social.agreed("activity/request/1"))

    def test_archived_visitor_and_future_preparation_preserve_player_choice(self):
        c = drowned_register()
        pending = c.scenes.resume()
        c.adventures.seed("market", Opportunity("jetty", "Town", "Flood", "Repair the pier",
                                                "Wood", "help"), at=800, duration=10)
        self.assertEqual(c.scenes.resume(), pending)
        with TemporaryDirectory() as path:
            db = Archive(Path(path) / "record.db", "Register", rules="Scale IX")
            first = db.start(c, handover="Su is waiting.")
            book = Path(path) / "book"
            rules = Path(__file__).resolve().parents[1] / "rules"
            db.transfer_book(first, book, rules_dir=rules)
            loaded = open_book(book, rules_dir=rules).session()
            self.assertEqual(loaded.scenes.resume(), pending)
            self.assertEqual(loaded.dumps(), c.dumps())
