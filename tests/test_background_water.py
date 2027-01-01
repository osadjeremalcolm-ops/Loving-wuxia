"""Branches share the outlet. Roots, allocated intake and sitting consume actual deliveries."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia import (Body, Chronicle, Community, Ecology, Injury, Institution, Person, Place,
                          Polity, Reserve, Routine, TreasureSource)
from living_wuxia.background import Ambition, Ballot, ChannelQi, CountVotes, SetDraw, TableMotion
from living_wuxia.ecology import Bloom
from living_wuxia.veins import Vein


class WaterTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky")
        for site in ("hill", "gate"):
            c.atlas.add_place(site, Place("sky", site.title()))
        c.people.add_community("school", Community("School", places=("hill",)), reason="Endowment")
        for name in ("pc", "lin", "keeper", "rival"):
            c.people.add_person(name, Person(name.title()), Body("Human", senses=("hearing",)),
                                place="hill")
        c.atlas.add_vein("root", "hill", Vein(0, 8, 4, 4))
        c.atlas.set_draw("root", {"channel": 2, "field": 2}, reason="Old division")
        self.draw = SetDraw("root", "channel", 4, house="school")
        c.households.divide("school", {self.draw.office: "keeper"}, evidence="The brass key")
        for name in ("lin", "rival"):
            c.reserves.set(name, "qi", Reserve(0, 20, 5), reason="Starting balance")
        c.reserves.set("lin", "breath", Reserve(3, 5, 1), reason="Starting balance")
        self.sit = ChannelQi("root", "channel", 6, "qi", 4, "Still water", 3)
        c.wilds.add("bed", Ecology("hill", "Reeds", "Shelter", "Oil"))
        c.wilds.register("stem", TreasureSource("bed", "stalk", "Rain", "Dawn", "Cool", "Wet", "Village"))
        self.bloom = Bloom("stem", "Green", 6, vein="root", branch="channel", per_unit=2)

    def plan(self, key, at, actor, action):
        self.c.background.plan(key, Ambition(actor, "hill", key, (action,)), first=at,
                               reason="First tide")

    def begin(self):
        self.c.intervals.begin("work", "pc", 15, activity="Fold", limits="Stay",
                               interrupt_for="Visitors")

    def sprout(self, at=3):
        self.c.ecology.schedule("sprout", self.bloom, first=at, reason="Spring")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def test_one_rate_changes_under_a_present_holder_with_exact_proportional_shortfall(self):
        self.plan("turn", 1, "keeper", replace(self.draw, rate=Fraction(9, 2)))
        self.plan("close", 3, "keeper", replace(self.draw, rate=0))
        self.begin()
        c = self.c
        c.background.run(limit=1)
        rates = c.atlas.demands("root")
        self.assertEqual(rates, {"channel": Fraction(9, 2), "field": 2})
        rates.clear()
        self.assertEqual(c.atlas.delivered("root"), {"channel": 2, "field": 2})
        c = self.replay()
        c.background.run(limit=1)
        self.assertEqual(c.atlas.delivered("root"), {"channel": 2 + Fraction(72, 13),
                                                      "field": 2 + Fraction(32, 13)})
        self.assertEqual(c.atlas.demands("root"), {"channel": 0, "field": 2})
        self.assertFalse(c.known("pc"))
        self.assertFalse(c.known("lin"))
        self.assertEqual(c.known("keeper", self.draw.office)[-1].statement,
                         replace(self.draw, rate=0).terms)
        self.replay()

    def test_history_survives_depletion_repair_and_a_world_rate_change(self):
        c = self.c
        c.atlas.revise_vein("root", Vein(3, 3, 1, 4), reason="Drought")
        c.advance(2)
        c.change_rate("sky", 2, "A faster tide")
        c.atlas.revise_vein("root", Vein(0, 0, 2, 1), reason="Silt")
        c.advance(1)
        c.atlas.set_draw("root", {"field": 4}, reason="Close the channel")
        c.advance(1)
        atlas = self.replay().atlas
        for at, amount in ((Fraction(1, 2), 1), (1, 2), (2, Fraction(5, 2)), (3, 3),
                           (4, Fraction(7, 2)), (6, Fraction(7, 2))):
            self.assertEqual(atlas.delivered_at("root", at)["channel"], amount)
        self.assertEqual(atlas.delivered_at("root", 6), atlas.delivered("root"))
        with self.assertRaises(ValueError):
            atlas.delivered_at("root", 7)

    def test_loss_of_right_or_personal_control_prevents_a_change(self):
        c = self.c
        self.plan("turn", 1, "keeper", self.draw)
        self.plan("usurp", 2, "rival", self.draw)
        c.households.divide("school", {self.draw.office: "rival"}, evidence="New term")
        c.background.protect("rival")
        self.begin()
        c.background.run()
        self.assertEqual(self.replay().atlas.demands("root")["channel"], 2)
        self.assertTrue(self.draw.blocked(c, "rival", "hill", {"rival"}))
        self.assertFalse(c.known("keeper"))

    def test_competing_rights_to_the_same_branch_pause_for_a_ruling(self):
        c = self.c
        c.people.add_community("mill", Community("Mill"), reason="Lease")
        c.households.divide("mill", {self.draw.office: "rival"}, evidence="Sealed counterclaim")
        self.plan("turn", 1, "keeper", self.draw)
        self.plan("close", 1, "rival", replace(self.draw, house="mill", rate=0))
        self.begin()
        self.assertIn("rate/4/root/channel", c.background.run().disputed)
        self.assertEqual(self.replay().atlas.demands("root")["channel"], 2)

    def court(self, *, operator="keeper"):
        c = self.c
        order = SetDraw("root", "channel", 3, institution="court", motion="bill")
        c.institutions.found("court", Institution(
            "Ford", "Canals", "hill", "Repair", "Tolls", "Families", "Clay seals"),
            founder="keeper", reason="Charter", powers=("table", "procedure", "appoint"))
        c.institutions.grant("court", "lin", "seal", by="keeper", reason="Election", powers=("bank",))
        c.institutions.grant("court", operator, "lock", by="keeper", reason="Term",
                             powers=(order.office,))
        c.courts.charter("court", Polity("Roll", "Ford", "Silt", "Election"))
        c.courts.procedure("court", order.office, ("bank",), by="keeper", reason="Consent")
        self.plan("open", 1, "keeper", TableMotion("court", "bill", order.office, order.terms, "Wait"))
        self.plan("ballot", 2, "lin", Ballot("court", "bill", "bank", "yes", order.terms))
        self.plan("vote", 3, "keeper", CountVotes("court", "bill", order.terms))
        return order

    def test_court_ruling_matches_exact_terms_and_can_only_be_enacted_once(self):
        c = self.c
        order = self.court()
        self.plan("wrong", 4, "keeper", replace(order, rate=8))
        self.plan("skip", 5, "keeper", replace(order, motion=""))
        self.plan("turn", 6, "keeper", order)
        self.begin()
        c.background.run(limit=5)
        self.assertTrue(c.courts.motion("bill").passed)
        self.assertEqual(c.atlas.demands("root")["channel"], 2)
        c = self.replay()
        c.background.run()
        self.assertEqual(c.atlas.demands("root")["channel"], 3)
        c.atlas.set_draw("root", {"channel": 1}, reason="Emergency")
        self.assertTrue(order.blocked(self.replay(), "keeper", "hill", set()))
        self.assertFalse(c.known("pc"))

    def test_an_operator_cannot_act_on_a_ruling_that_has_not_arrived(self):
        c = self.c
        order = self.court(operator="rival")
        self.plan("turn", 4, "rival", order)
        self.begin()
        c.background.run()
        self.assertTrue(c.courts.motion("bill").passed)
        self.assertEqual(c.atlas.demands("root")["channel"], 2)
        self.assertFalse(order.prompt(c, "rival"))
        c.tell("rival", "ruling/bill", "keeper", order.terms)
        self.assertFalse(order.blocked(self.replay(), "rival", "hill", set()))

    def test_local_sitting_creates_spent_intake_and_pays_a_real_release(self):
        c = self.c
        c.change_rate("sky", 2, "Fast time")
        paid = replace(self.sit, cost_pool="breath", cost=1)
        self.plan("sit", 3, "lin", paid)
        self.begin()
        c.background.run(limit=1)
        c = self.replay()
        self.assertEqual(c.now, Fraction(3, 2))
        self.assertEqual(c.reserves.get("lin", "qi").amount, 4)
        self.assertEqual(c.reserves.get("lin", "breath").amount, 2)
        self.assertEqual(c.reserves.remaining("lin", "activity/sit/1"), 0)
        self.assertEqual(c.reserves.source("lin", "activity/sit/1").source, "root / channel")
        self.assertTrue(c.calendar.busy("lin", "sky", 0, 3))
        self.assertFalse(c.known("pc"))
        with self.assertRaises(ValueError):
            c.reserves.from_vein("rival", "twice", "root", "channel", 1)
        c.reserves.from_vein("rival", "other", "root", "field", 6)
        self.replay()

    def test_an_old_surplus_cannot_cover_a_recent_shortfall(self):
        c = self.c
        c.advance(5)
        c.atlas.set_draw("root", {"channel": 1}, reason="Drought")
        c.advance(3)
        self.assertTrue(self.sit.blocked(c, "lin", "hill", set()))
        self.assertFalse(replace(self.sit, amount=3, yielded=2).blocked(self.replay(), "lin", "hill", set()))

    def test_interruption_and_healing_require_another_full_sitting(self):
        c = self.c
        wound = Injury("Hand", "Scar", "Fall", "No grip", "Tear", "Rest", "Dawn", ("Still water",))
        c.endurance.injure("lin", "scar", wound, evidence="Slip")
        c.advance(1)
        c.endurance.reassess("lin", "scar", None, evidence="Healed")
        c.advance(2)
        self.assertTrue(self.sit.blocked(c, "lin", "hill", set()))
        c.advance(1)
        self.assertFalse(self.sit.blocked(c, "lin", "hill", set()))
        c.calendar.add("shift", Routine("sky", "Duty", 3, 1, place="hill", participants=("lin",)))
        self.assertTrue(self.sit.blocked(self.replay(), "lin", "hill", set()))

    def test_protection_innate_capacity_and_outlet_checks_are_read_only(self):
        c = self.c
        c.reserves.set("lin", "innate", Reserve(0, 4, 1, innate=True), reason="Constitution")
        c.reserves.set("lin", "small", Reserve(1, 3, 2), reason="Bowl")
        c.advance(3)
        raw = c.dumps()
        self.assertTrue(self.sit.blocked(c, "lin", "hill", {"lin"}))
        for option in (replace(self.sit, pool="small"), replace(self.sit, pool="innate"),
                       replace(self.sit, cost_pool="breath", cost=2)):
            self.assertTrue(option.blocked(c, "lin", "hill", set()))
        self.assertEqual(c.dumps(), raw)

    def test_invalid_terms_and_locations(self):
        for changes in ({"house": ""}, {"rate": -1}, {"rate": True}, {"motion": "bill"},
                        {"institution": "court"}):
            with self.assertRaises((TypeError, ValueError)):
                replace(self.draw, **changes)
        for changes in ({"minutes": 0}, {"cost_pool": "breath"}, {"amount": True}, {"yielded": 7}):
            with self.assertRaises((TypeError, ValueError)):
                replace(self.sit, **changes)
        for option in (self.draw, self.sit):
            with self.assertRaises(ValueError):
                option.validate(self.c, "lin", "gate")
        self.assertNotEqual(replace(self.draw, vein="a/b", branch="c").office,
                            replace(self.draw, vein="a", branch="b/c").office)

    def test_duplicate_intake_is_rejected_before_booking_or_charging(self):
        c = self.c
        c.reserves.intake("lin", "activity/sit/1", 1, source="Other")
        c.advance(3)
        paid = replace(self.sit, cost_pool="breath", cost=1)
        raw = c.dumps()
        with self.assertRaises(ValueError):
            paid.apply(c, "lin", "hill", "activity/sit/1", "Sitting")
        self.assertEqual(c.dumps(), raw)

    def test_shared_delivery_forces_priority_between_roots_and_practitioner(self):
        self.sprout()
        self.plan("sit", 3, "lin", self.sit)
        self.begin()
        c = self.c
        self.assertIn("draw/4/root/channel", c.background.run().disputed)
        c.background.act("sit", reason="The school has priority")
        c = self.replay()
        c.background.run(limit=1)
        self.assertEqual(c.reserves.get("lin", "qi").amount, 4)
        self.assertFalse(c.wilds.history("stem"))
        self.assertEqual(self.replay().background.history("sprout")[0].stalled, 1)

    def test_bloom_first_blocks_sitting_and_explicit_collection(self):
        self.sprout()
        self.plan("sit", 3, "lin", self.sit)
        self.begin()
        c = self.c
        c.background.run()
        c.background.act("sprout", reason="Reeds come first")
        c = self.replay()
        c.background.run(limit=1)
        self.assertEqual(c.wilds.history("stem")[0].formed, 3)
        self.assertEqual(c.reserves.get("lin", "qi").amount, 0)
        with self.assertRaises(ValueError):
            c.reserves.from_vein("rival", "extra", "root", "channel", 1)
        c.advance(1)
        c.reserves.from_vein("rival", "later", "root", "channel", 2)
        self.replay()

    def test_explicit_collection_first_and_a_fractional_remainder(self):
        self.sprout()
        c = self.c
        c.advance(2)
        c.reserves.from_vein("rival", "early", "root", "channel", Fraction(7, 2))
        self.begin()
        self.replay().background.run(limit=1)
        c = self.replay()
        self.assertEqual(c.wilds.history("stem")[0].formed, 1)
        c.reserves.from_vein("lin", "late", "root", "channel", Fraction(1, 2))
        with self.assertRaises(ValueError):
            c.reserves.from_vein("rival", "another", "root", "channel", 1)
        self.replay()

    def test_late_sitting_leaves_older_delivery_available_to_an_earlier_registration(self):
        self.sprout(at=6)
        self.plan("sit", 5, "lin", self.sit)
        self.begin()
        self.c.background.run(limit=2)
        c = self.replay()
        self.assertEqual(c.wilds.history("stem")[0].formed, 3)
        self.assertEqual(c.reserves.get("lin", "qi").amount, 4)
        with self.assertRaises(ValueError):
            c.reserves.from_vein("rival", "duplicate", "root", "channel", 1)

    def test_old_independent_ledgers_replay_verbatim_then_share_future_delivery(self):
        self.sprout()
        self.begin()
        c = self.c
        c.background.run(limit=1)
        data = json.loads(c.dumps())
        self.assertEqual(data["format"], "lw-35")
        data["events"].append(["reserve", "vein", "rival", "old", "root", "channel", "6"])
        old = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        c = Chronicle.loads(old)
        self.assertEqual(c.dumps(), old)
        self.assertEqual(c.wilds.history("stem")[0].formed, 3)
        self.assertEqual(c.reserves.remaining("rival", "old"), 6)
        with self.assertRaises(ValueError):
            c.reserves.from_vein("lin", "twice", "root", "channel", 1)
        self.assertEqual(c.dumps(), old)
        c.background.run()
        self.assertEqual(json.loads(c.dumps())["format"], "lw-37")
        c.reserves.from_vein("lin", "fresh", "root", "channel", 24)
        self.c = c
        self.replay()

    def test_old_manual_first_overlap_cannot_spend_tomorrows_flow(self):
        self.sprout()
        self.begin()
        self.c.background.run(limit=1)
        data = json.loads(self.c.dumps())
        data["events"].insert(-1, ["reserve", "vein", "rival", "old", "root", "channel", "6"])
        old = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        self.c = c = Chronicle.loads(old)
        self.assertEqual(c.dumps(), old)
        self.assertEqual(c.wilds.history("stem")[0].formed, 3)
        c.advance(1)
        c.reserves.from_vein("lin", "today", "root", "channel", 2)
        with self.assertRaises(ValueError):
            c.reserves.from_vein("lin", "again", "root", "channel", 1)
        self.replay()

    def test_preview_honours_manual_claim_before_the_next_background_run(self):
        self.sprout()
        self.begin()
        c = self.c
        c.intervals.step(until=3)
        c.reserves.from_vein("rival", "first", "root", "channel", 6)
        raw = c.dumps()
        self.assertIsNone(c.background.preview("sprout").action)
        self.assertEqual(c.dumps(), raw)
        self.replay().background.act("sprout", reason="Check growth")
        self.assertFalse(self.replay().wilds.history("stem"))

    def test_join_happens_once_and_only_after_valid_calls(self):
        c = self.c
        c.advance(2)
        c.reserves.from_vein("rival", "early", "root", "channel", 4)
        self.sprout()
        self.begin()
        raw = c.dumps()
        for call in (lambda: c.background.run(limit=0), lambda: c.background.run(watch=("unknown",)),
                     lambda: c.background.act("sprout", reason="Too early")):
            with self.assertRaises((KeyError, ValueError)):
                call()
            self.assertEqual(c.dumps(), raw)
        c.background.run()
        joined = ["shared_flow", "join", "root", "channel"]
        self.assertEqual(json.loads(c.dumps())["events"].count(joined), 1)
        self.assertEqual(self.replay().wilds.history("stem")[0].formed, 1)
        data = json.loads(c.dumps())
        data["events"].append(joined)
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_sitting_after_recent_arrival_or_decision_cannot_claim_old_time(self):
        c = self.c
        c.advance(2)
        self.plan("sit", 3, "lin", self.sit)
        self.begin()
        c.background.run(limit=1)
        self.assertEqual(c.background.history("sit")[0].stalled, 1)
        c.atlas.locate("lin", "gate", reason="Summoned")
        c.advance(1)
        c.atlas.locate("lin", "hill", reason="Return")
        self.assertTrue(self.sit.blocked(self.replay(), "lin", "hill", set()))

    def test_two_practitioners_must_settle_priority_and_cannot_both_take_the_whole_branch(self):
        self.plan("one", 3, "lin", self.sit)
        self.plan("two", 3, "rival", self.sit)
        self.begin()
        c = self.c
        self.assertEqual(c.background.run().reason, "conflict")
        c.background.act("two", reason="The rival arrived first")
        c.background.run(limit=1)
        self.assertEqual(c.reserves.get("rival", "qi").amount, 4)
        self.assertEqual(self.replay().reserves.get("lin", "qi").amount, 0)
        data = json.loads(c.dumps())
        row = next(e for e in data["events"] if e[:3] == ["background", "act", "two"])
        draw = next(effect for effect in row[-1] if effect[0] == "shared_flow")
        draw[-2] = "8"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_two_operators_can_open_different_branches_at_the_same_instant(self):
        c = self.c
        other = replace(self.draw, branch="field", rate=1)
        c.households.divide("school", {other.office: "rival"}, evidence="Share of the field")
        self.plan("more", 2, "keeper", self.draw)
        self.plan("less", 2, "rival", other)
        self.begin()
        c.background.run(limit=2)
        self.assertEqual(self.replay().atlas.demands("root"), {"channel": 4, "field": 1})

    def test_amending_the_procedure_retires_an_unexecuted_ruling(self):
        c = self.c
        order = self.court()
        self.plan("turn", 5, "keeper", order)
        self.begin()
        c.background.run(limit=3)
        self.assertTrue(c.courts.motion("bill").passed)
        c.courts.procedure("court", order.office, ("bank", "mill"), by="keeper", reason="New charter")
        c.background.run()
        self.assertEqual(self.replay().atlas.demands("root")["channel"], 2)

    def test_a_newer_passed_ruling_supersedes_the_older_one(self):
        c = self.c
        order = self.court()
        later = replace(order, motion="freeze", rate=0)
        self.plan("second", 4, "keeper", TableMotion("court", "freeze", later.office, later.terms, "Wait"))
        self.plan("second-vote", 5, "lin", Ballot("court", "freeze", "bank", "yes", later.terms))
        self.plan("second-count", 6, "keeper", CountVotes("court", "freeze", later.terms))
        self.plan("late", 7, "keeper", order)
        self.begin()
        c.background.run()
        self.assertTrue(c.courts.motion("freeze").passed)
        self.assertEqual(self.replay().atlas.demands("root")["channel"], 2)

    def test_old_pending_bloom_preview_uses_current_shared_accounting_without_mutation(self):
        self.sprout()
        self.begin()
        self.c.intervals.step(until=3)
        data = json.loads(self.c.dumps())
        data["events"].append(["reserve", "vein", "rival", "old", "root", "channel", "6"])
        old = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        self.c = c = Chronicle.loads(old)
        self.assertIsNone(c.background.preview("sprout").action)
        self.assertEqual(c.dumps(), old)
        c.background.act("sprout", reason="Inspect the roots")
        self.assertFalse(self.replay().wilds.history("stem"))
