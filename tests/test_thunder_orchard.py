"""Four pupils, a fifth bell, and a single difference in the size of the harvest."""

from dataclasses import replace
from fractions import Fraction
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from living_wuxia import Chronicle, Recover
from living_wuxia.archives import Archive, open_book
from living_wuxia.background import Ambition, Haul
from living_wuxia.thunder_orchard import before_picking, thunder_orchard


class OrchardTests(unittest.TestCase):
    def test_a_single_extra_fruit_changes_the_next_bloom_the_sale_and_the_roost(self):
        for fifth in (False, True):
            c = thunder_orchard(fifth=fifth)
            self.assertEqual(c.now, 34)
            self.assertEqual(c.atlas.position("reed"), "town" if fifth else "grove")
            self.assertEqual(c.hunts.history("reed")[-1].tenure, "visitor" if fifth else "resident")
            self.assertEqual(c.atlas.budgets("reed")["fly"], 0 if fifth else 5)
            self.assertEqual(c.atlas.position("lu"), "grove" if fifth else "town")
            self.assertEqual(c.atlas.budgets("lu")["walk"], 4 if fifth else 0)
            self.assertEqual(c.harvest.available("activity/pick/1"), 5 if fifth else 0)
            self.assertEqual(c.markets.balance("lu"), 0 if fifth else 40)
            self.assertEqual(c.markets.balance("mei"), 40 if fifth else 0)
            self.assertEqual(sum(row.total for row in c.commerce.sales("market")), 0 if fifth else 40)
            seasons = c.wilds.history("tree")
            self.assertEqual(len(seasons), 1 if fifth else 2)
            self.assertEqual(seasons[0].lost, 1 if fifth else 2)
            self.assertEqual(seasons[-1].available("Green fruit"), 0 if fifth else 6)
            self.assertFalse(c.atlas.conditions("road").closed)
            self.assertFalse(c.wilds.active("canopy"))
            self.assertIn("clappers" if fifth else "fifth bell", c.scenes.resume().last.statement)
            self.assertEqual(c.background.run().due, ("review/request/1",))
            self.assertEqual(len(c.social.answers("activity/request/1")), 1)

    def test_the_observer_knows_the_sign_and_the_player_knows_the_request(self):
        c = thunder_orchard(fifth=True)
        self.assertEqual(c.known("su", "habitat/canopy")[0].received, 13)
        self.assertEqual(c.known("mei", "eaves")[0].received, 23)
        self.assertFalse(c.known("mei", "habitat/canopy"))
        self.assertFalse(c.known("keeper", "eaves"))
        self.assertFalse(c.known("keeper", "habitat/canopy"))
        self.assertNotIn("Bent Reed", c.scenes.inspect())
        self.assertNotIn("Lu", c.scenes.inspect())
        self.assertNotIn("heron", thunder_orchard().scenes.inspect())
        c.social.answer("activity/request/1", "keeper", "decline")
        c.intervals.resolve("review/request/1", "Keep the clappers loose.")
        c.intervals.end("Step down to check the bell.")
        self.assertFalse(Chronicle.loads(c.dumps()).social.agreed("activity/request/1"))

    def test_earlier_intervention_changes_the_outcome_without_changing_the_pick(self):
        c = before_picking(fifth=True)
        c.ecology.schedule("catch", Recover("canopy", "activity/pick/1"),
                           first=Fraction(747, 2), reason="A second echo jar catches the wave.")
        self.assertEqual(c.background.run().due, ("review/request/1",))
        left = c.harvest.lot("activity/pick/1")
        self.assertEqual((left.place, left.quantity), ("grove", 1))
        self.assertEqual(c.harvest.available("activity/pick/1"), 0)
        self.assertEqual(c.markets.balance("lu"), 40)
        self.assertEqual(c.atlas.position("reed"), "grove")
        self.assertFalse(c.hunts.sightings("reed"))
        self.assertEqual(len(c.wilds.history("tree")), 2)
        self.assertTrue(c.background.history("spread/4/echo/activity/pick/1")[0].stalled)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_no_departure_for_an_unpicked_or_underweight_order(self):
        for cancel in (True, False):
            c = before_picking()
            if cancel:
                c.background.cancel("pick", reason="Lu stays by the fire.")
            else:
                a = c.background.revisions("pick")[-1].ambition
                c.background.revise("pick", replace(a, options=(replace(a.options[0], quantity=3),)),
                                    reason="Keep three for the roost.")
            c.background.run()
            self.assertEqual(c.atlas.position("lu"), "grove")
            self.assertEqual(c.atlas.budgets("lu")["walk"], 4)
            self.assertFalse(c.commerce.sales("market"))
            self.assertFalse(c.background.history("request")[0].choice.action)
            self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_freight_promises_need_an_existing_plan_for_this_actor_at_this_site(self):
        c = before_picking()
        raw = c.dumps()
        for who, name in (("su", "pick/1"), ("lu", "listen/1"), ("lu", "fake/1"),
                          ("lu", "pick/0"), ("lu", "pick/01")):
            cargo = f"activity/{name}"
            action = Haul("road", "town", 4, stock=cargo, crop=cargo, quantity=1)
            with self.assertRaises(KeyError):
                c.background.plan("mine", Ambition(who, "grove", "Take the fruit", (action,)),
                                  first=390, reason="A second basket")
            self.assertEqual(c.dumps(), raw)

    def test_journal_and_road_state_match_after_reloading_every_step(self):
        for fifth in (True, False):
            c = before_picking(fifth=fifth)
            direct = Chronicle.loads(c.dumps())
            direct.background.run()
            for _ in range(25):
                stop = c.background.run(limit=1)
                if fifth and 14 <= c.now < 28:
                    self.assertTrue(c.atlas.conditions("road").closed)
                    self.assertFalse(c.atlas.conditions("air").closed)
                c = Chronicle.loads(c.dumps())
                if stop.reason == "question":
                    break
            self.assertEqual(c.dumps(), direct.dumps())

    def test_altering_the_cause_or_forging_a_yield_fails_replay(self):
        raw = thunder_orchard(fifth=True).dumps()
        for kind in ("cause", "yield"):
            data = json.loads(raw)
            if kind == "cause":
                link = next(e for e in data["events"] if e[:2] == ["ecology", "spread"])
                link[2][0] = "spread/4/echo/other"
            else:
                act = next(e for e in data["events"] if e[1:3] == ["act", "buds"])
                act[4]["outcome"] = "One hundred fruits."
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))

    def test_archive_and_transfer_keep_the_heron_and_unanswered_question(self):
        c = thunder_orchard(fifth=True)
        self.assertEqual(json.loads(c.dumps())["format"], "lw-35")
        with TemporaryDirectory() as path:
            db = Archive(Path(path) / "record.db", "Bells", rules="Scale IX")
            first = db.start(c, handover="Mei waits under the bell.")
            book = Path(path) / "book"
            rules = Path(__file__).resolve().parents[1] / "rules"
            db.transfer_book(first, book, rules_dir=rules)
            loaded = open_book(book, rules_dir=rules).session()
            self.assertEqual(loaded.scenes.resume(), c.scenes.resume())
            self.assertEqual(loaded.dumps(), c.dumps())
