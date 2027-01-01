"""The same treaty and the same relief can leave the two banks very different."""

from dataclasses import replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from living_wuxia import Chronicle, Claim, Environment, Injury, Standing
from living_wuxia.archives import Archive, open_book
from living_wuxia.ash_pass import ash_pass, before_ferry
from living_wuxia.background import Ambition, OpenPost, StandDown


def change(c, key, **changes):
    row = c.background.revisions(key)[-1].ambition
    c.background.revise(key, replace(row, options=(replace(row.options[0], **changes),)),
                        reason="Changed circumstances")


class FerryTests(unittest.TestCase):
    def test_ten_minutes_changes_the_sale_even_after_peace_is_implemented(self):
        for late, when, jars, payment, phrase in (
                (False, 17, 0, 21, "until spring"), (True, 27, 3, 0, "for the night")):
            c = ash_pass(late=late)
            self.assertEqual(c.now, 33)
            self.assertEqual(c.diplomacy.state("truce"), "in force")
            self.assertEqual([s.when for s in c.diplomacy.signatures("truce")], [6, 7])
            self.assertEqual([x.when for x in c.frontiers.history("ash")], [12, when])
            self.assertIsNone(c.frontiers.current("ash"))
            self.assertEqual(c.known("wen", "accord/truce")[0].received, when - 1)
            self.assertEqual(c.harvest.balance("rice").used, 4)
            self.assertEqual(c.forces.tally("watch").discharged, 3)
            self.assertEqual(c.harvest.available("ash"), jars)
            self.assertEqual(c.harvest.balance("ash").total, 3)
            self.assertEqual(c.markets.balance("mei"), payment or 6)
            self.assertEqual(c.markets.balance("boatmen"), 0 if late else 6)
            self.assertEqual(c.atlas.budgets("mei")["ferry"], 4 if late else 0)
            self.assertEqual(c.markets.spendable("tao"), 21 - payment)
            self.assertEqual(sum(s.total for s in c.commerce.sales("embers")), payment)
            self.assertIn(phrase, c.scenes.resume().last.statement)
            self.assertFalse(c.known("keeper", "accord/truce"))
            self.assertEqual(c.background.run().due, ("review/request/1",))
            self.assertEqual(len(c.social.answers("activity/request/1")), 1)
            self.assertIn("orchard", c.atlas.claims("pass"))
            self.assertEqual(json.loads(c.dumps())["format"], "lw-34")

    def test_a_lost_vote_leaves_the_proposal_unsigned_and_the_post_occupied(self):
        c = before_ferry()
        change(c, "fire", choice="no")
        c.background.run()
        self.assertFalse(c.courts.motion("chain").passed)
        self.assertEqual(c.diplomacy.pending("truce"), ("reed",))
        self.assertFalse(c.known("wen", "accord/truce"))
        self.assertTrue(c.atlas.conditions("ferry").closed)
        self.assertEqual(c.frontiers.staff("ash"), ("reed-1", "reed-2"))
        self.assertEqual(c.forces.tally("watch").ready, 1)
        self.assertFalse(c.commerce.sales("embers"))

    def test_latest_knowledge_does_not_reach_a_pass_automatically(self):
        c = before_ferry()
        c.background.cancel("tell", reason="The envoy keeps silent.")
        c.background.run()
        self.assertEqual(c.diplomacy.state("truce"), "in force")
        self.assertEqual(c.atlas.position("lu"), "pass")
        self.assertFalse(c.known("wen", "accord/truce"))
        self.assertTrue(c.frontiers.current("ash"))
        self.assertFalse(c.commerce.sales("embers"))

    def test_expired_or_narrower_terms_do_not_authorise_lifting_the_barrier(self):
        for condition in ("expired", "exception", "wrong crossing", "unproven"):
            c = before_ferry()
            text = c.background.revisions("talks")[0].ambition.options[0].text
            if condition == "expired":
                change(c, "talks", closes=17)
            elif condition == "exception":
                change(c, "talks", text=replace(text, exceptions=("cinders",)))
                change(c, "lift", conditions=("cinders",))
            elif condition == "unproven":
                change(c, "talks", text=replace(text, requires=("inspection",)))
            else:
                change(c, "talks", text=replace(text, covers=("post/upper",)))
            c.background.run()
            with self.subTest(condition=condition):
                self.assertTrue(c.atlas.conditions("ferry").closed)
                self.assertFalse(c.commerce.sales("embers"))

    def test_order_cannot_reuse_a_finding_or_substitute_a_rumour_or_failed_action(self):
        for issue in ("failed", "missing", "second post", "no guards", "injury"):
            c = before_ferry()
            if issue == "failed":
                change(c, "field", success=False)
            elif issue == "missing":
                c.background.cancel("field", reason="The watch never reached the winch.")
                c.tell("wen", "field/winch", "watch", "The watch has the windlass.")
            elif issue == "second post":
                barrier = c.background.revisions("bar")[0].ambition.options[0]
                c.background.plan("duplicate", Ambition("wen", "pass", "Take another post",
                                  (replace(barrier, post="upper", guards=1),)),
                                  first=1033, reason="Try the same finding.")
            elif issue == "no guards":
                change(c, "bar", guards=4)
            else:
                c.background.run(limit=11)
                c.endurance.injure("wen", "voice", Injury("Throat", "Hoarse", "Smoke", "Orders",
                                   "Swelling", "Rest", "Dusk", ("command",)), evidence="No voice")
            c.background.run()
            with self.subTest(issue=issue):
                self.assertFalse(c.frontiers.history("upper"))
                self.assertEqual(len(c.frontiers.history("ash")), 2 if issue == "second post" else 0)
                self.assertFalse(c.atlas.conditions("ferry").closed)

    def test_guards_cannot_leave_twice_and_relief_never_resurrects_a_casualty(self):
        c = before_ferry()
        c.background.plan("early", Ambition("wen", "pass", "Go home",
                          (StandDown("watch", "reed", ("reed-1",), "Early dismissal"),)),
                          first=1033, reason="Try to leave")
        c.background.run(limit=13)
        self.assertFalse(c.background.history("early")[0].choice.action)
        self.assertEqual(c.frontiers.staff("ash"), ("reed-1", "reed-2"))
        c.forces.account("watch", ("reed-1",), Standing("dead", "pass"), evidence="Landslide")
        self.assertEqual(c.frontiers.staff("ash"), ("reed-2",))
        c = Chronicle.loads(c.dumps())
        c.background.run()
        self.assertEqual(c.forces.tally("watch").dead, 1)
        self.assertEqual(c.forces.tally("watch").ready, 2)
        self.assertFalse(c.frontiers.staff("ash"))
        self.assertFalse(c.atlas.conditions("ferry").closed)

    def test_lifting_the_chain_cannot_clear_a_rockfall_or_cancel_fruit_rights(self):
        c = before_ferry()
        c.atlas.set_environment("rocks", Environment("pass", "Debris", "Dust", "Cliff",
                                ("ferry",), closed=True), reason="Landslide")
        c.background.run()
        self.assertIsNone(c.frontiers.current("ash"))
        self.assertEqual(set(c.atlas.environments("pass")), {"rocks"})
        self.assertTrue(c.atlas.conditions("ferry").closed)
        self.assertEqual(set(c.atlas.claims("pass")), {"orchard"})
        self.assertFalse(c.commerce.sales("embers"))

    def test_independent_map_change_requires_a_new_ruling(self):
        c = before_ferry()
        c.background.run(limit=12)
        other = Claim("pass", "Households", "Draw water")
        c.atlas.set_claim("post/ash", other, reason="Counterclaim")
        c.background.run()
        self.assertEqual(c.atlas.claims("pass")["post/ash"], other)
        self.assertTrue(c.atlas.conditions("ferry").closed)
        self.assertEqual(len(c.frontiers.history("ash")), 1)

    def test_short_inspection_delay_is_separate_from_a_complete_closure(self):
        c = before_ferry()
        change(c, "bar", delay=3)
        c.background.run(limit=12)
        state = c.atlas.conditions("ferry")
        self.assertEqual((state.closed, state.delay), (False, 3))
        self.assertEqual(c.atlas.conditions("ford").delay, 0)
        c.background.run()
        self.assertEqual(c.atlas.conditions("ferry").delay, 0)

    def test_a_tied_departure_and_post_order_pause_before_the_road_changes(self):
        c = before_ferry()
        c.background.cancel("bar", reason="Delay the order")
        action = c.background.revisions("bar")[0].ambition
        c.background.plan("retime", action, first=1043, reason="Secure the chain at dusk")
        result = c.background.run()
        self.assertEqual(result.reason, "conflict")
        self.assertIn("route/ferry", result.disputed)
        self.assertEqual(c.harvest.available("ash"), 3)
        c.background.act("cross", reason="The boat cast off just before the locks went on.")
        c.background.run()
        self.assertEqual(c.commerce.sales("embers")[0].total, 21)

    def test_a_different_revision_or_unauthorised_withdrawal_fails(self):
        c = before_ferry()
        change(c, "lift", revision=3)
        c.background.plan("unseal", Ambition("wen", "pass", "Abandon the post",
                          (OpenPost("ash", "reed", 1),)), first=1038, reason="Retreat")
        c.background.run()
        self.assertTrue(c.frontiers.current("ash"))
        self.assertFalse(c.background.history("unseal")[0].choice.action)

    def test_reload_every_step_and_personal_refusal(self):
        for late in (True, False):
            c = before_ferry(late=late)
            direct = Chronicle.loads(c.dumps())
            direct.background.run()
            for _ in range(30):
                stop = c.background.run(limit=1)
                c = Chronicle.loads(c.dumps())
                if stop.reason == "question":
                    break
            self.assertEqual(c.dumps(), direct.dumps())
            c.social.answer("activity/request/1", "keeper", "decline")
            c.intervals.resolve("review/request/1", "The hearth belongs to the shrine.")
            c.intervals.end("Close the shutters.")
            self.assertFalse(Chronicle.loads(c.dumps()).social.agreed("activity/request/1"))

    def test_edited_map_receipt_rejected_and_full_archive_preserved(self):
        c = ash_pass()
        data = json.loads(c.dumps())
        act = next(e for e in data["events"] if e[1:3] == ["act", "bar"])
        next(e for e in act[-1] if e[:2] == ["atlas", "claim"])[3]["holder"] = "Other"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        with TemporaryDirectory() as path:
            db = Archive(Path(path) / "record.db", "Ferry", rules="Scale IX")
            first = db.start(c, handover="Mei is waiting.")
            book = Path(path) / "book"
            rules = Path(__file__).resolve().parents[1] / "rules"
            db.transfer_book(first, book, rules_dir=rules)
            loaded = open_book(book, rules_dir=rules).session()
            self.assertEqual(loaded.scenes.resume(), c.scenes.resume())
            self.assertEqual(loaded.dumps(), c.dumps())
