"""A campaign decision belongs to the player at the point where the scene stopped."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from living_wuxia import Chronicle
from living_wuxia.archives import Archive, open_book
from living_wuxia.ash_pass import ash_pass
from living_wuxia.background import Ambition, Invite
from living_wuxia.bell_paper import bell_paper
from living_wuxia.cinder_bell import cinder_bell
from living_wuxia.drowned_register import drowned_register
from living_wuxia.lantern_weir import before_weir, lantern_weir
from living_wuxia.moth_rice import moth_rice
from living_wuxia.paper_moons import paper_moons
from living_wuxia.rain_lock import rain_lock
from living_wuxia.silk_tide import silk_tide
from living_wuxia.simulation import After
from living_wuxia.split_oar import split_oar
from living_wuxia.thunder_orchard import thunder_orchard


OPENINGS = (
    (ash_pass, "late"), (bell_paper, "trusts_runner"), (cinder_bell, "believe"),
    (drowned_register, "trust"), (lantern_weir, "divert"), (paper_moons, "boast"),
    (rain_lock, "short"), (silk_tide, "rain"), (split_oar, "helped"),
    (thunder_orchard, "fifth"),
)


class CampaignReplies(unittest.TestCase):
    def test_each_opening_allows_both_answers_at_the_original_instant(self):
        for opening, option in OPENINGS:
            for flag in (False, True):
                raw = opening(**{option: flag}).dumps()
                for decision, words in (("accept", "I agree."), ("decline", "I won't.")):
                    with self.subTest(scene=opening.__name__, flag=flag, decision=decision):
                        self.check_opening(Chronicle.loads(raw), decision, words)

    def check_opening(self, c, decision, words):
        scene = c.scenes.resume()
        watch = c.intervals.current()
        place = c.atlas.position(watch.body)
        purse = c.markets.balance(watch.person)
        request, = c.requests.pending()
        self.assertEqual((request.guest, request.subject, request.words, request.source),
                         (watch.body, scene.last.subject, scene.last.statement, scene.last.source))
        original = c.background.history(request.plan)[-1]
        self.assertEqual((request.review, request.event), (original.review, original.event))
        self.assertEqual(c.intervals.due(), (request.review,))
        self.assertEqual(c.scenes.speech(request.event).body, request.speaker)
        self.assertEqual(c.scenes.resume(), scene)

        reply = c.requests.reply(request.review, watch.body, decision, words, source="You")
        self.assertEqual((reply.review, reply.event, reply.body, reply.decision, reply.words),
                         (request.review, request.event, watch.body, decision, words))
        self.assertEqual((reply.when, c.now, c.reading(watch.world)),
                         (scene.when, scene.when, scene.local))
        self.assertEqual(c.atlas.position(watch.body), place)
        self.assertEqual(c.markets.balance(watch.person), purse)
        self.assertEqual(c.intervals.current(), watch)
        self.assertEqual(c.scenes.history(watch.person)[-1], scene)
        self.assertFalse(c.requests.pending())
        self.assertFalse(c.recap.keeper().pending)
        self.assertEqual(c.social.agreed(request.event), decision == "accept")
        answer = c.social.answers(request.event)[-1]
        self.assertEqual((answer.person, answer.decision), (watch.person, decision))
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(restored.requests.history(request.review), (reply,))
        self.assertEqual(restored.dumps(), c.dumps())

    def test_the_response_reaches_the_speaking_body_and_its_actual_owner(self):
        for opening, body, person in ((cinder_bell, "shadow", "rou"), (split_oar, "fisher", "xiu")):
            c = opening()
            request, = c.requests.pending()
            self.assertEqual(request.speaker, body)
            self.assertNotEqual(c.atlas.position(body), c.atlas.position(person))
            cut = c.recap.mark(person)
            words = "  Wait…\nWho else knows?  "
            reply = c.requests.reply(request.review, request.guest, "ask", words, source="You")
            c = Chronicle.loads(c.dumps())
            self.assertEqual(c.scenes.speech(reply.line).to, (body,))
            heard, = c.recap.observer(person, cut)
            self.assertEqual((heard.statement, reply.words), (words, words))
            self.assertEqual(c.requests.pending(), (request,))
            self.assertEqual(len(c.social.answers(request.event)), 1)

    def test_a_follow_up_before_any_pause_keeps_the_watch_at_the_weir(self):
        for divert, speaker in ((True, "su"), (False, "yun")):
            c = before_weir(divert=divert)
            stop = c.background.run()
            request, = c.requests.pending()
            self.assertEqual(request.speaker, speaker)
            question = c.requests.reply(request.review, "keeper", "ask",
                                        "Which bank?", source="Ferry keeper")
            c = Chronicle.loads(c.dumps())
            self.assertEqual(c.background.run().due, stop.due)
            self.assertEqual(c.requests.pending(), (request,))
            self.assertEqual(c.recap.keeper().pending, (request.review,))
            self.assertFalse(c.intervals.history(request.review))
            self.assertFalse(c.social.agreed(request.event))
            self.assertFalse(c.scenes.history("keeper"))
            self.assertEqual(c.now, stop.when)
            answer = c.requests.reply(request.review, "keeper", "decline",
                                      "I won't risk the fog.", source="Ferry keeper")
            self.assertNotEqual(answer.line, question.line)
            self.assertEqual(c.requests.history(request.review), (question, answer))
            self.assertEqual(c.now, stop.when)
            self.assertFalse(c.requests.pending())

    def test_a_price_agreement_does_not_spend_the_cooks_money_or_move_the_seed(self):
        for decision in ("accept", "decline"):
            c = moth_rice()
            request, = c.requests.pending()
            self.assertEqual((request.event, request.guest), ("activity/ferry/3", "miller"))
            ask = "Who will replace the seed?"
            c.requests.reply(request.review, "miller", "ask", ask, source="Yun", witnesses=("dou",))
            c = Chronicle.loads(c.dumps())
            self.assertEqual(c.requests.pending(), (request,))
            self.assertEqual([a.person for a in c.social.answers(request.event)], ["luo"])
            words = "Six coppers, agreed." if decision == "accept" else "I need it for sowing."
            c.requests.reply(request.review, "miller", decision, words, source="Yun")
            c = Chronicle.loads(c.dumps())
            self.assertEqual(c.social.agreed(request.event), decision == "accept")
            self.assertEqual([a.statement for a in c.recap.observer("dou")], [ask])
            self.assertEqual([a.statement for a in c.recap.observer("luo")], [ask, words])
            self.assertEqual([a.statement for a in c.recap.observer("miller")], [request.words])
            self.assertEqual(c.harvest.lot("seed").holder, "miller")
            self.assertEqual(c.harvest.available("seed"), 1)
            self.assertEqual((c.markets.balance("luo"), c.markets.balance("miller")), (6, 0))

    def test_only_the_accepted_third_boat_offer_prompts_a_second_invitation(self):
        c = moth_rice()
        first, = c.requests.pending()
        invite = Invite("miller", "seed", "Will you weigh it with me?", "Cook Luo")
        c.simulation.follow("weigh", After("ferry", option=1, result="accepted"),
                            Ambition("luo", "quay", "Weigh the seed", (invite,)),
                            delay=2, reason="Ask the miller before touching the sack.")
        c.requests.reply(first.review, "miller", "ask", "For six?", source="Yun")
        cut = c.recap.mark()
        self.assertFalse(c.simulation.history("weigh"))
        refused = Chronicle.loads(c.dumps())
        refused.requests.reply(first.review, "miller", "decline", "No.", source="Yun")
        self.assertFalse(refused.simulation.history("weigh"))
        reply = c.requests.reply(first.review, "miller", "accept", "Agreed.", source="Yun")
        c = Chronicle.loads(c.dumps())
        self.assertEqual(c.recap.keeper(until=cut).pending, (first.review,))
        self.assertFalse(c.recap.keeper().pending)
        self.assertEqual(c.simulation.trace("weigh"), ("activity/ferry/3", reply.line))
        self.assertEqual(c.background.run().when, 32)
        second, = c.requests.pending()
        self.assertEqual((second.plan, second.words), ("weigh", invite.words))
        self.assertFalse(c.social.agreed(second.event))
        self.assertEqual(c.harvest.available("seed"), 1)

    def test_the_open_question_can_fork_and_transfer_with_opposite_answers(self):
        c = moth_rice()
        request, = c.requests.pending()

        def respond(decision, words):
            return lambda book: book.requests.reply(request.review, "miller", decision,
                                                    words, source="Yun")

        with TemporaryDirectory() as folder:
            root = Path(folder)
            db = Archive(root / "ferry.db", "North Ferry", rules="Scale IX")
            first = db.start(c)
            asked = db.apply(first, "ask", "Ask about the quantity", respond("ask", "All of it?"))
            other = db.fork(asked, "sow")
            yes = db.apply(asked, "choose", "Agree", respond("accept", "Yes."))
            no = other.apply(other.load(), "choose", "Refuse", respond("decline", "No."),
                             handover="The miller still has the seed.")
            self.assertEqual(db.apply(asked, "choose", "Agree", self.fail), yes)
            self.assertEqual(db.load(asked.revision).session().requests.pending(), (request,))
            rules = Path(__file__).resolve().parents[1] / "rules"
            other.transfer_book(no, root / "book", rules_dir=rules)
            saved = open_book(root / "book", rules_dir=rules)
            self.assertEqual(saved, no)
            for point, choice in ((db.load(), "accept"), (saved, "decline")):
                book = point.session()
                self.assertFalse(book.requests.pending())
                self.assertEqual([r.decision for r in book.requests.history(request.review)],
                                 ["ask", choice])
                self.assertEqual(book.social.agreed(request.event), choice == "accept")
