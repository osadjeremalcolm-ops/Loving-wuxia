"""Re-enter a live instruction at any interruption, including a different world clock."""

from contextlib import redirect_stdout
from dataclasses import replace
from fractions import Fraction
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from living_wuxia import (Archive, Body, Chronicle, Clause, Pace, Person, Place, Reserve,
                          Say, Service, Step, Turning, TurnAttempt, open_book)
from living_wuxia.background import Ambition, Invite, Relay, Traverse
from living_wuxia.era_scale import YEAR
from living_wuxia.ink_fan import ink_fan
from living_wuxia.lifetime_scale import assess_lifetime
from living_wuxia.moth_rice import moth_rice
from living_wuxia.pine_pass import before_ascent, pine_pass

ACT = Clause("act", "Fold the paper.")
FOLD = TurnAttempt("Fold the paper", "A sharp crease.", basis="Dry paper on a level board.")
NOTE = Step(Clause("quote", "  Is that yours?  ", "mei"), Say("paper", "Li"))
WORDS = "  Fold the paper. Keep the cipher secret.  "


def courtyard(*, speed=1):
    c = Chronicle()
    c.add_world("sky", speed)
    c.atlas.add_place("yard", Place("sky", "Private court name"))
    c.atlas.add_place("pier", Place("sky", "Pier"))
    for person in ("li", "mei", "bao"):
        c.people.add_person(person, Person(person.title()), Body("Human", senses=("hearing",)),
                            place="yard")
    c.reserves.set("li", "breath", Reserve(3, 6, 2), reason="Half spent.")
    return c


def plan(c, *steps, **options):
    return c.turns.plan("letter", "li", WORDS, steps, limits="No promises.", **options)


def offer(c, at):
    c.background.plan("tea", Ambition("lin", "shop", "Tea at the counter.",
                      (Invite("qiu", "tea", "Cuppa?", "Lin"),), target=1),
                      first=at, reason="Water boils.")


