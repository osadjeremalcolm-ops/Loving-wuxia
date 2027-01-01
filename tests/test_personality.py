"""Personal priorities, earned experience, informed initiative and safe replay."""

from dataclasses import replace
from fractions import Fraction
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from living_wuxia import (Archive, Body, Chronicle, Crop, Demonstration, Opportunity, Person,
                          Place, Service, Turning, open_book)
from living_wuxia.background import Ambition, Investigate, Invite, Purchase, Rehearse, Relay
from living_wuxia.bell_paper import bell_paper
from living_wuxia.motives import Crossing, Heard, Identity, Interest, View
from living_wuxia.personality import Experience, Goal, Reaction, Temperament


class IndependentDecisions(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("cave", 2)
        c.atlas.add_place("kiln", Place("cave", "White Kiln"))
        for who in ("potter", "jun", "mei", "li"):
            c.people.add_person(who, Person(who, occupations=("glazier",)),
                                Body("Human", senses=("hearing",)), place="kiln")
        for who in ("jun", "mei"):
            c.training.begin(who, who, "Trace the rim")
        self.practice = Goal("Hold the rim", "craft", (Rehearse("jun", "steady hand", 5),))
        self.help = Goal("Ask for a hand", "company", (
            Invite("potter", "rim", "Would you turn the wheel?", "Jun"),))
        self.temper = Temperament(("craft", "company"))

    def start(self, *goals, temperament=None, until=60, review_after=None):
        c = self.c
        c.personality.set("jun", temperament or self.temper, reason="A shy apprentice")
        c.personality.pursue("kiln", "jun", "kiln", goals, first=10, period=10,
                             reason="Fire the first bowl.", review_after=review_after)
        c.intervals.begin("watch", "potter", until, activity="Watch the kiln.",
                          limits="Stay on site.", interrupt_for="A question.")
        return c

    def replay(self, c):
        raw = c.dumps()
        clone = Chronicle.loads(raw)
        self.assertEqual(clone.dumps(), raw)
        self.assertEqual(clone.personality.history("kiln"), c.personality.history("kiln"))
        return clone

    def buy(self, seller="li"):
        c = self.c
        c.harvest.reap("tray", Crop("Fig", "fruit", "kiln", seller, 1, 3,
                                    "Li", seller, seller, "Kiln family", "Dinner"))
        c.services.set("figs", Service("kiln", "Fig", 2, provider=seller), reason="Lunch")
        c.markets.fund("jun", 8, "Lunch money")
        return Goal("Buy fruit", "craft", (Purchase("figs", seller, "tray", 1, ceiling=2),))

    def test_reacts_to_new_view_without_granting_access_to_private_accounts(self):
        c = self.c
        c.social.record("jun", "mei", "rivalry", "fierce", reason="Lost at the fair")
        c.social.record("mei", "jun", "rivalry", "friendly", reason="Enjoys a challenge")
        c.tell("mei", "race", "Master", "Pairs only.")
        rule = Reaction("Jun wants a partner to beat Mei.",
                        (View("mei", "rivalry", "fierce"), Heard("race", statement="Pairs only.")),
                        prefer=("company",))
        c = self.start(self.help, self.practice, temperament=replace(self.temper, reactions=(rule,)))
        self.assertEqual(c.background.run(limit=1).when, 5)
        self.assertEqual(c.personality.history("kiln")[0].aim, self.practice.aim)
        c.tell("jun", "race", "Master", "Pairs only.")
        before = c.dumps()
        preview = c.personality.consider("kiln")
        self.assertEqual(preview.aim, self.help.aim)
        self.assertEqual(c.background.preview("kiln"), preview.choice)
        self.assertEqual(c.dumps(), before)
        c.social.record("jun", "mei", "rivalry", "settled", reason="Reconciled")
        c.background.run(limit=1)
        self.assertEqual(c.training.get("jun").spent, 10)
        self.assertFalse(self.replay(c).known("potter"))

    def test_competing_preferences_and_fear_never_override_refusal(self):
        c = self.c
        c.tell("jun", "flood", "Sister", "High water")
        rules = (Reaction("Family needs help", (Heard("flood"),), prefer=("company",)),
                 Reaction("Fear of the forge", (Identity("occupations", "glazier"),),
                          avoid=("company",)))
        self.start(self.help, self.practice, temperament=replace(self.temper, reactions=rules))
        c.background.run(limit=1)
        first, = c.personality.history("kiln")
        self.assertEqual(first.refused, ("company",))
        self.assertEqual(first.order, ("craft",))
        self.assertEqual(first.primary, True)
        self.assertEqual(c.personality.progress("kiln"), {"Ask for a hand": 0, "Hold the rim": 1})
        self.assertEqual(c.background.history("kiln")[0].successes, 1)
        c.personality.set("jun", replace(self.temper, reactions=rules[:1]),
                          reason="The forge was moved outdoors.")
        stop = c.background.run()
        self.assertEqual(stop.due, ("review/kiln/2",))
        self.assertEqual(c.background.agenda()[0].aim, self.help.aim)
        self.assertEqual([r.profile for r in self.replay(c).personality.history("kiln")], [1, 2])
        self.assertEqual(c.personality.profiles("jun")[0].temperament.reactions, rules)

    def test_setbacks_accumulate_across_opportunities_but_not_across_people(self):
        expensive = self.buy()
        expensive = replace(expensive, options=(replace(expensive.options[0], ceiling=1),
                                               self.practice.options[0]))
        rule = Reaction("Two wasted visits are enough.",
                        (Experience("Buy fruit", "setback", 2),), prefer=("company",))
        c = self.start(expensive, self.help, temperament=replace(self.temper, reactions=(rule,)))
        c.background.run(limit=1)
        c = self.replay(c)
        result = c.background.run()
        self.assertEqual((result.reason, result.when), ("question", 15))
        self.assertEqual(c.training.get("jun").spent, 10)
        self.assertEqual(c.markets.balance("jun"), 8)
        self.assertEqual(c.personality.progress("kiln")["Buy fruit"], 0)
        self.assertEqual(c.personality.memory("jun", "Buy fruit", "setback"),
                         ("activity/kiln/1", "activity/kiln/2"))
        self.assertFalse(Experience("Buy fruit", "setback").evidence(c, "mei"))
        self.assertEqual(len(self.replay(c).personality.history("kiln")[-1].reasons), 1)

    def test_a_protected_seller_has_not_refused_and_never_supplies_stock(self):
        buy = self.buy("potter")
        rule = Reaction("Give up after one refusal.", (Experience("Buy fruit", "setback"),),
                        prefer=("company",))
        c = self.start(buy, replace(self.help, requires=(Experience("Buy fruit", "setback"),)),
                       temperament=replace(self.temper, reactions=(rule,)), review_after=1)
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertFalse(c.personality.memory("jun", "Buy fruit", "setback"))
        self.assertEqual(c.harvest.available("tray"), 3)
        self.assertEqual(self.replay(c).markets.balance("jun"), 8)

    def test_request_retires_only_its_own_goal_and_cannot_spam_player(self):
        buy = replace(self.buy(), target=2)
        request = replace(self.help, requires=(Experience(buy.aim, "success"),))
        c = self.start(buy, request, temperament=Temperament(("company", "craft")))
        result = c.background.run()
        self.assertEqual(result.due, ("review/kiln/2",))
        self.assertEqual(c.personality.progress("kiln")[buy.aim], 1)
        self.assertEqual(c.intervals.next_at("kiln"), 30)
        c.social.answer("activity/kiln/2", "potter", "decline")
        c.intervals.resolve(result.due[0], "Keep the wheel idle.")
        c = self.replay(c)
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertEqual(c.personality.progress("kiln")[buy.aim], 2)
        self.assertEqual([r.aim for r in c.personality.history("kiln")],
                         [buy.aim, request.aim, buy.aim])
        self.assertEqual(c.markets.balance("jun"), 4)
        self.assertEqual(len(c.known("potter")), 1)
        self.assertIsNone(self.replay(c).intervals.next_at("kiln"))

    def test_delayed_lead_can_prompt_late_inquiry_without_hidden_knowledge(self):
        c = self.c
        c.leads.offer("work", Opportunity("kiln", "Clan", "Shortage", "Find a hand",
                                         "Dust", "job"), closes=3, places=1)
        ask = Goal("Find work", "craft", (Investigate("work", "uncertain", "ask"),))
        warn = replace(self.help, requires=(Interest("work", intent="ask"),))
        self.start(ask, warn, review_after=1)
        c.tell("mei", "job", "Porter", "Hands wanted.")
        self.assertEqual(c.background.run(limit=1).reason, "limit")
        self.assertFalse(c.personality.history("kiln")[0].setbacks)
        c.tell("jun", "job", "Porter", "Hands wanted.")
        self.assertEqual(c.background.run().due, ("review/kiln/3",))
        self.assertEqual(c.leads.meetings("work")[0].state, "expired")
        self.assertEqual(c.leads.accepted("work"), frozenset())
        self.assertFalse(c.personality.memory("jun", "Find work", "setback"))
        self.assertEqual(len(self.replay(c).leads.choices("work", "jun")), 1)

    def test_same_instant_message_changes_eligibility_only_after_delivery(self):
        c = self.c
        c.tell("li", "job", "Master", "I need help")
        c.background.plan("messenger", Ambition("li", "kiln", "Pass the word",
                          (Relay("jun", "job", "Li"),)), first=10, reason="A summons")
        self.start(replace(self.help, requires=(Heard("job"),)))
        self.assertEqual(c.background.run().disputed, ("person/jun",))
        self.assertFalse(c.known("jun"))
        c.background.act("messenger", reason="Li reached the yard as Jun arrived.")
        result = c.background.run()
        self.assertEqual((result.reason, result.when), ("question", 5))
        self.assertEqual(c.personality.history("kiln")[0].aim, self.help.aim)
        self.assertEqual(self.replay(c).known("potter", "job"), ())

    def test_reacting_to_failure_requires_a_ruling_and_can_change_again(self):
        c = self.c
        c.progression.establish("jun", 1, basis="Keeps a steady pulse")
        c.progression.offer("one", "jun", "Quiet clay", course="jun", risk="Kiln burn")
        c.progression.answer("one", "jun", "accept")
        condition = Crossing("failure", course="jun")
        self.assertFalse(condition.evidence(c, "jun"))
        with self.assertRaises(ValueError):
            condition.validate(c, "mei")
        self.start(self.practice, self.help,
                   temperament=replace(self.temper, reactions=(Reaction(
                       "Ask for supervision after a failed crossing.", (condition,),
                       avoid=("craft",)),)))
        c.background.run(limit=1)
        self.assertEqual(c.personality.history("kiln")[0].aim, self.practice.aim)
        c.progression.resolve("one", "failure", Demonstration(
            "The rim cracked", "Kiln test", "uncertain"), changes="Lost focus")
        self.assertEqual(self.replay(c).personality.consider("kiln").aim, self.help.aim)
        c.progression.offer("two", "jun", "Quiet clay", course="jun", risk="Kiln burn")
        c.progression.answer("two", "jun", "accept")
        c.progression.resolve("two", "partial", Demonstration(
            "A slower turn", "Kiln test", "uncertain", "Slower breath"), changes="Kept rhythm")
        c.intervals.step()  # The prior bout already occupied the first window.
        self.assertEqual(c.personality.consider("kiln").aim, self.practice.aim)
        self.assertFalse(condition.evidence(c, "jun"))
        self.assertEqual(self.replay(c).progression.get("jun").rank, 1)

    def test_own_repetition_never_renews_the_age_of_a_report(self):
        c = self.c
        c.tell("jun", "flood", "Master", "High water")
        c.advance(4)
        c.scenes.say("first", "jun", "flood", "High water", source="Jun", to=("mei",))
        self.assertFalse(Heard("flood", within=3).evidence(c, "jun"))
        self.assertTrue(Heard("flood", within=0).evidence(c, "mei"))
        c.tell("jun", "flood", "Master", "Bridge safe")
        reports = c.scenes.received("jun", "flood")
        self.assertEqual([idx for idx, _ in reports], [0, 2])
        self.assertFalse(Heard("flood", statement="High water").evidence(c, "jun"))

    def test_revise_after_a_real_obstacle_preserves_named_progress(self):
        c = self.start(replace(self.practice, target=3), review_after=1)
        c.background.run(limit=1)
        c.training.block("jun", "Cracked wheel", cause="Cold")
        self.assertEqual(c.background.run().due, ("review/kiln/2",))
        changed = replace(self.practice, target=2)
        c.personality.revise("kiln", (changed,), reason="Return the wheel sooner.")
        self.assertEqual(c.personality.progress("kiln"), {self.practice.aim: 1})
        c.training.resolve("jun", "Cracked wheel", reason="Wheel repaired")
        c.intervals.resolve("review/kiln/2", "Resume work.")
        c = self.replay(c)
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertEqual(c.training.get("jun").spent, 10)
        self.assertEqual(self.replay(c).personality.progress("kiln"), {self.practice.aim: 2})

    def test_protection_and_unavailable_time_are_not_memories_of_failure(self):
        c = self.start(self.practice, review_after=1)
        c.people.set_state("jun", "dormant", reason="Asleep")
        self.assertEqual(c.background.run(limit=2).reason, "limit")
        c.people.set_state("jun", "active", reason="Awake")
        c.background.protect("jun")
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertEqual(c.training.get("jun").spent, 0)
        self.assertEqual(c.personality.memory("jun", self.practice.aim, "setback"), ())
        self.assertFalse(any(r.evidence or r.aim for r in self.replay(c).personality.history("kiln")))
        with self.assertRaises(ValueError):
            c.personality.set("potter", self.temper, reason="Take over")
        with self.assertRaises(ValueError):
            c.personality.set("jun", self.temper, reason="Take over")

    def test_split_run_exact_across_a_reload(self):
        c = self.start(self.practice)
        original = c.dumps()
        single = c.background.run()
        split = Chronicle.loads(original)
        split.background.run(limit=2)
        split = self.replay(split)
        split.background.run()
        self.assertEqual(split.dumps(), c.dumps())
        self.assertEqual(single.when, Fraction(30))
        self.assertEqual([e.when for e in c.personality.history("kiln")], [5, 10, 15, 20, 25, 30])

    def test_personal_changes_are_private_and_transferable(self):
        c = bell_paper()
        view = c.scenes.resume()
        c.personality.set("bo", self.temper, reason="Bo wants to learn.")
        self.assertEqual(c.scenes.resume(), view)
        with TemporaryDirectory() as tmp:
            archive = Archive(Path(tmp) / "world.db", "Stakes", rules="Scale IX")
            point = archive.start(c, handover="Wait for the keeper.")
            rules = Path(__file__).resolve().parents[1] / "rules"
            book = Path(tmp) / "book"
            archive.transfer_book(point, book, rules_dir=rules)
            self.assertEqual(open_book(book, rules_dir=rules), point)
        self.assertEqual(json.loads(c.dumps())["format"], "lw-28")

    def test_invalid_bindings_and_revisions_leave_live_ledger_untouched(self):
        c = self.start(self.practice)
        before = c.dumps()
        for invalid in (
            lambda: c.personality.set("jun", Temperament(("unknown",)), reason="Drop active work"),
            lambda: c.background.revise("kiln", Ambition("jun", "kiln", "Bypass",
                                        self.practice.options), reason="Bypass"),
            lambda: c.personality.revise("kiln", (self.practice, self.practice), reason="Duplicate"),
            lambda: c.personality.revise("kiln", (replace(self.practice, motive="new"),), reason="New"),
            lambda: c.personality.revise("kiln", (replace(self.practice, options=(
                Rehearse("mei", "Use someone else's time", 5),)),), reason="Wrong actor"),
            lambda: c.personality.set("jun", replace(self.temper, reactions=(Reaction(
                "Self judgement", (View("jun", "trust", "yes"),), prefer=("craft",)),)), reason="Loop"),
            lambda: Temperament(("craft", "craft")),
            lambda: Reaction("Contradiction", (Heard("ice"),), ("craft",), ("craft",)),
            lambda: Goal("Aim", "craft", self.practice.options, requires=(object(),)),
            lambda: Crossing("instant mastery"),
            lambda: Experience("Hold the rim", "success", True),
        ):
            with self.assertRaises(ValueError):
                invalid()
            self.assertEqual(c.dumps(), before)

    def test_replay_cannot_relabel_a_private_motive_or_manufacture_evidence(self):
        raw = bell_paper().dumps()
        for case in ("aim", "reasons", "evidence", "kind", "condition", "version"):
            data = json.loads(raw)
            event = next(e for e in data["events"] if e[:3] == ["background", "act", "min"])
            if case == "aim":
                event[4]["reflection"]["aim"] = "Open the gate"
            elif case in ("reasons", "evidence"):
                event[4]["reflection"][case].append("Heard the keeper say yes")
            elif case == "kind":
                next(e for e in data["events"] if e[0] == "news")[0] = "background"
            elif case == "condition":
                profile = next(e for e in data["events"] if e[:2] == ["personality", "set"])
                profile[3]["reactions"][0]["when"][0][0] = "ReadGMNotes"
            else:
                data["format"] = "lw-27"
            with self.subTest(case=case), self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))

    def test_work_in_an_earlier_plan_can_awaken_a_later_aim(self):
        c = self.start(replace(self.practice, target=1))
        c.personality.pursue("evening", "jun", "kiln", (
            replace(self.help, requires=(Experience(self.practice.aim, "success"),)),
        ), first=20, reason="Ask for help after the solo test.")
        self.assertIsNone(c.personality.consider("evening").aim)
        c.background.run(limit=1)
        c = self.replay(c)
        self.assertIsNone(c.intervals.next_at("kiln"))
        self.assertEqual(c.personality.consider("evening").aim, self.help.aim)
        self.assertEqual(c.background.run().due, ("review/evening/1",))
        self.assertEqual(c.personality.memory("jun", self.practice.aim, "success"),
                         ("activity/kiln/1",))
        self.assertFalse(c.social.agreed("activity/evening/1"))

    def test_new_terms_after_a_decline_need_fresh_assent(self):
        c = self.start(self.help, self.practice, temperament=Temperament(("company", "craft")))
        self.assertEqual(c.background.run().due, ("review/kiln/1",))
        c.social.answer("activity/kiln/1", "potter", "decline")
        c.intervals.resolve("review/kiln/1", "The potter keeps working.")
        self.assertEqual(c.background.run(limit=1).decisions[0].choice.action,
                         self.practice.options[0])
        amended = replace(self.help, options=(replace(self.help.options[0],
                           words="Could you watch the rim instead?"),))
        c.personality.revise("kiln", (amended, self.practice), reason="Ask only for advice.")
        self.assertEqual(c.background.run().due, ("review/kiln/3",))
        c = self.replay(c)
        self.assertEqual(c.social.answers("activity/kiln/1")[-1].decision, "decline")
        self.assertEqual([a.person for a in c.social.answers("activity/kiln/3")], ["jun"])
        self.assertFalse(c.social.agreed("activity/kiln/3"))
