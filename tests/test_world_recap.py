"""The keeper can reconstruct a season. A witness sees only what reached them."""

from dataclasses import replace
from fractions import Fraction
import unittest

from living_wuxia import Body, Chronicle, Institution, Person, Place, Route, Vein
from living_wuxia.background import Ambition, CheckPassage, Invite, Rehearse, SetDraw
from living_wuxia.bell_paper import bell_paper
from living_wuxia.cinder_bell import cinder_bell
from living_wuxia.moth_rice import moth_rice
from living_wuxia.rain_lock import rain_lock
from living_wuxia.simulation import After
from living_wuxia.thunder_orchard import thunder_orchard


def school():
    c = Chronicle()
    c.add_world("river", reading=100)
    c.add_world("cloud", 2)
    c.atlas.add_place("pier", Place("river", "Muddy landing"))
    c.atlas.add_place("peak", Place("cloud", "Crest of winter"))
    for who in ("pc", "su", "lan", "mei"):
        place = "peak" if who == "mei" else "pier"
        c.people.add_person(who, Person(who), Body("Human", senses=("hearing",)), place=place)
        c.training.begin(who, who, "Learn the winter step.")
    c.intervals.begin("watch", "pc", 120, activity="Wait for a boat.",
                      limits="Stay on shore.", interrupt_for="Someone calls.")
    return c


def drill(c, key, who, at, **kwargs):
    goal = Ambition(who, c.atlas.position(who), "Cross the steps", (Rehearse(who, "Leap", 1),))
    c.background.plan(key, goal, first=at, reason="Evening practice", **kwargs)
    return goal


