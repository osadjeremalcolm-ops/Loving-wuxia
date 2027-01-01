"""A reply belongs to the original two people, words and instant."""

import json
import unittest

from living_wuxia import After, Body, Chronicle, Place
from living_wuxia.background import Ambition, Invite, Rehearse
from living_wuxia.ecology import Disturbance
from living_wuxia.ink_fan import ink_fan
from living_wuxia.lantern_weir import lantern_weir
from living_wuxia.moth_rice import moth_rice
from living_wuxia.motives import Heard
from living_wuxia.personality import Goal, Temperament
from living_wuxia.relationships import Response
from living_wuxia.split_oar import split_oar


def restore(c):
    data = c.dumps()
    other = Chronicle.loads(data)
    if other.dumps() != data:
        raise AssertionError("the exchange did not survive a round trip")
    return other


def question(who, guest="miller", subject="weigh"):
    return Ambition(who, "quay", "Weigh the grain",
                    (Invite(guest, subject, "Can you bring the scales?", "Cook"),))


class RequestTests(unittest.TestCase):
    def reject(self, c, action):
        before = c.dumps()
        with self.assertRaises((ValueError, KeyError, TypeError)):
            action()
        self.assertEqual(c.dumps(), before)

    def test_exact_text_is_independent_of_the_explicit_decision(self):
        c = ink_fan()
        words = "  Yes, but how many times did she try?  "
        c.requests.turn("ask", words)
        self.assertEqual(c.scenes.resume().last.statement, words)
        p, = c.requests.pending()
        self.assertFalse(c.social.agreed(p.event))
        self.assertEqual(c.requests.history(p.review)[0].decision, "ask")
        self.assertFalse(c.simulation.history("cut"))
        self.assertFalse(c.simulation.history("warm"))
        self.reject(c, lambda: c.requests.play_on())
        self.reject(c, lambda: c.requests.turn("ask", "Go on.", advance=True))
        c = restore(c)
        c.requests.turn("decline", "Go ahead and read the hinge, then.")
        self.assertFalse(c.social.agreed(p.event))
        self.assertEqual(c.simulation.history("warm")[0].when, 1)
        self.assertFalse(c.requests.pending())
        self.reject(c, lambda: c.requests.reply(p.review, p.guest, "accept", "Yes", source="Me"))

    def test_clarifications_bind_to_the_latest_question_and_preserve_original_terms(self):
        c = moth_rice()
        p, = c.requests.pending()
        self.reject(c, lambda: c.requests.clarify("Answer without a question"))
        for i in range(2):
            c.requests.turn("ask", f"What about boat {i + 1}?")
            c = restore(c)
            stop = c.requests.clarify(f"Boat {i + 1} made it home.")
            self.assertIn(p.words, stop.moment)
            self.assertEqual(c.social.proposal(p.event).terms, p.words)
            self.assertEqual(len(c.social.answers(p.event)), 1)
            self.reject(c, lambda: c.requests.clarify("And another thing."))
            c = restore(c)
        c.requests.turn("accept", "I'll sell it.")
        self.assertEqual(len(c.requests.history(p.review)), 3)
        self.assertTrue(c.social.agreed(p.event))
        self.assertEqual(c.now, 30)
        self.assertEqual(c.harvest.lot("seed").holder, "miller")
        restore(c)

    def test_unrelated_identical_line_cannot_become_the_pending_invitation(self):
        c = moth_rice()
        p, = c.requests.pending()
        c.tell("miller", p.subject, p.source, p.words)
        c.scenes.pause("miller", "An echo.", location="North Ferry", last=p.subject)
        c = restore(c)
        self.assertEqual(c.scenes.resume().last, c.scenes.history("miller")[0].last)
        self.reject(c, lambda: c.requests.turn("accept", "All right."))
        c.scenes.pause("miller", "Luo holds out a bowl.", location="North Ferry",
                       last=(p.subject, 0))
        c.requests.turn("accept", "All right.")
        self.assertTrue(c.social.agreed(p.event))

    def test_a_second_body_of_the_same_player_cannot_answer_on_their_behalf(self):
        c = moth_rice()
        p, = c.requests.pending()
        c.people.attach("miller", "echo", Body("Echo", senses=("hearing",)),
                        place="quay", reason="A new vessel")
        c.scenes.pause("echo", "The same conversation.", location="North Ferry", last=p.subject)
        c = restore(c)
        self.assertEqual(c.scenes.player(), "miller")
        self.assertEqual(c.scenes.body(), "echo")
        self.reject(c, lambda: c.requests.turn("accept", "Yes."))
        self.reject(c, lambda: c.requests.reply(p.review, "echo", "accept", "Yes.", source="Me"))

    def test_loss_of_the_original_speaking_bodys_attention_prevents_delivery(self):
        c = split_oar()
        p, = c.requests.pending()
        c.people.attend("xiu", ("xiu",))
        self.assertFalse(c.requests.pending())
        self.reject(c, lambda: c.requests.reply(p.review, p.guest, "accept", "Yes.", source="Clerk"))

    def test_private_answer_or_withdrawal_closes_the_shortcut_without_a_fake_reply(self):
        for who, decision in (("luo", "withdraw"), ("miller", "decline")):
            c = moth_rice()
            p, = c.requests.pending()
            c.social.answer(p.event, who, decision)
            self.assertFalse(c.requests.pending())
            self.reject(c, lambda: c.requests.reply(p.review, p.guest, "accept", "Yes.", source="Yun"))
            self.assertEqual(c.intervals.due(), (p.review,))
            self.assertFalse(c.requests.history(p.review))

    def test_wrong_body_new_location_and_manual_review_rejected_before_writing(self):
        c = moth_rice()
        p, = c.requests.pending()
        for review, guest in (("ferry", p.guest), ("review/ferry/2", p.guest), (p.review, "dou")):
            self.reject(c, lambda: c.requests.reply(review, guest, "accept", "Yes.", source="Yun"))
        c.atlas.add_place("lane", Place("river", "Alley"))
        c.atlas.locate(p.speaker, "lane", reason="Out of earshot.")
        self.assertFalse(c.requests.pending())
        self.reject(c, lambda: c.requests.reply(p.review, p.guest, "decline", "No.", source="Yun"))

    def test_invalid_witness_or_spoken_words_leave_no_partial_answer(self):
        c = moth_rice()
        p, = c.requests.pending()
        for extra in ({"witnesses": ("miller",)}, {"witnesses": ("lan",)},
                      {"witnesses": ("dou", "dou")}, {"recognised_by": ("dou",)},
                      {"witnesses": "dou"}, {"witnesses": ("luo",)}):
            self.reject(c, lambda: c.requests.reply(p.review, p.guest, "accept",
                                                     "I agree.", source="Yun", **extra))
        for kind, words in (("whisper", "No."), ("decline", "  ")):
            self.reject(c, lambda: c.requests.turn(kind, words))

    def test_spoken_permission_can_be_personal_evidence_without_setting_player_opinions(self):
        c = moth_rice()
        p, = c.requests.pending()
        c.relationships.watch("luo", Response(
            "accepted", "help", "reliable", "Yun offered seed for the crew.", toward="miller",
            subject="seed"))
        unseen = restore(c)
        unseen.requests.reply(p.review, p.guest, "accept", "Yes.", source="A voice")
        self.assertFalse(unseen.social.standing("luo", "miller"))
        c.requests.reply(p.review, p.guest, "accept", "Yes.", source="Yun",
                         recognised_by=("luo",))
        c = restore(c)
        self.assertEqual(c.social.standing("luo", "miller"), {"help": "reliable"})
        self.assertFalse(c.social.standing("miller", "luo"))

    def test_only_an_actual_witness_can_act_on_the_reply(self):
        c = moth_rice()
        p, = c.requests.pending()
        c.tell("dou", p.subject, "Yun", "Agreed.")
        c.simulation.follow("scales", After("ferry", result="accepted",
                            heard=Heard("seed", source="Yun", statement="Agreed.")),
                            question("dou"), delay=2, reason="Check the basket")
        silent = restore(c)
        silent.requests.reply(p.review, p.guest, "accept", "Agreed.", source="Yun")
        self.assertFalse(silent.simulation.history("scales"))
        answer = c.requests.reply(p.review, p.guest, "accept", "Agreed.", source="Yun",
                                  witnesses=("dou",))
        self.assertEqual(c.simulation.cause("scales"), (answer.line,))
        self.assertEqual(c.simulation.trace("scales"), (p.event, answer.line))
        c.tell("dou", p.subject, "Yun", "Wait.")
        c.background.run()
        self.assertIn("superseded", c.background.history("scales")[0].outcome)
        restore(c)

    def test_no_knowledge_or_physical_effect_shortcut_from_consent(self):
        c = lantern_weir()
        p, = c.requests.pending()
        for rule in (After(p.plan, result="accepted"), After(p.plan, result="declined", inspect=True)):
            self.reject(c, lambda: c.simulation.effect("slip", rule, Disturbance("canopy", "Flood"),
                                                      delay=1, reason="No physical cause"))
        job = Ambition("bo", "weir", "Help", (Invite("keeper", "rope", "Need a line?", "Bo"),))
        self.reject(c, lambda: c.simulation.follow("eavesdrop", After(p.plan, result="accepted"),
                                                  job, delay=1, reason="No report"))
        for key in ("valve", "bloom", "passing", "table"):
            self.reject(c, lambda: c.simulation.follow("fake", After(key, result="declined",
                                                      heard=Heard("river")), job,
                                                      delay=1, reason="No invitation"))

    def test_wrong_option_and_ordinary_success_do_not_masquerade_as_consent(self):
        c = moth_rice()
        self.reject(c, lambda: c.simulation.follow(
            "sale", After("ferry", result="accepted", option=0), question("luo"),
            delay=1, reason="A purchase cannot invite anyone"))
        for key in ("success", "setback", "performed", "declined"):
            c.simulation.follow(key, After("ferry", result=key), question("luo"),
                                delay=1, reason="Test what happened")
        c.requests.turn("accept", "All right.")
        self.assertFalse(any(c.simulation.history(k)
                             for k in ("success", "setback", "performed", "declined")))

    def test_taking_back_permission_cancels_the_work_even_if_the_answer_changes_again(self):
        c = ink_fan()
        p, = c.requests.pending()
        c.requests.turn("accept", "Enter.")
        r, = c.requests.history(p.review)
        self.assertTrue(c.requests.current(r.line))
        c.social.answer(p.event, "keeper", "withdraw")
        c.social.answer(p.event, "keeper", "accept")
        self.assertTrue(c.social.agreed(p.event))
        self.assertFalse(c.requests.current(r.line))
        c = restore(c)
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertIn("no longer current", c.background.history("cut")[0].outcome)
        self.assertEqual(c.reserves.get("yan", "qi").amount, 5)
        self.assertFalse(c.simulation.history("trial"))
        restore(c)

    def test_join_requires_a_still_current_answer_when_the_last_event_happens(self):
        c = moth_rice()
        p, = c.requests.pending()
        c.training.begin("scale", "luo", "Reset the scale")
        c.background.plan("reset", Ambition("luo", "quay", "Prepare", (Rehearse(
            "scale", "test", 1),)), first=392, reason="Before weighing")
        c.simulation.follow("scales", (After("ferry", result="accepted"), After("reset")),
                            question("luo"), delay=1, reason="Both conditions matter")
        c.scenes.pause("miller", "Luo waits.", location="North Ferry", last="seed")
        c.requests.turn("accept", "Agreed.")
        self.assertEqual(c.simulation.waiting("scales"), ("reset",))
        c.social.answer(p.event, "miller", "withdraw")
        c = restore(c)
        c.background.run()
        self.assertFalse(c.simulation.history("scales"))
        self.assertEqual(c.simulation.waiting("scales"), ("ferry",))

    def test_a_person_can_reconsider_goals_after_a_refusal(self):
        c = moth_rice()
        c.personality.set("luo", Temperament(("hunger", "pride")), reason="The crew comes first")
        c.simulation.pursue("next", After("ferry", result="declined"), "luo", "quay",
            (Goal("Find another cook", "hunger", question("luo", subject="cook").options),
             Goal("Offer a shift", "pride", question("luo", subject="shift").options)),
            delay=2, reason="Try something else")
        c.requests.turn("decline", "I must sow the last measure.")
        c.personality.set("luo", Temperament(("pride", "hunger")), reason="Make it up to Yun")
        c = restore(c)
        self.assertEqual(c.background.run().reason, "question")
        self.assertEqual(c.requests.pending()[0].subject, "shift")
        self.assertEqual(c.simulation.trace("next"),
                         ("activity/ferry/3", "reply/activity/ferry/3/1"))
        restore(c)

    def test_simultaneous_invitations_can_only_be_answered_individually(self):
        c = moth_rice()
        c.background.plan("second", question("dou", subject="share"), first=390,
                          reason="Dou has her own request")
        c.background.act("second", reason="Both cooks have approached the miller.")
        c.scenes.pause("miller", "Dou raises a hand.", location="Quay", last="share")
        self.assertEqual(len(c.requests.pending()), 2)
        self.reject(c, lambda: c.requests.turn("accept", "Yes.", advance=True))
        c.requests.turn("accept", "Yes.")
        self.assertTrue(c.social.agreed("activity/second/1"))
        self.assertFalse(c.social.agreed("activity/ferry/3"))
        self.assertEqual(c.intervals.due(), ("review/ferry/3",))
        self.reject(c, lambda: c.requests.turn("accept", "Yes again."))
        c.scenes.pause("miller", "Luo waits.", location="Quay", last="seed")
        c.requests.turn("decline", "I still need seed.")
        self.assertFalse(restore(c).recap.keeper().pending)

    def test_a_manual_question_is_never_treated_as_an_offer_or_revealed(self):
        from living_wuxia.intervals import Turning
        c = moth_rice()
        c.intervals.schedule("audit", Turning("river", 390, "Secret audit", "Hidden account"))
        c.scenes.pause("miller", "The knot is red.", location="Quay", last="seed")
        self.reject(c, lambda: c.requests.turn("decline", "No.", advance=True))
        c.requests.turn("decline", "No.")
        self.assertEqual(c.intervals.due(), ("audit",))
        self.reject(c, lambda: c.requests.play_on())
        self.assertNotIn("audit", c.scenes.inspect())

    def test_revision_of_a_scheduled_invite_does_not_reuse_the_old_narration(self):
        c = ink_fan()
        c.requests.turn("accept", "Enter.")
        c.requests.play_on(limit=1)
        self.assertEqual(c.now, 5)
        self.assertNotIn("furrow", c.scenes.inspect())
        c.background.revise("trial", Ambition("yan", "court", "Try the rope",
            (Invite("keeper", "rope", "Is the rope sound?", "Yan"),)), reason="Wind shifted")
        c = restore(c)
        stop = c.requests.play_on()
        self.assertEqual(stop.last.subject, "rope")
        self.assertNotIn("furrow", stop.render())
        self.assertNotIn("Wind shifted", stop.render())

    def test_scene_frame_is_private_until_a_matching_line_is_delivered(self):
        c = ink_fan()
        self.assertNotIn("furrow", c.scenes.inspect())
        self.reject(c, lambda: c.requests.frame("cut", "Private lesson"))
        self.reject(c, lambda: c.requests.frame("trial", "Duplicate"))
        c.requests.turn("accept", "Enter.")
        c.requests.play_on(limit=1)
        self.assertEqual(c.now, 5)
        delivered = restore(c).requests.play_on()
        self.assertIn("furrow", delivered.render())
        self.assertEqual(delivered.last.subject, "trial")
        self.assertNotIn("hinge", delivered.render())

    def test_conflicts_still_require_a_keeper_and_hide_the_disputed_work(self):
        c = moth_rice()
        for key in ("north", "south"):
            c.simulation.follow(key, After("ferry", result="accepted"), question("luo"),
                                delay=1, reason="Secret talk about the storehouse")
        stop = c.requests.turn("accept", "Yes.", advance=True)
        self.assertIn("game master", stop.moment)
        self.assertEqual(c.intervals.due(), ("north", "south"))
        self.assertNotIn("Secret", stop.render())
        self.assertNotIn("scales", stop.render())
        self.assertFalse(c.requests.pending())

    def test_registering_an_answer_rule_does_not_invalidate_the_scene(self):
        c = moth_rice()
        before = c.scenes.resume()
        c.simulation.follow("scales", After("ferry", result="declined"), question("luo"),
                            delay=1, reason="An alternative to a sale")
        c.requests.frame("scales", "Luo waves a brass weight.")
        self.assertEqual(c.scenes.resume(), before)
        c = restore(c)
        self.assertEqual(c.requests.turn("decline", "No.", advance=True).moment,
                         "Luo waves a brass weight.")

    def test_altered_history_keeps_neither_false_consent_nor_an_unearned_activation(self):
        c = ink_fan()
        c.requests.turn("ask", "Which trial?")
        c.requests.clarify("The ash cut.")
        c.requests.turn("accept", "Enter the ring.")
        self.assertEqual(json.loads(c.dumps())["format"], "lw-38")
        for field in ("decision", "recipient", "activation", "resolution", "question",
                      "answer-rule", "edition"):
            with self.subTest(field=field):
                raw = json.loads(c.dumps())
                events = raw["events"]
                accepted = next(e for e in events if e[:2] == ["requests", "reply"]
                                and e[2]["decision"] == "accept")
                if field == "decision":
                    accepted[2]["decision"] = "decline"
                if field == "recipient":
                    accepted[2]["person"] = "yan"
                if field == "activation":
                    accepted[2]["responses"][0]["key"] = "warm"
                if field == "resolution":
                    accepted[3].pop()
                if field == "question":
                    next(e for e in events if e[:2] == ["requests", "clarify"])[2] = "other"
                if field == "answer-rule":
                    next(e for e in events if e[0] == "answer_rule")[0] = "simulation"
                if field == "edition":
                    raw["format"] = "lw-37"
                with self.assertRaises(ValueError):
                    Chronicle.loads(json.dumps(raw))
