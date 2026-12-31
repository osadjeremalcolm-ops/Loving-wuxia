"""A speaker, an observer, the keeper and a reader of a panel can know different things."""

import json
import unittest

from living_wuxia import Body, Chronicle, Clause, Person, Place, Turning
from living_wuxia.crooked_hinge import bargain, crooked_hinge, fit
from living_wuxia.oven_snow import HAND, QUESTION, ROOM, oven_snow, reply
from living_wuxia.paper_wake import ask_again, name_it, paper_wake
from living_wuxia.pickle_lots import pickle_lots, tease, voice
from living_wuxia.two_edges import examine, two_edges


class SceneTests(unittest.TestCase):
    def unchanged(self, c, action, *args, **kwargs):
        before = c.dumps()
        with self.assertRaises((KeyError, TypeError, ValueError)):
            action(*args, **kwargs)
        self.assertEqual(c.dumps(), before)

    def replay(self, c):
        raw = c.dumps()
        other = Chronicle.loads(raw)
        self.assertEqual(raw, other.dumps())
        return other

    def test_the_exact_minute_and_fingers_survive_purse_checks(self):
        c = self.replay(oven_snow())
        raw = c.dumps()
        for _ in range(3):
            self.assertEqual(c.scenes.inspect(purse=True), "17:10  ◇  17 coppers")
            self.assertEqual(c.scenes.resume().last.statement, QUESTION)
            self.assertIn("red coat", c.scenes.inspect(topic="visitor"))
            self.assertNotIn("brown", c.scenes.inspect(topic="visitor"))
            self.assertNotIn("whale", c.scenes.inspect(topic="drawing"))
            self.assertEqual(c.letters.carrier("charcoal"), "nan")
            self.assertEqual(c.people.mind("nan").attachment("nan").hold, HAND)
            self.assertFalse(c.directions.outstanding("guest"))
            self.assertFalse(c.letters.deliveries("charcoal"))
        self.assertEqual(c.reading("market"), 1030)
        self.assertEqual(len(c.markets.entries("guest")), 2)
        self.assertEqual(c.dumps(), raw)

    def test_the_neighbour_did_not_identify_anyone(self):
        c = oven_snow()
        a, b = c.scenes.recall("guest", "visitor")
        self.assertEqual((a.received, b.received), (15, 25))
        self.assertEqual(c.scenes.recall("guest", "visitor", source="Aunt Nine"), (b,))
        self.assertFalse(c.scenes.recall("nan", "coat"))
        self.assertEqual(c.known("porter")[0].statement, "Yao")
        self.assertEqual(len(c.known("porter")), 1)
        self.assertFalse(c.scenes.recall("porter", "sketch"))
        self.assertFalse(c.scenes.recall("baker", "supper"))
        self.assertFalse(c.scenes.recall("little", "sketch"))

    def test_a_request_moves_the_paper_and_leaves_it_folded(self):
        c = oven_snow()
        now = reply(c, under_box=True)
        self.assertEqual(now.local, 1030)
        self.assertEqual(now.last.source, "Nan")
        self.assertEqual(c.letters.carrier("charcoal"), "guest")
        self.assertFalse(c.letters.deliveries("charcoal"))
        self.assertFalse(c.known("guest", "drawing"))
        self.assertEqual(c.markets.balance("guest"), 17)
        self.assertIsNone(c.people.mind("nan").attachment("nan").hold)
        self.assertEqual(c.letters.edition("charcoal").author, "visitor")
        self.assertEqual(self.replay(c).scenes.resume(), now)
        self.unchanged(c, reply, c, under_box=False)

    def test_paper_and_news_can_move_in_different_directions(self):
        c = oven_snow()
        stop = reply(c, under_box=False)
        self.assertEqual(stop.local, 1032)
        self.assertEqual(stop.company, ())
        self.assertEqual(c.atlas.position("nan"), "oven")
        self.assertEqual(c.letters.carrier("charcoal"), "baker")
        self.assertFalse(c.letters.deliveries("charcoal"))
        self.assertIn("Chestnut Court", c.scenes.recall("nan", "visitor")[-1].statement)
        self.assertNotIn("Chestnut Court", c.scenes.inspect(topic="visitor"))
        self.assertFalse(c.known("porter", "visitor"))
        self.replay(c)

    def test_other_news_does_not_displace_the_actual_answer(self):
        c = oven_snow()
        c.tell("guest", "cake", "A child", "I like mine with sesame.")
        c.scenes.pause("guest", "Waiting", location=ROOM, last="sketch")
        self.assertEqual(reply(c, under_box=True).last.source, "Nan")

    def test_failed_meeting_costs_no_minutes_or_answer(self):
        for who in ("baker", "nan", "guest"):
            c = oven_snow()
            if who == "guest":
                c.people.attend(who, ())
            else:
                c.people.change_form(who, Body("Human", senses=("sight",)), reason="Earmuffs")
            c.scenes.pause("guest", "Waiting", location=ROOM, last="sketch")
            self.unchanged(c, reply, c, under_box=False)
            self.assertFalse(c.directions.outstanding("guest"))

    def test_stale_view_or_different_player_cannot_resume(self):
        c = oven_snow()
        self.unchanged(c, c.scenes.resume, "nan")
        c.advance(1)
        self.unchanged(c, c.scenes.resume)
        self.assertEqual(c.scenes.history("guest")[0].clock, "17:10")
        self.unchanged(c, c.scenes.pause, "guest", "Here", location=ROOM, last=("coat", 1))
        self.unchanged(c, c.scenes.pause, "guest", "Here", location=ROOM,
                       company=(("baker", "Wu"),))

    def test_knowledge_of_a_technique_has_separate_steps(self):
        c = self.replay(paper_wake())
        recalled = c.scenes.ground("master", listener="pupil")
        self.assertEqual(len(recalled.accounts), 2)
        self.assertEqual(len(recalled.opinions), 1)
        self.assertEqual(recalled.opinions[0].evidence, recalled.accounts[:1])
        self.assertNotIn("tongue", str(recalled))
        self.assertNotIn("boards", str(c.scenes.ground("pupil")))
        self.assertFalse(c.scenes.ground("sister").accounts)
        self.assertIsNone(c.martial.mastery("pupil", "wake"))
        self.assertFalse(c.scenes.recall("master", "name"))
        name_it(c, "The Polite Duck")
        ask_again(c)
        self.assertIn("Polite Duck", str(c.scenes.recall("master", "name")))
        self.assertNotIn("Polite Duck", str(c.scenes.recall("sister", "name")))
        self.assertNotIn("tongue", str(c.known("master")))
        self.assertIsNone(c.martial.mastery("master", "wake"))
        self.replay(c)

    def test_do_not_turn_a_guess_into_a_fact(self):
        c = paper_wake()
        self.unchanged(c, c.scenes.infer, "sister", "spear", "He guessed.",
                       evidence=(("spear", 0),))
        self.unchanged(c, c.scenes.infer, "master", "spear", "Magic", evidence=())
        c.scenes.infer("pupil", "spear", "Perhaps he recognised it.", evidence=(("spear", 1),))
        self.assertNotIn("recognised", str(c.known("master")))
        self.assertNotIn("recognised", str(c.known("pupil")))
        self.assertIn("recognised", str(self.replay(c).scenes.ground("pupil")))

    def test_distinct_sources_and_one_delivery_per_line(self):
        c = two_edges()
        self.assertEqual([a.source for a in c.scenes.recall("guest", "reed", "fee")],
                         ["Old He", "Aunt Long", "Young He"])
        self.assertEqual(len(c.scenes.recall("guest", "edge", "pond", "question")), 5)
        self.assertEqual(c.scenes.ground("guest").accounts,
                         c.scenes.recall("guest", "edge", "question"))
        self.assertFalse(c.scenes.recall("child", "promise"))
        self.assertEqual(c.scenes.recall("guest", "leaf"), c.scenes.recall("guest", "promise"))
        self.assertFalse(c.social.agreed("roof"))
        self.assertEqual(c.intervals.next_at("leaf"), 884)
        self.assertEqual(c.calendar.next("collect").start, 900)
        self.assertFalse(c.scenes.recall("old", "fee"))
        self.assertEqual(len(examine(c).accounts), 4)
        self.assertEqual(self.replay(c).scenes.ground("guest"), c.scenes.ground("guest"))

    def test_one_account_under_two_topics_cannot_corroborate_itself(self):
        c = two_edges()
        self.unchanged(c, c.scenes.infer, "guest", "reed", "Two witnesses.",
                       evidence=(("edge", 0), ("reed", 0)))

    def test_partial_hearing_checks_location_sense_time_and_spoken_text(self):
        c = oven_snow()
        s = c.scenes
        self.unchanged(c, s.say, "cry", "nan", "paper", "Give it back.", source="A voice",
                       to=("guest",), witnesses=("baker",))
        s.say("cry", "nan", "paper", "Give it back.", source="A voice", to=("guest",))
        for who, words in (("guest", "Give"), ("porter", "No"), ("porter", "Give it back.")):
            self.unchanged(c, s.catch, "cry", who, "door", words, source="A voice", path="Crack")
        c.people.link("porter", False, reason="No reception")
        self.unchanged(c, s.catch, "cry", "porter", "door", "Give", source="A voice", path="Crack")
        c.people.link("porter", True, reason="Listening")
        s.catch("cry", "porter", "door", "Give", source="A voice", path="Crack")
        self.unchanged(c, s.catch, "cry", "porter", "door", "back", source="A voice", path="Crack")
        c.advance(1)
        self.unchanged(c, s.catch, "cry", "little", "door", "Give", source="A voice", path="Echo")
        self.assertEqual(len(c.known("porter", "door")), 1)
        self.replay(c)

    def test_echoes_in_two_bodies_reach_one_observer_once(self):
        c = pickle_lots()
        c.people.attach("guest", "echo", Body("Echo", senses=("hearing",)), place="line",
                        passive=True, reason="A reflection in the soup")
        c.scenes.say("warning", "aunt", "hot", "Warm!", source="Aunt", to=("guest",),
                     witnesses=("echo",), about=("bowl",))
        self.assertEqual(len(c.known("guest", "hot")), 1)
        c.people.separate("echo", Person("Moon"), share_memories=True, reason="Independent life")
        self.assertEqual(c.scenes.recall("echo", "bowl"), c.scenes.recall("guest", "bowl"))
        c.tell("guest", "bowl", "Pan", "One more?")
        self.assertNotEqual(c.scenes.recall("echo", "bowl"), c.scenes.recall("guest", "bowl"))
        self.replay(c)

    def test_replay_rejects_a_spurious_witness(self):
        data = json.loads(paper_wake().dumps())
        event = next(e for e in data["events"] if e[:2] == ["scene", "say"])
        event[-2].append("sister")
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))