class RecapTests(unittest.TestCase):
    def test_same_instant_with_explicit_precedence_replays_in_execution_order(self):
        c = school()
        drill(c, "a", "su", 102)
        drill(c, "z", "lan", 102)
        c.intervals.step()
        before = c.recap.mark()
        c.background.act("z", reason="First place in the drawing of lots.")
        first = c.recap.mark()
        c.background.run(limit=1)
        after = c.recap.mark()
        for book in (c, Chronicle.loads(c.dumps())):
            self.assertEqual([e.decision.key for e in book.recap.keeper(2, until=2).entries],
                             ["z", "a"])
            self.assertEqual([e.decision.key for e in book.recap.keeper(before, until=first).entries],
                             ["z"])
            self.assertEqual([e.decision.key for e in book.recap.keeper(first, until=after).entries],
                             ["a"])
            self.assertFalse(book.recap.keeper(after).entries)

    def test_reading_never_resolves_a_tie_or_selects_a_winner(self):
        c = school()
        drill(c, "one", "su", 102)
        drill(c, "two", "su", 102)
        stop = c.background.run()
        self.assertEqual(stop.reason, "conflict")
        raw = c.dumps()
        self.assertFalse(c.recap.keeper().entries)
        self.assertFalse(c.recap.observer("pc"))
        self.assertEqual(stop, c.background.run())
        self.assertEqual(c.dumps(), raw)

    def test_exact_numeric_bounds_and_unchanged_local_clocks(self):
        c = school()
        drill(c, "quick", "mei", 3, period=2, through=7)
        drill(c, "slow", "su", 103)
        c.background.run()
        view = c.recap.keeper(Fraction(5, 2), until=Fraction(7, 2))
        self.assertEqual((view.start, view.end), (Fraction(5, 2), Fraction(7, 2)))
        self.assertEqual([(r.world, r.decision.local) for r in view.entries],
                         [("cloud", 5), ("river", 103), ("cloud", 7)])
        self.assertEqual(c.recap.keeper(place="peak").groups[0].attempts, 3)
        self.assertEqual(c.recap.keeper(participant="su").groups[0].attempts, 1)
        self.assertEqual(c.now, 20)

    def test_a_long_repeating_plan_counts_only_new_credit_without_losing_history(self):
        c = school()
        drill(c, "turn", "su", 101, period=1, through=120)
        c.background.run(limit=6)
        cut = c.recap.mark()
        self.assertEqual(c.recap.keeper().groups[0].credits, 6)
        c.background.run()
        more = c.recap.keeper(cut)
        group, = more.by_system()["cultivation"]
        self.assertEqual((group.attempts, group.actions, group.credits), (14, 14, 14))
        self.assertEqual((group.first, group.last), (7, 20))
        self.assertEqual(tuple(e.decision for e in more.entries), c.background.history("turn")[6:])
        self.assertEqual(c.recap.keeper(cut), Chronicle.loads(c.dumps()).recap.keeper(cut))

    def test_follow_up_cites_the_decision_without_mechanically_informing_any_listener(self):
        c = school()
        drill(c, "earlier", "su", 102)
        second = Ambition("su", "pier", "Repeat", (Rehearse("su", "Another pass", 1),))
        c.simulation.follow("next", After("earlier"), second, delay=2, reason="Try the step again.")
        c.background.run()
        original, reaction = c.recap.keeper().entries
        self.assertEqual(original.causes, ())
        self.assertEqual(reaction.causes, (original.decision.event,))
        self.assertEqual(reaction.decision.when, 4)
        self.assertFalse(c.recap.observer("pc"))
        self.assertEqual(Chronicle.loads(c.dumps()).recap.keeper(), c.recap.keeper())

    def test_revision_changes_neither_old_aim_nor_historical_contact(self):
        c = school()
        goal = drill(c, "bell", "su", 102, period=2, through=104)
        c.background.run(limit=1)
        c.background.revise("bell", replace(goal, aim="Ask for help",
                            options=(Invite("pc", "bell", "May I borrow it?", "Su"),)),
                            reason="The gong is broken.")
        c.background.run()
        report = c.recap.keeper()
        self.assertEqual([e.aim for e in report.entries], ["Cross the steps", "Ask for help"])
        self.assertEqual([g.revision for g in report.groups], [1, 2])
        self.assertEqual([g.credits for g in report.groups], [1, 1])
        self.assertEqual(c.recap.keeper(participant="pc").entries, (report.entries[-1],))

    def test_personal_aims_follow_the_choice_made_at_the_time(self):
        for trusted in (True, False):
            c = bell_paper(trusts_runner=trusted)
            decisions = [r for r in c.recap.keeper().entries if r.decision.key == "min"]
            self.assertEqual([row.aim for row in decisions],
                             [r.aim for r in c.personality.history("min")])
            self.assertEqual(decisions[-1].aim, "Call out the rope crew." if trusted
                             else "Ask for a timed run.")

    def test_unselected_contacts_and_blocked_actions_never_count_as_encounters(self):
        c = school()
        c.background.plan("choice", Ambition("su", "pier", "Train first", (
            Rehearse("su", "Leap", 1), Invite("pc", "steps", "Watch?", "Su"))),
            first=103, reason="The boat is late.")
        drill(c, "other", "lan", 102)
        c.background.protect("lan")
        c.background.run()
        self.assertFalse(c.recap.keeper(participant="pc").entries)
        item, = c.recap.keeper(participant="lan").groups
        self.assertEqual((item.attempts, item.actions, item.credits), (1, 0, 0))
        self.assertFalse(c.recap.observer("pc"))

    def test_manual_resolution_of_a_missed_date_does_not_shift_a_decision(self):
        c = school()
        drill(c, "practice", "su", 102, period=3, through=105)
        c.intervals.step()
        c.intervals.resolve("practice", "The school is still shut.")
        c.background.run()
        result, = c.recap.keeper().entries
        self.assertEqual(result.decision.event, "activity/practice/2")
        self.assertEqual(Chronicle.loads(c.dumps()).recap.keeper().entries, (result,))

    def test_open_review_is_historical_even_after_a_same_minute_reply(self):
        c = moth_rice()
        raw = c.dumps()
        waiting = c.recap.mark()
        report = c.recap.keeper()
        self.assertEqual(report.pending, ("review/ferry/3",))
        self.assertEqual(set(report.by_system()), {"commerce", "society", "cultivation"})
        ask, = c.recap.keeper(participant="miller").groups
        self.assertEqual((ask.actions, ask.credits, ask.reviews), (1, 0, 1))
        self.assertEqual(len(c.recap.keeper(participant="dou").entries), 2)
        self.assertEqual(c.dumps(), raw)
        c.intervals.resolve("review/ferry/3", "The seed stays here.")
        self.assertFalse(c.recap.keeper().pending)
        self.assertEqual(report, c.recap.keeper(until=waiting))
        self.assertEqual(report, Chronicle.loads(c.dumps()).recap.keeper(until=waiting))

    def test_an_observer_sees_only_incoming_receipts_including_corrections(self):
        c = school()
        c.establish("treasure", "The buried retort lies below the inn.")
        c.tell("su", "treasure", "Watcher", "Under the inn")
        c.tell("pc", "rumour", "Su", "The jar is white.")
        start = c.recap.mark("pc")
        c.scenes.say("ask", "pc", "rumour", "Is it yours?", source="You", to=("su",))
        c.scenes.say("no", "su", "answer", "No.", source="Su", to=("pc",), about=("rumour",))
        end = c.recap.mark("pc")
        c.tell("pc", "rumour", "Lan", "The jar is blue.")
        raw = c.dumps()
        for session in (c, Chronicle.loads(raw)):
            self.assertEqual([x.statement for x in session.recap.observer("pc", start, until=end)],
                             ["No."])
            self.assertEqual([x.statement for x in session.recap.observer("pc", 0, until=0)],
                             ["The jar is white.", "No.", "The jar is blue."])
            self.assertEqual([x.statement for x in session.recap.observer("pc", end)],
                             ["The jar is blue."])
            self.assertFalse(session.recap.observer("mei"))
            self.assertEqual(session.dumps(), raw)

    def test_life_events_and_environmental_changes_do_not_create_receipts(self):
        c = rain_lock()
        birth = c.recap.keeper(participant="fei", until=0).entries[0]
        self.assertEqual(birth.decision.key, "birth")
        self.assertIsNone(birth.owner)
        self.assertIn("bo", birth.participants)
        self.assertEqual(birth.system, "families")
        self.assertEqual([a.subject for a in c.recap.observer("keeper")], ["ferry"])
        c = thunder_orchard(fifth=True)
        rows = c.recap.keeper(place="grove", system="ecology").entries
        self.assertTrue(any(e.owner is None and e.decision.key == "buds" for e in rows))
        self.assertIn("flight", [e.decision.key for e in rows])
        self.assertEqual([a.subject for a in c.recap.observer("keeper")], ["bells"])

    def test_water_and_observation_have_distinct_private_receipts(self):
        c = school()
        c.atlas.add_place("ford", Place("river", "Eastern Ford"))
        c.atlas.add_route("river", Route("pier", "ford", duration=3, description="Shoals"))
        c.atlas.add_vein("bank", "pier", Vein(2, 2, 1, 1))
        valve = SetDraw("bank", "food", 1, institution="guild")
        c.institutions.found("guild", Institution(
            "Guild", "Trade", "pier", "Shipping", "Fees", "Neighbours", "One vote"),
            founder="su", reason="Won the election.", powers=(valve.office,))
        check = CheckPassage("river", "road", "Steersman", sense="hearing")
        for key, actor, action in (("draw", "su", valve), ("listen", "lan", check)):
            c.background.plan(key, Ambition(actor, "pier", key, (action,)), first=103,
                              reason="Watch the river.")
        c.background.run()
        c = Chronicle.loads(c.dumps())
        self.assertEqual(set(c.recap.keeper().by_system()), {"water", "observation"})
        self.assertEqual([r.subject for r in c.recap.observer("su")], [valve.office])
        self.assertEqual([r.subject for r in c.recap.observer("lan")], ["road"])
        self.assertFalse(c.recap.observer("pc"))

    def test_scout_names_the_recruit_actually_approached(self):
        c = cinder_bell()
        record, = c.recap.keeper(participant="rou", until=3).entries
        self.assertEqual(record.decision.key, "find-sword")
        self.assertEqual(record.participants, ("lan", "rou"))

    def test_settled_sale_is_visible_to_keeper_under_its_actual_seller(self):
        sold = thunder_orchard()
        self.assertIn("buy", [r.decision.key for r in sold.recap.keeper(participant="lu").entries])
        missed = thunder_orchard(fifth=True)
        self.assertNotIn("buy", [r.decision.key for r in missed.recap.keeper(participant="lu").entries])

    def test_mismatched_marks_and_impossible_windows_raise_without_mutation(self):
        c = school()
        early = c.recap.mark()
        c.tell("pc", "bell", "Su", "Ring it")
        personal = c.recap.mark("pc")
        late = c.recap.mark()
        raw = c.dumps()
        for call in (lambda: c.recap.keeper(personal), lambda: c.recap.observer("su", personal),
                     lambda: c.recap.observer("pc", late), lambda: c.recap.keeper(late, until=early),
                     lambda: c.recap.keeper(-1), lambda: c.recap.keeper(until=1),
                     lambda: c.recap.observer("pc", True), lambda: c.recap.keeper(0.5),
                     lambda: c.recap.keeper(replace(late, position=10**6))):
            with self.assertRaises((TypeError, ValueError)):
                call()
        self.assertEqual(c.dumps(), raw)
