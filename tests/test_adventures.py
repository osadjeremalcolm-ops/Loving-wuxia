"""Ordinary needs, fleeting signs, local opportunities and competing visitors."""

import json
from dataclasses import replace
from fractions import Fraction
import unittest

from living_wuxia import Body, Chronicle, Injury, Opportunity, Person, Place, Reserve, Route
from living_wuxia.adventures import Method, Trigger
from living_wuxia.background import Ambition, Approach, Search, Undertake
from living_wuxia.legacies import Legacy
from living_wuxia.personality import Goal, Temperament
from living_wuxia.surveys import Site
from living_wuxia.traces import SignOfPassage


SIGN = SignOfPassage("Old board", "One seat on the ferry.", "sight", "A pilot deserted.")
OFFER = Opportunity("pier", "Guild", "A lost pilot", "Cross the river", "Tide", "pilot")
TRY = Approach("job", "Worth asking", "Take the oar")
SITE = Site("Ferry", "Tow chain", "Pilot", "Wet ropes", "Flood")
BURN = Injury("palm", "scar", "chain", "weak hand", "reopens", "wrap", "grip", blocked=("pull",))


class AdventureTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("river")
        c.add_world("isle", 3, reading=9)
        c.atlas.add_place("pier", Place("river", "Pier"))
        c.atlas.add_place("gate", Place("river", "Gate"))
        c.atlas.add_place("sands", Place("isle", "Sands"))
        for who in ("li", "wu", "pc"):
            c.people.add_person(who, Person(who.title()), Body("Human", senses=("sight",)),
                                place="pier", capacity=2)
            c.reserves.set(who, "qi", Reserve(4, 4, 2), reason="Rested")

    def plan(self, name, at, action=TRY, actor="li", **opts):
        self.c.background.plan(name, Ambition(actor, "pier", "Find work", (action,)),
                               first=at, reason="Pay the rent", **opts)

    def begin(self, until=40):
        self.c.intervals.begin("watch", "pc", until, activity="Wait", limits="Pier",
                               interrupt_for="A new notice")

    def entrant(self, *methods):
        c = self.c
        c.leads.offer("job", OFFER, places=1, closes=25)
        c.leads.encounter("job", "li", approach="Apply", outcome="Hired", accepted=True)
        for name, method in methods:
            c.adventures.prepare("job", name, method)

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def test_exact_expiry_successor_and_local_clock_change(self):
        c = self.c
        c.adventures.seed("fishing", replace(OFFER, place="sands"), at=15, duration=6)
        c.adventures.seed("job", OFFER, duration=4, trigger=Trigger("expired", "fishing"),
                          watch="pc", notice=SIGN)
        self.assertEqual(c.adventures.state("fishing"), "latent")
        self.begin()
        c.intervals.schedule("pause", self.turning(3))
        self.assertEqual(c.background.run().due, ("pause",))
        self.assertEqual(c.leads.get("fishing").when, 2)
        self.assertFalse(c.known("pc"))
        c.change_rate("isle", 2, "The current slackens")
        c.intervals.resolve("pause", "The boat is late.")
        c = self.replay()
        self.assertEqual(c.background.run().due, ("notice/job",))
        self.assertEqual(c.now, Fraction(9, 2))
        self.assertEqual(c.leads.lineage("job"), ("fishing", "job"))
        self.assertEqual(c.known("pc")[0].statement, SIGN.detail)
        self.assertFalse(c.known("li"))
        self.assertFalse(c.leads.accepted("job"))
        self.assertEqual(self.replay().background.run().due, ("notice/job",))
        self.c.intervals.resolve("notice/job", "Pass by.")
        self.assertEqual(self.c.background.run().reason, "endpoint")
        self.assertEqual(self.c.adventures.state("job"), "expired")
        self.assertFalse(self.c.traces.intact("notice/job"))

    @staticmethod
    def turning(at):
        from living_wuxia.intervals import Turning
        return Turning("river", at, "Wash", "Change the current?")

    def test_neither_seeding_nor_a_distant_watch_broadcasts_a_secret(self):
        c = self.c
        c.adventures.seed("job", OFFER, duration=10, notice=SIGN, watch="pc")
        c.atlas.locate("pc", "gate", reason="Elsewhere")
        self.plan("guess", 2)
        self.plan("look", 6, Search("pilot", "read", 3, ("sight",), ("notice/job",)), "wu")
        self.plan("ask", 7, TRY, "wu")
        self.begin()
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertFalse(c.known("li") or c.known("pc"))
        self.assertEqual(c.leads.accepted("job"), {"wu"})
        self.assertEqual(c.leads.choices("job")[0].statement, SIGN.detail)
        self.assertEqual(len(self.replay().leads.meetings("job")), 1)

    def test_hidden_sign_cannot_interrupt_and_reserved_keys_cannot_be_stolen(self):
        c = self.c
        hidden = replace(SIGN, requires=("wet",))
        with self.assertRaises(ValueError):
            c.adventures.seed("job", OFFER, duration=3, notice=hidden, watch="pc")
        c.adventures.seed("job", OFFER, duration=3, notice=hidden)
        raw = c.dumps()
        with self.assertRaises(ValueError):
            c.traces.leave("notice/job", "pier", SIGN)
        with self.assertRaises(ValueError):
            c.leads.offer("job", OFFER)
        with self.assertRaises(ValueError):
            c.adventures.seed("job", OFFER, duration=4)
        self.assertEqual(raw, c.dumps())
        self.assertEqual(c.adventures.refresh(), ("job",))
        self.assertFalse(self.replay().adventures.refresh())

    def test_closure_and_literal_road_conditions_change_opportunities(self):
        c = self.c
        c.atlas.add_route("ford", Route("pier", "gate", duration=5))
        c.adventures.seed("job", OFFER, duration=12, trigger=Trigger("road closed", "ford"))
        c.adventures.seed("other", OFFER, duration=12, trigger=Trigger("closed", "job"))
        self.assertFalse(c.adventures.refresh())
        c.atlas.set_route_conditions("ford", closed=True, reason="Flood")
        self.assertEqual(c.adventures.refresh(), ("job",))
        c.leads.close("job", cause="The boat sank.")
        self.assertEqual(c.adventures.refresh(), ("other",))
        self.assertEqual(self.replay().leads.lineage("other"), ("job", "other"))

    def test_erasable_marker_creates_a_new_need_at_exact_decay_even_without_visitors(self):
        c = self.c
        c.traces.leave("line", "pier", SIGN, life=11)
        c.adventures.seed("job", OFFER, duration=3, trigger=Trigger("trace gone", "line"))
        self.begin()
        c.background.run()
        self.assertEqual(c.leads.get("job").when, 11)
        self.assertEqual(self.replay().leads.state("job"), "expired")
        self.assertFalse(c.known("pc"))

    def test_new_breakthrough_and_real_stock_depletion_can_open_work(self):
        from living_wuxia import Crop, Demonstration
        c = self.c
        c.harvest.reap("lot", Crop("Reed", "stem", "pier", "wu", 1, 1, "Wu", "Wu", "Wu",
                                   "Dues paid", "Last reed"))
        c.training.begin("body", "li", "Rooted grip", target=1)
        for key, trigger in (("delivery", Trigger("sold out", "lot")),
                             ("teach", Trigger("breakthrough", "body"))):
            c.adventures.seed(key, OFFER, duration=7, trigger=trigger)
        self.assertFalse(c.adventures.refresh())
        c.harvest.use("lot", 1, reason="Rope")
        self.assertEqual(c.adventures.refresh(), ("delivery",))
        c.progression.establish("li", 0, basis="No refinement")
        c.advance(3)
        c.training.record("body", "grip", spent=2, conditions="Wind")
        c.progression.offer("winter", "li", "grip", course="body", risk="strain")
        c.progression.answer("winter", "li", "accept")
        c.progression.resolve("winter", "success", Demonstration(
            "Steady after the storm", "Watch", "independent", "The grip lasts"), changes="Steady")
        self.assertEqual(c.adventures.refresh(), ("teach",))
        self.assertEqual(self.replay().leads.get("teach").when, 3)

    def test_opening_from_last_action_at_endpoint_precedes_return_even_at_batch_cap(self):
        c = self.c
        c.leads.offer("job", OFFER, places=1)
        c.tell("li", "pilot", "Board", SIGN.detail)
        c.adventures.seed("next", OFFER, duration=5, trigger=Trigger("filled", "job"),
                          notice=SIGN, watch="pc")
        self.plan("one", 6)
        self.begin(6)
        clone = Chronicle.loads(c.dumps())
        self.assertEqual(c.background.run(limit=1).due, ("notice/next",))
        self.assertEqual(clone.background.run().due, ("notice/next",))
        self.assertEqual(clone.dumps(), c.dumps())

    def test_race_for_last_place_pauses_and_loser_remembers_a_real_defeat(self):
        c = self.c
        c.adventures.seed("job", OFFER, duration=20, places=1)
        for name in ("li", "wu"):
            c.tell(name, "pilot", "Board", SIGN.detail)
            c.personality.set(name, Temperament(("work",)), reason="Feed a family.")
            c.personality.pursue(name, name, "pier", (Goal("Apply", "work", (TRY,), target=1),),
                                 first=5, reason="Take the last seat")
        self.begin()
        race = c.background.run()
        self.assertEqual((race.reason, race.disputed), ("conflict", ("lead/job",)))
        self.assertFalse(c.leads.meetings("job"))
        c = self.replay()
        c.background.act("wu", reason="Wu was already at the counter.")
        c.background.run()
        self.assertEqual([m.state for m in c.leads.meetings("job")], ["open", "filled"])
        self.assertEqual(c.personality.progress("li"), {"Apply": 0})
        self.assertEqual(c.personality.memory("li", "Apply", "setback"), ("activity/li/1",))
        self.assertEqual(self.replay().leads.accepted("job"), {"wu"})

    def test_early_can_return_expired_does_not_repeat_and_correction_matters(self):
        c = self.c
        c.leads.offer("job", OFFER, opens=6, closes=9)
        for who in ("li", "wu"):
            c.tell(who, "pilot", "Notice", "Open")
        c.tell("wu", "pilot", "Keeper", "Withdrawn")
        self.plan("apply", 2, period=5, through=17)
        self.plan("via", 8, replace(TRY, statement="Open"), "wu")
        self.plan("late", 9, TRY, "wu", period=2, through=13)
        self.begin()
        c.background.run()
        self.assertEqual([m.state for m in c.leads.meetings("job")], ["early", "open", "expired"])
        self.assertEqual(c.background.history("late")[-1].successes, 0)
        self.assertEqual(len(self.replay().leads.choices("job", "li")), 1)

    def test_agreement_and_open_question_do_not_grant_a_reward(self):
        c = self.c
        c.social.propose("vote", "wu", ("wu", "li"), "Share the fee?")
        c.social.answer("vote", "wu", "accept")
        c.leads.offer("job", replace(OFFER, agreement="vote"))
        c.tell("li", "pilot", "Board", SIGN.detail)
        self.plan("attempt", 3, replace(TRY, question="Will the old bridge hold?"), period=4)
        self.begin()
        c.background.run(limit=1)
        self.assertFalse(c.leads.meetings("job"))
        c.social.answer("vote", "li", "accept")
        self.assertEqual(c.background.run().due, ("review/attempt/2",))
        self.assertEqual(c.markets.balance("li"), 0)
        self.assertFalse(self.replay().adventures.results("job"))

    def test_failure_keeps_the_cost_and_injury_and_a_new_method_can_salvage_the_job(self):
        c = self.c
        c.markets.fund("box", 6, "Guild fee")
        self.entrant(("pull", Method(3, "failure", "The chain burns.", injury=BURN, pool="qi", cost=1)),
                     ("pole", Method(4, "success", "Clear.", reward=4, fund="box")))
        c.adventures.seed("repair", OFFER, trigger=Trigger("failure", "job"), duration=9)
        for i, at in enumerate((4, 5, 7, 10, 16)):
            self.plan(str(i), at, Undertake("job", "pull" if i < 2 else "pole"))
        self.begin()
        c.background.run(limit=1)
        self.assertEqual(c.adventures.state("repair"), "open")
        self.assertEqual(c.background.history("0")[0].successes, 0)
        c = self.replay()
        c.background.run()
        self.assertEqual([r.result for r in c.adventures.results("job")], ["failure", "success"])
        self.assertEqual(c.reserves.get("li", "qi").amount, 3)
        self.assertEqual(c.markets.balance("li"), 4)
        self.assertEqual(c.markets.balance("box"), 2)
        self.assertEqual(c.background.history("2")[0].stalled, 1)
        self.assertIn("activity/0/1", self.replay().endurance.active("li"))

    def test_rumour_alone_cannot_substitute_for_private_discovery(self):
        c = self.c
        c.traces.leave("peg", "pier", SIGN)
        c.tell("li", "peg", "Wu", SIGN.detail)
        self.entrant(("mend", Method(3, "success", "New oar", signs=("peg",))))
        self.plan("too-soon", 4, Undertake("job", "mend"))
        self.plan("look", 8, Search("peg", "read", 2, ("sight",), ("peg",)))
        self.plan("early", 9, Undertake("job", "mend"))
        self.plan("later", 12, Undertake("job", "mend"))
        self.begin()
        c.background.run()
        r, = self.replay().adventures.results("job")
        self.assertEqual(r.when, 12)

    def test_late_loan_and_temporary_seal_cannot_cover_earlier_work(self):
        for kind in ("aid", "seal"):
            self.setUp()
            c = self.c
            c.progression.establish("li", 1, basis="Stance",
                                    functions=("float",) if kind == "seal" else ())
            self.entrant(("drift", Method(9, "success", "Moored", needs=("float",))))
            self.plan("quick", 10, Undertake("job", "drift"))
            self.plan("slow", 20, Undertake("job", "drift"))
            if kind == "seal":
                c.progression.influence("block", "li", kind, ("float",), source="Water", duration=9)
            c.advance(9)
            if kind == "aid":
                c.progression.influence("first", "li", kind, ("float",), source="Boat", duration=7)
                c.advance(1)
                c.progression.influence("last", "li", kind, ("float",), source="Log")
            self.begin()
            c.background.run()
            self.assertEqual(c.progression.available_since("li", "float"), 9)
            self.assertEqual(self.replay().adventures.results("job")[0].when, 20)

    def test_site_rewrite_competes_with_all_work_on_that_version(self):
        c = self.c
        self.entrant(("repair", Method(3, "success", "Fixed", site=SITE)))
        c.leads.offer("other", OFFER)
        c.leads.encounter("other", "wu", approach="Dive", outcome="Agreed", accepted=True)
        c.adventures.prepare("other", "dive", Method(2, "success", "The crack still leaks."))
        self.plan("fix", 5, Undertake("job", "repair"))
        self.plan("see", 5, Undertake("other", "dive"), "wu")
        self.begin()
        self.assertIn("site/pier", c.background.run().disputed)
        c.background.act("fix", reason="The seal was applied before the test.")
        c.background.run()
        self.assertFalse(self.replay().adventures.results("other"))

    def test_an_accepted_place_does_not_extend_a_deadline_or_allow_backdated_plans(self):
        self.entrant(("dry", Method(3, "success", "Ready")))
        c = self.c
        c.advance(21)
        self.plan("recent", 22, Undertake("job", "dry"))
        self.plan("late", 25, Undertake("job", "dry"))
        self.begin()
        c.background.run()
        self.assertFalse(c.adventures.results("job"))
        self.assertEqual(c.leads.state("job"), "filled")

    def test_underfunded_chest_cannot_charge_an_attempt_or_debit_a_protagonist(self):
        c = self.c
        method = Method(3, "success", "Pay day", pool="qi", cost=2, reward=4, fund="box")
        self.entrant(("pull", method))
        with self.assertRaises(ValueError):
            c.adventures.prepare("job", "steal", replace(method, fund="pc"))
        c.markets.fund("box", 3, "Donations")
        self.plan("poor", 5, Undertake("job", "pull"))
        self.begin()
        c.background.run()
        self.assertEqual(c.reserves.get("li", "qi").amount, 4)
        self.assertEqual(c.markets.balance("box"), 3)
        self.assertFalse(c.adventures.results("job"))

    def test_lost_teaching_body_cannot_grant_legacy(self):
        c = self.c
        c.people.attach("wu", "echo", Body("Echo"), place="pier", reason="Second voice")
        c.people.attend("wu", ("wu", "echo"))
        c.legacies.preserve("chart", Legacy("Song", "Wu", "Memory", "Teach", "Crew",
                            "Tune", "Voices", ("map",)), place="pier", instructor="echo")
        self.entrant(("sing", Method(3, "success", "Sung", legacy="chart", part="map")))
        c.people.lose_body("echo", reason="The echo dies.")
        self.plan("sing", 5, Undertake("job", "sing"))
        self.begin()
        c.background.run()
        self.assertFalse(self.replay().legacies.admitted("chart", "li", "map"))

    def test_no_partial_commit_on_duplicate_injury_key(self):
        c = self.c
        self.entrant(("pull", Method(3, "failure", "Scar", injury=BURN, pool="qi", cost=1)))
        c.endurance.injure("li", "activity/grip/1", BURN, evidence="Test")
        c.endurance.reassess("li", "activity/grip/1", None, evidence="Recovered")
        self.plan("grip", 8, Undertake("job", "pull"))
        self.begin()
        c.intervals.step()
        raw = c.dumps()
        with self.assertRaises(ValueError):
            c.background.run()
        self.assertEqual(c.dumps(), raw)
        self.assertFalse(c.adventures.results("job"))

    def test_replay_rejects_altered_trigger_receipt_and_format_downgrade(self):
        c = self.c
        c.adventures.seed("job", OFFER, at=2, duration=11, notice=SIGN)
        self.begin()
        c.background.run()
        raw = c.dumps()
        for change in ("date", "sign", "version"):
            data = json.loads(raw)
            self.assertEqual(data["format"], "lw-32")
            event = next(e for e in data["events"] if e[:2] == ["adventure", "open"])
            if change == "date":
                event[-1][0][4] = "45"
            elif change == "sign":
                event[-1].pop()
            else:
                data["format"] = "lw-31"
            with self.subTest(change=change), self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))

    def test_care_just_before_a_job_does_not_restore_use_in_the_past(self):
        c = self.c
        self.entrant(("pull", Method(5, "success", "The chain is clear.")))
        c.endurance.injure("li", "burn", BURN, evidence="Cannot grip")
        c.advance(8)
        c.endurance.reassess("li", "burn", None, evidence="Can grip again")
        self.plan("rush", 9, Undertake("job", "pull"))
        self.plan("wait", 13, Undertake("job", "pull"))
        self.begin()
        c.background.run()
        self.assertEqual(self.replay().adventures.results("job")[0].when, 13)