class TurnsTests(unittest.TestCase):
    def reload(self, c):
        raw = c.dumps()
        other = Chronicle.loads(raw)
        self.assertEqual(raw, other.dumps())
        return other

    def rejected(self, c, callback, *args, **kwargs):
        raw = c.dumps()
        with self.assertRaises((KeyError, TypeError, ValueError)):
            callback(*args, **kwargs)
        self.assertEqual(raw, c.dumps())

    def test_planning_preserves_raw_input_and_retries_are_idempotent(self):
        c = courtyard()
        first = plan(c, NOTE)
        self.assertEqual(first.words, WORDS)
        self.assertEqual(c.known("mei"), ())
        self.assertEqual(first, plan(c, NOTE))
        self.rejected(c, plan, c, Step(ACT, FOLD))
        self.rejected(c, c.turns.plan, "other", "li", WORDS, (NOTE,), limits="No.")
        c = self.reload(c)
        view = c.turns.play("letter")
        self.assertNotIn("cipher", view.render())
        self.assertNotIn("Private court", view.render())
        self.assertEqual(c.known("mei")[0].statement, NOTE.clause.text)
        self.assertFalse(c.known("bao"))
        raw = c.dumps()
        self.assertEqual(first, plan(c, NOTE))
        self.assertEqual(c.turns.run("letter").outcomes, ())
        self.assertEqual(raw, c.dumps())
        self.assertEqual(self.reload(c).turns.history("letter")[0].event, "turn/letter/1")

    def test_gist_needs_current_permission_and_stays_separate_from_intent(self):
        c = courtyard()
        c.directions.permit("li", allows=("gist",), limits="Polite thanks.")
        gist = Step(Clause("gist", "Thank Mei", "mei"),
                    Say("gift", "Li", wording="Much obliged.", witnesses=("bao",)))
        plan(c, Step(ACT, FOLD), gist)
        self.assertEqual(c.turns.run("letter", limit=1).reason, "limit")
        c.directions.permit("li", limits="My words only.")
        self.assertEqual(c.turns.run("letter").reason, "blocked")
        self.assertFalse(c.known("mei"))
        c.directions.permit("li", allows=("gist",), limits="Thanks.")
        self.assertEqual(c.turns.run("letter").reason, "complete")
        self.assertEqual(self.reload(c).known("bao")[0].statement, "Much obliged.")

    def test_quote_cannot_be_rewritten_or_settled_indirectly(self):
        c = courtyard()
        self.rejected(c, Step, NOTE.clause, Say("gift", "Li", wording="I promise."))
        self.rejected(c, Step, NOTE.clause, None)
        self.rejected(c, Step, ACT, FOLD, face=10)
        self.rejected(c, Step, ACT, None, paces=(Pace("li", "breath", 1, draw=1),))
        self.rejected(c, plan, c, Step(ACT, None, duration=1,
                                      paces=(Pace("mei", "breath", 1, draw=1),)))
        plan(c, NOTE)
        self.rejected(c, c.directions.speak, "letter", "bad", "x", source="Li")
        self.rejected(c, c.directions.cancel, "letter", reason="Override")
        self.rejected(c, c.turns.settle, "letter", c.turns.event("letter"), outcome="Done.")
        c.atlas.locate("mei", "pier", reason="Leaves.")
        self.assertEqual(c.turns.run("letter").reason, "blocked")
        self.assertFalse(c.known("mei"))

    def test_manual_step_waits_for_exact_ruling_and_preserves_the_tail(self):
        c = courtyard()
        plan(c, Step(ACT, None, duration=3), Step(ACT, None), NOTE)
        self.rejected(c, c.turns.settle, "letter", "turn/letter/1", outcome="Too early.")
        stop = c.turns.run("letter")
        self.assertEqual((stop.reason, stop.when), ("ruling", 3))
        c = self.reload(c)
        self.assertEqual(stop, c.turns.run("letter"))
        self.rejected(c, c.directions.settle, "letter", outcome="Skipped.")
        c.turns.settle("letter", stop.event, outcome="You fold the paper.")
        self.rejected(c, c.turns.settle, "letter", stop.event, outcome="Twice.")
        self.assertEqual(len(c.turns.pending("letter")), 2)
        c.turns.settle("letter", "turn/letter/2", outcome="The corners meet.")
        self.assertEqual(c.turns.run("letter").reason, "complete")
        c = self.reload(c)
        self.assertEqual(len(c.directions.completed("letter")), 3)
        self.assertEqual(c.now, 3)

    def test_exact_exhaustion_and_recovery_on_a_faster_clock(self):
        c = courtyard(speed=2)
        step = Step(ACT, FOLD, duration=2, paces=(Pace("li", "breath", 1, draw=2),))
        plan(c, step, NOTE)
        stop = c.turns.run("letter")
        self.assertEqual((stop.reason, stop.when), ("depleted", Fraction(3, 4)))
        self.assertEqual(c.intervals.current().elapsed, Fraction(3, 2))
        self.assertEqual(c.reserves.get("li", "breath").amount, 0)
        c = self.reload(c)
        raw = c.dumps()
        self.assertEqual(c.turns.run("letter"), stop)
        self.assertEqual(c.dumps(), raw)
        self.rejected(c, c.advance, 1)
        self.rejected(c, c.intervals.end, "Ignore costs.")
        self.rejected(c, c.intervals.step)
        self.rejected(c, c.turns.settle, "letter", stop.event, outcome="Free.")
        c.reserves.recover("li", "breath", 2, reason="A stored breath returns.")
        self.assertEqual(c.turns.run("letter").reason, "complete")
        self.assertEqual(c.now, 1)
        self.assertEqual(self.reload(c).reserves.get("li", "breath").amount, 1)

    def test_manual_turning_pauses_and_costs_are_preserved_on_cancellation(self):
        c = courtyard()
        c.intervals.schedule("later", Turning("sky", 1, "Secret knife", "Who saw?"))
        plan(c, Step(ACT, FOLD, duration=4, paces=(Pace("li", "breath", 1, draw=1),)), NOTE)
        still = c.turns.play("letter")
        self.assertNotIn("knife", still.render())
        self.rejected(c, c.turns.cancel, "letter", reason="Skip the question.")
        c.intervals.resolve("later", "The door opens.", interrupt="Go inside?")
        self.assertEqual(c.turns.run("letter").reason, "paused")
        c.turns.cancel("letter", reason="I leave.")
        c = self.reload(c)
        self.assertEqual((c.turns.run("letter").reason, c.now), ("cancelled", 1))
        self.assertFalse(c.turns.pending("letter"))
        self.assertFalse(c.known("mei"))
        self.assertEqual(c.reserves.get("li", "breath").amount, 2)
        self.assertIsNone(c.intervals.current())

    def test_question_at_endpoint_precedes_manual_settlement(self):
        c = courtyard()
        c.intervals.schedule("bell", Turning("sky", 3, "Bell", "Respond?"))
        plan(c, Step(ACT, None, duration=3))
        stop = c.turns.run("letter")
        self.assertEqual(stop.due, ("bell",))
        self.rejected(c, c.turns.settle, "letter", stop.event, outcome="Ignored.")
        c.intervals.resolve("bell", "Wait.", interrupt="Continue?")
        self.rejected(c, c.turns.settle, "letter", stop.event, outcome="Ignored.")
        c.intervals.resume("Yes.")
        self.assertEqual(c.turns.run("letter").reason, "ruling")
        c.turns.settle("letter", stop.event, outcome="The edges meet.")
        self.assertEqual(self.reload(c).now, 3)

    def test_watched_lifespan_also_applies_to_direct_background_and_endpoint(self):
        for years in (10, 11):
            c = courtyard()
            self.rejected(c, plan, c, NOTE, watch=("li",))
            c.longevity.register("li", 20, reason="Born in spring.")
            assess_lifetime(c, "li", 30, reason="A short prognosis.")
            plan(c, Step(ACT, None, duration=years * YEAR), watch=("li",))
            stop = c.turns.run("letter")
            self.assertEqual((stop.reason, stop.reassess), ("lifespan", ("li",)))
            c = self.reload(c)
            self.assertEqual(c.background.run().reason, "lifespan")
            self.assertEqual(c.now, 10 * YEAR)
            self.rejected(c, c.turns.settle, "letter", stop.event, outcome="Ignored.")
            assess_lifetime(c, "li", 40, reason="New evidence.")
            self.assertEqual(c.turns.run("letter").reason, "ruling")
            self.assertEqual(self.reload(c).now, years * YEAR)

    def test_veto_consumes_the_attempt_and_leaves_the_next_choice(self):
        c = courtyard()
        impossible = replace(FOLD, possible=False, outcome="Too wet to fold.")
        plan(c, Step(ACT, impossible), NOTE)
        stop = c.turns.run("letter")
        self.assertEqual((stop.reason, stop.event), ("blocked", "turn/letter/2"))
        self.assertIsNone(stop.outcomes[0].face)
        self.assertFalse(c.known("mei"))
        c.turns.cancel("letter", reason="Wait for the page to dry.")
        self.assertFalse(self.reload(c).known("mei"))

    def test_immediate_offer_before_purchase_gets_a_zero_time_watch(self):
        c = before_ascent()
        offer(c, 360)
        self.assertEqual(c.turns.play("ascent").last.statement, "Cuppa?")
        self.assertEqual((c.now, c.markets.balance("qiu")), (0, 15))
        c = self.reload(c)
        still = c.requests.turn("decline", "Another day.", advance=True)
        self.assertEqual((still.clock, c.markets.balance("qiu")), ("06:10", 6))
        self.assertEqual(self.reload(c).turns.event("ascent"), "turn/ascent/3")

    def test_no_conversation_back_at_the_shop_after_departure(self):
        c = before_ascent()
        offer(c, 365)
        self.assertEqual(c.turns.play("ascent").last.subject, "plum")
        self.assertFalse(c.known("qiu", "tea"))
        self.assertEqual(self.reload(c).now, 10)

    def test_observed_person_cannot_retroactively_depart(self):
        c = before_ascent()
        c.turns.cancel("ascent", reason="Change of plan.")
        c.background.plan("walk", Ambition("lin", "shop", "Leave.",
                          (Traverse("rise", "station", 8),), target=1), first=368, reason="Tea.")
        c.turns.plan("shop", "qiu", "Check on Lin.", (
            Step(ACT, FOLD, duration=5),
            Step(Clause("quote", "On your way?", "lin"), Say("road", "Qiu")),
            Step(ACT, None, duration=4),
        ), limits="No further questions.")
        self.assertEqual(c.turns.run("shop").reason, "ruling")
        self.assertEqual(self.reload(c).atlas.position("lin"), "shop")

    def test_redisplay_respects_clarification_and_actual_speakers(self):
        c = pine_pass()
        c.requests.turn("ask", "Who will see it?")
        self.assertEqual(c.turns.play("ascent").last.statement, "Who will see it?")
        c.requests.clarify("Only the couple.")
        self.assertEqual(c.turns.play("ascent").last.statement, "Only the couple.")
        self.reload(c).requests.turn("decline", "No, thank you.")
        c.atlas.locate("chen", "shop", reason="Leaves.")
        self.assertIsNone(c.turns.play("ascent").last)

    def test_limit_before_arrival_and_after_arrival_show_the_right_stop(self):
        c = pine_pass()
        c.requests.turn("decline", "No.")
        self.assertEqual(c.turns.run("ascent", limit=2).reason, "limit")
        self.assertEqual(self.reload(c).turns.play("ascent").location, "Pine Pass")

    def test_delivery_to_the_player_can_be_answered_during_a_long_action(self):
        c = courtyard()
        c.tell("mei", "message", "Boatman", "The boat is ready.")
        c.background.plan("call", Ambition("mei", "yard", "Report.",
                          (Relay("li", "message", "Mei"),), target=1), first=2, reason="Boat.")
        plan(c, Step(ACT, FOLD, duration=4))
        self.assertEqual(c.turns.play("letter").last.subject, "message")
        c.turns.respond("answer", "Cast off without me.")
        self.assertEqual(c.turns.event("letter"), "turn/letter/1")
        self.assertEqual(self.reload(c).turns.run("letter").when, 4)

    def test_no_reroll_after_a_setback_or_on_invalid_replay(self):
        c = pine_pass(face=None)
        c.requests.turn("decline", "Leave it.")
        with patch("living_wuxia.turn_checks.randbelow", return_value=2) as draw:
            self.assertEqual(c.turns.run("ascent").reason, "failure")
            c = self.reload(c)
            self.assertEqual(c.turns.run("ascent").outcomes, ())
            data = json.loads(c.dumps())
            finish = data["events"][-1]
            finish[4]["face"] = None
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
            draw.assert_called_once_with(20)

    def test_journal_rejects_inconsistent_steps_bindings_and_consequences(self):
        raw = pine_pass().dumps()
        for edit in ("order", "actor", "receipt", "extent", "duplicate", "version"):
            with self.subTest(edit=edit):
                data = json.loads(raw)
                events = data["events"]
                p, *other = [e for e in events if e[0] == "turn"]
                if edit == "order":
                    p[5].reverse()
                if edit == "actor":
                    p[-2][0][1] = "chen"
                if edit == "receipt":
                    other[0][-1].clear()
                if edit == "extent":
                    other[-1][4] = "369"
                if edit == "duplicate":
                    events.insert(events.index(p) + 1, p)
                if edit == "version":
                    data["format"] = "lw-38"
                with self.assertRaises(ValueError):
                    Chronicle.loads(json.dumps(data))

    def test_turns_preserve_the_complete_rulebook_in_a_sealed_handover(self):
        c = pine_pass()
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            book = Archive(folder / "camp.db", "Pine Pass", rules="Scale IX")
            checkpoint = book.start(c, handover="Chen is waiting. Leave the climb open.")
            rules = Path(__file__).resolve().parents[1] / "rules"
            book.transfer_book(checkpoint, folder / "export", rules_dir=rules)
            copied = open_book(folder / "export", rules_dir=rules).session()
            self.assertEqual(copied.dumps(), c.dumps())
            self.assertEqual(copied.turns.event("ascent"), "turn/ascent/3")

    def test_cancelled_climb_keeps_payment_and_spent_time_without_free_work(self):
        c = pine_pass()
        c.requests.turn("decline", "No.")
        c.turns.cancel("ascent", reason="Head back down.")
        c = self.reload(c)
        self.assertEqual(c.now, 10)
        self.assertEqual(c.reserves.get("qiu", "stamina").amount, 9)
        self.assertEqual(c.markets.balance("qiu"), 6)
        self.assertEqual(c.training.get("plum").completed, ("stride",))
        self.assertFalse(c.directions.pending("ascent"))
        self.assertEqual(c.atlas.position("qiu"), "station")

    def test_north_ferry_performance_is_atomic_and_cannot_be_paid_twice(self):
        c = moth_rice()
        offer, = c.requests.pending()
        self.rejected(c, c.turns.redirect, "miller", reason="Ignore the buyer.")
        c.requests.turn("accept", "Six coppers for the measure.")
        c.turns.redirect("miller", reason="Sell the rice.")
        clause = Clause("act", "Sell the measure.", "luo", agreement=offer.event)
        c.turns.plan("sale", "miller", clause.text, (Step(clause, None),), limits="One.")
        stop = c.turns.run("sale")
        self.assertEqual(stop.reason, "ruling")
        self.assertEqual(c.markets.balance("luo"), 6)

        def sell(session, event=stop.event):
            session.services.set("deal", Service("quay", "Moth rice", 6, provider="miller"),
                                 reason="Agreed price.")
            session.markets.bind_stock("deal", "seed", "The red knot.")
            session.markets.buy("deal", "luo", "miller", stock="seed", share="third")
            session.turns.settle("sale", event, outcome="Six coins change hands.")

        with TemporaryDirectory() as d:
            book = Archive(Path(d) / "camp.db", "Ferry", rules="Scale IX")
            start = book.start(c)
            with self.assertRaises(ValueError):
                book.apply(start, "sell", clause.text, lambda s: sell(s, "wrong"))
            self.assertEqual(book.load(), start)
            after = book.apply(start, "sell", clause.text, sell)
            self.assertEqual(book.apply(start, "sell", clause.text, sell), after)
            self.assertEqual(after.session().markets.balance("miller"), 6)
            self.assertEqual(after.session().harvest.lot("third").holder, "luo")

    def test_only_displayed_messenger_can_receive_direct_speech(self):
        c = ink_fan()
        self.rejected(c, c.turns.respond, "words", "Sure.")
        for answer in ("One cut.", "Try the bell."):
            c.requests.turn("accept", answer, advance=True)
        still = c.scenes.resume()
        c.tell("keeper", still.last.subject, still.last.source, still.last.statement)
        c.scenes.pause("keeper", "Someone repeats the words.", location="Court",
                       last=still.last.subject)
        self.rejected(c, c.turns.respond, "words", "Thank you.")
        self.assertTrue(c.intervals.due())

    def test_permission_does_not_survive_a_declined_offer(self):
        c = moth_rice()
        offer, = c.requests.pending()
        c.requests.turn("decline", "No.")
        c.turns.redirect("miller", reason="Take the sack.")
        clause = Clause("act", "Hand over the sack.", "luo", agreement=offer.event)
        c.turns.plan("sale", "miller", clause.text, (Step(clause, None),), limits="One.")
        self.assertEqual(c.turns.run("sale").reason, "blocked")
        self.rejected(c, c.turns.settle, "sale", "turn/sale/1", outcome="Sold.")

    def cli(self, *args):
        from living_wuxia.__main__ import main
        output = StringIO()
        with patch("sys.argv", ["living_wuxia", *map(str, args)]), redirect_stdout(output):
            main()
        return output.getvalue()

    def test_cli_start_reply_save_play_resume_and_recall(self):
        with TemporaryDirectory() as d:
            a, b, end = [Path(d) / name for name in ("a", "b", "end")]
            show = self.cli("--pine-pass", "--save", a)
            self.assertIn("Birch Station", show)
            self.assertNotIn("Xue", show)
            early = a.read_bytes()
            self.cli("--reply", a, "--decision", "accept", "--say", "Yes.", "--save", b)
            self.assertEqual(Chronicle.loads(b.read_text()).now, 10)
            final = self.cli("--play-on", b, "--save", end)
            self.assertIn("Pine Pass", final)
            self.assertIn("06:23", final)
            self.assertNotIn("Xue", final)
            self.assertEqual(final, self.cli("--resume", end))
            self.assertIn("Three pine needles", self.cli("--resume", end, "--recall", "breath"))
            self.assertEqual(a.read_bytes(), early)

    def test_cli_continues_the_old_festival_without_a_choice_menu(self):
        c = ink_fan()
        for answer in ("One cut.", "Try the bell."):
            c.requests.turn("accept", answer, advance=True)
        with TemporaryDirectory() as d:
            src, dst = Path(d) / "old", Path(d) / "new"
            src.write_text(c.dumps(), encoding="utf-8")
            words = "  Did your mother write that?  "
            output = self.cli("--speak", src, "--say", words, "--save", dst)
            self.assertIn("Did your mother write that?", output)
            other = Chronicle.loads(dst.read_text(encoding="utf-8"))
            self.assertEqual(other.known("yan", "verse/chime")[-1].statement, words)
            self.assertEqual(c.now, other.now)
            self.assertFalse(other.intervals.due())
            self.assertFalse(other.intervals.current())
            self.assertEqual(c.dumps(), src.read_text(encoding="utf-8"))

    def test_cli_custom_turn_on_existing_save_uses_verified_viewpoint_and_resumes(self):
        c = pine_pass()
        c.requests.turn("decline", "No.", advance=True)
        plan_data = dict(key="tea", words="Test the wind. Ask for tea.", limits="No purchase.",
                         steps=[dict(clause=dict(kind="act", text="Test the wind."),
                                     action=["Attempt", dict(goal="Test the wind",
                                             basis="An open window.", outcome="A cool breeze.")],
                                     duration="1/2"),
                                Step(Clause("quote", "Tea?", "guest"), Say("tea", "Qiu")).record()])
        with TemporaryDirectory() as d:
            src, dst, plan_file = [Path(d) / name for name in ("before", "after", "plan")]
            src.write_text(c.dumps(), encoding="utf-8")
            plan_file.write_text(json.dumps(plan_data), encoding="utf-8")
            view = self.cli("--turn", src, "--plan", plan_file, "--save", dst)
            self.assertIn("A cool breeze.", view)
            self.assertNotIn("open window", view)
            other = Chronicle.loads(dst.read_text(encoding="utf-8"))
            self.assertEqual(other.now, Fraction(47, 2))
            self.assertEqual(other.known("guest", "tea")[-1].statement, "Tea?")
            self.rejected(other, other.turns.submit, **plan_data)
            self.rejected(other, other.turns.submit, body="guest", **plan_data)
            self.rejected(other, other.turns.submit, **dict(plan_data, key="bad", steps=[{}]))
            self.assertEqual(src.read_text(encoding="utf-8"), c.dumps())

    def test_fixed_difficulty_setback_leaves_tail_and_retry_needs_changed_basis(self):
        c = courtyard()
        action = TurnAttempt("Read the faded ink", "The words reappear.", scale="One word",
                             difficulty=12, obstacle="The ink has faded.", stake="The address",
                             partial="A family name.", danger="The ink runs.",
                             failure="The paper tears.")
        plan(c, Step(ACT, action, face=10), NOTE)
        stop = c.turns.run("letter")
        self.assertEqual((stop.reason, stop.event), ("partial", "turn/letter/2"))
        self.assertFalse(c.known("mei"))
        c = self.reload(c)
        self.assertEqual(c.turns.run("letter").reason, "complete")
        c.turns.plan("retry", "li", "Try again.", (Step(ACT, action, face=19),), limits="Once.")
        self.assertEqual(c.turns.run("retry").reason, "blocked")
        c.turns.cancel("retry", reason="Use side light instead.")
        retry = replace(action, follows="turn/letter/1", changed="Move the candle.")
        c.turns.plan("side", "li", "Hold it sideways.", (Step(ACT, retry, face=19),), limits="Once.")
        self.assertEqual(c.turns.run("side").reason, "complete")
        self.assertEqual(self.reload(c).rulings.retry_basis("turn/side/1"),
                         ("turn/letter/1", "Move the candle."))

    def test_tied_claims_need_a_keeper_priority_without_leaking_intentions(self):
        c = courtyard()
        for key in ("gift", "visit"):
            c.background.plan(key, Ambition("mei", "yard", "Private wish.",
                              (Invite("li", key, "May I?", "Mei"),), target=1),
                              first=1, reason="Private plans.")
        plan(c, Step(ACT, FOLD, duration=4))
        stop = c.turns.run("letter")
        self.assertEqual(stop.reason, "conflict")
        self.assertTrue(stop.disputed)
        self.assertNotIn("Private", c.turns.play("letter").render())
        self.assertFalse(c.known("li"))
        c.background.act("gift", reason="The packet arrived first.")
        self.assertEqual(c.turns.play("letter").last.subject, "gift")
        self.assertEqual(self.reload(c).now, 1)