class PlayerChoices(unittest.TestCase):
    unchanged = SceneTests.unchanged
    replay = SceneTests.replay

    def test_quote_is_preserved_even_if_a_gist_was_allowed(self):
        c = pickle_lots()
        words = "  Yh, sure, Auntie...  "
        d = c.directions
        d.plan("line", "guest", (Clause("quote", words, "aunt"),), limits="Only this.")
        self.unchanged(c, d.speak, "line", "ok", "bowl", source="Yao", wording="Of course.")
        self.unchanged(c, d.settle, "line", outcome="Agreed")
        d.speak("line", "ok", "bowl", source="Yao")
        self.assertEqual(self.replay(c).known("aunt")[-1].statement, words)
        self.assertNotIn(words, str(c.known("judge")))
        self.unchanged(c, d.speak, "line", "again", "bowl", source="Yao")

    def test_gist_is_a_request_with_a_specific_listener(self):
        c = pickle_lots()
        tease(c)
        self.assertEqual(c.directions.outstanding("guest"), ("tease",))
        self.assertFalse(c.scenes.recall("aunt", "bowl", source="Yao"))
        voice(c)
        self.assertFalse(c.directions.pending("tease"))
        self.assertEqual(len(c.scenes.ground("guest", listener="aunt").said_to_listener), 1)
        self.assertFalse(c.scenes.ground("guest", listener="judge").said_to_listener)
        self.assertNotIn("without saying who", str(c.known("aunt")))
        self.assertIn("pickles", c.known("aunt")[-1].statement)
        self.assertEqual(c.atlas.position("guest"), "line")
        self.assertEqual(c.now, 0)
        self.replay(c)

    def test_pending_permissions_can_be_withdrawn(self):
        c = pickle_lots()
        tease(c)
        c.directions.permit("guest", limits="Let me choose every word.")
        c = self.replay(c)
        self.unchanged(c, voice, c)
        self.unchanged(c, c.directions.permit, "guest", allows=("promise",), limits="Anything")
        c.directions.cancel("tease", reason="Just laugh.")
        self.assertFalse(c.directions.outstanding("guest"))
        self.assertEqual(len(c.directions.preferences("guest")), 2)
        self.assertEqual(self.replay(c).directions.cancellation("tease")[1], "Just laugh.")

    def test_secondary_listener_is_not_an_address_for_a_new_person(self):
        c = pickle_lots()
        c.people.attach("aunt", "mask", Body("Mask", senses=("hearing",)), place="line",
                        passive=True, reason="A face in lacquer")
        d = c.directions
        d.plan("mask", "guest", (Clause("quote", "The key is upstairs.", "mask"),),
               limits="For Pan only.")
        c.people.separate("mask", Person("Wren"), share_memories=False, reason="A new mind")
        self.unchanged(c, d.speak, "mask", "door", "house", source="Yao")
        self.assertFalse(c.known("mask"))
        self.replay(c)

    def test_replacing_future_actions_keeps_the_spoken_offer(self):
        c = crooked_hinge()
        bargain(c, agree=False)
        self.unchanged(c, fit, c, cracked=False)
        c.directions.cancel("job", reason="The rate was different.")
        self.assertEqual(len(c.directions.completed("job")), 1)
        self.assertEqual(c.directions.completed("job")[0].speech, "price")
        self.assertEqual(c.markets.balance("worker"), 0)
        self.assertEqual(c.reading("town"), 615)
        self.assertIn("Five", self.replay(c).known("worker")[-1].statement)

    def test_price_never_authorises_a_new_purchase(self):
        c = crooked_hinge()
        bargain(c, agree=True)
        result = fit(c, cracked=True)
        self.assertEqual((result.clock, c.intervals.current().elapsed), ("11:00", 45))
        self.assertEqual(c.intervals.current().paused, ("Cost of timber",))
        self.assertEqual(c.markets.balance("owner"), 13)
        self.assertTrue(self.replay(c).directions.pending("job"))
        self.unchanged(c, c.intervals.step)
        self.unchanged(c, fit, c, cracked=False)

    def test_acceptance_allows_payment_once(self):
        c = crooked_hinge()
        bargain(c, agree=True)
        self.assertEqual(fit(c, cracked=False).clock, "12:00")
        self.assertEqual(c.intervals.span("fitting").elapsed, 105)
        self.assertEqual(c.markets.balance("owner"), 7)
        self.assertEqual(c.markets.balance("worker"), 6)
        self.assertFalse(c.directions.pending("job"))
        self.assertEqual(len(self.replay(c).directions.completed("job")), 2)
        self.unchanged(c, fit, c, cracked=False)

    def test_terms_can_be_withdrawn_before_work_begins(self):
        c = crooked_hinge()
        bargain(c, agree=True)
        c.social.answer("six", "owner", "withdraw")
        self.unchanged(c, fit, c, cracked=False)

    def test_a_prior_inspection_cannot_leave_a_partial_interval(self):
        c = crooked_hinge()
        bargain(c, agree=True)
        c.intervals.schedule("paint", Turning("town", 710, "First coat", "Dry?"))
        self.unchanged(c, fit, c, cracked=False)
        self.assertIsNone(c.intervals.current())

    def test_default_control_and_order_of_actions(self):
        c = two_edges()
        d = c.directions
        self.assertEqual(d.scope("guest").allows, ())
        steps = (Clause("gesture", "Pick up a rag."), Clause("quote", "No sale.", "smith"))
        d.plan("rag", "guest", steps, limits="Wait for an answer.")
        self.unchanged(c, d.settle, "rag", outcome="Taken")
        d.permit("guest", allows=("gesture",), limits="Only at this bench.")
        self.unchanged(c, d.speak, "rag", "sale", "edge", source="West")
        d.settle("rag", outcome="Rag in hand.")
        self.assertEqual(self.replay(c).directions.pending("rag"), steps[1:])
        d.speak("rag", "sale", "edge", source="West")
        self.assertEqual(c.known("smith")[-1].statement, "No sale.")
