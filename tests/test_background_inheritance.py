"""An opportunity to read can be scarce. A reader's memories are their own."""

from dataclasses import replace
import json
import unittest

from living_wuxia import Body, Chronicle, Injury, Legacy, Listing, Opportunity, Person, Place, Routine
from living_wuxia.background import Ambition
from living_wuxia.background_inheritance import Interpret, Study
from living_wuxia.last_print import last_print, sell
from living_wuxia.personality import Goal, Temperament


class InheritanceTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky", 2, reading=100)
        for place in ("pool", "inn"):
            c.atlas.add_place(place, Place("sky", place.title()))
        self.body = Body("Human", senses=("sight", "touch"))
        for who in ("fei", "su", "lan", "player"):
            c.people.add_person(who, Person(who.title()), self.body, place="pool")
        self.scroll = Legacy("Rain script", "Grandmother Su", "Turn mist into writing",
                             "Keep the ferry open", "A boatman", "Follow a current",
                             "One tide washes the names away", ("names", "route"))
        c.legacies.preserve("rain", self.scroll, place="pool", uses=1)
        self.see = Study("rain", "names", "sight", "A blue stroke curls upstream.", 6)
        self.gloss = Interpret("rain", "names", self.see.observation, "Begin at low tide", 4)

    def allow(self, person="fei", key="rain", by=None, granted=True):
        self.c.legacies.access(key, person, "names", by=by, granted=granted, reason="A test")

    def plan(self, key, when, action, actor="fei", place="pool"):
        self.c.background.plan(key, Ambition(actor, place, key, (action,)), first=100 + when,
                               reason="Observe the ferry marks")

    def start(self):
        self.c.intervals.begin("wait", "player", 160, activity="Fold paper boats",
                               limits="Stay by the water", interrupt_for="A visitor")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def rejected(self, action, actor="fei", place="pool"):
        before = self.c.dumps()
        with self.assertRaises(ValueError):
            action.apply(self.c, actor, place, "try", "A careful examination")
        self.assertEqual(self.c.dumps(), before)

    def test_impression_before_understanding_and_no_automatic_mastery(self):
        self.allow()
        c = self.c
        c.progression.establish("fei", 2, basis="Open return")
        self.plan("read", 6, self.see)
        self.plan("ponder", 10, self.gloss)
        self.start()
        c.background.run(limit=1)
        self.assertFalse(c.legacies.understood("rain", "fei"))
        self.assertEqual(c.legacies.remaining("rain"), 0)
        self.assertEqual([a.statement for a in c.known("fei")], [self.see.observation])
        self.assertFalse(c.known("su") or c.known("player"))
        self.assertTrue(c.calendar.busy("fei", "sky", 100, 106))
        c.legacies.lose("rain", "names", reason="High tide")
        self.allow(granted=False)
        c = self.replay()
        c.background.run()
        self.assertEqual(c.legacies.understood("rain", "fei"), {"names"})
        self.assertEqual(c.legacies.glosses("rain", "fei")[0].meaning, self.gloss.meaning)
        self.assertEqual(c.progression.get("fei").rank, 2)
        self.assertEqual(len(self.replay().known("fei")), 1)

    def test_competing_for_the_last_reading_across_different_parts(self):
        c = self.c
        self.allow()
        c.legacies.access("rain", "su", "route", granted=True, reason="A second boatman")
        self.plan("names", 8, self.see)
        self.plan("banks", 8, replace(self.see, part="route", observation="A sandbank"), "su")
        self.start()
        batch = c.background.run()
        self.assertEqual(batch.reason, "conflict")
        self.assertIn("legacy/rain", batch.disputed)
        self.assertEqual(c.legacies.remaining("rain"), 1)
        c = self.replay()
        c.background.act("banks", reason="Su arrived first")
        c.background.run()
        self.assertFalse(c.known("fei"))
        self.assertFalse(c.calendar.busy("fei", "sky", 100, 110))
        self.assertEqual(self.replay().known("su")[0].statement, "A sandbank")

    def test_repeated_plan_cannot_drain_every_copy_of_the_same_impression(self):
        c = self.c
        c.legacies.preserve("paper", self.scroll, place="pool", uses=3)
        self.allow(key="paper")
        c.background.plan("reread", Ambition("fei", "pool", "Remember the names",
                          (replace(self.see, legacy="paper"),)), first=106, period=8,
                          through=130, reason="Test each wave")
        self.start()
        c.background.run()
        self.assertEqual(c.legacies.remaining("paper"), 2)
        self.assertEqual(len(self.replay().legacies.glimpses("paper", "fei")), 1)

    def test_access_body_condition_and_survival_of_the_original(self):
        c = self.c
        c.advance(5)
        self.rejected(self.see)
        self.allow()
        self.rejected(self.see)
        c.advance(3)
        self.rejected(replace(self.see, sense="hearing"))
        self.rejected(replace(self.see, part="route"))
        c.people.change_form("fei", Body("Bat", senses=("hearing",)), reason="At dusk")
        c.advance(3)
        self.rejected(self.see)
        c.people.change_form("fei", self.body, reason="At dawn")
        self.rejected(self.see)
        c.advance(3)
        c.endurance.injure("fei", "dust", Injury("Eye", "Red", "Wind", "Blurred vision",
                           "A scar", "Rinse", "Read a line", blocked=("sight",)), evidence="Dust")
        self.rejected(self.see)
        c.endurance.reassess("fei", "dust", None, evidence="Clear eyes")
        c.legacies.lose("rain", "names", reason="The river rises")
        self.rejected(self.see)
        self.assertEqual(self.replay().legacies.remaining("rain"), 1)

    def test_consent_must_cover_the_whole_sitting_in_local_time(self):
        c = self.c
        c.social.propose("tide", "lan", ("fei", "lan"), "Trade a lift for a look")
        c.legacies.preserve("reed", self.scroll, place="pool", agreement="tide", uses=1)
        self.allow(key="reed")
        watch = replace(self.see, legacy="reed")
        c.social.answer("tide", "fei", "accept")
        c.advance(3)
        self.rejected(watch)
        c.social.answer("tide", "lan", "accept")
        c.advance(2)
        c.social.answer("tide", "fei", "withdraw")
        self.rejected(watch)
        c.social.answer("tide", "fei", "accept")
        c.advance(2)
        c.change_rate("sky", 1, "Slack tide")
        c.advance(1)
        self.rejected(watch)
        c.advance(1)
        watch.apply(c, "fei", "pool", "read", "The tide turns")
        self.assertEqual(self.replay().legacies.remaining("reed"), 0)

    def test_a_dormant_or_absent_reader_cannot_claim_the_previous_minutes(self):
        c = self.c
        self.allow()
        c.advance(5)
        c.people.set_state("fei", "dormant", reason="Sleep")
        c.advance(5)
        c.people.set_state("fei", "active", reason="Wake")
        self.rejected(self.see)
        c.atlas.locate("fei", "inn", reason="Lunch")
        c.advance(6)
        c.atlas.locate("fei", "pool", reason="Return")
        self.rejected(self.see)
        c.advance(3)
        self.see.apply(c, "fei", "pool", "read", "Full sitting")
        self.assertEqual(self.replay().legacies.remaining("rain"), 0)

    def test_a_future_opportunity_does_not_grant_a_place_or_disclose_the_source(self):
        c = self.c
        self.allow()
        c.adventures.seed("boat", Opportunity("pool", "Ferryman", "Rain", "A viewing",
                                               "One seat", "ticket"), at=120, duration=10, places=1)
        gated = replace(self.see, lead="boat")
        self.plan("read", 8, gated)
        self.allow("su")
        self.plan("look", 8, gated, "su")
        self.assertFalse(gated.prompt(c, "fei"))
        self.assertIsNone(c.background.preview("read").action)
        self.start()
        self.assertEqual(c.background.run(limit=2).reason, "limit")
        self.assertEqual(c.adventures.state("boat"), "latent")
        self.assertFalse(c.known("fei"))
        self.assertEqual(self.replay().legacies.remaining("rain"), 1)

    def test_accepted_place_cannot_be_substituted_by_a_rumour_or_another_person(self):
        c = self.c
        c.leads.offer("boat", Opportunity("pool", "Ferryman", "Rain", "A viewing",
                                          "One seat", "ticket"), places=1)
        self.allow()
        self.allow("su")
        c.tell("fei", "ticket", "Lan", "It is yours")
        see = replace(self.see, lead="boat")
        c.advance(3)
        self.rejected(see)
        c.leads.encounter("boat", "su", approach="Line up", outcome="A seat", accepted=True)
        self.rejected(see, "su")
        c.advance(3)
        self.rejected(see)
        see.apply(c, "su", "pool", "view", "Su takes the boat")
        self.assertEqual(self.replay().known("su")[0].statement, self.see.observation)

    def test_a_living_source_must_agree_have_time_and_be_free_of_player_control(self):
        c = self.c
        c.legacies.preserve("song", self.scroll, place="pool", instructor="lan")
        lesson = replace(self.see, legacy="song", tutor="lan")
        self.allow(key="song", by="su")
        c.advance(3)
        self.rejected(lesson)
        self.allow(key="song", by="lan")
        c.calendar.add("boat", Routine("sky", "Untie a boat", 108, 3, participants=("lan",)))
        self.plan("busy", 12, lesson)
        self.plan("free", 18, lesson)
        self.start()
        c.background.run()
        self.assertIsNone(c.background.history("busy")[0].choice.action)
        self.assertTrue(c.calendar.busy("lan", "sky", 112, 118))
        self.assertTrue(c.calendar.busy("fei", "sky", 112, 118))
        c.background.protect("lan")
        self.rejected(replace(lesson, observation="A second curl"))
        self.assertEqual(len(self.replay().legacies.glimpses("song", "fei")), 1)

    def test_no_false_personal_setback_when_tutor_is_the_player(self):
        c = self.c
        c.legacies.preserve("song", self.scroll, place="pool", instructor="player")
        self.allow(key="song", by="player")
        lesson = replace(self.see, legacy="song", tutor="player")
        c.personality.set("fei", Temperament(("learn",)), reason="Needs a new route")
        c.personality.pursue("pupil", "fei", "pool", (
            Goal("Study", "learn", (lesson,)),), first=110, reason="Take a lesson")
        self.start()
        c.background.run()
        self.assertFalse(c.personality.history("pupil")[0].setbacks)
        self.assertFalse(c.calendar.busy("player", "sky", 100, 120))
        self.assertFalse(self.replay().known("fei"))

    def test_custody_changes_who_can_supply_the_physical_original(self):
        c = self.c = last_print()
        read = Study("ink", "margin", "touch", "Paper rough at the fold", 4)
        c.advance(4)
        self.rejected(read, "buyer", "shop")
        self.assertFalse(replace(read, tutor="lin").blocked(c, "buyer", "shop", ()))
        sell(c)
        self.rejected(replace(read, tutor="lin"), "buyer", "shop")
        self.rejected(read, "buyer", "shop")
        c.advance(4)
        read.apply(c, "buyer", "shop", "read", "Examine the leaf")
        self.assertEqual(self.replay().markets.ware("leaf").holder, "buyer")

    def test_loan_consignment_and_return_each_begin_new_custody_on_replay(self):
        c = self.c = last_print()
        self.assertEqual(c.markets.custody_since("leaf"), 0)
        c.advance(3)
        c.markets.consign("leaf", Listing("finder", 1, 0, "Offer the proof"))
        self.assertEqual(c.markets.custody_since("leaf"), 3)
        c.advance(2)
        c.markets.unsold("leaf", "lin", "No takers")
        self.assertEqual(c.markets.custody_since("leaf"), 5)
        c.advance(1)
        c.keeping.entrust("leaf", "lin", "buyer", terms="Take it out on the steps")
        self.assertEqual(c.markets.custody_since("leaf"), 6)
        c.advance(2)
        c.keeping.restore("leaf", "buyer", "lin", evidence="The same stain")
        self.assertEqual(self.replay().markets.custody_since("leaf"), 8)

    def test_a_carried_original_begins_its_next_sitting_at_the_new_site(self):
        for loan in (False, True):
            c = self.c = last_print()
            if loan:
                c.keeping.entrust("leaf", "lin", "buyer", terms="Take it to the quay")
            else:
                sell(c)
            leg = c.atlas.plan("shop", "quay", actor="buyer").legs[0]
            if loan:
                c.keeping.travel("buyer", leg, ("leaf",), reason="Walk to the quay")
            else:
                c.atlas.travel("buyer", leg)
                c.markets.carry("leaf", "buyer", "In the book satchel")
            self.assertEqual(self.replay().markets.custody_since("leaf"), c.now)
            self.rejected(Study("ink", "margin", "sight", "Two dots", 3), "buyer", "quay")

    def test_meaning_is_personal_revisable_and_retractable_after_departure(self):
        c = self.c
        self.allow()
        c.advance(3)
        self.see.apply(c, "fei", "pool", "read", "Look across the river")
        c.tell("su", "rain", "Fei", self.see.observation)
        c.atlas.locate("fei", "inn", reason="A night ashore")
        c.advance(2)
        self.rejected(self.gloss, "su")
        self.rejected(replace(self.gloss, observation="A curl"), place="inn")
        self.gloss.apply(c, "fei", "inn", "guess", "Compare the ink")
        reverse = replace(self.gloss, previous=self.gloss.meaning, meaning="Begin at high tide")
        self.rejected(reverse, place="inn")
        c.advance(2)
        reverse.apply(c, "fei", "inn", "reverse", "Compare with the tide tables")
        c.advance(2)
        retract = replace(self.gloss, previous=reverse.meaning, meaning="")
        retract.apply(c, "fei", "inn", "retract", "The tide tables were upside down")
        c.advance(2)
        self.rejected(self.gloss, place="inn")
        self.assertFalse(self.replay().legacies.understood("rain", "fei"))
        self.assertEqual(len(c.legacies.glosses("rain", "fei")), 3)

    def test_corrupted_interval_and_source_costs_cannot_replay(self):
        self.allow()
        self.plan("read", 8, self.see)
        self.start()
        self.c.background.run()
        raw = self.c.dumps()
        for family in ("legacy", "routine"):
            data = json.loads(raw)
            event = next(e for e in data["events"] if e[1:3] == ["act", "read"])
            event[-1].remove(next(e for e in event[-1] if e[0] == family))
            with self.subTest(family=family), self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
